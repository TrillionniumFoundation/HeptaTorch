"""Preserve every attempted3908 build byte and complete ELF-row reports within unchanged original export caps."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import base64
import json
import io
import os
import stat
import tarfile
import zlib


def files_below(root):
    names = []
    for directory, subdirs, leaves in os.walk(root, followlinks=False):
        for name in subdirs:
            path = Path(directory) / name
            need(stat.S_ISDIR(path.lstat().st_mode) and path.resolve(strict=True) == path,
                 "canonical ordinary evidence directory")
        for name in leaves:
            path = Path(directory) / name
            need(path.is_relative_to(root), "contained complete attempted evidence")
            names.append(path.relative_to(root).as_posix())
    return sorted(names)


def bounded_read(path, maximum):
    path = Path(path)
    need(0 <= path.lstat().st_size <= maximum, "bounded complete original report size")
    raw, fact = read(path)
    need(len(raw) <= maximum, "entire unchanged report remains within its original bound")
    return raw, fact["stat"]


C = types.SimpleNamespace(need=need, identity=identity, read=bounded_read, save=save)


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
    intended = ["run.json", "admission/result.json", "admission/source-processes.json",
                "admission/wide-source/result.json", "admission/wide-source/input-custody-before.json",
                "admission/wide-source/historical-source-qualification.json",
                "admission/wide-source/input-custody-after.json", "admission/wide-source/prepared/report.json",
                "admission/wide-source/prepared/source/source-admission.json",
                "admission/wide-source/prepared/source/composition.json",
                "admission/wide-source/prepared/partition/partition.json",
                "admission/wide-source/prepared/partition/manifest.json",
                "admission/wide-source/prepared/independent-check-only/build.json",
                "admission/wide-source/prepared/source/source.failure.json",
                "admission/wide-source/prepared/failure.json",
                "admission/wide-source/prepared/parent-preparation/report.json",
                "admission/wide-source/prepared/parent-preparation/source/composition.json",
                "admission/wide-source/prepared/parent-preparation/source/source-admission.json",
                "linker-source/result.json", "linker-bind/result.json", "cold/result.json",
                "custody/result.json", "streamed-linker/source/result.json",
                "streamed-linker/toolchain/build.json"]
    for side in ("a", "b"):
        intended.extend("streamed-linker/cold-" + side + "/" + leaf for leaf in
                        ("build.json", "source-admission.json", "driver-result.json", "stream-build-derivation.json"))
        intended.extend("cold/" + side + "/native/" + leaf for leaf in
                        ("build.json", "complete-native-argument-derivation.json", "relocation-audit.json"))
        intended.extend("cold/" + side + "/source/" + leaf for leaf in ("manifest.json", "partition.json"))
    paths = {name for name in intended if (root / name).is_file()}
    paths.update(path.relative_to(root).as_posix() for path in root.rglob("*-failure.json"))
    paths.update(path.relative_to(root).as_posix() for path in root.rglob("failure.txt"))
    paths.update(path.relative_to(root).as_posix() for path in root.rglob("controller-failure.txt"))
    for parent in (root / "processes", root / "admission/processes", root / "cold/processes",
                   root / "streamed-linker/processes"):
        if parent.exists():
            paths.update(path.relative_to(root).as_posix() for path in parent.rglob("runner.*")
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
            fact = dict(member=member, role="main3908-call-forwarders-complete-report-part",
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
    plan = dict(schema="heptatorch.main3908.call-forwarders.complete-report-export-plan.v1",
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
    streams.insert(0, ("main3908-call-forwarders-complete-export-plan.json", "main3908-call-forwarders-complete-report-index",
                       raw_plan, compressed_plan, encoded_plan))
    # No chunk is printed before the entire selected population and cap have passed.
    for member, role, raw, compressed, encoded in streams:
        for record in chunks(member, role, raw, compressed, encoded):
            print(json.dumps(record, sort_keys=True, separators=(",", ":")), flush=True)
    result = dict(status="PASS_COMPLETE_MAIN3908_CALL_FORWARDER_REPORT_EXPORT", plan=C.identity(raw_plan),
                  streams=len(streams), complete_files=len(files), encoded_characters=total_encoded,
                  whole_selected_bytes=total_raw, earlier_failures_unchanged=True, qualification="TRANSPORT_ONLY")
    C.save(artifact / "export-result.json", result)
    print(json.dumps(result, sort_keys=True))


def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    root, output, base = args.root.absolute(), args.output.absolute(), args.base.absolute()
    need(root.resolve(strict=True) == root and base.resolve(strict=True) == base,
         "complete actual evidence root and fixed source checkout")
    need(not output.is_relative_to(root), "archive outside the actual evidence tree")
    contract_raw = read(HERE / "contract.json")[0]
    need(identity(contract_raw)["sha256"] == args.contract_sha256, "workflow-pinned whole contract")
    inputs = common.bind_inputs(base, decode(contract_raw))
    output.mkdir(parents=True, exist_ok=False)
    names = files_below(root)
    need(names and "run.json" in names, "complete attempted run evidence exists")
    bundle = output / "complete-evidence.tar.gz"
    roster = []
    with tarfile.open(bundle, "x:gz", compresslevel=1) as archive:
        for name in names:
            raw, fact = read(common.relative(root, name))
            member = tarfile.TarInfo("evidence/" + name)
            member.size = len(raw)
            member.mode = fact["mode"]
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ""
            archive.addfile(member, io.BytesIO(raw))
            roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))
    need(files_below(root) == names, "complete evidence membership unchanged")
    with tarfile.open(bundle, "r:gz") as archive:
        members = archive.getmembers()
        need(len(members) == len(roster)
             and [m.name for m in members] == ["evidence/" + r["path"] for r in roster],
             "all archive payloads once, in exact recorded order")
        for member, row in zip(members, roster):
            need(member.isfile() and member.mode == row["mode"], "whole archived regular payload and original mode")
            stream = archive.extractfile(member)
            need(stream is not None, "whole archived payload reader")
            with stream:
                raw = stream.read()
            original, fact = read(common.relative(root, row["path"]))
            need(raw == original and identity(raw) == row["identity"]
                 and fact["mode"] == row["mode"] and fact["stat"] == row["physical"],
                 "complete independent archive readback and unchanged original payload")
    digest = hashlib.sha256()
    total = 0
    with bundle.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            total += len(chunk)
            digest.update(chunk)
    need(bundle.stat().st_size == total, "whole completed archive size")
    result = dict(schema="heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1",
        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",
        archive=dict(bytes=total, sha256=digest.hexdigest()), complete_files=roster,
        independent_every_payload_readback=True, all_original_payloads_unchanged=True,
        complete_fixed_inputs=inputs.finish(), earlier_failure_conclusions_changed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    save(output / "complete-archive.json", result)
    export_reports(root, output)
    print(common.canonical(dict(status=result["status"], archive=result["archive"],
        complete_files=len(roster), application_executed=False, qualification="HOLD")), flush=True)


if __name__ == "__main__":
    main()
