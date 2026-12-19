"""Preserve every attempted build byte; export complete UTF8 report parts within original caps."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C

RAW_PART = 900000
MAX_STREAM = 1 << 20
MAX_ENCODED = 4 << 20
CHUNK = 16384
MAX_FILE = 16 << 20
MAX_SELECTED = 64 << 20


def ranges(raw):
    raw.decode("utf-8", errors="strict")
    if not raw:
        return [(0, 0, b"")]
    result, at = [], 0
    while at < len(raw):
        end = min(len(raw), at + RAW_PART)
        while end < len(raw) and raw[end] & 0xc0 == 0x80:
            end -= 1
        C.need(at < end <= at + RAW_PART, "nonempty complete UTF8 range")
        part = raw[at:end]
        part.decode("utf-8", errors="strict")
        result.append((at, end, part))
        at = end
    C.need(b"".join(part for _, _, part in result) == raw, "complete contiguous whole report recovery")
    return result


def encode(raw):
    C.need(len(raw) <= MAX_STREAM, "unchanged original raw stream cap")
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, MAX_STREAM + 1)
    restored += decoder.flush()
    C.need(restored == raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
           "complete zlib EOF and exact raw byte roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    return compressed, encoded


def chunks(member, role, raw, compressed, encoded):
    count = (len(encoded) + CHUNK - 1) // CHUNK
    C.need(count >= 1, "empty original files still have a complete nonempty zlib wrapper")
    for i in range(count):
        part = encoded[i * CHUNK:(i + 1) * CHUNK]
        yield dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member, role=role,
                   complete_identity=C.identity(raw), compressed_identity=C.identity(compressed),
                   encoding="base64-zlib", chunk_index=i, chunk_count=count, text_offset=i * CHUNK,
                   encoded=part, chunk_text_sha256=hashlib.sha256(part.encode("ascii")).hexdigest(),
                   complete_zlib_EOF_and_byte_roundtrip=True)


def export_reports(root, artifact):
    intended = ["source/result.json", "toolchain/build.json", "old/build.json", "old/source-admission.json",
                "cold-a/build.json", "cold-a/source-admission.json", "cold-a/driver-result.json",
                "cold-a/stream-build-derivation.json", "cold-b/build.json", "cold-b/source-admission.json",
                "cold-b/driver-result.json", "cold-b/stream-build-derivation.json",
                "cold-comparison.json", "behavior/result.json", "custody/result.json"]
    paths = {name for name in intended if (root / name).is_file()}
    paths.update(path.relative_to(root).as_posix() for path in root.glob("*-failure.json"))
    paths.update(path.relative_to(root).as_posix() for path in (root / "behavior").glob("*.object.json"))
    paths.update(path.relative_to(root).as_posix() for path in (root / "behavior/processes").glob("*/receipt.json"))
    paths.update(path.relative_to(root).as_posix() for path in (root / "processes").glob("*/runner.*")
                 if path.name in ("runner.json", "runner.stdout", "runner.stderr"))
    files, streams, total_raw, total_encoded = [], [], 0, 0
    for name in sorted(paths):
        raw, physical = C.read(root / name, MAX_FILE)
        total_raw += len(raw)
        C.need(total_raw <= MAX_SELECTED, "unchanged full selected report byte cap")
        parts = []
        for ordinal, (start, end, part) in enumerate(ranges(raw)):
            member = "reports/" + name + ".part-" + str(ordinal).zfill(4) + ".utf8"
            compressed, encoded = encode(part)
            total_encoded += len(encoded)
            fact = dict(member=member, role="streamed-linker-complete-report-part",
                        part_index=ordinal, start=start, end_exclusive=end,
                        complete_identity=C.identity(part), compressed_identity=C.identity(compressed),
                        encoded_characters=len(encoded))
            parts.append(fact)
            streams.append((member, fact["role"], part, compressed, encoded))
        C.need(parts[0]["start"] == 0 and parts[-1]["end_exclusive"] == len(raw)
               and all(a["end_exclusive"] == b["start"] for a, b in zip(parts, parts[1:])),
               "exact whole report range coverage including empty file")
        files.append(dict(path=name, complete_identity=C.identity(raw),
                          complete_original_physical=physical, complete_parts=parts))
    plan = dict(schema="heptatorch.streamed-linker.complete-report-export-plan.v1",
                qualification="TRANSPORT_ONLY", complete_files=files,
                missing_intended_reports=[name for name in intended if name not in paths],
                whole_selected_bytes=total_raw, complete_part_streams=len(streams),
                raw_part_bytes=RAW_PART, original_raw_stream_cap=MAX_STREAM,
                original_global_encoded_character_cap=MAX_ENCODED,
                original_chunk_characters=CHUNK, all_whole_file_bytes_retained=True,
                no_native_execution_in_export=True, no_qualification_promoted=True)
    raw_plan = (json.dumps(plan, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with (artifact / "complete-export-plan.json").open("xb") as output:
        output.write(raw_plan)
    # The index must fit one unchanged stream. It is also retained in the full artifact.
    compressed_plan, encoded_plan = encode(raw_plan)
    total_encoded += len(encoded_plan)
    C.need(total_encoded <= MAX_ENCODED, "unchanged complete global inline encoded cap; full archive remains")
    streams.insert(0, ("streamed-linker-complete-export-plan.json", "streamed-linker-complete-report-index",
                       raw_plan, compressed_plan, encoded_plan))
    # No chunk is printed before the entire selected population and cap have passed.
    for member, role, raw, compressed, encoded in streams:
        for record in chunks(member, role, raw, compressed, encoded):
            print(json.dumps(record, sort_keys=True, separators=(",", ":")), flush=True)
    result = dict(status="PASS_COMPLETE_STREAMED_LINKER_REPORT_EXPORT", plan=C.identity(raw_plan),
                  streams=len(streams), complete_files=len(files), encoded_characters=total_encoded,
                  whole_selected_bytes=total_raw, earlier_failures_unchanged=True, qualification="TRANSPORT_ONLY")
    C.save(artifact / "export-result.json", result)
    print(json.dumps(result, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "upstream", "root", "artifact"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    C.environment()
    cfg = C.config()
    baseline, upstream = a.baseline.resolve(strict=True), a.upstream.resolve(strict=True)
    root = a.root.resolve(strict=True)
    artifact = a.artifact.absolute()
    artifact.mkdir(parents=True, exist_ok=False)
    archiver = C.load(baseline / "tools/archive_evidence.py",
                      cfg["baseline_inputs"]["tools/archive_evidence.py"],
                      "streamed_linker_original_archive")
    roots = dict(run=root, current=C.ROOT, baseline=baseline, upstream=upstream)
    actual = sorted(path.name for path in root.iterdir())
    allowed = {"source", "toolchain", "old", "cold-a", "cold-b", "cold-comparison.json",
               "behavior", "custody", "processes"}
    allowed.update(phase + "-failure.json" for phase in
                   ("source", "toolchain", "old", "cold-a", "cold-b", "compare", "behavior", "custody"))
    C.need(set(actual) <= allowed, "every complete producer-root output explicitly admitted")
    includes = ["run/" + name for name in actual]
    includes.extend(["current/" + cfg["namespace"], "current/" + cfg["source_namespace"],
                     "current/" + cfg["workflow_path"]])
    includes.extend("baseline/" + name for name in sorted(cfg["baseline_inputs"]))
    includes.extend("upstream/" + name for name in
                     ("hepta", "tools", "examples/hia_bootstrap", "docs", "pyproject.toml"))
    manifest = archiver.pack(artifact / "bundle", roots, includes)
    C.save(artifact / "archive-result.json",
           dict(status="COMPLETE_ORIGINAL_ARCHIVE_CREATED", archive=manifest["archive"],
                complete_members=len(manifest["members"]), missing_inputs=manifest["missing_inputs"],
                qualification="TRANSPORT_ONLY", original_execution_outcomes_unchanged=True))
    checker_path = baseline / "tools/current_runtime/nested_options_logical_v1/archive_check.py"
    C.fixed(checker_path, cfg["baseline_inputs"][str(checker_path.relative_to(baseline))])
    supervisor = C.load(baseline / "tests/current_runtime_process.py",
                        cfg["baseline_inputs"]["tests/current_runtime_process.py"],
                        "stream_linker_original_archive_supervisor")
    process_directory = artifact / "readback-process"
    process_directory.mkdir()
    command = C.python(checker_path, "--bundle", artifact / "bundle")
    for label, path in roots.items():
        command.extend(["--root", label + "=" + str(path)])
    for relative in ("toolchain/hepta-stack-budget/native/stack-module-compiler",
                     "old/generator-session-linker-image16",
                     "cold-a/generator-session-linker-object-stream",
                     "cold-b/generator-session-linker-object-stream"):
        command.extend(["--member", "run/" + relative])
    command.extend(["--output", str(artifact / "complete-archive-readback.json")])
    receipt = supervisor.execute(command, process_directory, 1800, cwd=C.ROOT, mirror_stderr=False)
    C.need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
           and not receipt["forced_cleanup"] and not receipt.get("timed_out", False)
           and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"],
           "complete original sequential archive, every member and actual binary readback")
    export_reports(root, artifact)


if __name__ == "__main__":
    main()
