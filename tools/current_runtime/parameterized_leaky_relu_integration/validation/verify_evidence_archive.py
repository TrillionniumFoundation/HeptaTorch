#!/usr/bin/env python3
"""Verify the complete published full32 READBACK-EVIDENCE archive without extraction.

The archive contains reports, complete readback artifacts, frozen reader sources
and all failed reader attempts. It does not contain the original 1.31 GB native
execution tree. This command verifies published bytes and their internal links;
it does not rerun native, Torch, compiler, or the original numeric predicates.
"""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(name):
    path = PurePosixPath(name)
    need(isinstance(name, str) and name and not path.is_absolute()
         and str(path) == name and ".." not in path.parts
         and "\\" not in name and "\0" not in name,
         "canonical relative regular-file member")
    return name

def json_bytes(contents, name):
    return json.loads(contents[name])

def terminal(contents, prefix, succeeded):
    value = json_bytes(contents, prefix + "/terminal-status.json")
    need(value["schema"] == "heptatorch.public-h-process-terminal.v1"
         and value["source"] == "h_process_status", "authoritative public terminal schema")
    need(value["state"] == ("succeeded" if succeeded else "failed")
         and value["exit_code"] == (0 if succeeded else 1)
         and value["timed_out"] is value["cancelled"] is False
         and value["output_complete"] is value["output_durable"]
         is value["terminal_publication_confirmed"] is True
         and all(x is False for x in value["log_truncated"].values()),
         "complete recorded original terminal")
    need("launch_nonce" not in value
         and value["transport_metadata_omitted"] == ["launch_nonce"],
         "internal transport nonce omitted")
    for stream in ("stdout", "stderr"):
        raw = contents[prefix + "/" + stream + ".bin"]
        row = value[stream]
        need(sha(raw) == row["sha256"] and len(raw) == row["bytes"]
             == value["log_bytes"][stream], "complete terminal stream bytes")
    return value

def verify(args):
    before = args.archive.lstat()
    need(stat.S_ISREG(before.st_mode) and not args.archive.is_symlink(),
         "physical regular archive file")
    compressed = args.archive.read_bytes()
    after = args.archive.stat()
    need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "unchanged complete archive read")
    need(sha(compressed) == args.expected_sha256, "trusted complete archive SHA256")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    decoded = decoder.decompress(compressed, max_length=256 * 1024 * 1024 + 1)
    need(len(decoded) <= 256 * 1024 * 1024 and decoder.eof
         and decoder.unused_data == b"", "one complete XZ stream, no trailing bytes")
    contents, infos = {}, {}
    with tarfile.open(fileobj=io.BytesIO(decoded), mode="r:") as archive:
        need(not archive.pax_headers, "no global PAX metadata")
        members = archive.getmembers()
        for item in members:
            name = canonical(item.name)
            need(name not in contents and item.isfile() and not item.linkname
                 and not item.pax_headers and not item.sparse,
                 "one ordinary regular file per member")
            stream = archive.extractfile(item)
            need(stream is not None, "readable complete member")
            raw = stream.read()
            need(len(raw) == item.size, "complete TAR member size")
            contents[name], infos[name] = raw, item
    need(members, "nonempty evidence archive")
    end = max(m.offset_data + ((m.size + 511) // 512) * 512 for m in members)
    need(len(decoded) % 512 == 0 and len(decoded) - end >= 1024
         and not any(decoded[end:]), "two TAR end records and a zero-only tail")
    manifest = json_bytes(contents, "MANIFEST.json")
    need(manifest["schema"] == "heptatorch.full32.readback-evidence-archive.v1"
         and manifest["original_native_execution_raw_included"] is False,
         "explicit metadata/readback scope")
    entries = manifest["entries"]
    need(len(entries) == manifest["file_count"]
         and len({r["path"] for r in entries}) == len(entries)
         and {r["path"] for r in entries} | {"MANIFEST.json"} == set(contents),
         "all and only complete manifested members")
    for row in entries:
        name = canonical(row["path"])
        raw = contents[name]
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"]
             and infos[name].mode == row["mode"], "member SHA256/size/mode: " + name)
    need(sum(r["bytes"] for r in entries) == manifest["bytes"], "complete member byte census")
    need(sha(contents["original/run.json"]) == args.expected_run_sha256
         and sha(contents["readback/report.json"]) == args.expected_readback_sha256,
         "trusted original run and independent report identities")
    run = json_bytes(contents, "original/run.json")
    report = json_bytes(contents, "readback/report.json")
    original = terminal(contents, "original", True)
    terminal(contents, "reader-runs/v4", True)
    need(run["status"] == "SCOPED_PASS" and run["phase"] == "complete"
         and len(run["suites"]) == report["suites"] == 32
         and run["functions"] == report["functions"] == 933
         and run["units"] == report["objects_per_build"] == 17
         and run["source_sha256"] == report["source_sha256"]
         and run["native_sha256"] == report["native_sha256"],
         "complete exact selected32 shared image")
    need(report["status"] == "PASS_COMPLETE_EXECUTION_READBACK_WITH_EXPLICIT_PREDICATE_SCOPE"
         and report["original_job_id"] == original["job_id"]
         and report["original_run_sha256"] == args.expected_run_sha256
         and report["original_terminal_status_sha256"] == sha(contents["original/terminal-status.json"])
         and report["complete_archive_verified"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "retain original execution-directory and incomplete-full-rewrite scope")
    for name, row in report["artifacts"].items():
        raw = contents["readback/" + canonical(name)]
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"],
             "every complete original readback artifact")
    inventory = json_bytes(contents, "readback/raw-manifest.json")
    need(inventory["file_count"] == report["raw_files"] == len(inventory["entries"])
         and inventory["bytes"] == report["raw_bytes"]
         == sum(r["bytes"] for r in inventory["entries"])
         and len({r["path"] for r in inventory["entries"]}) == inventory["file_count"],
         "complete original raw manifest, without substituting its claims for physical raw")
    bound = json_bytes(contents, "readback/bound-inputs.json")
    need(len(bound["records"]) == report["all_bound_files"]
         and bound["every_record_reopened_at_end"] is True,
         "complete published bound-input manifest")
    for version in (1, 2, 3, 4):
        prefix = "reader-source/v" + str(version)
        snapshot = json_bytes(contents, prefix + "/snapshot-manifest.json")
        need(len(snapshot["files"]) == 7, "all seven frozen reader files")
        for row in snapshot["files"]:
            raw = contents[prefix + "/" + Path(row["snapshot"]).name]
            need(sha(raw) == row["sha256"] and len(raw) == row["bytes"],
                 "complete frozen reader source bytes")
        if version < 4:
            terminal(contents, "reader-runs/v" + str(version), False)
            failure = json_bytes(contents, "reader-runs/v" + str(version) + "/failure.json")
            need(failure["status"] == "FAIL_READBACK"
                 and failure["original_native_run_modified"] is False
                 and failure["native_executed_by_readback"] is False,
                 "failed reader attempts preserved as failures")
    return dict(schema="heptatorch.full32.readback-evidence-archive-verification.v1",
        status="PASS_READBACK_EVIDENCE_ARCHIVE_BYTES",
        archive_sha256=args.expected_sha256, archive_bytes=len(compressed),
        decoded_tar_bytes=len(decoded), members=len(contents),
        manifest_sha256=sha(contents["MANIFEST.json"]),
        all_member_bytes_sizes_modes_verified=True, single_XZ_stream=True, zero_TAR_tail=True,
        original_run_sha256=args.expected_run_sha256,
        independent_readback_sha256=args.expected_readback_sha256,
        original_selected_suites=32, original_functions=933,
        original_raw_manifest_files=report["raw_files"], original_raw_manifest_bytes=report["raw_bytes"],
        complete_readback_artifacts_present=True, all_four_frozen_reader_versions_present=True,
        all_three_failed_reader_attempts_preserved=True,
        original_native_execution_raw_included=False,
        original_physical_raw_verified_by_this_command=False,
        numeric_predicates_rerun_by_this_command=False, native_executed=False,
        Torch_executed=False, compiler_executed=False,
        full_pytorch_rewrite_complete=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    for name in ("expected-sha256", "expected-run-sha256", "expected-readback-sha256"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    for name in ("expected_sha256", "expected_run_sha256", "expected_readback_sha256"):
        need(re.fullmatch("[0-9a-f]{64}", getattr(args, name)) is not None, "explicit trusted SHA256")
    result = verify(args)
    raw = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        with args.output.open("x") as stream:
            stream.write(raw)
    print(raw, end="")

if __name__ == "__main__":
    main()
