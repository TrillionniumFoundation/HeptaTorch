#!/usr/bin/env python3
"""Split a verified PAX evidence archive into exact raw parts for separate uploads."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import traceback

BLOCK = 1024 * 1024
MAX_PART_BYTES = 96 * BLOCK
MAX_PARTS = 8


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def pin(path):
    digest, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while data := stream.read(BLOCK):
            digest.update(data)
            count += len(data)
    return dict(bytes=count, sha256=digest.hexdigest())


def stable(path):
    before = path.stat()
    result = pin(path)
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(tuple(getattr(before, key) for key in fields) == tuple(getattr(after, key) for key in fields),
         "source changed during complete identity read: " + path.name)
    return dict(**result, mode=stat.S_IMODE(after.st_mode),
                stability={key: getattr(after, key) for key in fields})


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save(path, value):
    temporary = path.with_name(path.name + ".writing")
    with temporary.open("xb") as stream:
        stream.write(encode(value))
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def verify_parts(directory, parts, expected, limit):
    digest, total = hashlib.sha256(), 0
    for index, row in enumerate(parts, 1):
        need(row["index"] == index and row["offset"] == total
             and 0 < row["bytes"] <= limit, "raw part order, offset or length mismatch")
        path = directory / row["directory"] / row["filename"]
        local, size = hashlib.sha256(), 0
        with path.open("rb") as stream:
            while data := stream.read(BLOCK):
                local.update(data)
                digest.update(data)
                size += len(data)
        need(size == row["bytes"] and local.hexdigest() == row["sha256"],
             "complete raw part identity mismatch: " + str(index))
        total += size
    result = dict(bytes=total, sha256=digest.hexdigest())
    need(result == expected, "complete reassembled archive identity mismatch")
    return dict(**result, every_part_completely_rehashed=True,
                complete_ordered_stream_rehashed=True, second_archive_file_written=False)


def split(archive, output, part_bytes=MAX_PART_BYTES):
    need(0 < part_bytes <= MAX_PART_BYTES, "part size must be between 1 byte and 96 MiB")
    archive = archive.resolve(strict=True)
    inputs = dict(archive=archive,
                  manifest=archive.with_name(archive.name + ".manifest.jsonl.gz"),
                  verification=archive.with_name(archive.name + ".verification.json"))
    need(all(path.is_file() for path in inputs.values()), "all three original packaging files are required")
    output = output.resolve()
    need(not output.exists(), "fresh split output directory required")
    with inputs["verification"].open("rb") as stream:
        verification_raw = stream.read(2 * BLOCK + 1)
    need(len(verification_raw) <= 2 * BLOCK, "bounded original packaging verification")
    verification = json.loads(verification_raw)
    need(not output.is_relative_to(Path(verification["root"]).resolve()),
         "split output must remain outside the original evidence input tree")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.complete-evidence-split-report.v1", status="RUNNING",
                  original_inputs_deleted=False, native_or_Torch_executed=False,
                  numerical_qualification_added=False)
    save(output / "report.json", report)
    before = {}
    try:
        before = {key: stable(path) for key, path in inputs.items()}
        need(before["verification"]["bytes"] <= 2 * BLOCK, "bounded original packaging verification")
        need(inputs["verification"].read_bytes() == verification_raw,
             "original packaging verification unchanged since destination preflight")
        need(verification["schema"] == "heptatorch.complete-evidence-tar.v1"
             and verification["status"] == "PASS_COMPLETE_EVIDENCE_TAR_READBACK"
             and verification["all_original_paths_bytes_modes_and_links_retained"] is True
             and verification["full_gzip_crc_read"] is True
             and verification["original_inputs_unchanged"] is True
             and verification["numerical_qualification_added_by_packaging"] is False,
             "original complete packager PASS is required")
        for role in ("archive", "manifest"):
            need({key: before[role][key] for key in ("bytes", "sha256")}
                 == {key: verification[role][key] for key in ("bytes", "sha256")},
                 "original " + role + " identity differs from the complete packaging verification")
        expected = {key: before["archive"][key] for key in ("bytes", "sha256")}
        count = (expected["bytes"] + part_bytes - 1) // part_bytes
        need(1 <= count <= MAX_PARTS, "the complete archive must fit at most eight raw parts")
        required = expected["bytes"] + count * (before["manifest"]["bytes"] + before["verification"]["bytes"])
        need(shutil.disk_usage(output).free >= required + 64 * BLOCK, "sufficient space for every exact part and metadata copy")
        parts, offset = [], 0
        with archive.open("rb") as source:
            for index in range(1, count + 1):
                directory = output / ("part-%02d" % index)
                directory.mkdir()
                filename = "archive.part-%02d.bin" % index
                size = min(part_bytes, expected["bytes"] - offset)
                remaining, digest = size, hashlib.sha256()
                with (directory / filename).open("xb") as target:
                    while remaining:
                        data = source.read(min(BLOCK, remaining))
                        need(data, "short original archive while splitting")
                        target.write(data)
                        digest.update(data)
                        remaining -= len(data)
                    target.flush()
                    os.fsync(target.fileno())
                for role, name in (("manifest", "original.manifest.jsonl.gz"),
                                   ("verification", "original.verification.json")):
                    target = directory / name
                    shutil.copy2(inputs[role], target)
                    with target.open("rb") as stream:
                        os.fsync(stream.fileno())
                    need(pin(target) == {key: before[role][key] for key in ("bytes", "sha256")}
                         and stat.S_IMODE(target.stat().st_mode) == before[role]["mode"],
                         "every complete original metadata copy and mode")
                parts.append(dict(index=index, directory=directory.name, filename=filename,
                                  offset=offset, bytes=size, sha256=digest.hexdigest()))
                offset += size
            need(not source.read(1), "unexpected trailing original archive bytes")
        rebuilt = verify_parts(output, parts, expected, part_bytes)
        sources = {key: dict(path=str(path), name=path.name,
                   **{field: before[key][field] for field in ("bytes", "sha256", "mode")})
                   for key, path in inputs.items()}
        manifest = dict(schema="heptatorch.complete-evidence-split.v1", source_files=sources,
            original_packager_status=verification["status"], part_bytes_limit=part_bytes,
            maximum_part_count=MAX_PARTS, part_count=count, parts=parts,
            per_part_original_metadata_files=dict(manifest="original.manifest.jsonl.gz",
                                                  verification="original.verification.json"),
            complete_reassembly=rebuilt, original_PAX_archive_bytes_preserved=True,
            original_archive_extracted_or_repacked=False, native_or_Torch_executed=False,
            numerical_qualification_added=False, splitter=pin(Path(__file__).resolve()))
        raw = encode(manifest)
        (output / "split-manifest.json").write_bytes(raw)
        for row in parts:
            target = output / row["directory"] / "split-manifest.json"
            with target.open("xb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            need(target.read_bytes() == raw, "identical complete split manifest in every part")
        after = {key: stable(path) for key, path in inputs.items()}
        need(before == after, "all three original packaging files unchanged after complete split and readback")
        report.update(status="PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY", source_files=sources,
            original_verification=verification, part_count=count, parts=parts,
            part_bytes_limit=part_bytes, complete_reassembly=rebuilt,
            split_manifest=pin(output / "split-manifest.json"), all_original_inputs_unchanged=True,
            complete_manifest_and_both_original_metadata_files_in_every_part=True)
        save(output / "report.json", report)
        destination = os.environ.get("GITHUB_OUTPUT")
        if destination:
            with Path(destination).open("a") as stream:
                stream.write("part_count=" + str(count) + "\n")
                stream.write("split_manifest_sha256=" + report["split_manifest"]["sha256"] + "\n")
        return report
    except BaseException:
        report.update(status="FAIL_COMPLETE_EVIDENCE_SPLIT", traceback=traceback.format_exc(),
                      original_inputs_deleted=False)
        if before:
            report["original_input_identities_before"] = before
            report["original_inputs_unchanged_after_failure"] = (
                before == {key: stable(path) for key, path in inputs.items()})
        save(output / "report.json", report)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--part-bytes", type=int, default=MAX_PART_BYTES,
                        help="maximum raw bytes per part, at most 96 MiB; smaller values support offline fixtures")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use assertion-enabled isolated Python -I -S -B")
    report = split(args.archive, args.output, args.part_bytes)
    print(json.dumps({key: report[key] for key in ("status", "part_count", "complete_reassembly", "split_manifest")}, sort_keys=True))


if __name__ == "__main__":
    main()
