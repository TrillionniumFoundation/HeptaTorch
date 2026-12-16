#!/usr/bin/env python3
"""Read the complete exact diagnostic artifact and print its bounded original-parent census."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile

ARTIFACT = dict(id=16979643456, run_id=49758220667, job_id=153286276585,
    head_sha="610a495c1ad953a39719aa937ccbef7b3f89bddc", bytes=17796484,
    sha256="98cdbc89533fce106e815af2ec25bb031177796522072c86e953a469a5234317")
ORIGINAL = dict(id=16979151263, run_id=49748414547, job_id=153253572044,
    head_sha="8b5aae748e1f4cc9b71af0add603f269e101f517", bytes=1973449458,
    sha256="98ca8bfc5621c2e8508d6f558676b814158efcd6d135d9eceec6059573a3df09")
TAR = dict(bytes=3820503040, members=29157,
    sha256="6b97941085de83a66154e7193a3ab72c1db9ca80b815488dd9418ee58095516d")
PREFIX = "runner-temp/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise/"
PARENT = PREFIX + "application/acquire2440/aggregate.hepta"
FALLBACK = "rankn_i64_bitwise_previous_command"
SOURCE_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
REPORT = "readback/diagnostic.json"
SELECTED = "readback/selected/"
OLD = "tools/current_runtime/rankn_i64_bitwise_v1/added/" + FALLBACK + ".hepta"
UNARY = "tools/current_runtime/rankn_i64_unary_v1/after/command.hepta"


def need(ok, reason):
    if not ok:
        raise ValueError("exact bitwise diagnostic artifact: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh bounded report directory")
    before = args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == ARTIFACT["bytes"], "whole ZIP extent")
    digest = hashlib.sha256()
    with args.zip.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
    need(digest.hexdigest() == ARTIFACT["sha256"], "entire exact diagnostic ZIP SHA-256")
    metadata_raw = args.metadata.read_bytes()
    metadata = json.loads(metadata_raw)
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "official exact diagnostic producer and artifact identity")
    retained, inventory, names = {}, {}, set()
    required = {REPORT, SELECTED + PARENT, SELECTED + "workspace/" + OLD,
                SELECTED + "workspace/" + UNARY, "official-artifact.json"}
    total = 0
    with zipfile.ZipFile(args.zip) as archive:
        for info in archive.infolist():
            name = info.filename
            parsed = PurePosixPath(name)
            need(name and not parsed.is_absolute() and str(parsed) == name.rstrip("/")
                 and not any(part in (".", "..") for part in parsed.parts)
                 and "\0" not in name and name not in names,
                 "every ZIP member has one complete normalized relative name")
            names.add(name)
            mode = (info.external_attr >> 16) & 0xffff
            need(not stat.S_ISLNK(mode), "diagnostic ZIP contains ordinary member data, no symlink")
            if info.is_dir():
                need(info.file_size == 0, "directory ZIP extent")
                inventory[name] = dict(kind="directory", mode=mode)
                continue
            need(info.file_size <= 384 << 20 and total + info.file_size <= 2 << 30,
                 "bounded complete diagnostic member extents")
            digest, size, pieces = hashlib.sha256(), 0, []
            with archive.open(info) as stream:
                while block := stream.read(1 << 20):
                    digest.update(block)
                    size += len(block)
                    if name in required:
                        pieces.append(block)
            need(size == info.file_size, "every diagnostic ZIP member completely read through CRC/EOF")
            total += size
            inventory[name] = dict(kind="file", mode=mode, bytes=size, sha256=digest.hexdigest(),
                                   compressed_bytes=info.compress_size, CRC=info.CRC)
            if name in required:
                retained[name] = b"".join(pieces)
        need(set(retained) == required, "all exact report, source and original metadata members exist")
    after = args.zip.stat()
    need(all(getattr(before, key) == getattr(after, key) for key in
         ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")),
         "entire ZIP unchanged during every member read")
    report_raw = retained[REPORT]
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.bitwise2468.original-parent-failure-diagnostic.v1"
         and report["status"] == "PASS_READ_ONLY_EXACT2468_BITWISE_PARENT_FAILURE_DIAGNOSTIC"
         and report["original_artifact"] == ORIGINAL and report["complete_archive"] == TAR
         and report["all_original_archive_bytes_verified"] is True
         and report["complete_original_member_count"] == 29157
         and report["original_failure_preserved"] is True,
         "exact complete original ZIP/TAR/member verification receipt remains bound")
    original_metadata = json.loads(retained["official-artifact.json"])
    need(original_metadata["id"] == ORIGINAL["id"]
         and original_metadata["size_in_bytes"] == ORIGINAL["bytes"]
         and original_metadata["digest"] == "sha256:" + ORIGINAL["sha256"]
         and original_metadata["workflow_run"]["id"] == ORIGINAL["run_id"]
         and original_metadata["workflow_run"]["head_sha"] == ORIGINAL["head_sha"],
         "entire preserved original artifact metadata independently agrees")
    for name, fact in report["complete_selected_member_identities"].items():
        row = inventory.get(SELECTED + name)
        need(row is not None and {key:row[key] for key in ("bytes","sha256")} == fact,
             "every complete selected original member agrees with the original readback")
    for relative, fact in report["complete_frozen_sources"].items():
        row = inventory.get(SELECTED + "workspace/" + relative)
        need(row is not None and {key:row[key] for key in ("bytes","sha256")} == fact,
             "every complete frozen source container agrees with the original archive")
    source = retained[SELECTED + PARENT]
    need(identity(source) == report["actual_source"] and identity(source)["sha256"] == SOURCE_SHA
         and report["actual_parent_functions"] == 2440, "actual complete fixed acquire2440 source")
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    need(source.startswith(HEADER) and len(matches) == 2440, "all2440 complete actual declarations")
    bodies, end = {}, len(HEADER)
    for match in matches:
        name = match[1].decode()
        need(match.start() == end and name not in bodies, "no omitted source byte or duplicate function")
        bodies[name], end = match[0], match.end()
    need(end == len(source), "entire original aggregate consumed exactly")
    current = report["all_declared_current_parent_functions"]
    mismatches = report["all_current_parent_mismatches"]
    actual_mismatches = {}
    for name, row in current.items():
        actual = bodies.get(name)
        fact = identity(actual) if actual is not None else None
        need(fact == row["actual"] and row["every_byte_equal"] == (fact == row["expected"]),
             "every current-parent actual body and declared equality independently rechecked")
        if fact != row["expected"]:
            actual_mismatches[name] = row
            detail = mismatches[name]
            need(detail["expected"] == row["expected"] and detail["actual"] == fact
                 and identity(detail["expected_utf8"].encode()) == row["expected"]
                 and ((detail["actual_utf8"] is None and actual is None)
                      or (type(detail["actual_utf8"]) is str and detail["actual_utf8"].encode() == actual)),
                 "every mismatch retains both entire original and actual body")
    need(set(actual_mismatches) == set(mismatches)
         and len(current) == report["current_parent_contract_functions"]
         and len(mismatches) == report["current_parent_mismatch_count"],
         "entire current contract and every mismatch counted without filtering")
    fixed = report["all_declared_original_fixed_helpers"]
    originals = report["all_four_original_derivation_parent_bodies"]
    need(len(fixed) == 33 and len(originals) == 4, "all33 helpers and all4 original derivations retained")
    for name, row in fixed.items():
        actual = identity(bodies[name]) if name in bodies else None
        need(actual == row["actual"] and row["every_byte_identity_equal"] == (actual == row["expected"]),
             "entire fixed geometry/storage/Owner helper identity independently reread")
    for name, row in originals.items():
        actual = identity(bodies[row["original_name"]]) if row["original_name"] in bodies else None
        need(actual == row["actual"] and row["every_byte_equal"] == (actual == row["expected"]),
             "all complete derivation parent bodies independently reread")
    need(sum(not row["every_byte_identity_equal"] for row in fixed.values()) ==
             report["original_fixed_helper_mismatch_count"]
         and sum(not row["every_byte_equal"] for row in originals.values()) ==
             report["original_derivation_parent_mismatch_count"],
         "all helper and original-body discrepancy counts preserved")
    old, unary = retained[SELECTED + "workspace/" + OLD], retained[SELECTED + "workspace/" + UNARY]
    mapping = report["combined_fallback_source_mapping"]
    mapped = old
    for edit in mapping["original_to_combined_edits"]:
        a,b = edit["before"].encode(),edit["after"].encode()
        need(a and a != b and type(edit["count"]) is int and edit["count"] > 0
             and mapped.count(a) == edit["count"], "whole original fallback forward count")
        mapped = mapped.replace(a,b)
    inverse = mapped
    for edit in reversed(mapping["original_to_combined_edits"]):
        a,b = edit["before"].encode(),edit["after"].encode()
        need(inverse.count(b) == edit["count"], "whole original fallback inverse count")
        inverse = inverse.replace(b,a)
    need(inverse == old and unary.count(b"fn command(") == 1
         and mapped == unary.replace(b"fn command(", ("fn " + FALLBACK + "(").encode(),1)
         and identity(mapped) == mapping["combined"]
         and identity(old) == mapping["original_standalone"]
         and identity(unary) == mapping["preceding_unary_command"]
         and bodies[FALLBACK] == mapping["actual_current_utf8"].encode()
         and identity(bodies[FALLBACK]) == mapping["actual"]
         and mapping["every_actual_byte_equal"] == (bodies[FALLBACK] == mapped),
         "both entire fallback derivations and the actual complete-parent body independently rechecked")
    receipt = report["original_failed_process"]
    need(report["original_build_status"] == "FAIL_COMPLETE2468_BITWISE_CFG_BUILD"
         and receipt["exit_code"] == 1 and receipt["started"] is True
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt.get("timed_out", False) is False,
         "the original source-admission failure remains a real completed failure")
    need(all(report[key] is False for key in
         ("compiler_invoked_by_diagnostic","native_invoked_by_diagnostic","HIA_source_edited",
          "original_limits_or_predicates_edited","original_failure_reclassified_as_build_pass",
          "runtime_qualified","full_pytorch_rewrite_complete")),
         "the original read-only diagnostic makes no native or numerical qualification claim")
    args.output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.bitwise2468.original-parent-census-readback.v1",
        status="PASS_COMPLETE_DIAGNOSTIC_ARTIFACT_AND_ORIGINAL_PARENT_CENSUS_READBACK",
        diagnostic_artifact=ARTIFACT, diagnostic_report=identity(report_raw),
        diagnostic_ZIP_members=len(inventory), diagnostic_uncompressed_member_bytes=total,
        original_artifact=ORIGINAL, complete_original_archive=TAR,
        actual_source=identity(source), actual_parent_functions=2440,
        current_parent_contract_functions=len(current),
        current_parent_mismatch_count=len(actual_mismatches),
        all_declared_current_parent_functions=current,
        all_current_parent_mismatches=mismatches,
        all_declared_original_fixed_helpers=fixed,
        original_fixed_helper_mismatch_count=report["original_fixed_helper_mismatch_count"],
        all_four_original_derivation_parent_bodies=originals,
        original_derivation_parent_mismatch_count=report["original_derivation_parent_mismatch_count"],
        complete_frozen_sources=report["complete_frozen_sources"],
        selected_original_member_count=len(report["complete_selected_member_identities"]),
        complete_combined_fallback_source_mapping=mapping,
        exactly_one_combined_fallback_mismatch=(set(actual_mismatches)=={FALLBACK} and bodies[FALLBACK]==mapped),
        original_failed_process=receipt, original_stderr=report["original_stderr"],
        original_failure_preserved=True, all_original_archive_bytes_verified=True,
        every_diagnostic_ZIP_member_read=True, every_actual_contract_body_independently_reread=True,
        compiler_invoked=False, native_invoked=False, HIA_source_edited=False,
        old_failed_build_reclassified=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    dump(args.output / "census.json",result)
    dump(args.output / "complete-diagnostic-ZIP-member-inventory.json",inventory)
    dump(args.output / "official-diagnostic-artifact.json",metadata)
    for name,row in mismatches.items():
        (args.output / (name + ".original.hepta")).write_text(row["expected_utf8"])
        if row["actual_utf8"] is not None:
            (args.output / (name + ".actual.hepta")).write_text(row["actual_utf8"])
    print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)


if __name__ == "__main__":
    main()
