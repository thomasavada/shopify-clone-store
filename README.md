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

Preferred: [Skills CLI](https://github.com/vercel-labs/skills) (`npx skills`). The repo has `SKILL.md` at the root, so `owner/repo` works.

Preview (no install):

```bash
npx skills add thomasavada/shopify-clone-store --list
```

**Grok, user-wide** (all projects → `~/.grok/skills/`):

```bash
npx skills add thomasavada/shopify-clone-store -g -a grok -y
```

**Claude Code, user-wide** (`~/.claude/skills/`):

```bash
npx skills add thomasavada/shopify-clone-store -g -a claude-code -y
```

**Both agents, user-wide:**

```bash
npx skills add thomasavada/shopify-clone-store -g -a grok -a claude-code -y
```

**This repo only** (omit `-g`; lands in `./.grok/skills/` when `-a grok`):

```bash
npx skills add thomasavada/shopify-clone-store -a grok -y
```

Interactive (CLI detects agents and asks scope):

```bash
npx skills add thomasavada/shopify-clone-store
```

Update / remove:

```bash
npx skills update shopify-clone-store -g -y
npx skills remove shopify-clone-store -g -a grok -y
npx skills ls -g -a grok
```

`-g` = user (`~/.<agent>/skills/`). No `-g` = project (`./.<agent>/skills/`). `-y` skips prompts. `--copy` if you cannot symlink.

The skill appears in Grok’s slash menu within a few seconds.

**git clone** (if you do not want the Skills CLI):

```bash
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.grok/skills/shopify-clone-store
git clone https://github.com/thomasavada/shopify-clone-store.git .grok/skills/shopify-clone-store
git -C ~/.grok/skills/shopify-clone-store pull
```

The clone **is** the skill directory. `SKILL.md` must sit at `<scope>/shopify-clone-store/SKILL.md`, not one folder deeper.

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
