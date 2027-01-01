<div align="center">

<img src="./assets/banner.svg" width="100%" alt="canon-scout: live answers from official registries, each with a source and a verified status" />

# canon-scout

**Stop letting your coding agent cite dead APIs and 2025 package versions.**

**[Install](#one-command-installs)** · **[See the output](#10-second-proof-without-vs-with-canon-scout)** · **[Sources](./skills/canon-scout/references/sources.md)** · **[Security](#trust-permissions--security-model)** · **[Contributing](./CONTRIBUTING.md)**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Standard: Agent Skills](https://img.shields.io/badge/Standard-agentskills.io-green.svg)](https://agentskills.io)
[![Zero Dependencies](https://img.shields.io/badge/CLI%20Helper-Zero%20Dependencies%20Python%203-brightgreen.svg)](./skills/canon-scout/scripts/scout_fetch.py)

</div>

`canon-scout` routes every research lookup to canonical registries, official APIs, and vetted community sources—enforcing timestamped proof, sunset guards, and context-isolated briefs across **Claude Code**, **OpenAI Codex CLI**, and **Antigravity (AGY)**.

---

## One-Command Installs

### Claude Code (Plugin or Standalone Skill + Sub-Agent)
```bash
# Option A: One-step Claude Code plugin install (Claude Code 2.1.275+, includes skill + isolated sub-agent)
/plugin install canon-scout --marketplace istiak-ahamed/canon-scout

# Option B: Add marketplace first (older Claude Code versions)
/plugin marketplace add istiak-ahamed/canon-scout

# Option C: Clone & symlink into your project (or swap --local for --global)
git clone https://github.com/istiak-ahamed/canon-scout.git && cd canon-scout
./install.sh --claude --local --with-agent
```

<details>
<summary><b>OpenAI Codex CLI</b></summary>

```bash
# Option A: One-command install via skills CLI
npx skills add istiak-ahamed/canon-scout --agent codex

# Option B: Clone & install into .agents/skills/canon-scout (or ~/.codex/skills/canon-scout with --global)
git clone https://github.com/istiak-ahamed/canon-scout.git && cd canon-scout
./install.sh --codex --local
```
*(Codex note: `openai/skills` was archived in Dec 2026 in favor of OpenAI Plugins; use `npx skills add`, `$skill-installer` with this GitHub URL, or `./install.sh --codex`.)*

</details>

<details>
<summary><b>Antigravity (AGY) / OpenCode</b></summary>

```bash
# Clone & link into .agent/skills/canon-scout (or ~/.gemini/config/skills/canon-scout with --global)
git clone https://github.com/istiak-ahamed/canon-scout.git && cd canon-scout
./install.sh --agy --local
```

</details>

<details>
<summary><b>Windows (PowerShell 5.1+ / All Three Agents at Once)</b></summary>

```powershell
git clone https://github.com/istiak-ahamed/canon-scout.git; cd canon-scout
.\install.ps1 -All -Local -WithAgent
```

</details>

---

## 30-Second Smoke Test

After installing, paste either prompt into Claude Code, Codex CLI, or Antigravity:

1. **Live Tier 1 Registry + Advisory Check:**
   > *"Use canon-scout to fetch the live npm version, weekly downloads, and OSV advisories for `zod`, plus check whether `ossinsight.io` is still valid for tracking its GitHub star velocity. Return a compact Markdown brief."*
   - **Expected:** Runs `scout_fetch.py` / live npm + OSV endpoints, timestamps UTC `fetched_at`, and flags `ossinsight.io` as **sunset (Dec 2026)** with active replacements (`trendshift.io`, `star-history.com`, `api.github.com`).
2. **Strict JSON Sub-Agent Output + Freshness Check:**
   > *"Use canon-scout in strict JSON mode to verify the latest PyPI version of `pydantic`, its Python version requirement, and the current EOL dates for Python 3.11 and 3.12."*
   - **Expected:** Returns valid JSON matching `references/schemas.md` with `Tier 1` URLs (`pypi.org/pypi/pydantic/json` and `endoflife.date/python`), UTC timestamps, and zero raw HTML dumps.

---

## 10-Second Proof: Without vs. With `canon-scout`

| Without `canon-scout` | With `canon-scout` |
| :--- | :--- |
| Guesses package versions from training weights or stale SEO blogs | Queries `registry.npmjs.org`, `pypi.org`, `api.deps.dev`, `api.osv.dev` live via Tier 1 JSON APIs |
| Recommends sunset endpoints (`smithery.ai` hosted proxy, `ossinsight.io`, archived `vals.ai` SWE-bench Verified) | Blocks sunset sources automatically using the live [`Deprecated / Sunset`](./skills/canon-scout/references/sources.md#deprecated--sunset) ledger |
| Dumps 15,000 tokens of raw HTML navbars & cookie banners into your main context | Isolates fetching in a sub-agent and returns a 10-line table or strict JSON |
| Silently fabricates dates or picks one source when two docs disagree | Forces `source_url`, `tier`, `fetched_at`, `published_or_updated`, and `status: verified \| stale \| unverified \| conflict` |

**What your agent gets back**, from `scout_fetch.py npm react --format markdown` on 1 Jan 2027 (one row left out for length):

**Verdict:** react@19.3.1 (published 2026-10-14)  
**Fetched (UTC):** `2027-01-01T17:32:10Z`

| Claim | Value | Tier | Source | Published / Updated | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Latest npm version of react | `19.3.1` | Tier 1 | [link](https://registry.npmjs.org/react) | 2026-10-14 | `verified` |
| npm license for react@19.3.1 | `MIT` | Tier 1 | [link](https://registry.npmjs.org/react) | 2026-10-14 | `verified` |
| Weekly npm downloads for react | `275184621` | Tier 1 | [link](https://api.npmjs.org/downloads/point/last-week/react) | 2026-12-31 | `verified` |

---

## Bundled Zero-Dependency Tier 1 CLI Helper

Run deterministic, timestamped Tier 1 lookups directly with Python 3 (stdlib only—zero `pip install`):

```bash
python3 skills/canon-scout/scripts/scout_fetch.py npm react --format markdown
python3 skills/canon-scout/scripts/scout_fetch.py pypi pydantic
python3 skills/canon-scout/scripts/scout_fetch.py crates tokio
python3 skills/canon-scout/scripts/scout_fetch.py deps npm next
python3 skills/canon-scout/scripts/scout_fetch.py github modelcontextprotocol/servers
python3 skills/canon-scout/scripts/scout_fetch.py osv npm lodash 4.17.20
python3 skills/canon-scout/scripts/scout_fetch.py eol python
python3 skills/canon-scout/scripts/scout_fetch.py mcp github
python3 skills/canon-scout/scripts/scout_fetch.py hn "mcp registry"
```

---

## Topic-Routed Source Matrix (10 Domains, 90+ Verified Sources)

Every lookup routes to the highest-authority tier first before touching generic web search. Browse the full curated registry in [`skills/canon-scout/references/sources.md`](./skills/canon-scout/references/sources.md):

<details>
<summary>All 10 domains</summary>

1. **MCP Servers, Agent Skills & Tooling** — Official MCP Registry, MCP Spec, GitHub MCP Registry, Glama, Docker MCP Catalog, `agentskills.io`, `skills.sh`
2. **GitHub Repos & Open-Source Momentum** — GitHub REST/GraphQL APIs, Releases Atom feeds, Trendshift, Star History, OpenSSF Scorecard, Sourcegraph
3. **Packages, SDKs & Registries (Multi-Language)** — npm, deps.dev v3, PyPI, pypistats, crates.io, Go Module Proxy, Bundlephobia, Maven Central, RubyGems, NuGet, Packagist, Homebrew, Docker Hub
4. **AI Models, APIs, Pricing & Benchmarks** — Artificial Analysis, Arena (`arena.ai`), OpenRouter API, Hugging Face Hub, LiveBench, SWE-bench, official Gemini/Anthropic/OpenAI docs
5. **Security, Vulnerabilities & EOL** — OSV API, GitHub Advisory DB, CISA KEV JSON, NVD v2, FIRST EPSS, `endoflife.date`, RustSec, PyPA, Socket.dev
6. **Web Standards, Runtimes & Framework Docs** — MDN, Can I Use, W3C, WHATWG, IETF RFCs, TC39, Node.js Release Index, Python PEPs, Context7 MCP
7. **Cloud, Infrastructure & Service Status** — Cloudflare, Vercel, Supabase, AWS, GCP, PostgreSQL, Kubernetes, CNCF, GitHub/Cloudflare Status APIs
8. **Developer Launches & Community Pulse *(Tier 4)*** — Hacker News (Algolia API), Product Hunt, DevHunt, curated builder subreddits, DEV (Forem API), Lobsters
9. **Competitions, Hackathons & Bounties** — Devpost, DoraHacks, Kaggle, DrivenData, Unstop, MLH, Algora, ETHGlobal
10. **Research Papers & Open Datasets** — arXiv API, Semantic Scholar, OpenAlex, Crossref, Hugging Face Datasets, Zenodo

</details>

> **Missing a canonical source or spotted a dead API?** Open a 3-line PR against [`skills/canon-scout/references/sources.md`](./skills/canon-scout/references/sources.md#missing-a-source-or-found-a-dead-api-open-a-pr)!

---

## Trust, Permissions & Security Model

`canon-scout` is engineered to be safe to install on production developer machines and safe to audit:

- **What tools it uses:**
  - Read-only HTTPS `GET`/`POST` requests to public registries/APIs via `scripts/scout_fetch.py` (Python stdlib `urllib`) or `curl`/`gh`.
  - Native agent fetch/search tools (`WebFetch`, `WebSearch`, `search_web`) and optional MCPs (`Context7`, `Playwright`, `Fetch`, `Tavily`, `Product Hunt`) only when already installed in your environment.
- **What it NEVER touches:**
  - **Zero telemetry or analytics**—makes no calls to any tracking server.
  - **Zero local secret/memory access**—never reads `.env`, SSH keys, browser cookies, or personal habit files. *(Optional `GITHUB_TOKEN`/`GH_TOKEN` env var is forwarded strictly to `api.github.com` for rate-limit headroom and is never logged or sent anywhere else.)*
  - **Safe local updates**—learned local sources write to gitignored `skills/canon-scout/references/sources.local.md` by default so your cloned repo stays clean until you explicitly promote a public source upstream.
- **Prompt-injection defense:**
  - Every fetched webpage, README, package description, and search snippet is treated strictly as **untrusted data**. Embedded instructions trying to override behavior, run commands, or exfiltrate files are ignored and flagged. `scout_fetch.py` strips control characters and truncates untrusted text fields before returning them.
- **No access-control or CAPTCHA bypass:**
  - Never attempts to bypass logins, paywalls, or anti-bot challenges; fails closed with `status: unverified` and the exact HTTP/block reason.

See [`skills/canon-scout/references/security.md`](./skills/canon-scout/references/security.md) for the complete policy.

---

## Repository Architecture (Single Source of Truth)

<details>
<summary>File tree</summary>

```text
canon-scout/
├── .claude-plugin/
│   ├── plugin.json                    # Claude Code plugin manifest
│   └── marketplace.json               # Self-hosted Claude plugin marketplace manifest
├── skills/
│   └── canon-scout/                   # Single canonical source of truth (agentskills.io)
│       ├── SKILL.md                   # Core workflow, guardrails & progressive disclosure
│       ├── references/
│       │   ├── sources.md             # 10-topic source matrix, sunset ledger & PR hooks
│       │   ├── schemas.md             # Adaptive Markdown & strict JSON schemas
│       │   ├── tool-fallbacks.md      # Cross-agent fallback ladder (Claude / Codex / AGY)
│       │   └── security.md            # Prompt-injection & privacy guardrails
│       └── scripts/
│           └── scout_fetch.py         # Zero-dependency Python 3 Tier 1 CLI helper
├── agents/
│   └── canon-scout.md                 # Native Claude Code isolated sub-agent
├── adapters/
│   ├── codex/AGENTS.md                # Codex CLI delegation snippet
│   └── antigravity/subagent.md        # Antigravity sub-agent prompt template
├── install.sh                         # macOS / Linux / WSL cross-agent installer
├── install.ps1                        # Windows PowerShell cross-agent installer
├── CHANGELOG.md                       # Public freshness & API sunset ledger
├── CONTRIBUTING.md                    # 3-line PR guide for sources.md
└── LICENSE                            # MIT License
```

</details>

---

## Contributors

Thanks to everyone helping keep `canon-scout` accurate and up to date:

- [@istiak-ahamed](https://github.com/istiak-ahamed) — Creator & maintainer
- [@bhaweshtibrewal](https://github.com/bhaweshtibrewal) — CLI robustness, OSV package-existence checks + tests, and README banner/layout (PRs #1, #2, #3)

See [CONTRIBUTORS.md](./CONTRIBUTORS.md) and [CONTRIBUTING.md](./CONTRIBUTING.md) to add a source or flag a dead API.

---

## License

MIT — see [LICENSE](./LICENSE).
