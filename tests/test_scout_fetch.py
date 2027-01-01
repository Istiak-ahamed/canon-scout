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


if __name__ == "__main__":
    unittest.main()
