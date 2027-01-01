"""Offline tests for scout_fetch.py. Run with: python3 -m unittest discover tests"""

from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "canon-scout" / "scripts"))

import scout_fetch  # noqa: E402

OSV_URL = "https://api.osv.dev/v1/query"


def fake_http(osv_reply, registry_reply):
    """Stand in for http_json: one reply for OSV, another for the registry lookup."""
    calls = []

    def _http_json(url, **_kwargs):
        calls.append(url)
        return osv_reply if url == OSV_URL else registry_reply

    return _http_json, calls


class OsvPackageExistence(unittest.TestCase):
    def osv(self, osv_reply, registry_reply, ecosystem="npm", package="lodash"):
        http, calls = fake_http(osv_reply, registry_reply)
        with mock.patch.object(scout_fetch, "http_json", http):
            return scout_fetch.fetch_osv(ecosystem, package, None, 5), calls

    def assert_unverified(self, result, reason):
        self.assertTrue(result["lookup_failed"])
        self.assertEqual([c["status"] for c in result["claims"]], ["unverified"])
        self.assertIsNone(result["claims"][0]["value"])
        self.assertIn(reason, result["unverified_reasons"][0])

    def test_unknown_package_is_not_a_verified_zero(self):
        result, _ = self.osv(({}, None), (None, "HTTP 404 Not Found for x"), package="lodahs")
        self.assert_unverified(result, "package not found")

    def test_failed_existence_check_is_not_a_verified_zero(self):
        result, _ = self.osv(({}, None), (None, "Request timed out after 5s for x"))
        self.assert_unverified(result, "timed out")

    def test_ecosystem_without_a_check_is_not_a_verified_zero(self):
        result, _ = self.osv(({}, None), ({}, None), ecosystem="Hex")
        self.assert_unverified(result, "ecosystem 'Hex'")

    def test_existing_package_keeps_its_verified_zero(self):
        result, _ = self.osv(({}, None), ({"versions": []}, None))
        self.assertNotIn("lookup_failed", result)
        self.assertEqual(result["claims"][0]["value"], 0)
        self.assertEqual(result["claims"][0]["status"], "verified")

    def test_package_with_advisories_needs_no_extra_request(self):
        result, calls = self.osv(({"vulns": [{"id": "GHSA-1"}]}, None), (None, "HTTP 404"))
        self.assertEqual(result["claims"][0]["value"], 1)
        self.assertEqual(calls, [OSV_URL])

    def test_scoped_and_maven_names_are_escaped(self):
        _, calls = self.osv(({}, None), ({}, None), package="@types/node")
        self.assertEqual(calls[1], "https://api.deps.dev/v3/systems/npm/packages/%40types%2Fnode")
        _, calls = self.osv(({}, None), ({}, None), ecosystem="maven", package="org.a:b")
        self.assertEqual(calls[1], "https://api.deps.dev/v3/systems/maven/packages/org.a%3Ab")

    def test_cli_exits_non_zero_for_an_unknown_package(self):
        http, _ = fake_http(({}, None), (None, "HTTP 404 Not Found for x"))
        with mock.patch.object(scout_fetch, "http_json", http), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(scout_fetch.main(["osv", "npm", "lodahs"]), 1)


def deps_dev(*versions):
    return {"versions": [{"versionKey": {"version": v}} for v in versions]}, None


class OsvVersionExistence(unittest.TestCase):
    def osv(self, ecosystem, version, registry_reply, osv_reply=({}, None)):
        http, calls = fake_http(osv_reply, registry_reply)
        with mock.patch.object(scout_fetch, "http_json", http):
            return scout_fetch.fetch_osv(ecosystem, "pkg", version, 5), calls

    def assert_confirmed(self, ecosystem, version, registry_reply):
        result, _ = self.osv(ecosystem, version, registry_reply)
        self.assertNotIn("lookup_failed", result, (ecosystem, version))
        self.assertEqual(result["claims"][0]["value"], 0)

    def assert_unconfirmed(self, ecosystem, version, registry_reply):
        result, _ = self.osv(ecosystem, version, registry_reply)
        self.assertTrue(result.get("lookup_failed"), (ecosystem, version))
        self.assertIsNone(result["claims"][0]["value"])
        self.assertIn(f"version {version} is not among", result["unverified_reasons"][0])

    def test_unknown_version_is_not_a_verified_zero(self):
        for ecosystem in ("npm", "pypi", "crates", "go", "maven", "nuget", "rubygems"):
            self.assert_unconfirmed(ecosystem, "99.0.0", deps_dev("1.0.0", "9.0.0", "99.0.1"))
        self.assert_unconfirmed("npm", "1.0.0", deps_dev())

    def test_listed_version_keeps_its_verified_zero(self):
        for ecosystem in ("npm", "pypi", "crates", "go", "maven", "nuget", "rubygems"):
            self.assert_confirmed(ecosystem, "1.0.0", deps_dev("0.9.0", "1.0.0"))

    def test_equivalent_spellings_match(self):
        for ecosystem, typed, listed in (
            ("npm", "v4.17.21", "4.17.21"),
            ("go", "1.6.0", "v1.6.0"),
            ("go", "v3.2.0", "v3.2.0+incompatible"),
            ("go", "1.20.0", "go1.20"),
            ("pypi", "3.2", "3.2.0"),
            ("pypi", "4.0-RC.1", "4.0.0rc1"),
            ("pypi", "1.0alpha", "1.0.0a0"),
            ("pypi", "1.0-1", "1.0.0.post1"),
            ("pypi", "2024.01", "2024.1.0"),
            ("pypi", "1!1.0.DEV2", "1!1.0.0.dev2"),
            ("pypi", "1.13.0+cu117", "1.13.0"),
            ("pypi", "2004D", "2004d"),
            ("nuget", "12.0.3.0", "12.0.3"),
            ("nuget", "1.0.0-Beta1", "1.0.0-beta1"),
            ("rubygems", "6.0", "6.0.0"),
            ("rubygems", "1.13.0-x86_64-linux", "1.13.0"),
            ("maven", "2.0-BETA9", "2.0-beta9"),
        ):
            self.assert_confirmed(ecosystem, typed, deps_dev(listed))

    def test_close_but_different_versions_do_not_match(self):
        for ecosystem, typed, listed in (
            ("npm", "1.0", "1.0.0"),
            ("npm", "1.0.0", "1.0.0-beta"),
            ("maven", "2.0.0", "2.0"),
            ("pypi", "1.0", "1.0.0rc1"),
            ("pypi", "1.0", "1.0.0.post1"),
            ("pypi", "1.0.dev1", "1.0.0a1"),
            ("pypi", "1.0", "1!1.0"),
            ("pypi", "1.10", "1.1"),
            ("pypi", "10", "1.0"),
            ("rubygems", "6.0.0", "6.0.0.rc1"),
        ):
            self.assert_unconfirmed(ecosystem, typed, deps_dev(listed))

    def test_packagist_versions_come_from_its_own_list(self):
        reply = {"packages": {"pkg": [{"version": "v5.3.0"}, {"version": "2.0.4"}]}}, None
        self.assert_confirmed("packagist", "5.3.0", reply)
        self.assert_confirmed("packagist", "v2.0.4", reply)
        self.assert_unconfirmed("packagist", "5.3.1", reply)

    def test_version_with_advisories_needs_no_extra_request(self):
        result, calls = self.osv("npm", "1.0.0", deps_dev(), ({"vulns": [{"id": "GHSA-1"}]}, None))
        self.assertEqual(result["claims"][0]["value"], 1)
        self.assertEqual(calls, [OSV_URL])

    def test_cli_exits_non_zero_for_an_unknown_version(self):
        http, _ = fake_http(({}, None), deps_dev("4.17.21"))
        with mock.patch.object(scout_fetch, "http_json", http), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(scout_fetch.main(["osv", "npm", "lodash", "99.0.0"]), 1)
            self.assertEqual(scout_fetch.main(["osv", "npm", "lodash", "4.17.21"]), 0)


if __name__ == "__main__":
    unittest.main()
