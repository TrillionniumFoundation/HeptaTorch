#!/usr/bin/env python3
"""Store exact current110 source Git blobs; never create commits or move refs."""
import argparse
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import time
import urllib.error
import urllib.request

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
API = "https://api.github.com/repos/" + REPOSITORY + "/git/blobs"
ENTRY_PIN = (11424, "8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete persisted response differs")
    return pin(raw)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        raise ValueError("Git blob API redirects are refused")


def api(opener, token, method, suffix="", value=None):
    need(method in ("GET", "POST"), "blob-only API method required")
    need((method == "POST" and suffix == "") or
         (method == "GET" and len(suffix) == 41 and suffix[0] == "/" and
          all(c in "0123456789abcdef" for c in suffix[1:])), "blob-only API path required")
    url = API + suffix
    body = None if value is None else json.dumps(value, separators=(",", ":")).encode()
    for attempt in range(6):
        request = urllib.request.Request(url, data=body, method=method,
            headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                     "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28",
                     "User-Agent": "HeptaTorch-current110-source-blob-publication"})
        try:
            with opener.open(request, timeout=45) as response:
                raw = response.read()
                need(response.status in (200, 201), "unexpected blob API status")
                return json.loads(raw), raw, response.status
        except urllib.error.HTTPError as error:
            raw = error.read()
            if method == "GET" and error.code == 404:
                return None, raw, 404
            throttled = error.code == 429 or (error.code == 403 and b"rate limit" in raw.lower())
            transient = error.code in (500, 502, 503, 504)
            if attempt < 5 and (throttled or transient):
                delay = error.headers.get("Retry-After", "")
                pause = min(60, max(1, int(delay))) if delay.isdecimal() else min(60, 2 ** (attempt + 1))
                time.sleep(pause)
                continue
            raise ValueError("Git blob API failed with HTTP " + str(error.code)) from None
    raise ValueError("Git blob API retry bound exceeded")

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    token = os.environ.pop("CURRENT110_GITHUB_TOKEN", "")
    need(token and os.environ.get("GITHUB_REPOSITORY") == REPOSITORY, "authorized repository-scoped CI token required")
    root = Path(os.path.abspath(args.repo))
    entry_path = root / "tools/current_runtime/current110.py"
    need(not any(path.is_symlink() for path in (entry_path, *entry_path.parents)), "symlink entry refused")
    entry_raw = entry_path.read_bytes()
    need((len(entry_raw), pin(entry_raw)["sha256"]) == ENTRY_PIN, "exact reviewed entry required")
    spec = importlib.util.spec_from_file_location("_current110_blob_source_entry", entry_path)
    entry = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(entry)
    context = entry.load(root / "runtime/current110")
    source_result = entry.check(context)
    need(source_result["status"] == "PASS_COMPLETE110_SOURCE_ONLY", "complete source admission required")
    output = entry.clean(args.output)
    need(not output.exists() and root != output and root not in output.parents and output not in root.parents,
         "fresh publication report output outside the checkout required")
    output.mkdir(parents=True, exist_ok=False)
    save(output / "SOURCE_CHECK.json", encode(source_result))
    report = {"schema": "heptatorch.current110.verified-source-git-blobs.v1", "status": "FAIL",
              "repository": REPOSITORY, "profile": entry.EXPECTED_PROFILE,
              "files": [], "source_files": 110, "branches_modified": False, "commits_created": False,
              "native_executed": False, "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    failure = None
    try:
        opener = urllib.request.build_opener(NoRedirect())
        verified_blobs = {}
        for name, expected in sorted(context["profile"]["files"].items()):
            canonical = PurePosixPath(name)
            need(str(canonical) == name and not canonical.is_absolute() and ".." not in canonical.parts,
                 "fixed ordinary source path required")
            raw = context["data"][name]
            need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "source pin changed")
            sha = git_blob(raw)
            if sha in verified_blobs:
                previous = verified_blobs[sha]
                reused, receipts = previous["reused"], previous["receipts"]
            else:
                response, original, status = api(opener, token, "GET", "/" + sha)
                first = save(output / "responses" / (sha + ".get.json"), original)
                reused = response is not None
                if reused:
                    need(response["encoding"] == "base64" and response["size"] == len(raw)
                         and response["sha"] == sha, "existing Git blob metadata differs")
                    decoded = base64.b64decode("".join(response["content"].split()), validate=True)
                    need(decoded == raw, "complete existing Git blob differs")
                    receipts = [{"method": "GET", "status": status, "response": first}]
                else:
                    response, original, status = api(opener, token, "POST",
                        value={"encoding": "base64", "content": base64.b64encode(raw).decode("ascii")})
                    posted = save(output / "responses" / (sha + ".post.json"), original)
                    need(response["sha"] == sha, "created Git blob identity differs")
                    posted_status = status
                    checked, checked_raw, checked_status = api(opener, token, "GET", "/" + sha)
                    need(checked is not None and checked["encoding"] == "base64"
                         and checked["size"] == len(raw) and checked["sha"] == sha,
                         "new Git blob readback metadata differs")
                    checked_bytes = base64.b64decode("".join(checked["content"].split()), validate=True)
                    need(checked_bytes == raw, "whole newly created Git blob readback differs")
                    checked_pin = save(output / "responses" / (sha + ".readback.json"), checked_raw)
                    receipts = [{"method": "GET", "status": 404, "response": first},
                                {"method": "POST", "status": posted_status, "response": posted},
                                {"method": "GET", "status": checked_status, "response": checked_pin}]
                verified_blobs[sha] = {"reused": reused, "receipts": receipts, "first_name": name}
            row = {"name": name, "path": "runtime/current110/" + name,
                   **pin(raw), "git_blob_sha1": sha, "reused_existing_blob": reused,
                   "original_API_responses": receipts,
                   "same_blob_first_file": verified_blobs[sha]["first_name"]}
            report["files"].append(row)
            save(output / "members" / (str(len(report["files"])).zfill(3) + ".json"), encode(row))
        need(len(report["files"]) == 110, "all 110 source blobs required")
        entry.recheck(context)
        report["all_complete_inputs_unchanged"] = True
        report["status"] = "PASS_ALL110_EXACT_GIT_BLOBS_NO_REF_CHANGE"
    except Exception as error:
        failure = str(error)
        report["error"] = failure
    report_pin = save(output / "SOURCE_BLOBS.json", encode(report))
    print(json.dumps({"status": report["status"], "source_files_stored": len(report["files"]),
                      "report": report_pin, "branches_modified": False, "runtime_qualified": False}, sort_keys=True))
    return 1 if failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
