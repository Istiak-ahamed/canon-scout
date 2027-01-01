#!/usr/bin/env python3
"""
canon-scout Tier 1 CLI Helper (zero external dependencies, Python 3.9+)

Queries canonical registry and API endpoints directly, strips untrusted prose,
stamps UTC fetch timestamps, and fails closed with `status: unverified` on error.

Usage:
  python3 scout_fetch.py npm react
  python3 scout_fetch.py pypi pydantic
  python3 scout_fetch.py crates tokio
  python3 scout_fetch.py deps npm next
  python3 scout_fetch.py github modelcontextprotocol/servers
  python3 scout_fetch.py osv npm lodash 4.17.20
  python3 scout_fetch.py eol python
  python3 scout_fetch.py mcp github
  python3 scout_fetch.py hn "mcp registry"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

USER_AGENT = "canon-scout/0.1.1 (+https://github.com/istiak-ahamed/canon-scout)"
GITHUB_API_VERSION = "2026-03-10"
DEFAULT_TIMEOUT = 12


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sanitize_text(value: Any, max_len: int = 180) -> str | None:
    """Strip control characters and collapse whitespace from untrusted remote text."""
    if value is None:
        return None
    text = str(value)
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        return text[: max_len - 3].rstrip() + "..."
    return text


def iso_date_only(ts: Any) -> str | None:
    if not ts or not isinstance(ts, str):
        return None
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", ts.strip())
    return match.group(1) if match else sanitize_text(ts, 32)


def http_json(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> tuple[Any | None, str | None]:
    req_headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)

    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req_headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw), None
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code} {exc.reason} for {url}"
    except urllib.error.URLError as exc:
        return None, f"Network error ({exc.reason}) for {url}"
    except TimeoutError:
        return None, f"Request timed out after {timeout}s for {url}"
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON response from {url}: {exc.msg}"


def make_claim(
    claim: str,
    value: Any,
    source_url: str | None,
    tier: str,
    fetched_at: str,
    published_or_updated: str | None = None,
    status: str = "verified",
    notes: str | None = None,
) -> dict[str, Any]:
    return {
        "claim": claim,
        "value": value,
        "source_url": source_url,
        "tier": tier,
        "fetched_at": fetched_at,
        "published_or_updated": published_or_updated,
        "status": status,
        "notes": notes,
    }


def make_unverified(query: str, source_url: str, tier: str, reason: str) -> dict[str, Any]:
    now = utc_now_iso()
    return {
        "query": query,
        "fetched_at": now,
        "summary": f"Live verification failed: {reason}",
        "claims": [
            make_claim(
                claim=query,
                value=None,
                source_url=source_url,
                tier=tier,
                fetched_at=now,
                published_or_updated=None,
                status="unverified",
                notes=reason,
            )
        ],
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": [reason],
        "lookup_failed": True,
    }


def fetch_npm(package: str, timeout: int) -> dict[str, Any]:
    encoded = urllib.parse.quote(package, safe="@/")
    reg_url = f"https://registry.npmjs.org/{encoded}"
    dl_url = f"https://api.npmjs.org/downloads/point/last-week/{encoded}"
    now = utc_now_iso()

    data, err = http_json(reg_url, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"npm metadata for {package}", reg_url, "Tier 1", err or "Unexpected response")

    dist_tags = data.get("dist-tags") or {}
    latest = dist_tags.get("latest")
    times = data.get("time") or {}
    latest_time = iso_date_only(times.get(latest) or times.get("modified"))
    version_meta = (data.get("versions") or {}).get(latest, {}) if latest else {}
    deprecated = version_meta.get("deprecated")
    license_val = version_meta.get("license") or data.get("license")
    if isinstance(license_val, dict):
        license_val = license_val.get("type")

    status = "stale" if deprecated else "verified"
    notes = f"Deprecated: {sanitize_text(deprecated)}" if deprecated else None

    claims = [
        make_claim(
            f"Latest npm version of {package}",
            latest,
            reg_url,
            "Tier 1",
            now,
            latest_time,
            status=status,
            notes=notes,
        ),
        make_claim(
            f"npm license for {package}@{latest}",
            sanitize_text(license_val, 64),
            reg_url,
            "Tier 1",
            now,
            latest_time,
            status="verified" if license_val else "unverified",
        ),
    ]

    if len(dist_tags) > 1:
        extra_tags = {k: v for k, v in dist_tags.items() if k != "latest"}
        claims.append(
            make_claim(
                f"Additional npm dist-tags for {package}",
                extra_tags,
                reg_url,
                "Tier 1",
                now,
                latest_time,
            )
        )

    dl_data, dl_err = http_json(dl_url, timeout=timeout)
    unverified_reasons: list[str] = []
    if dl_err or not isinstance(dl_data, dict):
        unverified_reasons.append(dl_err or "Weekly downloads lookup failed")
        claims.append(
            make_claim(
                f"Weekly npm downloads for {package}",
                None,
                dl_url,
                "Tier 1",
                now,
                None,
                status="unverified",
                notes=dl_err,
            )
        )
    else:
        claims.append(
            make_claim(
                f"Weekly npm downloads for {package}",
                dl_data.get("downloads"),
                dl_url,
                "Tier 1",
                now,
                iso_date_only(dl_data.get("end")),
            )
        )

    return {
        "query": f"npm package metadata for {package}",
        "fetched_at": now,
        "summary": f"{package}@{latest} (published {latest_time or 'unknown'})"
        + (" [DEPRECATED]" if deprecated else ""),
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [notes] if deprecated and notes else [],
        "unverified_reasons": unverified_reasons,
    }


def fetch_pypi(package: str, timeout: int) -> dict[str, Any]:
    encoded = urllib.parse.quote(package, safe="")
    url = f"https://pypi.org/pypi/{encoded}/json"
    now = utc_now_iso()

    data, err = http_json(url, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"PyPI metadata for {package}", url, "Tier 1", err or "Unexpected response")

    info = data.get("info") or {}
    version = info.get("version")
    files = (data.get("releases") or {}).get(version, []) if version else []
    upload_date = None
    yanked = False
    if files:
        upload_date = iso_date_only(files[-1].get("upload_time_iso_8601") or files[-1].get("upload_time"))
        yanked = all(bool(f.get("yanked")) for f in files)

    status = "stale" if yanked else "verified"
    notes = "All distribution files for latest release are yanked" if yanked else None

    claims = [
        make_claim(
            f"Latest PyPI version of {package}",
            version,
            url,
            "Tier 1",
            now,
            upload_date,
            status=status,
            notes=notes,
        ),
        make_claim(
            f"Requires-Python for {package}=={version}",
            sanitize_text(info.get("requires_python"), 64),
            url,
            "Tier 1",
            now,
            upload_date,
            status="verified" if info.get("requires_python") else "unverified",
        ),
        make_claim(
            f"License for {package}",
            sanitize_text(info.get("license_expression") or info.get("license"), 80),
            url,
            "Tier 1",
            now,
            upload_date,
            status="verified" if (info.get("license_expression") or info.get("license")) else "unverified",
        ),
    ]

    return {
        "query": f"PyPI package metadata for {package}",
        "fetched_at": now,
        "summary": f"{package}=={version} (uploaded {upload_date or 'unknown'})",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [notes] if yanked and notes else [],
        "unverified_reasons": [],
    }


def fetch_crates(crate: str, timeout: int) -> dict[str, Any]:
    encoded = urllib.parse.quote(crate, safe="")
    url = f"https://crates.io/api/v1/crates/{encoded}"
    now = utc_now_iso()

    data, err = http_json(url, timeout=timeout)
    if err or not isinstance(data, dict) or "crate" not in data:
        return make_unverified(f"crates.io metadata for {crate}", url, "Tier 1", err or "Unexpected response")

    c = data["crate"]
    ver = c.get("max_stable_version") or c.get("newest_version")
    updated = iso_date_only(c.get("updated_at"))

    claims = [
        make_claim(f"Latest stable crates.io version of {crate}", ver, url, "Tier 1", now, updated),
        make_claim(f"Recent 90-day downloads for {crate}", c.get("recent_downloads"), url, "Tier 1", now, updated),
        make_claim(f"Total downloads for {crate}", c.get("downloads"), url, "Tier 1", now, updated),
    ]
    if c.get("repository"):
        claims.append(
            make_claim(f"Canonical repository for {crate}", sanitize_text(c.get("repository"), 160), url, "Tier 1", now, updated)
        )

    return {
        "query": f"crates.io metadata for {crate}",
        "fetched_at": now,
        "summary": f"{crate} {ver} (updated {updated or 'unknown'})",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": [],
    }


def fetch_deps(ecosystem: str, package: str, timeout: int) -> dict[str, Any]:
    eco_map = {
        "npm": "npm",
        "pypi": "pypi",
        "python": "pypi",
        "cargo": "cargo",
        "crates": "cargo",
        "go": "go",
        "maven": "maven",
        "nuget": "nuget",
    }
    sys_name = eco_map.get(ecosystem.lower(), ecosystem.lower())
    encoded = urllib.parse.quote(package, safe="")
    url = f"https://api.deps.dev/v3/systems/{sys_name}/packages/{encoded}"
    now = utc_now_iso()

    data, err = http_json(url, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"deps.dev metadata for {sys_name}:{package}", url, "Tier 1", err or "Unexpected response")

    versions = data.get("versions") or []
    default_ver = next((v for v in versions if v.get("isDefault")), versions[-1] if versions else None)
    if not default_ver:
        return make_unverified(f"deps.dev metadata for {sys_name}:{package}", url, "Tier 1", "No versions returned")

    ver_str = (default_ver.get("versionKey") or {}).get("version")
    pub_date = iso_date_only(default_ver.get("publishedAt"))
    ver_url = f"https://api.deps.dev/v3/systems/{sys_name}/packages/{encoded}/versions/{urllib.parse.quote(str(ver_str), safe='')}"
    ver_detail, ver_err = http_json(ver_url, timeout=timeout)

    claims = [
        make_claim(f"deps.dev default version for {sys_name}:{package}", ver_str, url, "Tier 1", now, pub_date),
    ]
    unverified: list[str] = []
    if ver_err or not isinstance(ver_detail, dict):
        unverified.append(ver_err or "Version detail lookup failed")
    else:
        claims.append(
            make_claim(
                f"Licenses for {sys_name}:{package}@{ver_str}",
                ver_detail.get("licenses") or [],
                ver_url,
                "Tier 1",
                now,
                pub_date,
            )
        )
        advisories = ver_detail.get("advisoryKeys") or []
        claims.append(
            make_claim(
                f"Known deps.dev advisories for {sys_name}:{package}@{ver_str}",
                len(advisories),
                ver_url,
                "Tier 1",
                now,
                pub_date,
                notes=", ".join(a.get("id", "") for a in advisories[:5]) if advisories else None,
            )
        )
        slsa = ver_detail.get("slsaProvenances") or []
        claims.append(
            make_claim(
                f"SLSA provenance attestations for {sys_name}:{package}@{ver_str}",
                len(slsa) > 0,
                ver_url,
                "Tier 1",
                now,
                pub_date,
            )
        )

    return {
        "query": f"deps.dev metadata for {sys_name}:{package}",
        "fetched_at": now,
        "summary": f"{sys_name}:{package}@{ver_str} (published {pub_date or 'unknown'})",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": unverified,
    }


def fetch_github(repo: str, timeout: int) -> dict[str, Any]:
    if not re.match(r"^[\w.-]+/[\w.-]+$", repo):
        return make_unverified(
            f"GitHub repo {repo}",
            "https://api.github.com",
            "Tier 1",
            "Expected <owner>/<repo> (letters, digits, '.', '-', '_' only)",
        )

    owner, name = repo.split("/", 1)
    if owner in {".", ".."} or name in {".", ".."}:
        return make_unverified(
            f"GitHub repo {repo}",
            "https://api.github.com",
            "Tier 1",
            "Expected <owner>/<repo> ('.' and '..' path segments are not allowed)",
        )
    repo_url = f"https://api.github.com/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(name)}"
    rel_url = f"{repo_url}/releases/latest"
    now = utc_now_iso()

    headers = {"X-GitHub-Api-Version": GITHUB_API_VERSION}
    # Strictly forward optional GITHUB_TOKEN only to official api.github.com
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    data, err = http_json(repo_url, headers=headers, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"GitHub repo metadata for {repo}", repo_url, "Tier 1", err or "Unexpected response")

    pushed = iso_date_only(data.get("pushed_at"))
    archived = bool(data.get("archived"))
    lic = (data.get("license") or {}).get("spdx_id")
    repo_status = "stale" if archived else "verified"
    repo_note = "Repository is archived (read-only)" if archived else None

    claims = [
        make_claim(f"GitHub stars for {repo}", data.get("stargazers_count"), repo_url, "Tier 1", now, pushed, status=repo_status, notes=repo_note),
        make_claim(f"GitHub open issues for {repo}", data.get("open_issues_count"), repo_url, "Tier 1", now, pushed, status=repo_status),
        make_claim(f"Last push date for {repo}", pushed, repo_url, "Tier 1", now, pushed, status=repo_status),
        make_claim(f"Archived status for {repo}", archived, repo_url, "Tier 1", now, pushed, status=repo_status, notes=repo_note),
        make_claim(f"License (SPDX) for {repo}", lic, repo_url, "Tier 1", now, pushed, status="verified" if lic else "unverified"),
    ]

    rel_data, rel_err = http_json(rel_url, headers=headers, timeout=timeout)
    unverified: list[str] = []
    if rel_err or not isinstance(rel_data, dict):
        # 404 simply means the repo has no GitHub Releases published
        if rel_err and "HTTP 404" in rel_err:
            claims.append(
                make_claim(f"Latest GitHub Release for {repo}", "None published", rel_url, "Tier 1", now, pushed)
            )
        else:
            unverified.append(rel_err or "Latest release lookup failed")
            claims.append(
                make_claim(f"Latest GitHub Release for {repo}", None, rel_url, "Tier 1", now, None, status="unverified", notes=rel_err)
            )
    else:
        rel_date = iso_date_only(rel_data.get("published_at"))
        claims.append(
            make_claim(f"Latest GitHub Release for {repo}", sanitize_text(rel_data.get("tag_name"), 64), rel_data.get("html_url") or rel_url, "Tier 1", now, rel_date)
        )

    return {
        "query": f"GitHub repository metadata for {repo}",
        "fetched_at": now,
        "summary": f"{repo}: {data.get('stargazers_count')} stars, last push {pushed}"
        + (" [ARCHIVED]" if archived else ""),
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [repo_note] if archived and repo_note else [],
        "unverified_reasons": unverified,
    }


# OSV ecosystem -> deps.dev system, used to confirm that a package and version exist.
OSV_TO_DEPS_DEV = {
    "npm": "npm",
    "PyPI": "pypi",
    "crates.io": "cargo",
    "Go": "go",
    "Maven": "maven",
    "NuGet": "nuget",
    "RubyGems": "rubygems",
}

# Ecosystems where 1.0 and 1.0.0 name the same release. Go is here for its standard
# library: deps.dev lists "go1.20" and OSV calls it 1.20.0.
ZERO_PADDED_ECOSYSTEMS = {"PyPI", "NuGet", "RubyGems", "Packagist", "Go"}

PEP440_VERSION = re.compile(
    r"(?:(?P<epoch>\d+)!)?(?P<release>\d+(?:\.\d+)*)"
    r"(?:[-_.]?(?P<pre>alpha|a|beta|b|preview|pre|c|rc)[-_.]?(?P<pre_n>\d*))?"
    r"(?:-(?P<post_implicit>\d+)|[-_.]?(?P<post>post|rev|r)[-_.]?(?P<post_n>\d*))?"
    r"(?:[-_.]?(?P<dev>dev)[-_.]?(?P<dev_n>\d*))?"
)
PEP440_PRE_ALIASES = {"alpha": "a", "beta": "b", "c": "rc", "pre": "rc", "preview": "rc"}


def version_key(osv_eco: str, version: str) -> str:
    """Spell a version one way, so equivalent forms compare equal within an ecosystem."""
    text = version.strip().lower()
    if osv_eco == "Maven":
        # Maven coordinates are literal: 2.0 and 2.0.0 are different artifacts.
        return text
    # Build metadata, Go's "+incompatible" and PyPI local labels do not change the release.
    text = re.sub(r"^(?:go|[v=]+)(?=\d)", "", text).split("+", 1)[0]
    if osv_eco == "RubyGems":
        # Gemfile.lock adds a platform: 1.13.0-x86_64-linux.
        text = text.split("-", 1)[0]

    if osv_eco == "PyPI":
        match = PEP440_VERSION.fullmatch(text)
        if match:
            part = match.groupdict()
            text = ".".join(str(int(n)) for n in part["release"].split("."))
            if part["epoch"] and int(part["epoch"]):
                text = f"{int(part['epoch'])}!{text}"
            if part["pre"]:
                text += f"-{PEP440_PRE_ALIASES.get(part['pre'], part['pre'])}{int(part['pre_n'] or 0)}"
            if part["post"] or part["post_implicit"]:
                text += f"-post{int(part['post_implicit'] or part['post_n'] or 0)}"
            if part["dev"]:
                text += f"-dev{int(part['dev_n'] or 0)}"

    if osv_eco in ZERO_PADDED_ECOSYSTEMS:
        text = re.sub(r"^(?:\d+!)?\d+(?:\.\d+)*", lambda m: re.sub(r"(?:\.0+)+$", "", m.group()), text)
    return text


def unconfirmed_reason(osv_eco: str, package: str, version: str | None, timeout: int) -> str | None:
    """Return None if the package (and version, if given) is known to exist, else why not."""
    if osv_eco in OSV_TO_DEPS_DEV:
        source = "deps.dev"
        encoded = urllib.parse.quote(package, safe="")
        url = f"https://api.deps.dev/v3/systems/{OSV_TO_DEPS_DEV[osv_eco]}/packages/{encoded}"
    elif osv_eco == "Packagist":
        source = "Packagist"
        url = f"https://repo.packagist.org/p2/{urllib.parse.quote(package, safe='/')}.json"
    else:
        return f"no package-existence check is available for ecosystem '{osv_eco}'"

    data, err = http_json(url, timeout=timeout)
    if err and err.startswith("HTTP 404"):
        return f"package not found ({err}); check the spelling"
    if err or not version:
        return err

    data = data if isinstance(data, dict) else {}
    if osv_eco == "Packagist":
        releases = [r for group in (data.get("packages") or {}).values() for r in group]
    else:
        releases = [r.get("versionKey") or {} for r in data.get("versions") or []]
    listed = [str(r["version"]) for r in releases if r.get("version")]
    if version_key(osv_eco, version) in {version_key(osv_eco, v) for v in listed}:
        return None
    return (
        f"version {sanitize_text(version, 60)} is not among the {len(listed)} versions {source} lists; "
        "check the spelling, or it may be too new to be listed"
    )


def fetch_osv(ecosystem: str, package: str, version: str | None, timeout: int) -> dict[str, Any]:
    eco_map = {
        "npm": "npm",
        "pypi": "PyPI",
        "python": "PyPI",
        "cargo": "crates.io",
        "crates": "crates.io",
        "crates.io": "crates.io",
        "go": "Go",
        "maven": "Maven",
        "nuget": "NuGet",
        "rubygems": "RubyGems",
        "packagist": "Packagist",
    }
    osv_eco = eco_map.get(ecosystem.lower(), ecosystem)
    url = "https://api.osv.dev/v1/query"
    now = utc_now_iso()

    body: dict[str, Any] = {"package": {"name": package, "ecosystem": osv_eco}}
    if version:
        body["version"] = version

    data, err = http_json(url, method="POST", payload=body, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"OSV advisories for {osv_eco}:{package}", url, "Tier 1", err or "Unexpected response")

    vulns = data.get("vulns") or []
    target = f"{osv_eco}:{package}" + (f"@{version}" if version else "")
    if not vulns:
        # OSV answers "no advisories" for names and versions it has never heard of, so a
        # typo would read as a clean bill of health.
        reason = unconfirmed_reason(osv_eco, package, version, timeout)
        if reason:
            return make_unverified(
                f"OSV advisories for {target}",
                url,
                "Tier 1",
                f"OSV returned 0 advisories, but this could not be confirmed to exist: {reason}",
            )
    vuln_ids = [
        {
            "id": v.get("id"),
            "aliases": (v.get("aliases") or [])[:3],
            "modified": iso_date_only(v.get("modified")),
            "summary": sanitize_text(v.get("summary"), 120),
        }
        for v in vulns[:10]
    ]

    claims = [
        make_claim(
            f"OSV vulnerability count for {target}",
            len(vulns),
            "https://osv.dev/list?q=" + urllib.parse.quote(package),
            "Tier 1",
            now,
            now[:10],
            notes=f"Showing first {len(vuln_ids)} of {len(vulns)}" if vulns else "No matching OSV advisories found",
        )
    ]
    if vuln_ids:
        claims.append(
            make_claim(
                f"Top OSV advisory IDs for {target}",
                vuln_ids,
                url,
                "Tier 1",
                now,
                vuln_ids[0].get("modified"),
            )
        )

    return {
        "query": f"OSV security advisories for {target}",
        "fetched_at": now,
        "summary": f"{len(vulns)} OSV advisory record(s) matched for {target}",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": [],
    }


def fetch_eol(product: str, timeout: int) -> dict[str, Any]:
    encoded = urllib.parse.quote(product.lower(), safe="-_")
    url = f"https://endoflife.date/api/{encoded}.json"
    now = utc_now_iso()

    data, err = http_json(url, timeout=timeout)
    if err or not isinstance(data, list):
        return make_unverified(f"EOL lifecycle for {product}", url, "Tier 1", err or "Unexpected response")

    claims = []
    for entry in data[:5]:
        cycle = entry.get("cycle")
        latest = entry.get("latest")
        eol = entry.get("eol")
        lts = entry.get("lts")
        rel_date = iso_date_only(entry.get("latestReleaseDate") or entry.get("releaseDate"))
        is_eol = eol is True or (isinstance(eol, str) and eol < now[:10])
        claims.append(
            make_claim(
                f"{product} cycle {cycle} (latest {latest})",
                f"EOL: {eol}" + (" (LTS)" if lts else ""),
                f"https://endoflife.date/{encoded}",
                "Tier 1",
                now,
                rel_date,
                status="stale" if is_eol else "verified",
                notes="End-of-life reached" if is_eol else None,
            )
        )

    return {
        "query": f"Release lifecycle & EOL dates for {product}",
        "fetched_at": now,
        "summary": f"Top {len(claims)} release cycles for {product} from endoflife.date",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": [],
    }


def fetch_mcp(query: str, timeout: int) -> dict[str, Any]:
    encoded = urllib.parse.quote(query)
    url = f"https://registry.modelcontextprotocol.io/v0/servers?search={encoded}&limit=5"
    now = utc_now_iso()

    data, err = http_json(url, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"Official MCP Registry search for '{query}'", url, "Tier 1", err or "Unexpected response")

    servers = data.get("servers") or []
    claims = []
    for item in servers[:5]:
        srv = item.get("server") if isinstance(item, dict) and "server" in item else item
        if not isinstance(srv, dict):
            continue
        name = sanitize_text(srv.get("name"), 100)
        version = sanitize_text(srv.get("version"), 40)
        repo = (srv.get("repository") or {}).get("url") if isinstance(srv.get("repository"), dict) else None
        claims.append(
            make_claim(
                f"MCP server: {name}",
                f"v{version}" if version else "listed",
                sanitize_text(repo, 160) or url,
                "Tier 1",
                now,
                None,
                notes=sanitize_text(srv.get("description"), 120),
            )
        )

    if not claims:
        claims.append(
            make_claim(
                f"Official MCP Registry matches for '{query}'",
                0,
                url,
                "Tier 1",
                now,
                now[:10],
            )
        )

    return {
        "query": f"Official MCP Registry search for '{query}'",
        "fetched_at": now,
        "summary": f"Found {len(servers)} server match(es) in the Official MCP Registry for '{query}'",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": [],
    }


def fetch_hn(query: str, timeout: int) -> dict[str, Any]:
    encoded = urllib.parse.quote(query)
    url = f"https://hn.algolia.com/api/v1/search?query={encoded}&tags=story&hitsPerPage=5"
    now = utc_now_iso()

    data, err = http_json(url, timeout=timeout)
    if err or not isinstance(data, dict):
        return make_unverified(f"Hacker News pulse for '{query}'", url, "Tier 4", err or "Unexpected response")

    hits = data.get("hits") or []
    claims = []
    for h in hits[:5]:
        oid = h.get("objectID")
        hn_url = f"https://news.ycombinator.com/item?id={oid}" if oid else url
        claims.append(
            make_claim(
                sanitize_text(h.get("title"), 120) or "HN discussion",
                f"{h.get('points', 0)} pts / {h.get('num_comments', 0)} comments",
                hn_url,
                "Tier 4",
                now,
                iso_date_only(h.get("created_at")),
            )
        )

    return {
        "query": f"Hacker News community pulse for '{query}'",
        "fetched_at": now,
        "summary": f"Top {len(claims)} Hacker News stories matching '{query}' (Tier 4 community pulse)",
        "claims": claims,
        "conflicts": [],
        "sunset_warnings": [],
        "unverified_reasons": [],
    }


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        f"## Research Brief: {result['query']}",
        "",
        f"**Verdict:** {result['summary']}  ",
        f"**Fetched (UTC):** `{result['fetched_at']}`",
        "",
        "| Claim | Value | Tier | Source | Published / Updated | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for c in result["claims"]:
        val = json.dumps(c["value"]) if isinstance(c["value"], (dict, list)) else str(c["value"])
        val = val.replace("|", "\\|")
        claim_txt = str(c["claim"]).replace("|", "\\|")
        src = f"[link]({c['source_url']})" if c.get("source_url") else "—"
        pub = c.get("published_or_updated") or "—"
        lines.append(f"| {claim_txt} | `{val}` | {c['tier']} | {src} | {pub} | `{c['status']}` |")

    notes_section = []
    for w in result.get("sunset_warnings") or []:
        notes_section.append(f"- **Sunset / Deprecation:** {w}")
    for u in result.get("unverified_reasons") or []:
        notes_section.append(f"- **Unverified:** {u}")
    if notes_section:
        lines.extend(["", "### Caveats", *notes_section])

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    # Shared options live on parent parsers so `--format`/`--timeout` work both
    # before AND after the subcommand without subparser defaults overwriting root flags.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format")
    common.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds")

    common_sub = argparse.ArgumentParser(add_help=False)
    common_sub.add_argument("--format", choices=["json", "markdown"], default=argparse.SUPPRESS, help="Output format")
    common_sub.add_argument("--timeout", type=int, default=argparse.SUPPRESS, help="HTTP timeout in seconds")

    parser = argparse.ArgumentParser(
        prog="scout_fetch.py",
        description="Zero-dependency Tier 1 registry & API fetcher for canon-scout.",
        parents=[common],
    )

    sub = parser.add_subparsers(dest="command", required=True)
    sp = lambda *a, **k: sub.add_parser(*a, parents=[common_sub], **k)

    p_npm = sp("npm", help="Query npm registry + weekly downloads")
    p_npm.add_argument("package", help="npm package name (e.g. react, @modelcontextprotocol/sdk)")

    p_pypi = sp("pypi", help="Query PyPI JSON API")
    p_pypi.add_argument("package", help="PyPI package name (e.g. pydantic)")

    p_crates = sp("crates", help="Query crates.io API")
    p_crates.add_argument("crate", help="Rust crate name (e.g. tokio)")

    p_deps = sp("deps", help="Query deps.dev v3 API")
    p_deps.add_argument("ecosystem", help="Ecosystem: npm, pypi, cargo, go, maven, nuget")
    p_deps.add_argument("package", help="Package name")

    p_gh = sp("github", help="Query GitHub REST API (repo + latest release)")
    p_gh.add_argument("repo", help="Repository as <owner>/<repo>")

    p_osv = sp("osv", help="Query OSV vulnerability database")
    p_osv.add_argument("ecosystem", help="Ecosystem: npm, PyPI, crates.io, Go, Maven, NuGet")
    p_osv.add_argument("package", help="Package name")
    p_osv.add_argument("version", nargs="?", default=None, help="Optional exact version")

    p_eol = sp("eol", help="Query endoflife.date release cycles")
    p_eol.add_argument("product", help="Product slug (e.g. python, nodejs, postgresql)")

    p_mcp = sp("mcp", help="Search Official MCP Registry")
    p_mcp.add_argument("query", help="Search keyword")

    p_hn = sp("hn", help="Search Hacker News via Algolia API (Tier 4)")
    p_hn.add_argument("query", help="Search keyword")

    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args(argv)

    dispatch = {
        "npm": lambda: fetch_npm(args.package, args.timeout),
        "pypi": lambda: fetch_pypi(args.package, args.timeout),
        "crates": lambda: fetch_crates(args.crate, args.timeout),
        "deps": lambda: fetch_deps(args.ecosystem, args.package, args.timeout),
        "github": lambda: fetch_github(args.repo, args.timeout),
        "osv": lambda: fetch_osv(args.ecosystem, args.package, args.version, args.timeout),
        "eol": lambda: fetch_eol(args.product, args.timeout),
        "mcp": lambda: fetch_mcp(args.query, args.timeout),
        "hn": lambda: fetch_hn(args.query, args.timeout),
    }

    result = dispatch[args.command]()
    if args.format == "markdown":
        print(render_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    # Fail closed: a failed primary lookup must not look like success to a script/CI.
    return 1 if result.get("lookup_failed") else 0


if __name__ == "__main__":
    raise SystemExit(main())
