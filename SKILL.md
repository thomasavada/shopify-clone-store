---
name: shopify-clone-store
description: >
  Clone a live Shopify storefront (catalog + visual design) onto a target
  Shopify store using the Shopify AI toolkit and Admin GraphQL. Use when
  the user says clone this Shopify site, replica store, copy this brand
  onto my myshopify store, rebuild jonesroad-style on a test shop, or
  runs /shopify-clone-store. Do not steal theme source. Never commit tokens.
---

# Clone a Shopify storefront onto a target shop

Rebuild a **public Shopify storefront** on a **target shop** the user owns: products, collections, pages, menu, and a matching theme. Source of truth is the live site + Admin API, not memory.

Required inputs (ask if missing):

1. Source URL (e.g. `https://www.example.com`)
2. Target `*.myshopify.com`
3. Admin access: `shpat_` custom-app token **or** `shopify store auth`

Do not copy a merchant's paid/custom theme Liquid from their CDN. Recreate the look with OS 2.0 sections + CSS on Horizon (or a small custom theme).

## 0 · Skills and auth

Load **shopify-admin** + **shopify-use-shopify-cli** when writing/running Admin GraphQL.

`shopify store auth` is **OAuth**. It cannot ingest a `shpat_` token. A `shpat_` token is a custom-app credential — call Admin GraphQL with `X-Shopify-Access-Token`.

If the user pasted `shpat_`, use it via env (`SHOPIFY_ADMIN_TOKEN`). Do not echo the full token in chat, commits, or scripts on disk. Warn them the token is now in the thread and should be rotated if shared.

Minimum scopes for a full clone: `write_products`, `write_publications`, `write_files`, `write_themes`, `write_theme_code`, `write_online_store_pages`, `write_online_store_navigation`, `read_themes`. `write_*` includes read.

Probe:

```
{ shop { name myshopifyDomain } currentAppInstallation { accessScopes { handle } } publications(first: 10) { nodes { id name } } }
```

Note the **Online Store** publication GID. Products/collections must be published there.

OAuth path (no token):

```
shopify store auth --store <shop>.myshopify.com --scopes write_products,write_files,write_themes,write_theme_code,write_online_store_pages,write_online_store_navigation,write_publications
```

Do not add `read_all_orders` or other gated scopes — the CLI connector app will fail the handshake.

## 1 · Capture the source (public)

From the source origin:

- `GET /products.json?limit=250` (paginate `page=` until empty)
- `GET /collections.json?limit=250`
- For merchandising collections: `/collections/<handle>/products.json?limit=250`
- `GET /pages/<handle>.json` for about, faq, shipping, privacy, terms, contact
- Homepage HTML: nav labels + order, announcement, footer columns, hero copy
- CSS signals: `font-family`, button radius, product-card pattern (hover image, ATC+price bar)
- `Shopify.theme` in the page source (confirms it is Shopify)

Skip source products that are not catalog: gift cards, shipping-protection, store-service SKUs.

Save JSON under `/tmp/<brand>-clone/` — not the skill repo.

## 2 · Catalog → target

Delete demo snowboard / Hydrogen products on the target.

Import with `productSet` (`scripts/import_catalog.py` or equivalent). Rules:

- `status: ACTIVE`
- `inventoryPolicy: CONTINUE`, `inventoryItem.tracked: false` so items are buyable
- Unique option values; default `Title` / `Default Title` if none
- Image `filename` **must keep the real extension**. Do not slice the basename — long Shopify filenames truncated at 80 chars drop `.jpg` and fail with `Provided filename extension must match original source`
- Prefix `https:` on `//cdn...` URLs
- After create, `publishablePublish` to the Online Store publication
- `productSet` with many files/variants: `synchronous: false` and poll `productOperation`

Then:

- `collectionCreate` for the merchandising set the **live nav** uses (not every internal collection)
- `collectionAddProducts` by handle map
- Publish collections
- `menuUpdate` **main-menu** to match the live header link order (usually 4–6 items, not 9+)
- `pageCreate` / `pageUpdate` for captured pages (`isPublished: true`)

## 3 · Theme (rebuild, don't steal)

Duplicate or restyle **Horizon** on the target. Add custom sections (`jrb-*` style names are fine; prefix with a short brand slug).

Minimum overlay:

- `sections/<slug>-header.liquid` + `header-group.json`
- `sections/<slug>-footer.liquid` + `footer-group.json`
- Homepage sections: announcement, hero, featured product grid, collections, founder/quote, values
- `sections/<slug>-product.liquid` + `templates/product.json`
- `sections/<slug>-collection.liquid` + `templates/collection.json`
- `assets/<slug>.css` + `assets/<slug>.js` linked from `layout/theme.liquid`

**Header:** copy the live top-nav labels and count. Centered wordmark. Right: shade/search/cart. Too many links collide with the logo.

**Product cards:** square media, hover second image, condensed uppercase title, black bar `Shop now` + price.

**PDP (beauty/shade products):** two columns (inline `grid-template-columns` **cannot** be overridden by a `<style>` media query — put layout in the CSS file). Shade **chips**, not a `<select>`. ATC button with price on the right. Accordions for description / how-to. Variant click must set `input[name=id]` **and** swap the main image from `variant.featured_image`.

**Hero gotchas:**

- `image_picker` values like `shopify://shop_images/file.webp` often stay blank if Shopify transcoded to `.png`
- `file_url` / `file_img_url` can render an empty `src` and Shopify drops the `<img>`
- Hardcode a same-origin Files CDN URL that `curl -I` returns 200: `https://<shop>.myshopify.com/cdn/shop/files/<file>.png?width=2400`
- Match `aspect-ratio` to the asset (a 3:1 still in a 16:9 box + white type on white crop = “hero missing”)
- Light stills need **dark type**, `object-position: right center` if the product sits on one side

Upload logos/section images with `fileCreate`. Wait until `fileStatus: READY`.

`themeFilesUpsert` then `themePublish` the theme you edited.

## 4 · Verify in the browser

Development stores are often password-gated (`/password`). Try the password the user gives (common: `1`). Then walk:

1. Home — hero image visible, nav matches live, cards + hover
2. Collection — grid of cloned products
3. PDP — shade chips, image swap, add to cart
4. Cart — line item + count

If CSS/Liquid looks stale, cache-bust (`?v=`) or confirm `themeFilesUpsert` actually wrote the file you think you wrote.

## Hard stops

- Do not unzip or rehost the source shop's theme assets as a theme
- Do not commit `shpat_`, `.env`, or `/tmp` dumps
- Do not request gated scopes on `shopify store auth`
- Do not claim pixel-perfect if licensed fonts / apps (reviews, quiz, Klaviyo) were not installed
