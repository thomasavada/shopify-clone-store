# shopify-clone-store

Clone a **public Shopify storefront** (catalog + look) onto a shop you own. Rebuilds Horizon / OS 2.0 — does not steal the source theme.

Agent procedure: [SKILL.md](SKILL.md). This file is for humans.

## Install

```bash
npx skills add thomasavada/shopify-clone-store -g -a grok -y
```

That is the [Skills CLI](https://github.com/vercel-labs/skills). `SKILL.md` is at the repo root, so `owner/repo` works. `-g` = user-wide (`~/.grok/skills/`). `-a grok` = Grok Build. `-y` skips prompts.

Preview without installing:

```bash
npx skills add thomasavada/shopify-clone-store --list
```

| Target | Command |
|---|---|
| Grok, all projects | `npx skills add thomasavada/shopify-clone-store -g -a grok -y` |
| Claude Code, all projects | `npx skills add thomasavada/shopify-clone-store -g -a claude-code -y` |
| Grok + Claude | `npx skills add thomasavada/shopify-clone-store -g -a grok -a claude-code -y` |
| This repo only (Grok) | `npx skills add thomasavada/shopify-clone-store -a grok -y` |
| Interactive | `npx skills add thomasavada/shopify-clone-store` |

Omit `-g` to install into the current project (`./.grok/skills/` when `-a grok`). Add `--copy` if the machine cannot symlink.

The skill shows up in Grok’s slash menu within a few seconds.

### Update / remove / list

```bash
npx skills update shopify-clone-store -g -y
npx skills remove shopify-clone-store -g -a grok -y
npx skills ls -g -a grok
```

### git clone (no Skills CLI)

```bash
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.grok/skills/shopify-clone-store
# or this repo only:
git clone https://github.com/thomasavada/shopify-clone-store.git .grok/skills/shopify-clone-store
git -C ~/.grok/skills/shopify-clone-store pull
```

The clone **is** the skill directory. `SKILL.md` must sit at `<scope>/shopify-clone-store/SKILL.md`, not one folder deeper.

## Run

```
/shopify-clone-store https://www.example.com your-dev.myshopify.com
```

- TUI: `/skills shopify-clone-store`
- Automatic: Grok invokes it when the prompt matches the skill description

No source URL? The agent offers brands from [references/clone-roster.md](references/clone-roster.md) after probing `products.json`.

## Auth (OAuth, not API key)

Default is Shopify CLI OAuth. Do not paste a `shpat_` Admin token unless the CLI handshake fails.

```bash
shopify store auth --store your-dev.myshopify.com --scopes write_products,write_files,write_themes,write_theme_code,write_online_store_pages,write_online_store_navigation,write_publications
# click Install in Admin, then:
shopify store execute --store your-dev.myshopify.com --query '{ shop { name } }' --json
```

Full flow: [SKILL.md](SKILL.md) Step 2.

## Catalog helper (optional)

CLI must already be authed for that shop:

```bash
curl -sS "https://www.example.com/products.json?limit=250" -o /tmp/products.json
export SHOPIFY_STORE='your-dev.myshopify.com'
export PRODUCTS_JSON=/tmp/products.json
python3 <SKILL_DIR>/scripts/import_catalog.py
```

`<SKILL_DIR>` is the directory that contains this skill’s `SKILL.md`. `SHOPIFY_ADMIN_TOKEN` is the `shpat_` fallback only.

## Layout

Matches `/create-skill`:

```
shopify-clone-store/
├── SKILL.md
├── scripts/
│   └── import_catalog.py
└── references/
    ├── checklist.md
    └── clone-roster.md
```

## Hard rules

- Rebuild Horizon / OS 2.0 sections. Do not unzip the source shop’s theme.
- Never commit tokens, `.env`, or `/tmp` dumps.
- Licensed fonts and third-party apps (reviews, quizzes) will not 1:1.
