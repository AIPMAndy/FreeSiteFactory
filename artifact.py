#!/usr/bin/env python3
"""Fingerprint a preflighted static build for a zero-cost deployment handoff."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile


def snapshot(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected a real build directory")
    if {p.name for p in root.iterdir()} != {"public", "wrangler.json"}:
        raise ValueError("Expected only public/ and wrangler.json")
    if not (root / "public").is_dir() or not (root / "wrangler.json").is_file():
        raise ValueError("Invalid build layout")
    files = {}
    def fail_walk(error):
        raise error
    for folder, dirs, names in os.walk(root, followlinks=False, onerror=fail_walk):
        for name in sorted(dirs + names):
            p = Path(folder) / name
            if p.is_symlink():
                raise ValueError("Symlink rejected: " + name)
            if p.is_dir():
                continue
            if not p.is_file():
                raise ValueError("Non-regular entry rejected: " + name)
            with p.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            files[p.relative_to(root).as_posix()] = digest
    if "public/index.html" not in files:
        raise ValueError("Missing index.html")
    return {"schema": 1, "algorithm": "sha256", "files": dict(sorted(files.items()))}


def check(root, expected):
    actual = snapshot(root)
    if actual != expected:
        raise ValueError("Build changed since handoff; rerun preflight and snapshot")
    return actual


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "build"
        public = root / "public"
        public.mkdir(parents=True)
        config = root / "wrangler.json"
        config.write_text("{}", encoding="utf-8")
        (public / "index.html").write_bytes(b"<h1>Test</h1>")
        app = public / "app.js"
        app.write_bytes(b"one")
        expected = snapshot(root)
        assert check(root, json.loads(json.dumps(expected))) == expected
        assert expected["files"]["public/app.js"] == hashlib.sha256(b"one").hexdigest()
        def rejects():
            try:
                check(root, expected)
            except ValueError:
                return
            raise AssertionError("Changed build was accepted")
        app.write_bytes(b"two"); rejects()
        app.unlink(); rejects()
        app.write_bytes(b"one")
        extra = public / "extra.css"
        extra.write_bytes(b"x"); rejects(); extra.unlink()
        config.write_text('{"changed":true}', encoding="utf-8"); rejects()
        config.write_text("{}", encoding="utf-8")
        link = public / "alias.js"
        link.symlink_to(app); rejects(); link.unlink()
        assert check(root, expected) == expected
    print("PASS: deterministic inventory, digest, modified/missing/extra assets, config and symlink guards")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["snapshot", "check", "test"])
    parser.add_argument("build", nargs="?")
    parser.add_argument("manifest", nargs="?")
    args = parser.parse_args()
    try:
        if args.command == "test":
            self_test()
        elif args.command == "snapshot" and args.build and not args.manifest:
            print(json.dumps(snapshot(args.build), indent=2))
        elif args.command == "check" and args.build and args.manifest:
            expected = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
            result = check(args.build, expected)
            print(f"ARTIFACT_MATCH: {len(result['files'])} files; not deployed")
        else:
            parser.error("snapshot <build> | check <build> <manifest> | test")
    except (OSError, ValueError) as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
