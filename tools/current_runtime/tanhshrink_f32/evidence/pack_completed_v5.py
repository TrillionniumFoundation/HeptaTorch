#!/usr/bin/env python3
"""Archive completed Tanhshrink evidence without claiming new native qualification."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def regular(path):
    row = path.lstat()
    need(stat.S_ISREG(row.st_mode), "regular evidence file required: " + str(path))
    return row


def census(root):
    result = {}
    for path in sorted(root.rglob("*")):
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            continue
        regular(path)
        result[path.relative_to(root).as_posix()] = path
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("numeric", "reader", "two-cold", "topology", "source", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    for name in ("numeric-report", "reader-report", "two-cold-report", "source-contract"):
        parser.add_argument("--expected-" + name + "-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,
         "isolated unoptimized source-only archiver required")
    for name in ("numeric", "reader", "two_cold", "topology", "source"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    output = args.output.absolute()
    for root in (args.numeric, args.reader, args.two_cold, args.topology, args.source):
        need(output != root and root not in output.parents,
             "archive must stay outside every immutable input tree")

    def checked(path, expected):
        regular(path)
        raw = path.read_bytes()
        need(sha(raw) == expected, "pinned completed input: " + str(path))
        return json.loads(raw)

    producer = checked(args.numeric / "report.json", args.expected_numeric_report_sha256)
    reader = checked(args.reader / "report.json", args.expected_reader_report_sha256)
    build = checked(args.two_cold / "report.json", args.expected_two_cold_report_sha256)
    contract = checked(args.source / "source-contract.json", args.expected_source_contract_sha256)
    need(producer["status"] == "PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE"
         and producer["cases"] == 2376 and producer["lifecycle_cases"] == 23
         and producer["native_processes"] == 151, "complete bounded producer required")
    need(reader["status"] == "PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
         and reader["native_report_sha256"] == args.expected_numeric_report_sha256
         and reader["complete_execution_directory_verified"] is True
         and reader["all_original_requests_responses_and_owner_bytes_consumed"] is True,
         "completed independent physical and main-matrix readback required")
    need(build["status"] == "PASS_TWO_COLD_BUILDS_ONLY"
         and build["functions"] == producer["functions"] == 1036,
         "two actual cold builds required")
    need(contract["candidate_source_sha256"] == build["source_sha256"]
         == producer["source_sha256"] == reader["source_sha256"]
         and build["native_sha256"] == producer["native_sha256"] == reader["native_sha256"],
         "one exact native candidate across all completed stages")

    sources = {}
    complete = {}
    for prefix, root in (("numeric", args.numeric), ("reader", args.reader),
                         ("native-saved-probe", args.topology)):
        complete[prefix] = census(root)
        for relative, path in complete[prefix].items():
            sources[prefix + "/" + relative] = path
    observed = json.loads((args.reader / "evidence-files.json").read_bytes())
    need(set(observed) == set(complete["numeric"]), "exact independent execution census")
    for relative, path in complete["numeric"].items():
        raw = path.read_bytes()
        need(observed[relative] == dict(bytes=len(raw), sha256=sha(raw)),
             "numeric evidence changed after independent readback: " + relative)

    build_names = ("report.json", "source-controls.json", "source-inputs.json",
                   "candidate/projection.json", "native-1/build.json", "native-2/build.json")
    for relative in build_names:
        sources["two-cold-reports/" + relative] = args.two_cold / relative
    for relative, path in census(args.two_cold / "logs").items():
        sources["two-cold-reports/logs/" + relative] = path
    for section in ("kernel_files", "local_inputs"):
        for relative, expected in contract[section].items():
            path = args.source / relative
            need(sha(path.read_bytes()) == expected, "sealed source input unchanged: " + relative)
            sources["sealed-source/" + relative] = path
    for relative in ("source-contract.json", "README.md"):
        sources["sealed-source/" + relative] = args.source / relative
    sources["archive-driver/pack_completed_v5.py"] = Path(__file__).resolve()

    rows, counts, totals = [], {}, {}
    for name, path in sorted(sources.items()):
        info, raw = regular(path), path.read_bytes()
        need(len(raw) == info.st_size, "stable source size")
        prefix = name.split("/", 1)[0]
        counts[prefix] = counts.get(prefix, 0) + 1
        totals[prefix] = totals.get(prefix, 0) + len(raw)
        rows.append(dict(member=name, physical_path=str(path), bytes=len(raw), sha256=sha(raw),
                         mode=stat.S_IMODE(info.st_mode)))
    manifest = dict(schema="heptatorch.tanhshrink-f32.complete-export-manifest.v1",
        complete_numeric_directory=True, complete_reader_directory=True,
        complete_native_saved_probe_directory=True, complete_cold_build_directories=False,
        all_external_validation_and_cold_build_dependencies_included=False,
        external_dependencies="Exact shared wheel and external build inputs remain bound by numeric/source-input-manifest.json, reader/read-files.json and the cold-build reports.",
        source_sha256=producer["source_sha256"], native_sha256=producer["native_sha256"],
        files=len(rows), bytes=sum(row["bytes"] for row in rows),
        category_files=counts, category_bytes=totals, members=rows)
    mraw = encoded(manifest)
    output.mkdir(parents=True, exist_ok=False)
    (output / "complete-evidence-manifest.json").write_bytes(mraw)
    archive = output / "complete-native-evidence.tar.xz"
    with tarfile.open(archive, "w:xz", preset=6) as stream:
        for row in rows:
            raw = sources[row["member"]].read_bytes()
            need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "stable archive input")
            member = tarfile.TarInfo(row["member"])
            member.size, member.mode, member.mtime = len(raw), row["mode"], 0
            stream.addfile(member, io.BytesIO(raw))
        member = tarfile.TarInfo("complete-evidence-manifest.json")
        member.size, member.mode, member.mtime = len(mraw), 0o644, 0
        stream.addfile(member, io.BytesIO(mraw))
    with tarfile.open(archive, "r:xz") as stream:
        need(stream.getnames() == [row["member"] for row in rows]
             + ["complete-evidence-manifest.json"], "all exact archive member names")
        for row in rows:
            member = stream.getmember(row["member"])
            need(member.isfile() and member.size == row["bytes"] and member.mode == row["mode"],
                 "exact regular member size and mode")
            need(sha(stream.extractfile(member).read()) == row["sha256"], "roundtrip member bytes")
            path = sources[row["member"]]
            info = regular(path)
            need(info.st_size == row["bytes"] and stat.S_IMODE(info.st_mode) == row["mode"]
                 and sha(path.read_bytes()) == row["sha256"], "original input unchanged")
        need(stream.extractfile("complete-evidence-manifest.json").read() == mraw,
             "complete embedded manifest")
    for prefix, root in (("numeric", args.numeric), ("reader", args.reader),
                         ("native-saved-probe", args.topology)):
        need(census(root) == complete[prefix], "complete original directory census unchanged")
    raw = archive.read_bytes()
    result = dict(schema="heptatorch.tanhshrink-f32.complete-export.v1",
        status="PASS_COMPLETE_EVIDENCE_ARCHIVE_ONLY", archive_path=str(archive),
        archive_bytes=len(raw), archive_sha256=sha(raw),
        manifest_path=str(output / "complete-evidence-manifest.json"),
        manifest_bytes=len(mraw), manifest_sha256=sha(mraw),
        original_files=len(rows), original_bytes=manifest["bytes"],
        category_files=counts, category_bytes=totals,
        all_archive_members_bytes_modes_sha256_verified=True,
        all_original_files_unchanged_after_archiving=True,
        all_external_validation_and_cold_build_dependencies_included=False,
        native_executed_by_archiver=False, Torch_executed_by_archiver=False,
        new_numerical_qualification_claimed=False, full_pytorch_rewrite_complete=False)
    (output / "complete-evidence-bundle.json").write_bytes(encoded(result))
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
