"""Recover the complete fixed original artifact without rerunning SOURCE."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import types
import urllib.request


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def save(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole exclusive write")
    need(path.read_bytes() == raw, "whole saved equality")


def metadata_matches(value, fixed):
    for key in ("id", "name", "size_in_bytes", "digest"):
        need(value[key] == fixed[key], "exact immutable artifact " + key)
    need(value["expired"] is False, "original artifact available")
    for key in ("id", "repository_id", "head_repository_id", "head_sha", "head_branch"):
        need(value["workflow_run"][key] == fixed["workflow_run"][key],
             "exact original workflow association " + key)


class RefuseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("artifact metadata must not redirect")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("metadata", "emit"))
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and __debug__, "isolated CPython3.12")
    root, scope = args.repository.resolve(strict=True), args.scope.resolve(strict=True)
    need(scope.is_dir() and scope.is_relative_to(Path(os.environ["RUNNER_TEMP"]).resolve(strict=True))
         and not scope.is_relative_to(root), "external recovery scope")
    raw = args.input.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed input")
    fixed = json.loads(raw)
    need(fixed["schema"] == "heptatorch.source13.original-artifact-recovery.v1"
         and fixed["repository"] == os.environ["GITHUB_REPOSITORY"]
         and fixed["artifact"]["id"] == 17781405574
         and fixed["artifact"]["workflow_run"]["id"] == 51616675629,
         "one fixed original artifact")
    if args.mode == "metadata":
        token = os.environ["GH_TOKEN"]
        need(bool(token), "read-only workflow token")
        request = urllib.request.Request(
            "https://api.github.com/repos/" + fixed["repository"] +
            "/actions/artifacts/" + str(fixed["artifact"]["id"]),
            headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28"})
        with urllib.request.build_opener(RefuseRedirect()).open(request, timeout=60) as response:
            body = response.read(262145)
        need(len(body) <= 262144, "bounded whole metadata")
        metadata_matches(json.loads(body), fixed["artifact"])
        save(scope / "original-artifact-metadata.json", body)
        return
    metadata_matches(json.loads((scope / "original-artifact-metadata.json").read_bytes()), fixed["artifact"])
    pin = fixed["original_emitter"]
    path = root / pin["path"]
    need(path.resolve(strict=True) == path, "whole original emitter path")
    body = path.read_bytes()
    need(identity(body) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}, "whole emitter")
    E = types.ModuleType("unchanged_complete_original_emitter")
    E.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    need(E.LIMIT == fixed["console_limit_bytes"] == 2 * 1024 * 1024, "original shared console limit")
    E.controls(scope)
    downloaded = scope / "received"
    origin_metadata = (downloaded / "original-artifact-metadata.json").read_bytes()
    metadata_matches(json.loads(origin_metadata), fixed["original_artifact"])
    received = downloaded / "received"
    need(received.resolve(strict=True) == received and received.is_dir(), "original artifact directory")
    def inventory():
        rows = {}
        for item in sorted(received.rglob("*")):
            need(not item.is_symlink(), "no artifact symbolic links")
            if item.is_file():
                complete, fact = E.read_complete(item)
                if complete is not None:
                    need(identity(complete) == fact["identity"], "captured complete bytes and full fact agree")
                else:
                    need(fact["identity"]["bytes"] > E.LIMIT, "whole oversized file intentionally not captured")
                rows[item.relative_to(received).as_posix()] = fact["identity"]
            else:
                need(item.is_dir(), "regular artifact file or directory")
        return rows
    before = inventory()
    roles = fixed["roles"]
    need(len(roles) == 6 and len({r[0] for r in roles}) == len({r[1] for r in roles}) == 6,
         "exact six recovery roles")
    need(all(name in before for role, name in roles), "all original requested files")
    captured = io.BytesIO()
    index = E.emit_complete_or_index(received, tuple(tuple(row) for row in roles), captured)
    complete = captured.getvalue()
    need(len(complete) == index["actual_console_bytes"] <= E.LIMIT
         and index["partial_JSON_payload_emitted"] is False, "whole bounded transcript")
    need(before == inventory(), "all original artifact bytes unchanged")
    save(scope / "complete-framed-console.txt", complete)
    report = dict(schema="heptatorch.source13.original-artifact-recovery.report.v1",
        status="RECOVERED_ORIGINAL_FILES_NO_EXECUTION_QUALIFICATION",
        download_artifact=fixed["artifact"], original_artifact=fixed["original_artifact"],
        original_artifact_metadata=identity(origin_metadata), complete_original_file_inventory=before,
        complete_original_file_count=len(before), complete_original_bytes=sum(r["bytes"] for r in before.values()),
        complete_console=identity(complete), complete_emission_index=index,
        original_log_GET_repeated=False, source_controls_rerun=False,
        actual_HIA=False, actual_Torch=False, native_qualification=False)
    save(scope / "recovery-report.json",
         (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    need(sys.stdout.buffer.write(complete) == len(complete), "entire saved console emitted")
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
