# Output Schemas & Freshness Rules

`canon-scout` uses **adaptive output**:
- **Default (interactive chat):** Compact Markdown brief.
- **Structured / Sub-agent caller:** Strict JSON payload when the user asks for
  JSON, when piped into automation, or when invoked as an isolated sub-agent.

---

## Required Claim Fields

Every individual claim returned in **either** format must include all 7 fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `claim` | `string` | Concise, atomic factual statement (e.g., `"Latest npm version of react"`) |
| `value` | `string \| number \| boolean \| null` | Exact verified value, version, date, metric, or `null` if `unverified` |
| `source_url` | `string \| null` | Direct canonical URL verified live (never a homepage if a specific endpoint/doc URL exists) |
| `tier` | `"Tier 1" \| "Tier 2" \| "Tier 3" \| "Tier 4"` | Authority level from `SKILL.md` |
| `fetched_at` | `string` | ISO-8601 UTC date or timestamp (`YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SSZ`) |
| `published_or_updated` | `string \| null` | Source release, publish, or last-updated date (`YYYY-MM-DD`), or `null` if unavailable |
| `status` | `"verified" \| "stale" \| "unverified" \| "conflict"` | Verification & freshness verdict |

### Status Semantics

- **`verified`**: Confirmed live from an authoritative source within freshness thresholds.
- **`stale`**: Authoritative source reached, but `published_or_updated` or cached metadata exceeds the freshness threshold, OR the package/API/repo is marked deprecated/archived/sunset. Always note why in `notes`.
- **`unverified`**: Live verification failed (HTTP error, timeout, auth/paywall, CAPTCHA/bot gate, or no primary source found). Must include the exact reason; never guess `value`.
- **`conflict`**: Two Tier 1 or Tier 2 sources disagree on the same claim. Emit both sources and values explicitly so the caller can decide.

---

## Freshness Thresholds (Default)

| Data Class | Examples | Stale Cutoff |
| :--- | :--- | :--- |
| **Fast-moving** | Package versions (npm/PyPI/crates.io/deps.dev), CVEs/OSV/KEV, AI leaderboards & pricing, active hackathons/bounties | **> 7 days** |
| **Medium-moving** | Developer launches (HN, Product Hunt, DevHunt), GitHub momentum, community pulse | **> 30 days** |
| **Reference** | Official framework/API docs, language specs, RFCs, cloud limits | **> 90 days** |

*Note on package release dates:* A stable package whose latest release was
published 6 months ago is **not** stale if queried **live** from Tier 1 today
(`fetched_at` is today) and is neither deprecated nor superseded. Flag `stale`
when (a) the cached/MCP result itself is older than the threshold, (b) a doc
page documents an older major version than the current live release, or (c) an
endpoint/package/repo is archived, deprecated, or unmaintained beyond threshold.

---

## Format A: Compact Markdown Brief (Default)

Keep responses tight, scannable, and free of raw HTML or multi-paragraph fluff:

```markdown
## Research Brief: <Topic / Query>

**Verdict:** <1–2 sentence distilled takeaway>
**Fetched (UTC):** YYYY-MM-DDTHH:MM:SSZ

| Claim | Value | Tier | Source | Published / Updated | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Latest `pkg` npm version | `19.2.0` | Tier 1 | [registry.npmjs.org/pkg](https://registry.npmjs.org/pkg) | 2026-11-14 | `verified` |
| Known critical OSV advisories | `0` | Tier 1 | [api.osv.dev](https://osv.dev) | 2027-01-01 | `verified` |
| Legacy proxy endpoint | Sunset (Oct 2026) | Tier 2 | [docs link](https://example.com) | 2026-10-01 | `stale` |

### Conflicts / Caveats (omit if none)
- **Conflict:** <Source A> reports `X` while <Source B> reports `Y`.
- **Unverified:** <Claim> could not be verified live because `<exact HTTP/auth/timeout reason>`.
```

---

## Format B: Strict JSON Schema (Sub-Agent / Programmatic)

Return **only** a valid JSON object matching this structure (wrapped in a
`json` code fence when replying in markdown, or raw JSON if requested):

```json
{
  "query": "Verify latest react npm version and known OSV advisories",
  "fetched_at": "2027-01-01T14:30:00Z",
  "summary": "react@19.x is live on npm with 0 active OSV advisories for the latest tag.",
  "claims": [
    {
      "claim": "Latest npm dist-tag version of react",
      "value": "19.2.0",
      "source_url": "https://registry.npmjs.org/react",
      "tier": "Tier 1",
      "fetched_at": "2027-01-01T14:30:00Z",
      "published_or_updated": "2026-11-14",
      "status": "verified",
      "notes": null
    }
  ],
  "conflicts": [],
  "sunset_warnings": [],
  "unverified_reasons": []
}
```
