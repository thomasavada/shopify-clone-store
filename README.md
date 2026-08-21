# shopify-clone-store

Clone a **public Shopify storefront** (catalog + look) onto a shop you own. Rebuilds Horizon / OS 2.0 — does not steal the source theme.

Works with **Claude Code** (default), **Grok Build**, and **OpenAI Codex**. Agent procedure: [SKILL.md](SKILL.md). This file is for humans.

## Prerequisites

This skill is a clone playbook. Store writes go through **Shopify CLI OAuth** (`shopify store auth` + `shopify store execute`). GraphQL/Liquid help comes from the **[Shopify AI Toolkit](https://shopify.dev/docs/apps/build/ai-toolkit)**. You need both.

### 1. Shopify CLI

```bash
npm install -g @shopify/cli@latest
shopify version
```

### 2. Shopify AI Toolkit

Official plugin per host ([docs](https://shopify.dev/docs/apps/build/ai-toolkit)):

| Agent | Install | Check |
|---|---|---|
| **Claude Code** (default) | `claude plugin install shopify-ai-toolkit@claude-plugins-official` | `claude plugin list` lists `shopify-ai-toolkit` |
| **Codex** | `codex plugin add shopify@openai-curated` | Restart Codex; `shopify-admin` / `shopify-use-shopify-cli` appear as skills |
| **Grok** | no official plugin — install the skills: `npx skills add Shopify/shopify-ai-toolkit -g -a grok -y` | `npx skills ls -g -a grok` includes `shopify-admin` and `shopify-use-shopify-cli` |

Then restart the agent. You are ready when **both** are true:

- Skills include `shopify-admin` and `shopify-use-shopify-cli`
- `shopify store execute --help` prints the CLI help

Fallback if the plugin path is unavailable (any agent):

```bash
npx skills add Shopify/shopify-ai-toolkit -g -a claude-code -y   # or -a grok / -a codex
```

Manual skills do not auto-update. Prefer the plugin on Claude and Codex.

## Install this skill

Default — **Claude Code**, user-wide (`~/.claude/skills/`):

```bash
npx skills add thomasavada/shopify-clone-store -g -a claude-code -y
```

That is the [Skills CLI](https://github.com/vercel-labs/skills). `SKILL.md` is at the repo root, so `owner/repo` works. `-g` = user-wide. `-y` skips prompts.

Preview without installing:

```bash
npx skills add thomasavada/shopify-clone-store --list
```

| Target | Command |
|---|---|
| Claude Code, all projects **(default)** | `npx skills add thomasavada/shopify-clone-store -g -a claude-code -y` |
| Grok, all projects | `npx skills add thomasavada/shopify-clone-store -g -a grok -y` |
| Codex, all projects | `npx skills add thomasavada/shopify-clone-store -g -a codex -y` |
| Claude + Grok + Codex | `npx skills add thomasavada/shopify-clone-store -g -a claude-code -a grok -a codex -y` |
| This repo only (Claude) | `npx skills add thomasavada/shopify-clone-store -a claude-code -y` |
| Interactive | `npx skills add thomasavada/shopify-clone-store` |

Omit `-g` to install into the current project (`./.claude/skills/` when `-a claude-code`). Add `--copy` if the machine cannot symlink.

The skill shows up in the slash menu within a few seconds.

### Update / remove / list

```bash
npx skills update shopify-clone-store -g -y
npx skills remove shopify-clone-store -g -a claude-code -y
npx skills ls -g -a claude-code
```

Swap `-a claude-code` for `-a grok` or `-a codex` as needed.

### git clone (no Skills CLI)

```bash
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.claude/skills/shopify-clone-store
# Grok:
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.grok/skills/shopify-clone-store
# Codex:
git clone https://github.com/thomasavada/shopify-clone-store.git ~/.codex/skills/shopify-clone-store
```

The clone **is** the skill directory. `SKILL.md` must sit at `<scope>/shopify-clone-store/SKILL.md`, not one folder deeper.

## Run

```
/shopify-clone-store https://www.example.com your-dev.myshopify.com
```

- TUI: `/skills shopify-clone-store`
- Automatic: the agent invokes it when the prompt matches the skill description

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
