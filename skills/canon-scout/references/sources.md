# Canon Scout — Topic-Routed Source Registry

Canonical, high-signal sources organized by engineering domain. Always route to
the matching topic row first, prefer Tier 1 APIs over HTML scraping, and verify
entries against the `Deprecated / Sunset` and `Blocked / Low-Signal` sections
before calling external tools.

> **Deployment & Update Rule:** When running locally on a cloned repo, write
> personal or unreviewed discoveries to `references/sources.local.md` (gitignored)
> first. Only **append** reviewed, public, non-personal sources directly to this
> file when promoting upstream or opening a PR—never replace or wipe existing
> verified sections.

---

## Verified Defaults

### 1. MCP Servers, Agent Skills & Agent Tooling

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Official MCP Registry** | `https://registry.modelcontextprotocol.io` (`GET /v0/servers`) | Tier 1 | None | Canonical MCP server metadata with verified GitHub/DNS namespace ownership and REST API |
| 2 | **MCP Specification** | `https://modelcontextprotocol.io/specification` | Tier 2 | None | Authoritative protocol versions, transport specs, tool/resource/prompt schemas |
| 3 | **MCP Reference Servers** | `https://github.com/modelcontextprotocol/servers` | Tier 2 | None | Official reference implementations and official-partner directory |
| 4 | **GitHub MCP Registry** | `https://github.com/mcp` | Tier 2 | None | Curated MCP discovery index with verified repos and one-click client configs |
| 5 | **Glama MCP Directory** | `https://glama.ai/mcp/servers` | Tier 2 | None | Broad searchable index with letter grades for license, security, quality, and maintenance |
| 6 | **Docker MCP Catalog** | `https://hub.docker.com/mcp` | Tier 1 | None | Versioned, containerized MCP servers with provenance for isolated deployment |
| 7 | **mcp.so** | `https://mcp.so` | Tier 3 | None | Community directory covering MCP servers, clients, CLI tools, and agent skills |
| 8 | **Agent Skills Open Standard** | `https://agentskills.io` | Tier 2 | None | Cross-agent `SKILL.md` format specification and best practices |
| 9 | **skills.sh** | `https://skills.sh` | Tier 3 | None | Install-count leaderboard and cross-agent skill discovery (`npx skills add`) |
| 10 | **Claude Code Plugin Docs** | `https://code.claude.com/docs` | Tier 2 | None | Official Claude Code plugin manifests, marketplace rules, and validation specs |
| 11 | **OpenAI Codex / Agents Docs** | `https://developers.openai.com` | Tier 2 | None | Official Codex CLI skills, OpenAI Plugins, and Agents SDK specifications |

---

### 2. GitHub Repos, Code Search & Open-Source Momentum

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **GitHub REST API** | `https://api.github.com` (`X-GitHub-Api-Version: 2026-03-10`) | Tier 1 | Optional token | Ground truth for repos, commits, tags, releases, issues, PR velocity, archived flags |
| 2 | **GitHub GraphQL API** | `https://api.github.com/graphql` | Tier 1 | Token | Batched multi-repo queries, discussions, release edges, contributor velocity |
| 3 | **GitHub Releases Atom Feed** | `https://github.com/<owner>/<repo>/releases.atom` | Tier 1 | None | Zero-auth XML feed of recent releases without hitting REST rate limits |
| 4 | **GitHub Trending** | `https://github.com/trending` | Tier 2 | None | Baseline daily, weekly, and monthly discovery across programming languages |
| 5 | **Trendshift** | `https://trendshift.io` | Tier 3 | None | Live daily/weekly/monthly momentum rankings built to surface rising repos before peak |
| 6 | **Star History** | `https://star-history.com` | Tier 3 | None | Time-series star growth tracking and multi-repo trajectory comparisons |
| 7 | **GitHub Topics** | `https://github.com/topics/<topic>` | Tier 2 | None | Ecosystem-wide discovery by tag (e.g., `mcp`, `osv`, `ai-agents`) sorted by recent push |
| 8 | **OpenSSF Scorecard API** | `https://api.securityscorecards.dev/projects/github.com/<owner>/<repo>` | Tier 1 | None | Automated open-source supply-chain health and maintenance scores |
| 9 | **Sourcegraph Code Search** | `https://sourcegraph.com/search` | Tier 3 | None | Cross-repository real-world API usage and symbol search |
| 10 | **Libraries.io API** | `https://libraries.io/api` | Tier 1 | API key | Dependent repo counts, SourceRank, and cross-ecosystem dependency links |

---

### 3. Packages, SDKs & Registry APIs (Multi-Language)

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **npm Registry API** | `https://registry.npmjs.org/<pkg>` | Tier 1 | None | Canonical JS/TS versions, dist-tags, deprecation warnings, peer deps, publish timestamps |
| 2 | **npm Downloads API** | `https://api.npmjs.org/downloads/point/last-week/<pkg>` | Tier 1 | None | Official download counts (`last-day`, `last-week`, `last-month`, custom ranges) |
| 3 | **deps.dev API v3** | `https://api.deps.dev/v3/` (`https://docs.deps.dev/api/v3/`) | Tier 1 | None | Unified JSON/gRPC metadata across npm, PyPI, Cargo, Go, Maven, NuGet: versions, licenses, dependency graphs, SLSA provenance, advisories |
| 4 | **PyPI JSON API** | `https://pypi.org/pypi/<pkg>/json` | Tier 1 | None | Direct Python package versions, upload timestamps, `requires_python`, yanked flags |
| 5 | **PyPI Stats API** | `https://pypistats.org/api/packages/<pkg>/recent` | Tier 1 | None | Official PyPI download telemetry (last day / week / month) |
| 6 | **crates.io API** | `https://crates.io/api/v1/crates/<crate>` | Tier 1 | None (set UA) | Direct Rust crate versions, MSRV, owners, recent and total downloads |
| 7 | **Go Module Proxy & pkg.go.dev** | `https://proxy.golang.org/<mod>/@latest` & `https://pkg.go.dev/<mod>` | Tier 1 | None | Canonical Go module versions, release timestamps, and package docs |
| 8 | **Bundlephobia** | `https://bundlephobia.com/api/size?package=<pkg>@<ver>` | Tier 2 | None | Frontend minified/gzipped bundle size, tree-shaking, and dependency impact for npm packages |
| 9 | **Maven Central Search API** | `https://search.maven.org/solrsearch/select?q=g:<group>+AND+a:<artifact>&wt=json` | Tier 1 | None | Canonical JVM (Java/Kotlin/Scala) artifact versions and timestamps |
| 10 | **RubyGems API** | `https://rubygems.org/api/v1/gems/<gem>.json` | Tier 1 | None | Ruby gem versions, downloads, dependencies, and SHA checksums |
| 11 | **NuGet Registration API** | `https://api.nuget.org/v3/registration5-semver1/<pkg>/index.json` | Tier 1 | None | .NET/C# package versions, target frameworks, and deprecation metadata |
| 12 | **Packagist API** | `https://repo.packagist.org/p2/<vendor>/<pkg>.json` | Tier 1 | None | PHP Composer package versions, PHP constraints, and abandoned flags |
| 13 | **Homebrew Formulae API** | `https://formulae.brew.sh/api/formula/<pkg>.json` | Tier 1 | None | macOS/Linux CLI tool versions, deprecations, and install analytics |
| 14 | **Docker Hub Registry API** | `https://hub.docker.com/v2/repositories/<ns>/<repo>/tags` | Tier 1 | None | Container image tags, digests, architectures, and last-pushed timestamps |

---

### 4. AI Models, APIs, Pricing & Benchmarks

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Artificial Analysis Leaderboards** | `https://artificialanalysis.ai/leaderboards/models` | Tier 2 | None | Composite intelligence, coding-agent, TTFT, throughput, and cost-per-task benchmarks *(always cite effort tier)* |
| 2 | **Arena (formerly LMSYS / lmarena)** | `https://arena.ai` | Tier 2 | None | Blind human-preference Elo rankings across text, WebDev, search, agent, and multimodal categories |
| 3 | **OpenRouter Models API** | `https://openrouter.ai/api/v1/models` | Tier 1 | None | Machine-readable live model IDs, context lengths, modalities, and per-token pricing across providers |
| 4 | **Hugging Face Hub API** | `https://huggingface.co/api/models/<repo>` | Tier 1 | None | Open-weights model metadata, licenses, parameter counts, downloads, and safetensors configs |
| 5 | **Google Gemini API Docs & Pricing** | `https://ai.google.dev/gemini-api/docs` | Tier 2 | None | Canonical Gemini model IDs, rate limits, context windows, and pricing |
| 6 | **Anthropic Docs & Models** | `https://docs.anthropic.com` | Tier 2 | None | Canonical Claude model IDs, pricing, tool-use specs, and deprecations |
| 7 | **OpenAI API Docs & Models** | `https://platform.openai.com/docs/models` | Tier 2 | None | Canonical OpenAI model IDs, capabilities, context limits, and retirement dates |
| 8 | **LiveBench** | `https://livebench.ai` | Tier 2 | None | Contamination-resistant, continuously refreshed reasoning/coding/math benchmarks |
| 9 | **SWE-bench Leaderboards** | `https://www.swebench.com` | Tier 2 | None | Software-engineering issue-resolution evaluations *(check split saturation before citing)* |
| 10 | **Ollama Library** | `https://ollama.com/library` | Tier 2 | None | Local open-weights model tags, quantization sizes, and context defaults |

---

### 5. Security, Vulnerabilities, Advisories & EOL Fact-Checking

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **OSV API** | `https://api.osv.dev/v1/query` (`https://osv.dev`) | Tier 1 | None | Aggregates GHSA, PyPA, RustSec, Go, npm, Debian; query directly by package+version or commit hash |
| 2 | **GitHub Advisory Database** | `https://github.com/advisories` (`https://api.github.com/advisories`) | Tier 1 | None | GHSA entries mapped to CVE IDs, CVSS v3/v4, affected ranges, patched versions, and EPSS |
| 3 | **CISA KEV Catalog** | `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json` | Tier 1 | None | Ground truth JSON feed for CVEs confirmed as actively exploited in the wild |
| 4 | **NVD CVE API v2** | `https://services.nvd.nist.gov/rest/json/cves/2.0` | Tier 1 | Optional key | Official NIST CVE records, CPE matches, CVSS vectors, and CWE classifications |
| 5 | **FIRST EPSS API** | `https://api.first.org/data/v1/epss?cve=<CVE-ID>` | Tier 1 | None | Empirical 30-day exploitation probability scores and percentiles for any CVE |
| 6 | **endoflife.date API** | `https://endoflife.date/api/<product>.json` | Tier 1 | None | Canonical release cycles, LTS windows, and EOL dates for Node, Python, Postgres, Ubuntu, etc. |
| 7 | **RustSec Advisory DB** | `https://rustsec.org/advisories/` | Tier 1 | None | Authoritative Rust security advisories and unmaintained crate notices |
| 8 | **PyPA Advisory Database** | `https://github.com/pypa/advisory-database` | Tier 1 | None | Canonical Python ecosystem advisories feeding `pip-audit` and OSV |
| 9 | **Socket.dev** | `https://socket.dev` | Tier 2 | None | Supply-chain risk signals (install scripts, network access, typosquatting, maintainer changes) |
| 10 | **Snyk Vulnerability DB** | `https://security.snyk.io` | Tier 2 | None | Cross-ecosystem vulnerability write-ups, PoC status, and upgrade remediation paths |

---

### 6. Web Standards, Runtimes & Official Framework Docs

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **MDN Web Docs** | `https://developer.mozilla.org` | Tier 2 | None | Canonical HTML, CSS, Web API behavior, and browser compatibility tables (BCD) |
| 2 | **Can I Use (JSON)** | `https://caniuse.com` (`github.com/Fyrd/caniuse`) | Tier 2 | None | Live browser engine support percentages for CSS/JS/Web APIs |
| 3 | **W3C Technical Reports** | `https://www.w3.org/TR/` | Tier 1 | None | Official W3C Candidate Recommendations and Standards (ARIA, WCAG, CSSWG) |
| 4 | **WHATWG Living Standards** | `https://spec.whatwg.org` | Tier 1 | None | Canonical HTML, DOM, Fetch, URL, and Streams specifications |
| 5 | **IETF Datatracker / RFCs** | `https://datatracker.ietf.org` | Tier 1 | None | Authoritative RFCs (HTTP/3, OAuth 2.1, JWT, TLS, WebSockets) and active drafts |
| 6 | **TC39 Proposals** | `https://github.com/tc39/proposals` | Tier 1 | None | Exact ECMAScript proposal stages (Stage 0–4) and shipping timelines |
| 7 | **Node.js Release Index** | `https://nodejs.org/dist/index.json` | Tier 1 | None | Official Node.js versions, LTS codenames, V8/npm bundled versions, release dates |
| 8 | **Python PEPs & Release Schedule** | `https://peps.python.org` & `https://devguide.python.org/versions/` | Tier 1 | None | Official Python language proposals, active branches, and security-fix dates |
| 9 | **Context7 MCP** | *(Local MCP tool when installed)* | Tier 2 | MCP | Version-pinned official library documentation directly inside coding agents |

---

### 7. Cloud, Infrastructure, Databases & Service Status

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Cloudflare Developer Docs** | `https://developers.cloudflare.com` | Tier 2 | None | Workers, Durable Objects, R2, D1, Queues, Turnstile limits, and changelogs |
| 2 | **Vercel Docs & Changelog** | `https://vercel.com/docs` & `https://vercel.com/changelog` | Tier 2 | None | Functions, Fluid Compute, AI SDK, Queues, Sandbox, and platform release notes |
| 3 | **Supabase Docs & Changelog** | `https://supabase.com/docs` & `https://supabase.com/changelog` | Tier 2 | None | Postgres extensions, Auth, RLS, Edge Functions, Realtime, and Storage updates |
| 4 | **AWS Docs & What's New** | `https://docs.aws.amazon.com` | Tier 2 | None | Service quotas, IAM actions, region availability, and launch announcements |
| 5 | **Google Cloud Release Notes** | `https://cloud.google.com/release-notes` | Tier 2 | None | Product GA/Preview dates, deprecations, and breaking changes |
| 6 | **PostgreSQL Release Notes** | `https://www.postgresql.org/docs/release/` | Tier 1 | None | Exact Postgres major/minor features, bug fixes, and security patches |
| 7 | **Kubernetes Release Notes** | `https://relnotes.k8s.io` | Tier 1 | None | Filterable K8s API removals, deprecations, and SIG changes by version |
| 8 | **CNCF Cloud Native Landscape** | `https://landscape.cncf.io` | Tier 2 | None | Graduated/incubating/sandbox CNCF project status and category maps |
| 9 | **GitHub Status API** | `https://www.githubstatus.com/api/v2/status.json` | Tier 1 | None | Live GitHub Actions, API, Git, and Packages outage verification |
| 10 | **Cloudflare Status API** | `https://www.cloudflarestatus.com/api/v2/status.json` | Tier 1 | None | Live Cloudflare network and Workers incident verification |

---

### 8. Developer Launches, Distribution & Community Pulse

> Always label claims sourced solely from this section as **`Tier 4`** (community/secondary). Verify technical assertions against Tier 1–2 sources whenever possible.

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Hacker News & Algolia API** | `https://news.ycombinator.com` (`https://hn.algolia.com/api/v1/search`) | Tier 4 | None | Show HN launches, candid architecture critique, and developer sentiment |
| 2 | **Product Hunt** | `https://www.producthunt.com` *(or Product Hunt MCP if installed)* | Tier 4 | Optional | 24-hour global product launch leaderboards for consumer and B2B dev tools |
| 3 | **DevHunt** | `https://devhunt.org` | Tier 4 | None | Weekly launchpad dedicated strictly to developer tools, APIs, and SDKs |
| 4 | **Reddit Builder Communities** | `r/SideProject`, `r/ClaudeAI`, `r/AI_Agents`, `r/LocalLLaMA`, `r/artificial`, `r/AIToolTesting`, `r/Entrepreneur` | Tier 4 | None | Unfiltered tool reactions, distribution tests, and builder feedback *(verify each subreddit's self-promo rules before recommending posts)* |
| 5 | **DEV Community & Forem API** | `https://dev.to` (`https://dev.to/api/articles`) | Tier 4 | None | Practical implementation write-ups, launch walkthroughs, and dev-tool deep dives |
| 6 | **Lobsters** | `https://lobste.rs` | Tier 4 | None | High-signal systems, PL, security, and infrastructure engineering discussions |

---

### 9. Competitions, Hackathons, Bounties & Grants

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Devpost** | `https://devpost.com/hackathons` | Tier 2 | None | Global online & IRL software/AI hackathons; filter by theme, eligibility, prize pool, deadline |
| 2 | **DoraHacks** | `https://dorahacks.io/hackathon` | Tier 2 | None | Frontier-tech hackathons and builder bounties across AI agents, OSS, Web3, quantum, biotech |
| 3 | **Kaggle Competitions** | `https://www.kaggle.com/competitions` | Tier 2 | None | Flagship ML, data science, and autonomous agent competitions with prize pools & leaderboards |
| 4 | **DrivenData** | `https://www.drivendata.org/competitions` | Tier 2 | None | Prize-backed AI and data competitions focused on science, health, climate, and social impact |
| 5 | **Unstop** | `https://unstop.com/hackathons` | Tier 2 | None | Online, student, open-source, and corporate hiring hackathons (strong South Asia & remote coverage) |
| 6 | **MLH Hackathon Season** | `https://mlh.io/seasons` | Tier 2 | None | Official Major League Hacking global student and open-builder calendar |
| 7 | **Algora Bounties** | `https://algora.io/bounties` | Tier 2 | None | Paid open-source GitHub issue bounties with verified payouts |
| 8 | **ETHGlobal Events** | `https://ethglobal.com/events` | Tier 2 | None | Global async and IRL Web3/ZK/agent builder hackathons and prize tracks |

---

### 10. Research Papers, Preprints & Open Datasets

| # | Source | Endpoint / URL | Tier | Auth | Best For |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **arXiv API** | `https://export.arxiv.org/api/query` | Tier 1 | None | Direct XML metadata, abstracts, versions, and dates for CS/AI/ML preprints |
| 2 | **Semantic Scholar API** | `https://api.semanticscholar.org/graph/v1/paper/search` | Tier 1 | Optional key | Citation counts, influential citations, venue verification, and paper graphs |
| 3 | **OpenAlex API** | `https://api.openalex.org/works` | Tier 1 | None | Open scholarly metadata across journals, conferences, institutions, and DOIs |
| 4 | **Crossref API** | `https://api.crossref.org/works/<doi>` | Tier 1 | None | Canonical DOI verification, publisher metadata, and publication dates |
| 5 | **Hugging Face Datasets API** | `https://huggingface.co/api/datasets` | Tier 1 | None | Open ML benchmark & training datasets, licenses, splits, and download stats |
| 6 | **Zenodo API** | `https://zenodo.org/api/records` | Tier 1 | None | Versioned scientific datasets, artifacts, and DOI-backed code releases |
| 7 | **Google Dataset Search** | `https://datasetsearch.research.google.com` | Tier 3 | None | Broad cross-repository discovery for structured public datasets |

---

## User-Approved Upgrades

Community-promoted and user-verified sources that beat generic fallbacks.
Entries here are checked **before** generic web search for their matching topic.

| Topic | Domain / Endpoint | Best For | Auth Needed | Added Date | Why It Won |
| :--- | :--- | :--- | :--- | :--- | :--- |
| *(Open for PRs — use the 3-line template below!)* | — | — | — | — | — |

---

## Deprecated / Sunset

Do **not** route active lookups or runtime configs to these endpoints. Always
use the documented replacement.

| Source | Status | Date | Replacement | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `smithery.ai` hosted proxies / API / CLI / SDKs | Sunset / Shut down | 2026-10 | `registry.modelcontextprotocol.io`, `hub.docker.com/mcp`, local stdio/HTTP MCP | Treat `smithery.ai` as a static reference directory only; never generate runtime configs pointing to Smithery hosted proxies |
| `ossinsight.io` | Sunset / Shut down | 2026-12 | `trendshift.io`, `star-history.com`, `api.github.com` | Route star velocity and repo analytics to active replacements |
| `vals.ai` SWE-bench Verified leaderboard | Archived / Saturated | 2026-09 | `artificialanalysis.ai`, `livebench.ai`, newer un-saturated splits | Archived after top models exceeded 96%; verify benchmark saturation before citing raw scores |
| `openai/skills` GitHub catalog | Archived | 2026-12 | Direct GitHub URL installs (`$skill-installer`), `npx skills add`, OpenAI Plugins | Use direct repo/plugin installs rather than legacy catalog listings |
| `pulsemcp.com` directory submissions | Paused (Read-only) | 2026 | `registry.modelcontextprotocol.io`, `glama.ai/mcp/servers` | Acceptable for read-only browsing only; do not assume latest servers are listed |
| `lmarena.ai` domain | Rebranded | 2026 | `arena.ai` | Canonical domain migrated to `arena.ai` |

---

## Blocked / Low-Signal Sources

Skip or downgrade these patterns—never cite them as Tier 1–3 evidence:
- Unofficial npm/PyPI/GitHub scraper mirrors and repackaged README farms
- AI-generated SEO listicles ("Top 15 X tools in 202X" with no citations or benchmarks)
- Bare search-engine snippets without opening and verifying the underlying primary page
- Paywalled aggregators where the primary claim cannot be directly inspected (mark `unverified` instead)

---

## Missing a Source or Found a Dead API? Open a PR!

Help keep the registry sharp! Add **one row** to `User-Approved Upgrades` (or
`Deprecated / Sunset`) using this 3-line PR description:

```markdown
- **Topic & Endpoint:** `<topic>` — `<domain or API URL>`
- **Best For & Auth:** `<what canonical data it returns>` (Auth: None / Optional / Key)
- **Why It Wins / Proof:** `<link to live endpoint or docs showing freshness & reliability>`
```

*Scope guardrail: Strictly public, technical sources only—no private internal URLs, API keys, credentials, or personal bookmarks.*
