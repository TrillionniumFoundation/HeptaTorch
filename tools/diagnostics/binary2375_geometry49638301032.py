#!/usr/bin/env python3
"""Read the exact binary2375 failure and every original huge-empty Torch observation."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN = 49638301032
ARTIFACT = 16929008243
HEAD = "cffb83a06974facc2842c47ca5c2df87e979bb91"
ZIP_BYTES = 2822760568
ZIP_SHA = "b6aa211b102abe2d3abebe300f09a686d02d58200e756a6a5bcc695e8b60a80a"
TAR_BYTES = 5764198400
TAR_SHA = "f457530fffac078d5c5c17df3e3c9e221dd8c30d60a256e8ab6b87136804cab4"
MEMBERS = 67180
ELF_BYTES = 8978432
ELF_SHA = "544f4fd372217a0bbd44676361a4fee0c3a2ca02710883d5418ae335ba0553d7"
SOURCE_SHA = "6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd"
PREFIX = "runner-temp/hia-int32-binary2375/"
NATIVE = PREFIX + "evidence/binary-twelve-stage/native/int32-binary-geometry/"
MAX_SELECTED_BYTES = 256 << 20
SOURCE_PINS = {
    "tests/rankn_int32_binary_v1/huge_empty_reference.py": "55d7244960ba25b072fd4f00539d84f68b3d2b75c84fd0c4b6ba4c8b71c91e06",
    "tests/rankn_int32_binary_v1/collect_huge_empty_reference.py": "12bb328683b4bd53378c4d45ba06b2fea662ee335dd80411882d8509ec3c93b9",
    "tests/rankn_int32_binary_v1/geometry_control.py": "c943e2045468a2eafe673fb9e2d94852942a87b93ec3e48fda3c8a1e97fd2dbe",
    "tests/rankn_int32_binary_v1/i64_geometry_control.py": "ed609dc42e5089a96d43c70e5fa1f57ed8e8af5430c5b6a029c40a97d8799d0e",
    "tests/rankn_int32_binary_v1/compare_huge_empty.py": "aa1763acb891a10b5e19e074a8dcaf189725c16494a5ac5890f7f61bd1c89150",
    "tests/rankn_int32_binary_v1/i64_compare_huge_empty.py": "d54cc56ae8175c64725fbb1de33e3bd227bf021083d8d2fc2752cde66d4943ad",
    "tests/rankn_int32_binary_v1/execute.py": "19f27c4523b0c4e3b3da75fd4d0416f3ce16ff5908595d0f887f582618152814",
    "tests/rankn_int32_binary_v1/source-edits.json": "e1694273273c169672eab4c7d5fec865fe72f57eeb765546a6f1f6b3f58cd8c6",
    "tests/rankn_int32_binary_v1/sources.py": "bbdab9e27a9c89bf6aa9322ed9ed9f0c4fac6cc1f594c6919d297eb3de774b20",
    "tests/rankn_int32_binary_v1/entry.py": "7f131bcd44fea799339ef2714c804f8b87359d780dce554d7ea544a76c680cfd",
    "tools/current_runtime/rankn_empty_tensor_v1/after/rankn_wire_geometry_count.hepta": "227e4875734acccd002bfeaaa5bb5ce18e051aded79ebfa6e88cb1ea5f9b11e0",
    "tools/current_runtime/rankn_empty_tensor_v1/after/rankn_geometry_count.hepta": "9332b01baeb2b0c07f2b3b925342bfd2e48cf22fc254727cac2d2e1282375d7c"
}
SELECTED = {PREFIX + name: target for name, target in {
    "application/candidate.json": "application-candidate.json",
    "application/native/build.json": "application-build.json",
    "application/native/heptatorch": "exact-image/heptatorch",
    "application/composed/aggregate.hepta": "exact-image/aggregate.hepta",
    "application/composed/source-admission.json": "source-admission.json",
    "evidence/binary-twelve-stage/report.json": "coordinator-report.json",
    "evidence/binary-twelve-stage/processes/reference-int32-binary-huge/runner.json": "processes/reference-int32-binary-huge/runner.json",
    "evidence/binary-twelve-stage/processes/reference-int32-binary-huge/runner.stdout": "processes/reference-int32-binary-huge/runner.stdout",
    "evidence/binary-twelve-stage/processes/reference-int32-binary-huge/runner.stderr": "processes/reference-int32-binary-huge/runner.stderr",
    "evidence/binary-twelve-stage/processes/native-int32-binary-geometry/runner.json": "processes/native-int32-binary-geometry/runner.json",
    "evidence/binary-twelve-stage/processes/native-int32-binary-geometry/runner.stdout": "processes/native-int32-binary-geometry/runner.stdout",
    "evidence/binary-twelve-stage/processes/native-int32-binary-geometry/runner.stderr": "processes/native-int32-binary-geometry/runner.stderr"
}.items()}
SELECTED.update({"workspace/" + path: "original-source/" + path for path in SOURCE_PINS})

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")

def emit(value):
    print(json.dumps(value, sort_keys=True, allow_nan=False), flush=True)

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



def diagnose(root):
    source_root = root / "original-source"
    identities = {}
    for path, expected in SOURCE_PINS.items():
        raw = (source_root / path).read_bytes()
        need(digest(raw) == expected, "complete pinned original binary producer: " + path)
        identities[path] = dict(bytes=len(raw), sha256=expected)
    reference_root = root / "actual-reference"
    raw = (reference_root / "observations.jsonl").read_bytes()
    report = json.loads((reference_root / "report.json").read_bytes())
    collector = json.loads((reference_root / "process.json").read_bytes())
    stdout = (reference_root / "process.stdout").read_bytes()
    stderr = (reference_root / "process.stderr").read_bytes()
    rows = [json.loads(line) for line in raw.splitlines()]
    dump(root / "actual-original-six-reference-rows.json", rows)
    emit(dict(stage="complete-original-huge-empty-reference-rows", original_run=RUN,
              actual_reference_report=report, rows=rows))
    producer_path = "tests/rankn_int32_binary_v1/huge_empty_reference.py"
    collector_path = "tests/rankn_int32_binary_v1/collect_huge_empty_reference.py"
    need(report["status"] == "PASS_RANKN_INT32_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE"
         and report["cases"] == len(rows) == 6
         and report["calls"] == 15 and report["successes"] == 12
         and report["operation_errors"] == 3 and report["construction_errors"] == 1
         and report["observations_sha256"] == digest(raw)
         and report["sources"] == {"huge_empty_reference.py": SOURCE_PINS[producer_path]}
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2"
         and report["layout_conversion_used"] is False and report["native_executed"] is False,
         "all six actual original-only Torch observations and fixed producer identity")
    need(collector["exit_code"] == 0 and collector["command"][1:3] == ["-I", "-B"]
         and collector["stdout_bytes"] == len(stdout)
         and collector["stderr_bytes"] == len(stderr) == 0
         and collector["collector_sha256"] == SOURCE_PINS[collector_path]
         and json.loads(stdout) == report,
         "complete original successful collector process and exact output")
    assignments = [node for node in ast.parse((source_root / producer_path).read_bytes()).body
                   if isinstance(node, ast.Assign) and len(node.targets) == 1
                   and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "CASES"]
    need(len(assignments) == 1, "one complete frozen case declaration")
    cases = ast.literal_eval(assignments[0].value)
    need([row["id"] for row in rows] == [item[0] for item in cases],
         "full actual original case order")
    for row, (name, shape, strides) in zip(rows, cases):
        need(row["input"] == dict(dtype=7,shape=shape,strides=strides,offset=0,
                                 storage_elements=0,physical_hex=""),
             "whole actual fixed construction input")
        if row["construction_status"] == "success":
            need([result["action"] for result in row["results"]] == [1,2,3],
                 "every actual operation after successful construction")
        else:
            need(row["construction_status"] == "error" and row["results"] == [],
                 "an actual construction failure has no invented subsequent operation")
    failed_constructions = [row for row in rows if row["construction_status"] == "error"]
    need(len(failed_constructions) == 1
         and failed_constructions[0]["id"] == "F-trailing-zero-reverse"
         and failed_constructions[0]["input"]["shape"] == [262144,262144,262144,262144,0],
         "exact actual trailing-zero construction failure")
    native = json.loads((root / "native-geometry/report.json").read_bytes())
    need(native["status"] == "FAIL" and native["native_executed"] is True
         and native["torch_executed"] is False
         and native["build"]["functions"] == 2375
         and native["build"]["source_sha256"] == SOURCE_SHA
         and native["build"]["native_sha256"] == ELF_SHA
         and native["error"]["type"] == "AssertionError"
         and native["error"]["message"] ==
             "('trailing-zero-representable-C-strides-create-left', 'status', 2, 'expected', 0)",
         "original native failure and its exact source/image identity")
    need([row["id"] for row in native["cases"]] ==
             ["broadcast-count-over-limit","leading-zero-unrepresentable-C-stride"]
         and all([entry["action"] for entry in row["actions"]] == [1,2,3]
                 and all(entry["actual_status"] == 2 and entry["complete_owner_rollback"]
                         for entry in row["actions"]) for row in native["cases"]),
         "the two complete original boundary controls before the real failing constructor")
    processes = {}
    for label, expected_exit in (("reference-int32-binary-huge",0),("native-int32-binary-geometry",1)):
        base = root / "processes" / label
        receipt = json.loads((base / "runner.json").read_bytes())
        out, err = (base / "runner.stdout").read_bytes(), (base / "runner.stderr").read_bytes()
        need(receipt["started"] is True and receipt["exit_code"] == expected_exit
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and receipt["stdout_bytes"] == len(out) and receipt["stderr_bytes"] == len(err) == 0
             and receipt["stdout_sha256"] == digest(out)
             and receipt["stderr_sha256"] == digest(err)
             and receipt["running_descendants_after_cleanup"] == []
             and receipt["cleanup_errors"] == [],
             "complete original supervised process, actual streams and cleanup")
        processes[label] = receipt
    source = (root / "exact-image/aggregate.hepta").read_bytes()
    parsed = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",source,re.M))
    functions = {match[1].decode():match[0] for match in parsed}
    need(len(functions) == len(parsed) == 2375
         and b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n" +
             b"".join(functions.values()) == source, "whole original2375 function census")
    geometry = {}
    for name in ("rankn_wire_geometry_count","rankn_geometry_count"):
        path = "tools/current_runtime/rankn_empty_tensor_v1/after/" + name + ".hepta"
        original = (source_root / path).read_bytes()
        need(functions[name] == original, "actual complete empty-construction helper equals frozen source")
        need(b'prefix_limit:u64 = const() {"value":18446744073709551615}' in original
             and b"branch prefix_fits prefix_product(" in original,
             "actual existing prefix overflow guard")
        geometry[name] = dict(bytes=len(original),sha256=digest(original))
    coordinator = json.loads((root / "coordinator-report.json").read_bytes())
    result = dict(schema="heptatorch.binary2375.original-huge-empty-diagnostic.v1",
        status="PASS_EXACT_ORIGINAL_BINARY2375_CONSTRUCTION_DIAGNOSTIC",
        original_run=RUN,original_artifact=ARTIFACT,original_head=HEAD,
        original_workflow_failed=True,original_native_geometry_status=native["status"],
        original_coordinator_status=coordinator["status"],
        complete_reference_report=report,complete_actual_reference_rows=rows,
        matching_original_construction_refusal=failed_constructions[0],
        native_failure=native["error"],complete_preceding_native_controls=native["cases"],
        complete_original_processes=processes,complete_original_sources=identities,
        complete_original_geometry_functions=geometry,source_sha256=SOURCE_SHA,native_sha256=ELF_SHA,
        conclusion="The actual fixed Torch and current native constructor both refuse this full trailing-zero input. The older geometry control still requires native construction success.",
        native_executed_by_diagnostic=False,actual_Torch_executed_by_diagnostic=False,
        original_failed_run_requalified=False,full_binary_matrix_qualification_claimed=False,
        full_pytorch_rewrite_complete=False)
    dump(root / "diagnostic-report.json",result)
    emit(dict(status=result["status"],matching_original_construction_refusal=failed_constructions[0],
              complete_original_geometry_functions=geometry,original_failed_run_requalified=False))
    return result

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
    need(metadata["id"] == ARTIFACT and metadata["name"] == "hia-int32-binary2375-49638301032-1"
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
        need(len(infos) == 4 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"},
             "exact four-file original transport envelope including complete native readback")
        need(all(not row.is_dir() and not row.flag_bits & 1 for row in infos),
             "ordinary unencrypted outer artifact members")
        need(outer.getinfo("manifest.json").file_size <= 64 << 20
             and outer.getinfo("SHA256SUMS").file_size <= 4096
             and outer.getinfo("native-member-readback.json").file_size <= 1 << 20,
             "bounded manifest, checksums and native readback")
        manifest_raw = outer.read("manifest.json")
        checksums_raw = outer.read("SHA256SUMS")
        expected_sums = (TAR_SHA + "  native-evidence.tar\n" + digest(manifest_raw) + "  manifest.json\n").encode()
        need(checksums_raw == expected_sums, "complete original archive and manifest checksum records")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == [] and len(manifest["members"]) == MEMBERS,
             "complete original transport manifest without missing inputs")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and archive["sha256"] == TAR_SHA
             and archive["size"] == outer.getinfo("native-evidence.tar").file_size == TAR_BYTES,
             "exact nested archive size and originally logged digest")
        members = {row["path"]: row for row in manifest["members"]}
        need(len(members) == len(manifest["members"]), "unique complete original member names")
        for name in members:
            pure = PurePosixPath(name)
            need(not pure.is_absolute() and str(pure) == name and ".." not in pure.parts,
                 "normalized original archive member path")
        selected_names = dict(SELECTED)
        huge = [name for name in members
                if name.startswith(PREFIX + "evidence/binary-twelve-stage/")
                and name.endswith("/int32-binary-huge/observations.jsonl")]
        need(len(huge) == 1, "one complete original huge-empty reference directory")
        huge_prefix = huge[0].removesuffix("observations.jsonl")
        for name, value in members.items():
            if value["kind"] != "file":
                continue
            if name.startswith(huge_prefix):
                selected_names[name] = "actual-reference/" + name[len(huge_prefix):]
            if name.startswith(NATIVE):
                selected_names[name] = "native-geometry/" + name[len(NATIVE):]
        present = set(selected_names) & set(members)
        required_reference = {"observations.jsonl","report.json","process.json",
                              "process.stdout","process.stderr"}
        failed_name = "native/int32-binary-geometry"
        selection = dict(stage="original-binary-failure-manifest-selection",
            failed_directory=failed_name, actual_reference_prefix=huge_prefix,
            missing_fixed=sorted(set(SELECTED)-present),
            missing_reference=sorted({huge_prefix+name for name in required_reference}-present),
            native_geometry_files=sum(name.startswith(NATIVE) for name in present),
            complete_tar_readback_finished=False)
        (selected_output / "original-manifest.json").write_bytes(manifest_raw)
        (selected_output / "original-SHA256SUMS").write_bytes(checksums_raw)
        (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
        dump(selected_output / "original-manifest-selection.json",selection)
        emit(selection)
        need(set(SELECTED) <= present
             and {huge_prefix+name for name in required_reference} <= present
             and NATIVE + "report.json" in present,
             "all fixed source/process identities, full reference and original failed geometry evidence")
        need(len(present) <= 8192 and sum(members[name]["size"] for name in present) <= 1 << 30,
             "bounded complete original reference and native geometry evidence")
        for output_name in selected_names.values():
            pure = PurePosixPath(output_name)
            need(not pure.is_absolute() and str(pure) == output_name
                 and ".." not in pure.parts, "normalized selected output path")
        need(len(set(selected_names.values())) == len(selected_names),
             "distinct selected output names")
        readback_raw = outer.read("native-member-readback.json")
        readback = json.loads(readback_raw)
        need(readback["archive"] == dict(bytes=TAR_BYTES, sha256=TAR_SHA)
             and readback["complete_members"] == MEMBERS,
             "original complete native-member readback agrees with retained archive")
        (selected_output / "original-native-member-readback.json").write_bytes(readback_raw)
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
                    name = selected_names[member.name]
                    target = selected_output / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                    mode = int(expected["mode"], 8)
                    need(member.mode == mode and not mode & 0o7000, "exact ordinary original file mode")
                    target.chmod(mode)
                    saved[member.name] = dict(output=name, bytes=len(raw), sha256=digest(raw), mode=mode)
            while reader.read(1 << 20):
                pass
            need(reader.size == archive["size"] and reader.hash.hexdigest() == TAR_SHA,
                 "complete nested archive read and digest, including unrelated payload bytes")
        need(seen == set(members) and set(saved) == present,
             "complete archive traversal with only the requested files materialized")
        (selected_output / "original-manifest.json").write_bytes(manifest_raw)
        (selected_output / "original-SHA256SUMS").write_bytes(checksums_raw)
    (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
    receipt = dict(schema="heptatorch.exact-failed-run-diagnostic.v1",
        status="PASS_EXACT_ARTIFACT_DIAGNOSTIC_READ_ONLY", repository=REPOSITORY,
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        failed_directory_selected_from_complete_archive=failed_name,
        original_zip=dict(bytes=total, sha256=ZIP_SHA), original_archive=archive,
        original_manifest=dict(bytes=len(manifest_raw), sha256=digest(manifest_raw)),
        selected=saved, missing_optional=[],
        unrelated_payloads_extracted=False, original_evidence_modified=False,
        numerical_tests_rerun_by_artifact_reader=False, original_failed_run_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(selected_output / "diagnostic-receipt.json", receipt)
    print(json.dumps(dict(stage="complete-original-evidence-verified", **receipt), sort_keys=True), flush=True)
    binary = selected_output / "exact-image/heptatorch"
    source = selected_output / "exact-image/aggregate.hepta"
    need(digest(binary.read_bytes()) == ELF_SHA and binary.stat().st_size == ELF_BYTES
         and digest(source.read_bytes()) == SOURCE_SHA, "complete exact original native image and HIA source")
    result = diagnose(selected_output)
    emit(dict(status="COMPLETE_EXACT2375_BINARY_GEOMETRY_DIAGNOSTIC",
              matching_original_construction_refusal=result["matching_original_construction_refusal"],
              original_run_requalified=False,runtime_qualified=False,
              note="All original artifact bytes and original failure are retained. This reader executes neither Torch nor the native image."))


if __name__ == "__main__":
    main()
