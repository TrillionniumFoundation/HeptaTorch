#!/usr/bin/env python3
"""Read selected failure evidence from one exact, digest-pinned failed CI artifact."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import sys
import tarfile
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN = 49594501111
ARTIFACT = 16908558765
HEAD = "23931c49c39ef7e86de9721f3bacefd119153475"
ZIP_BYTES = 2149255883
ZIP_SHA = "3b8abf8b90267608623aac1aaceedfc9ae8c72e84a7f1a6972184b0b298cca65"
TAR_SHA = "ecf1fc6de653974f00c396c69966ddac67534a7db514e89e9ea0cc5ff346a886"
PREFIX = "runner-temp/hia-nested-dual-options/"
SELECTED = {
    PREFIX + "evidence/same-image/report.json": "coordinator-report.json",
    PREFIX + "evidence/same-image/processes/native-nested88/runner.json": "native-nested88-runner.json",
    PREFIX + "evidence/same-image/processes/native-nested88/runner.stderr": "native-nested88.stderr",
    PREFIX + "evidence/same-image/processes/native-nested88/runner.stdout": "native-nested88.stdout",
    PREFIX + "evidence/same-image/native/nested88/report.json": "nested88-report.json",
    PREFIX + "evidence/same-image/native/nested88/execution/runner.json": "mixed88-execution-runner.json",
    PREFIX + "evidence/same-image/native/nested88/execution/runner.stderr": "mixed88-execution.stderr",
    PREFIX + "evidence/same-image/native/nested88/execution/runner.stdout": "mixed88-execution.stdout",
    PREFIX + "evidence/same-image/native/nested88/gate/report.json": "mixed88-supervised-report.json",
    PREFIX + "evidence/same-image/native/nested88/gate/native/report.json": "mixed88-native-report.json",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/native88/runner.json": "mixed88-native-runner.json",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/native88/runner.stderr": "mixed88-native.stderr",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/native88/runner.stdout": "mixed88-native.stdout",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/raw-replay88/runner.json": "mixed88-replay-runner.json",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/raw-replay88/runner.stderr": "mixed88-replay.stderr",
    PREFIX + "evidence/same-image/native/nested88/gate/replay.json": "mixed88-replay-report.json",
    PREFIX + "application/candidate.json": "application-candidate.json",
    PREFIX + "application/native/build.json": "application-build.json",
}
REQUIRED = {name for name, output in SELECTED.items() if output in (
    "coordinator-report.json", "native-nested88-runner.json", "native-nested88.stderr",
    "native-nested88.stdout", "mixed88-execution.stderr")}
MAX_SELECTED_BYTES = 64 << 20


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


class StripRedirectAuthorization(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, target):
        need(urllib.parse.urlsplit(target).scheme == "https", "HTTPS artifact redirect")
        redirected = super().redirect_request(request, response, code, message, headers, target)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


class DigestReader:
    def __init__(self, stream):
        self.stream = stream
        self.hash = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        data = self.stream.read(count)
        self.hash.update(data)
        self.size += len(data)
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated Python without site or bytecode")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    selected_output = output / "selected"
    selected_output.mkdir()
    token = os.environ["GH_TOKEN"]
    need(bool(token), "read-only GitHub Actions token is present")
    opener = urllib.request.build_opener(StripRedirectAuthorization())

    def request(suffix):
        return urllib.request.Request(
            "https://api.github.com/repos/" + REPOSITORY + suffix,
            headers={"Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "User-Agent": "HeptaTorch-exact-failure-evidence-reader"})

    with opener.open(request("/actions/artifacts/" + str(ARTIFACT)), timeout=90) as response:
        raw_metadata = response.read((1 << 20) + 1)
    need(len(raw_metadata) <= 1 << 20, "bounded artifact identity response")
    metadata = json.loads(raw_metadata)
    need(metadata["id"] == ARTIFACT and metadata["name"] == "hia-nested-dual-options-49594501111-1"
         and metadata["size_in_bytes"] == ZIP_BYTES and not metadata["expired"]
         and metadata["digest"] == "sha256:" + ZIP_SHA
         and metadata["workflow_run"]["id"] == RUN
         and metadata["workflow_run"]["head_sha"] == HEAD
         and metadata["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "exact original failed run, commit and finalized artifact digest")
    print(json.dumps(dict(stage="download-original-artifact", run=RUN, artifact=ARTIFACT,
                          bytes=ZIP_BYTES, sha256=ZIP_SHA)), flush=True)
    zip_path = output / "original-artifact.zip"
    total, zip_hash = 0, hashlib.sha256()
    with opener.open(request("/actions/artifacts/" + str(ARTIFACT) + "/zip"), timeout=90) as response:
        with zip_path.open("xb") as destination:
            while block := response.read(1 << 20):
                total += len(block)
                need(total <= ZIP_BYTES, "artifact download stays within exact recorded length")
                zip_hash.update(block)
                destination.write(block)
    need(total == ZIP_BYTES and zip_hash.hexdigest() == ZIP_SHA,
         "complete original artifact ZIP bytes match GitHub's retained digest")
    print(json.dumps(dict(stage="zip-digest-verified", bytes=total, sha256=ZIP_SHA)), flush=True)

    saved, seen = {}, set()
    with zipfile.ZipFile(zip_path) as outer:
        infos = outer.infolist()
        need(len(infos) == 3 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS"},
             "exact three-file original transport envelope")
        need(all(not row.is_dir() and not row.flag_bits & 1 for row in infos),
             "ordinary unencrypted outer artifact members")
        need(outer.getinfo("manifest.json").file_size <= 64 << 20
             and outer.getinfo("SHA256SUMS").file_size <= 4096, "bounded manifest and checksums")
        manifest_raw = outer.read("manifest.json")
        checksums_raw = outer.read("SHA256SUMS")
        expected_sums = (TAR_SHA + "  native-evidence.tar\n" + digest(manifest_raw) + "  manifest.json\n").encode()
        need(checksums_raw == expected_sums, "complete original archive and manifest checksum records")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == [] and len(manifest["members"]) == 88052,
             "complete original transport manifest without missing inputs")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and archive["sha256"] == TAR_SHA
             and 0 < archive["size"] == outer.getinfo("native-evidence.tar").file_size <= 64 << 30,
             "exact nested archive size and originally logged digest")
        members = {row["path"]: row for row in manifest["members"]}
        need(len(members) == len(manifest["members"]), "unique complete original member names")
        for name in members:
            pure = PurePosixPath(name)
            need(not pure.is_absolute() and str(pure) == name and ".." not in pure.parts,
                 "normalized original archive member path")
        present = set(SELECTED) & set(members)
        need(REQUIRED <= present, "original coordinator, failing process receipt and stderr retained")
        for name in present:
            need(members[name]["kind"] == "file" and "hardlink_to" not in members[name]
                 and 0 <= members[name]["size"] <= MAX_SELECTED_BYTES,
                 "selected evidence is a bounded original regular file")
        with outer.open("native-evidence.tar") as nested:
            reader = DigestReader(nested)
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                for member in tar:
                    need(member.name in members and member.name not in seen,
                         "every original tar member has one exact manifest entry")
                    seen.add(member.name)
                    if member.name not in present:
                        continue
                    expected = members[member.name]
                    need(member.isfile() and not member.islnk() and member.size == expected["size"],
                         "selected member is the original ordinary file")
                    stream = tar.extractfile(member)
                    need(stream is not None, "selected original member has a byte stream")
                    with stream:
                        raw = stream.read(MAX_SELECTED_BYTES + 1)
                    need(len(raw) == expected["size"] and digest(raw) == expected["sha256"],
                         "entire selected member bytes equal original transport manifest")
                    name = SELECTED[member.name]
                    (selected_output / name).write_bytes(raw)
                    saved[member.name] = dict(output=name, bytes=len(raw), sha256=digest(raw))
            while reader.read(1 << 20):
                pass
            need(reader.size == archive["size"] and reader.hash.hexdigest() == TAR_SHA,
                 "complete nested archive read and digest, including unrelated payload bytes")
        need(seen == set(members) and set(saved) == present,
             "complete archive traversal with only the requested files materialized")
    (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
    receipt = dict(schema="heptatorch.exact-failed-run-diagnostic.v1",
        status="PASS_EXACT_ARTIFACT_DIAGNOSTIC_READ_ONLY", repository=REPOSITORY,
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        original_zip=dict(bytes=total, sha256=ZIP_SHA), original_archive=archive,
        original_manifest=dict(bytes=len(manifest_raw), sha256=digest(manifest_raw)),
        selected=saved, missing_optional=sorted(set(SELECTED) - present),
        unrelated_payloads_extracted=False, original_evidence_modified=False,
        numerical_tests_rerun=False, original_failed_run_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(selected_output / "diagnostic-receipt.json", receipt)
    print(json.dumps(dict(stage="complete-original-evidence-verified", **receipt), sort_keys=True), flush=True)
    for source, row in saved.items():
        path = selected_output / row["output"]
        raw = path.read_bytes()
        print(json.dumps(dict(diagnostic="selected-original-file", original_path=source, **row)), flush=True)
        if path.suffix in (".stderr", ".stdout"):
            for index, line in enumerate(raw.decode("utf-8", errors="backslashreplace").splitlines(), 1):
                print(json.dumps(dict(diagnostic="original-process-stream", file=path.name,
                                      line=index, text=line)), flush=True)
        else:
            value = json.loads(raw)
            keys = ("status", "native_executed", "all_required_gates_completed", "failures", "traceback",
                    "completed", "cases", "planned_cases", "error", "error_type", "message", "started",
                    "exit_code", "stdout_EOF", "stderr_EOF", "stderr_bytes", "stderr_sha256",
                    "timed_out", "forced_cleanup", "cleanup_errors", "command", "functions", "units_planned",
                    "source_sha256", "native_sha256", "objects_reused", "all_inputs_unchanged")
            print(json.dumps(dict(diagnostic="original-report-fields", file=path.name,
                                  fields={key: value[key] for key in keys if key in value}),
                             sort_keys=True), flush=True)
    print(json.dumps(dict(status=receipt["status"],
        note="Read-only diagnosis of the failed nested2330 run. A started child is not an admitted numerical gate; original status and streams are unchanged.")),
        flush=True)


if __name__ == "__main__":
    main()
