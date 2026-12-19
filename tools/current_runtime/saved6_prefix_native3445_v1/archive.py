"""Retain complete attempted build bytes with modes and export complete bounded proof streams."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "45ff9c9aa87c0923528c2416be4f65dd6715658cf220ba0262322ceacf29f8a2":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import base64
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


def original_inline_member_names(root):
    names = ["run.json", "admission/result.json", "cold/result.json", "custody/result.json"]
    for phase in ("source", "toolchain", "linker32", "linker16", "cold", "custody"):
        names.extend("processes/" + phase + "/" + name
                     for name in ("runner.json", "runner.stdout", "runner.stderr", "controller-failure.txt"))
    names.extend(stage + "/build.json" for stage in ("toolchain", "linker32", "linker16"))
    names.extend("cold/" + side + "/native/" + name for side in ("a", "b")
                 for name in ("build.json", "complete-native-argument-derivation.json"))
    names.extend("cold/" + side + "/source/partition.json" for side in ("a", "b"))
    names.extend("admission/complete-source/" + name for name in (
        "result.json", "failure.json", "literal-composition.json", "original-source-gates.json",
        "complete-input-identities.json", "original65/manifest.json", "packed62/manifest.json",
        "packed62/partition.json", "independent-source-check/build.json"))
    for phase in ("compose", "original65", "packed62", "independent-source-check"):
        names.extend("admission/complete-source/process-" + phase + "/" + name
                     for name in ("process.json", "stdout.bin", "stderr.bin"))
    names.extend("admission/" + name for name in (
        "baseline-first-fit-result.json", "affinity62/manifest.json", "affinity62/partition.json",
        "affinity-independent/build.json"))
    for phase in ("affinity-partition", "affinity-independent"):
        names.extend("admission/processes/" + phase + "/" + name
                     for name in ("runner.json", "runner.stdout", "runner.stderr"))
    names.append("admission/int64-composition/source-admission.json")
    names.extend("admission/processes/int64-compose/" + name
                 for name in ("runner.json", "runner.stdout", "runner.stderr"))
    return names


def inline_member_names(root):
    names = original_inline_member_names(root)
    extra = ["admission/original3439/" + name[len("admission/"):]
             for name in names if name.startswith("admission/")]
    extra.extend(("admission/saved6-composition/source-admission.json",
                  "admission/complete-source/strict-source.json",
                  "admission/affinity63/manifest.json", "admission/affinity63/partition.json"))
    extra.extend("admission/processes/saved6-compose/" + name
                 for name in ("runner.json", "runner.stdout", "runner.stderr"))
    for name in extra:
        need(name not in names, "distinct complete Saved6 proof member")
        names.append(name)
    return names


def inline_report_parts_prefix(name):
    need(name.endswith(".json"), "only complete UTF8 JSON proof reports may use ordered parts")
    return "inline-proof-parts/" + name + ".parts"


def verify_inline_report_parts(root, name, whole, whole_fact):
    prefix = inline_report_parts_prefix(name)
    whole.decode("utf-8")
    decode(whole)
    index_name = prefix + "/index.json"
    index_raw = read(common.relative(root, index_name))[0]
    index = decode(index_raw)
    need(index["schema"] == "heptatorch.complete-native-inline-report-parts.v1"
         and index["original_member"] == name
         and index["whole"] == identity(whole)
         and index["whole_physical_file"] == whole_fact
         and index["encoding"] == "utf-8"
         and index["maximum_part_bytes"] == 900000
         and index["original_single_payload_limit"] == 1048576
         and index["join"] == "concatenate complete part bytes in ordinal order without separators"
         and type(index["parts_count"]) is int
         and index["parts_count"] == len(index["parts"]) > 0,
         "whole original large JSON report and complete ordered sidecar index")
    names, pieces, offset = [index_name], [], 0
    for ordinal, row in enumerate(index["parts"]):
        part_name = prefix + "/part-" + str(ordinal).zfill(3) + ".txt"
        need(type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and type(row["offset"]) is int and row["offset"] == offset
             and row["path"] == part_name
             and type(row["bytes"]) is int and 0 < row["bytes"] <= 900000,
             "canonical complete report part order, source offset and unchanged bounded payload")
        raw = read(common.relative(root, part_name),
                   dict(bytes=row["bytes"], sha256=row["sha256"]))[0]
        raw.decode("utf-8")
        names.append(part_name)
        pieces.append(raw)
        offset += len(raw)
    need(offset == len(whole) and b"".join(pieces) == whole
         and read(common.relative(root, name)) == (whole, whole_fact),
         "all original report bytes restored and original complete physical file unchanged")
    return names


def prepare_inline_report_parts(root):
    names = inline_member_names(root)
    need(len(names) == len(set(names)), "complete original inline proof inventory has no duplicate member")
    for name in names:
        path = common.relative(root, name)
        if not path.exists():
            continue
        whole, whole_fact = read(path)
        if len(whole) <= 1048576:
            continue
        prefix = inline_report_parts_prefix(name)
        whole.decode("utf-8")
        decode(whole)
        index_path = common.relative(root, prefix + "/index.json")
        if index_path.exists():
            verify_inline_report_parts(root, name, whole, whole_fact)
            continue
        directory = common.relative(root, prefix)
        directory.mkdir(parents=True, exist_ok=False)
        rows, offset = [], 0
        while offset < len(whole):
            end = min(offset + 900000, len(whole))
            while end < len(whole) and (whole[end] & 192) == 128:
                end -= 1
            need(end > offset, "positive complete UTF8 JSON report part")
            raw = whole[offset:end]
            raw.decode("utf-8")
            part_name = prefix + "/part-" + str(len(rows)).zfill(3) + ".txt"
            common.write_new(common.relative(root, part_name), raw)
            rows.append(dict(ordinal=len(rows), offset=offset, path=part_name, **identity(raw)))
            offset = end
        index = dict(schema="heptatorch.complete-native-inline-report-parts.v1",
            original_member=name, whole=identity(whole), whole_physical_file=whole_fact,
            encoding="utf-8", maximum_part_bytes=900000, original_single_payload_limit=1048576,
            join="concatenate complete part bytes in ordinal order without separators",
            parts_count=len(rows), parts=rows)
        save(index_path, index)
        verify_inline_report_parts(root, name, whole, whole_fact)


def expanded_inline_member_names(root):
    names = []
    for name in inline_member_names(root):
        path = common.relative(root, name)
        if not path.exists():
            continue
        whole, whole_fact = read(path)
        if len(whole) <= 1048576:
            names.append(name)
        else:
            names.extend(verify_inline_report_parts(root, name, whole, whole_fact))
    need(len(names) == len(set(names)), "complete expanded inline inventory has no duplicate payload")
    return names


def emit(root):
    names = expanded_inline_member_names(root)
    rows, total = [], 0
    for name in names:
        path = common.relative(root, name)
        if not path.exists():
            continue
        raw = read(path)[0]
        need(len(raw) <= 1048576, "bounded whole native proof payload")
        compressed = zlib.compress(raw, 9)
        need(zlib.decompress(compressed) == raw, "entire compressed proof roundtrip")
        encoded = base64.b64encode(compressed).decode("ascii")
        count = (len(encoded) + 16383) // 16384
        total += len(encoded)
        need(total <= 4194304, "complete native proof inline budget")
        for index in range(count):
            chunk = encoded[index * 16384:(index + 1) * 16384]
            print(common.canonical(dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",
                original_member="saved6_prefix3445-native/" + name, role="saved6_prefix3445-complete-native-proof",
                complete_identity=identity(raw), compressed_identity=identity(compressed), encoding="base64-zlib",
                chunk_index=index, chunk_count=count, text_offset=index * 16384,
                chunk_text_sha256=hashlib.sha256(chunk.encode("ascii")).hexdigest(),
                complete_zlib_EOF_and_byte_roundtrip=True, encoded=chunk)), flush=True)
        rows.append(dict(path=name, identity=identity(raw), compressed_identity=identity(compressed),
                         chunks=count, encoded_characters=len(encoded)))
    print(common.canonical(dict(status="COMPLETE_SAVED6_PREFIX3445_NATIVE_PROOF_EXPORT",
        streams=rows, complete_encoded_characters=total, application_executed=False,
        Torch_executed=False, qualification="HOLD")), flush=True)


def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--archive-source-sha256", required=True)
    args = parser.parse_args()
    root, output, base = args.root.absolute(), args.output.absolute(), args.base.absolute()
    need(root.resolve(strict=True) == root and base.resolve(strict=True) == base,
         "complete actual evidence root and fixed source checkout")
    need(not output.is_relative_to(root), "archive outside the actual evidence tree")
    contract_raw = read(HERE / "contract.json")[0]
    need(identity(contract_raw)["sha256"] == args.contract_sha256, "workflow-pinned whole contract")
    inputs = common.bind_inputs(base, decode(contract_raw))
    archive_source_path = Path(__file__).resolve(strict=True)
    archive_source, archive_source_fact = read(archive_source_path)
    need(identity(archive_source)["sha256"] == args.archive_source_sha256,
         "whole workflow-pinned actual archive controller")
    inputs.read(archive_source_path, identity(archive_source))
    archive_source_copy = common.relative(root, "inline-proof-controller/archive.py")
    common.write_new(archive_source_copy, archive_source)
    archive_source_copy.chmod(archive_source_fact["mode"])
    copied, copied_fact = read(archive_source_copy, identity(archive_source))
    need(copied == archive_source and copied_fact["mode"] == archive_source_fact["mode"],
         "whole executed controller preserved independently inside attempted evidence")
    output.mkdir(parents=True, exist_ok=False)
    inline_preparation_error = None
    try:
        prepare_inline_report_parts(root)
    except BaseException as error:
        inline_preparation_error = error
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
    result = dict(schema="heptatorch.saved6_prefix3445.complete-attempted-native-evidence-archive.v1",
        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",
        archive=dict(bytes=total, sha256=digest.hexdigest()), complete_files=roster,
        independent_every_payload_readback=True, all_original_payloads_unchanged=True,
        complete_fixed_inputs=inputs.finish(), earlier_failure_conclusions_changed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    result["executed_archive_controller"] = dict(identity=identity(archive_source), source_physical=archive_source_fact,
        archived_path="inline-proof-controller/archive.py", archived_physical=copied_fact,
        original_inline_payload_bytes=1048576, original_inline_encoded_total=4194304, part_bytes=900000)
    save(output / "complete-archive.json", result)
    if inline_preparation_error is not None:
        raise inline_preparation_error
    emit(root)
    print(common.canonical(dict(status=result["status"], archive=result["archive"],
        complete_files=len(roster), application_executed=False, qualification="HOLD")), flush=True)


if __name__ == "__main__":
    main()
