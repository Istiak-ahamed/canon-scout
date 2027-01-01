# Contributing to `canon-scout`

Contributions are welcome—especially new canonical APIs, niche developer
directories, and reports of dead/sunset endpoints!

## Fast Path: Add a Source or Flag a Dead API (3-Line PR)

Edit [`skills/canon-scout/references/sources.md`](./skills/canon-scout/references/sources.md)
and **append** (never overwrite unrelated rows) one row to `User-Approved Upgrades`
or `Deprecated / Sunset`, then open a PR with these 3 lines:

```markdown
- **Topic & Endpoint:** `<topic>` — `<domain or API URL>`
- **Best For & Auth:** `<what canonical data it returns>` (Auth: None / Optional / Key)
- **Why It Wins / Proof:** `<link to live endpoint or docs showing freshness & reliability>`
```

## Local Experiments vs. Upstream Repo Updates

When using `canon-scout` day-to-day on a cloned repo:
1. Keep experimental, team-internal, or unreviewed sources in
   `skills/canon-scout/references/sources.local.md` (gitignored by default).
2. Promote only **public, verifiable, non-personal technical sources** into
   `skills/canon-scout/references/sources.md` via an append-only PR.

## Submission Checklist

- [ ] Strictly public, technical source (zero personal info, private URLs, API keys, or credentials)
- [ ] Endpoint or documentation URL was verified live recently (no SEO listicles or abandoned mirrors)
- [ ] If marking a source sunset/deprecated, include the shutdown/archive date and a live replacement
- [ ] If changing plugin manifests or `SKILL.md`, run `claude plugin validate --profile directory --strict .`
