# shopify-clone-store

Grok skill: clone a **public Shopify storefront** (catalog + look) onto a shop you own. Agent procedure is [SKILL.md](SKILL.md) — this file is install only.

Layout matches `/create-skill`:

```
shopify-clone-store/
├── SKILL.md
├── scripts/
│   └── import_catalog.py
└── references/
    ├── checklist.md
    └── clone-roster.md
```

## Install

**User** (all projects) — default if you are not inside a repo:

```bash
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.grok/skills/shopify-clone-store
```

**Project** (this repo only):

```bash
git clone https://github.com/thomasavada/shopify-clone-store.git .grok/skills/shopify-clone-store
```

The clone **is** the skill directory. `SKILL.md` must sit at `<scope>/shopify-clone-store/SKILL.md`, not one folder deeper.

```bash
git -C ~/.grok/skills/shopify-clone-store pull
```

Claude Code: same tree under `~/.claude/skills/shopify-clone-store`.

The skill appears in the slash menu within a few seconds (skills reload when files change).

## Run

- Slash: `/shopify-clone-store https://www.example.com your-dev.myshopify.com`
- TUI: `/skills shopify-clone-store`
- Automatic: Grok invokes it when the prompt matches the skill description

Auth is **OAuth** (`shopify store auth` + `shopify store execute`). Do not paste an Admin API key unless the CLI handshake fails. Flow: [SKILL.md](SKILL.md) Step 2.

Catalog helper (optional; CLI must already be authed for that shop):

```bash
curl -sS "https://www.example.com/products.json?limit=250" -o /tmp/products.json
export SHOPIFY_STORE='your-dev.myshopify.com'
export PRODUCTS_JSON=/tmp/products.json
python3 <SKILL_DIR>/scripts/import_catalog.py
```

`<SKILL_DIR>` is the directory that contains this skill's `SKILL.md`. `SHOPIFY_ADMIN_TOKEN` is the `shpat_` fallback only.

## Hard rules

- Rebuild Horizon / OS 2.0 sections. Do not unzip the source shop’s theme.
- Never commit tokens, `.env`, or `/tmp` dumps.
- Licensed fonts and third-party apps (reviews, quizzes) will not 1:1.
