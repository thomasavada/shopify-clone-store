# shopify-clone-store

Agent skill: clone a **public Shopify storefront** (catalog + look) onto a shop you own, using the **Shopify AI toolkit** (Admin GraphQL) — not by stealing the source theme.

Triggers: `/shopify-clone-store`, “clone this Shopify site to my store”, “replica store”.

## Install

`SKILL.md` is at the repo root. Clone **into** the host skills directory:

```bash
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.grok/skills/shopify-clone-store
# or
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.claude/skills/shopify-clone-store
```

```bash
git -C ~/.grok/skills/shopify-clone-store pull
```

Then `/shopify-clone-store`.

No source URL? The agent offers Chase Chappell storefronts from [references/clone-roster.md](references/clone-roster.md) (Medicube, Cecred, Grüns, True Classic, …) after probing `products.json`.

## What a run needs

| Input | Example |
|---|---|
| Source storefront | `https://www.jonesroadbeauty.com` |
| Target shop | `your-dev.myshopify.com` |
| Auth | custom-app `shpat_` **or** `shopify store auth` |

`shopify store auth` is OAuth. It cannot ingest a `shpat_` token. The skill uses the token as `X-Shopify-Access-Token` when you paste one.

## Catalog helper (optional)

```bash
curl -sS "https://www.example.com/products.json?limit=250" -o /tmp/products.json
export SHOPIFY_ADMIN_TOKEN='shpat_…'   # do not commit
export SHOPIFY_STORE='your-dev.myshopify.com'
export PRODUCTS_JSON=/tmp/products.json
python3 ~/.grok/skills/shopify-clone-store/scripts/import_catalog.py
```

Theme rebuild, menus, pages, and browser QA stay in the agent following `SKILL.md`.

The agent scores the run against [references/checklist.md](references/checklist.md) and loops (max 4) until required rows PASS.

## Hard rules

- Rebuild Horizon / OS 2.0 sections. Do not unzip the source shop’s theme.
- Never commit tokens, `.env`, or `/tmp` dumps.
- Licensed fonts and third-party apps (reviews, quizzes) will not 1:1.

## Layout

```
SKILL.md
README.md
LICENSE
references/checklist.md
references/clone-roster.md
scripts/import_catalog.py
```
