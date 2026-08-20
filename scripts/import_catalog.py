#!/usr/bin/env python3
"""Import a public Shopify products.json dump into a target shop via productSet.

Env:
  SHOPIFY_ADMIN_TOKEN   shpat_… (required)
  SHOPIFY_STORE         foo.myshopify.com (required)
  PRODUCTS_JSON         path to products.json (default: ./products.json)
  PUBLICATION_ID        gid://shopify/Publication/… (optional; probed if empty)
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urlparse

API_VERSION = "2025-10"
SKIP = {"gift-card", "package-protection"}
TOKEN = os.environ["SHOPIFY_ADMIN_TOKEN"]
STORE = os.environ["SHOPIFY_STORE"].replace("https://", "").rstrip("/")
API = f"https://{STORE}/admin/api/{API_VERSION}/graphql.json"
PRODUCTS_JSON = Path(os.environ.get("PRODUCTS_JSON", "products.json"))

PRODUCT_SET = """
mutation productSet($synchronous: Boolean!, $input: ProductSetInput!) {
  productSet(synchronous: $synchronous, input: $input) {
    product { id handle }
    productSetOperation { id status }
    userErrors { field message code }
  }
}
"""
PRODUCT_OP = """
query productOperation($id: ID!) {
  productOperation(id: $id) {
    ... on ProductSetOperation {
      status
      product { id handle }
      userErrors { field message }
    }
  }
}
"""


def gql(query: str, variables: dict | None = None, retries: int = 6):
    payload = {"query": query}
    if variables is not None:
        payload["variables"] = variables
    body = json.dumps(payload).encode()
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(
            API,
            data=body,
            headers={
                "Content-Type": "application/json",
                "X-Shopify-Access-Token": TOKEN,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.load(resp)
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                last = raw
                continue
            raise RuntimeError(f"HTTP {e.code}: {raw[:800]}") from e
        if data.get("errors"):
            msg = json.dumps(data["errors"])[:800]
            if "throttl" in msg.lower():
                time.sleep(2 + attempt * 2)
                last = msg
                continue
            raise RuntimeError(msg)
        return data["data"]
    raise RuntimeError(f"retries exhausted: {last}")


def abs_url(url: str | None) -> str | None:
    if not url:
        return None
    if url.startswith("//"):
        return "https:" + url
    if url.startswith("http"):
        return url
    return url


def filename_for(handle: str, idx: int, url: str) -> str:
    path = unquote(urlparse(url).path)
    base = os.path.basename(path) or f"{handle}-{idx}.jpg"
    if "." not in base:
        base += ".jpg"
    stem, ext = os.path.splitext(base)
    keep = 80 - len(ext) - len(str(idx)) - len(handle) - 2
    return f"{handle[:20]}-{idx}-{stem[: max(keep, 8)]}{ext}"


def publication_id() -> str | None:
    env = os.environ.get("PUBLICATION_ID")
    if env:
        return env
    data = gql("{ publications(first: 10) { nodes { id name } } }")
    for n in data["publications"]["nodes"]:
        if n["name"] == "Online Store":
            return n["id"]
    return None


def publish(resource_id: str, pub: str | None):
    if not pub:
        return
    gql(
        """
        mutation publishablePublish($id: ID!, $input: [PublicationInput!]!) {
          publishablePublish(id: $id, input: $input) { userErrors { message } }
        }
        """,
        {"id": resource_id, "input": [{"publicationId": pub}]},
    )


def wait_op(op_id: str, timeout: int = 180) -> dict:
    start = time.time()
    while time.time() - start < timeout:
        op = gql(PRODUCT_OP, {"id": op_id})["productOperation"]
        if op and op.get("status") in ("COMPLETE", "COMPLETED"):
            return op
        if op and op.get("status") in ("FAILED", "CANCELED", "CANCELLED"):
            raise RuntimeError(op)
        time.sleep(1.2)
    raise TimeoutError(op_id)


def build_input(product: dict) -> dict:
    handle = product["handle"]
    options = product.get("options") or []
    variants = product.get("variants") or []
    images = product.get("images") or []

    option_defs = []
    for opt in options:
        seen = []
        for val in opt.get("values") or []:
            name = (val or "Default Title").strip() or "Default Title"
            if name not in seen:
                seen.append(name)
        if not seen:
            seen = ["Default Title"]
        option_defs.append(
            {
                "name": opt.get("name") or "Title",
                "position": opt.get("position") or (len(option_defs) + 1),
                "values": [{"name": n} for n in seen],
            }
        )
    if not option_defs:
        option_defs = [{"name": "Title", "values": [{"name": "Default Title"}]}]

    files, seen_src = [], set()
    for idx, img in enumerate(images, start=1):
        src = abs_url(img.get("src"))
        if not src or src in seen_src:
            continue
        seen_src.add(src)
        files.append(
            {
                "originalSource": src,
                "alt": product["title"],
                "filename": filename_for(handle, idx, src),
                "contentType": "IMAGE",
            }
        )

    variant_inputs = []
    for v in variants:
        option_values = []
        for i, opt in enumerate(option_defs):
            name = (v.get(f"option{i + 1}") or "Default Title").strip() or "Default Title"
            option_values.append({"optionName": opt["name"], "name": name})
        row = {
            "optionValues": option_values,
            "price": v.get("price") or "0.00",
            "taxable": bool(v.get("taxable", True)),
            "inventoryPolicy": "CONTINUE",
            "inventoryItem": {
                "tracked": False,
                "requiresShipping": bool(v.get("requires_shipping", True)),
                "sku": v.get("sku") or "",
            },
        }
        if v.get("compare_at_price"):
            row["compareAtPrice"] = v["compare_at_price"]
        feat = abs_url((v.get("featured_image") or {}).get("src"))
        if feat:
            row["file"] = {
                "originalSource": feat,
                "alt": f"{product['title']} {v.get('title') or ''}".strip(),
                "filename": filename_for(handle, 0, feat),
                "contentType": "IMAGE",
            }
        variant_inputs.append(row)

    tags = product.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]

    return {
        "title": product["title"],
        "handle": handle,
        "descriptionHtml": product.get("body_html") or "",
        "vendor": product.get("vendor") or "",
        "productType": product.get("product_type") or "",
        "tags": tags,
        "status": "ACTIVE",
        "productOptions": option_defs,
        "variants": variant_inputs,
        "files": files,
    }


def existing_handles() -> set[str]:
    found, cursor = set(), None
    while True:
        after = f', after: "{cursor}"' if cursor else ""
        data = gql(
            f"{{ products(first: 50{after}) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ handle }} }} }}"
        )
        conn = data["products"]
        found.update(n["handle"] for n in conn["nodes"])
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]
    return found


def main():
    products = json.loads(PRODUCTS_JSON.read_text())["products"]
    pub = publication_id()
    have = existing_handles()
    todo = [p for p in products if p["handle"] not in SKIP]
    print(f"import {len(todo)} products → {STORE} (skip {len(products) - len(todo)})")
    for i, product in enumerate(todo, start=1):
        handle = product["handle"]
        if handle in have:
            print(f"[{i}/{len(todo)}] skip {handle}")
            continue
        payload = build_input(product)
        sync = len(payload["files"]) <= 6 and len(payload["variants"]) <= 8
        print(f"[{i}/{len(todo)}] {handle} v={len(payload['variants'])} img={len(payload['files'])} sync={sync}")
        data = gql(PRODUCT_SET, {"synchronous": sync, "input": payload})
        result = data["productSet"]
        if result["userErrors"]:
            print("  userErrors", result["userErrors"])
            continue
        pid = None
        if result.get("product"):
            pid = result["product"]["id"]
        elif result.get("productSetOperation"):
            op = wait_op(result["productSetOperation"]["id"])
            pid = (op.get("product") or {}).get("id")
        if pid:
            publish(pid, pub)
            have.add(handle)
        time.sleep(0.2)


if __name__ == "__main__":
    main()
