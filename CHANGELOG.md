# Changelog

All notable changes to `canon-scout`, its canonical source registry, and the
deprecated/sunset ledger are tracked here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2027-01-01

### Added
- **Canonical Skill (`skills/canon-scout/SKILL.md`):** Cross-agent `agentskills.io`-compliant workflow with Tier 1–4 source hierarchy, freshness thresholds (7d / 30d / 90d), fail-closed `unverified` handling, and adaptive Markdown/JSON output.
- **10-Topic Source Registry (`skills/canon-scout/references/sources.md`):** 90+ curated canonical APIs, registries, official docs, security databases, AI leaderboards, hackathon directories, and community pulse sources.
- **Two-Layer Self-Expanding Registry:** Safe gitignored `references/sources.local.md` overlay for local discoveries plus explicit append-only upstream promotion to `references/sources.md`.
- **Zero-Dependency Tier 1 CLI (`skills/canon-scout/scripts/scout_fetch.py`):** Stdlib-only Python 3 helper supporting `npm`, `pypi`, `crates`, `deps`, `github`, `osv`, `eol`, `mcp`, and `hn` with UTC timestamps and prompt-injection text sanitization.
- **Cross-Agent Packaging & Isolation:**
  - `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` for native Claude Code plugin & marketplace installation.
  - `agents/canon-scout.md` isolated Claude Code sub-agent plus `adapters/codex/AGENTS.md` and `adapters/antigravity/subagent.md`.
  - `install.sh` (macOS/Linux/WSL) and `install.ps1` (Windows PowerShell) supporting `--claude`, `--codex`, `--agy`, `--all`, `--local`, `--global`, `--symlink`, `--copy`, `--with-agent`, `--force`, and `--dry-run`.

### Sunset & Freshness Ledger Initialized
- Flagged `smithery.ai` hosted proxies/API/CLI/SDKs as **sunset (Oct 2026)** → routed to `registry.modelcontextprotocol.io` & `hub.docker.com/mcp`.
- Flagged `ossinsight.io` as **sunset (Dec 2026)** → routed to `trendshift.io`, `star-history.com`, & `api.github.com`.
- Flagged `vals.ai` SWE-bench Verified leaderboard as **archived/saturated (Sep 2026)** → routed to `artificialanalysis.ai` & `livebench.ai`.
- Flagged `openai/skills` catalog as **archived (Dec 2026)** → routed to direct `$skill-installer` URLs, `npx skills add`, & OpenAI Plugins.
- Flagged `pulsemcp.com` submissions as **paused (read-only)** and `lmarena.ai` as **rebranded to `arena.ai`**.
