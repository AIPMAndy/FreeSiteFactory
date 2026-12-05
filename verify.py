#!/usr/bin/env python3
"""Verify anonymous HTML delivery against a known Git blob; never declares LIVE."""
import argparse
import hashlib
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_BYTES = 2 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def git_blob_sha(body):
    return hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()


def verify(url, expected, opener=None):
    p = urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise ValueError("Use the exact public HTTPS URL without credentials, query or fragment")
    if not re.fullmatch(r"[0-9a-f]{40}", expected):
        raise ValueError("Expected a 40-character Git blob SHA (not commit SHA)")
    result = {"url": url, "expected_blob": expected, "status": "UNVERIFIED", "browser_test": "REQUIRED", "traffic": "unknown"}
    opener = opener or build_opener(NoRedirect())
    try:
        req = Request(url, headers={"User-Agent": "AndySiteFactory/1.0", "Accept": "text/html", "Accept-Encoding": "identity", "Cache-Control": "no-cache"})
        with opener.open(req, timeout=15) as response:
            result["http_status"] = response.status
            body = response.read(MAX_BYTES + 1)
            if response.status != 200 or response.geturl() != url or response.headers.get_content_type() != "text/html":
                result["reason"] = "Expected direct HTTP 200 HTML at the exact URL"
            elif len(body) > MAX_BYTES:
                result["reason"] = "HTML exceeds verification limit"
            else:
                result["observed_blob"] = git_blob_sha(body)
                if result["observed_blob"] == expected:
                    result["status"] = "HTTP_VERIFIED"
                else:
                    result["reason"] = "Delivered HTML differs from expected Git blob"
    except HTTPError as exc:
        result.update(http_status=exc.code, reason="HTTP error or redirect; verify the configured public URL")
    except (URLError, TimeoutError, OSError) as exc:
        result["reason"] = "Network verification unavailable: " + str(exc)
    return result


def self_test():
    from email.message import Message
    from io import BytesIO
    from unittest.mock import Mock

    url = "https://example.com/tool/"
    body = b"<!doctype html><title>Tool</title>"
    expected = git_blob_sha(body)
    assert git_blob_sha(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"
    def mock(data=body, status=200, final=url, content_type="text/html"):
        response = BytesIO(data)
        response.status = status
        response.geturl = lambda: final
        response.headers = Message()
        response.headers["Content-Type"] = content_type
        return Mock(open=Mock(return_value=response))
    assert verify(url, expected, mock())["status"] == "HTTP_VERIFIED"
    for fixture in [mock(b"stale"), mock(status=404), mock(final=url+"login"), mock(content_type="text/plain"), mock(b"x"*(MAX_BYTES+1)), Mock(open=Mock(side_effect=URLError("offline"))), Mock(open=Mock(side_effect=HTTPError(url,302,"redirect",{},None)))]:
        assert verify(url, expected, fixture)["status"] == "UNVERIFIED"
    for bad in ["http://example.com/", "https://user@example.com/", url+"?x=1"]:
        try:
            verify(bad, expected, mock())
        except ValueError:
            continue
        raise AssertionError("Invalid URL accepted")
    print("PASS: Git hash, matching HTML, stale, 404, redirect, MIME, size, network and URL guards")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?")
    parser.add_argument("blob_sha", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.url or not args.blob_sha:
        parser.error("url and blob_sha are required")
    try:
        result = verify(args.url, args.blob_sha)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "HTTP_VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
