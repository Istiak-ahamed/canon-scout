# Cross-Agent Tool Detection & Fallback Matrix

`canon-scout` runs natively across **Claude Code**, **OpenAI Codex CLI**, and
**Antigravity (AGY)**—each of which exposes a different mix of built-in tools
and MCP servers. Always pick the fastest **Tier 1** path available in the
current environment, and fall back cleanly on error, timeout, or stale data.

---

## Fallback Ladder (Highest to Lowest Priority)

### Lane 1 — Structured Registries & JSON APIs (Tier 1)
1. **Bundled Helper Script (`scripts/scout_fetch.py`)** via shell (`python3` / `python`)
   - Covers: `npm`, `pypi`, `crates`, `deps`, `github`, `osv`, `eol`, `mcp`, `hn`.
   - Zero external dependencies; returns compact JSON with UTC timestamps and stripped text.
2. **Direct CLI HTTP / GitHub CLI** (`curl -fsSL`, `Invoke-RestMethod`, `gh api`)
   - Use for any Tier 1 JSON endpoint in `references/sources.md` not yet wrapped by `scout_fetch.py`.
   - For GitHub REST API, include header `X-GitHub-Api-Version: 2026-03-10`.
3. **Fetch MCP / Native WebFetch**
   - Use when shell execution is disabled or restricted (e.g., read-only sandbox).
4. **Search + Primary Page Verification**
   - Only when direct API access is blocked; never treat a bare search snippet as Tier 1 proof.

### Lane 2 — Official Documentation & Specs (Tier 2)
1. **Context7 MCP** (if installed)
   - Resolve library ID first, then query version-specific docs.
   - **Freshness rule:** Cross-check the version Context7 returns against the live Tier 1 registry version whenever version recency matters.
2. **Direct Official Doc Fetch** (Fetch MCP / Native `WebFetch` / `curl`)
   - Prefer raw Markdown (`README.md`, `CHANGELOG.md`, `llms.txt` when officially hosted) over heavy HTML pages.
3. **Firecrawl / Playwright / Browser Tool**
   - Use only when official docs are client-side JS-rendered and plain HTTP fetch returns an empty shell.

### Lane 3 — Dynamic Discovery & Community Pulse (Tiers 3–4)
1. **Search Tool** (Native `WebSearch`, Tavily, or environment search tool)
   - Use targeted queries (`site:docs.example.com`, exact error/release strings, date filters).
   - Always follow through and fetch the primary URL before elevating a claim above snippet level.
2. **Product Hunt MCP / HN Algolia API / Forem API**
   - Prefer structured APIs (`hn.algolia.com/api/v1/search`, `dev.to/api/articles`) over scraping HTML feeds.
3. **Browser / Playwright MCP**
   - Last resort for JS-heavy leaderboards or hackathon listings. Never dump raw DOM into the main context.

---

## Agent Environment Mapping

| Capability | Claude Code | OpenAI Codex CLI | Antigravity (AGY) |
| :--- | :--- | :--- | :--- |
| **Shell / Tier 1 Script** | `Bash` (`python3 scripts/scout_fetch.py ...`) | Shell command (`python3 scripts/scout_fetch.py ...`) | `run_command` (`python scripts/scout_fetch.py ...`) |
| **Direct Web Fetch** | `WebFetch` / Fetch MCP | `curl` / Fetch MCP | `run_command` (`curl`/`python`) / Fetch MCP |
| **Web Search** | `WebSearch` / Tavily MCP | Web search tool / Tavily | `search_web` / Tavily skill |
| **Official Library Docs** | Context7 MCP / `WebFetch` | Context7 MCP / `curl` | Context7 MCP (`resolve-library-id`, `query-docs`) |
| **JS-Rendered Pages** | Playwright MCP / Firecrawl | Playwright MCP / Firecrawl | `browser` sub-agent / Playwright MCP |
| **Context Isolation** | `agents/canon-scout.md` sub-agent | Delegated agent / `AGENTS.md` rule | `invoke_subagent` (`research` or custom) |

---

## Failure & Degraded-Mode Handling

When a step fails, follow this exact decision rule:
- **HTTP 404 / 410 (Not Found / Gone):** Verify spelling/package name once; if an entire service/endpoint is permanently gone, log a sunset warning and move to the next source in `references/sources.md`.
- **HTTP 403 / 429 (Rate Limit / Auth):** Do **not** retry in a tight loop or bypass access controls. Fall back to an alternate Tier 1 mirror/feed (e.g., `releases.atom` or `deps.dev` instead of unauthenticated GitHub REST API) or report `status: unverified` with the exact HTTP code.
- **CAPTCHA / Anti-Bot Gate / Login Wall:** Stop immediately for that URL—never attempt to solve or bypass challenges. Try an official API/feed alternative; if none exists, return `status: unverified` (`"Blocked by anti-bot challenge or login wall"`).
- **Suspiciously Stale MCP Result:** If an MCP returns data noticeably older than the freshness threshold or missing a recent release, verify live via `scout_fetch.py` or direct URL fetch and prefer the live canonical result.
