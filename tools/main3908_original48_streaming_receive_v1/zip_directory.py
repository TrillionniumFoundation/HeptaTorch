import mmap
#!/usr/bin/env python3
"""Read the fixed failed diagnostic ZIP and export its original saved bytes without any replay."""
import argparse
import ast
import binascii
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import traceback
import types
import zipfile
import zlib

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":40409,"sha256":"39cced10d87f7c8b7e9cd4691501e621830a86579773e75d741545c661b2abce"}
READER_PATH = "tools/explicit2492_short32_failure_recovery_v1/recover.py"


def need(ok, reason):
    if not ok:
        raise AssertionError("fixed guarded2487 pure join: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON object key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read_stable(path)[0] == raw, "whole independent report bytes through EOF")
    return identity(raw)


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    tree = ast.parse(raw)
    answer = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in answer, "unique complete top-level source definition")
            answer[node.name] = b"".join(lines[node.lineno - 1:node.end_lineno])
    return answer


def official(helper, contract, token, output, label):
    prefix = "/actions/runs/" + str(contract["run_id"])
    run = helper.api_json(contract, prefix, token, output / (label + "-run.json"))
    need(encoded(run) == encoded(contract["expected_run_metadata"])
         and run["run_attempt"] == contract["run_attempt"] == 1
         and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the entire fixed actual original failed run remains unchanged")
    populations = {}
    for kind, expected in (("jobs", contract["expected_jobs"]),
                           ("artifacts", contract["expected_artifacts_metadata"])):
        rows, totals = [], []
        for page in range(1, 21):
            suffix = prefix + "/" + kind + "?per_page=100&page=" + str(page)
            value = helper.api_json(contract, suffix, token,
                output / (label + "-" + kind + "-" + str(page) + ".json"))
            need(type(value["total_count"]) is int and type(value[kind]) is list,
                 "complete official population response")
            totals.append(value["total_count"])
            rows.extend(value[kind])
            if len(value[kind]) < 100:
                break
        else:
            need(False, "complete original official population reached EOF")
        need(len(set(totals)) == 1 and totals[0] == len(rows)
             and len({row["id"] for row in rows}) == len(rows)
             and encoded(sorted(rows, key=lambda row: row["id"]))
                 == encoded(sorted(expected, key=lambda row: row["id"])),
             "every full original " + kind + " record and population census remains unchanged")
        populations[kind] = rows
        save(output / (label + "-complete-" + kind + ".json"), rows)
    artifact = next(row for row in populations["artifacts"] if row["id"] == contract["artifact_id"])
    need(artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "the one exact whole fixed failed-replay archive")
    return dict(run=run, jobs=populations["jobs"], artifacts=populations["artifacts"],
                fixed_artifact=artifact)


def extra_fields(raw):
    result, at = {}, 0
    while at < len(raw):
        need(at + 4 <= len(raw), "whole ZIP extra-field header")
        key, count = struct.unpack_from("<HH", raw, at)
        at += 4
        need(key not in result and at + count <= len(raw), "unique complete ZIP extra-field extent")
        result[key] = raw[at:at + count]
        at += count
    need(at == len(raw), "complete ZIP extra fields through EOF")
    return result


def zip64_fields(extra, fields):
    pending = [(name, value, bits) for name, value, bits in fields
               if value == (1 << bits) - 1]
    values = {name: value for name, value, bits in fields}
    if not pending:
        return values
    need(1 in extra, "all ZIP64 sentinel values have the complete ZIP64 field")
    raw, at = extra[1], 0
    for name, value, bits in pending:
        width = 4 if name == "disk" else 8
        need(at + width <= len(raw), "whole ZIP64 size or offset")
        values[name] = int.from_bytes(raw[at:at + width], "little")
        at += width
    need(at == len(raw), "all ZIP64 field bytes consumed exactly")
    return values


def zip_directory(raw, expected_names, maximum):
    need(isinstance(raw, mmap.mmap) and len(raw) >= 22, "whole fixed read-only memory-mapped ZIP extent")
    end = raw.rfind(b"PK\x05\x06", max(0, len(raw) - 65557))
    need(end >= 0 and end + 22 <= len(raw), "complete ZIP end-of-central-directory record")
    disk, first_disk, disk_count, count, size, offset, comment = struct.unpack_from("<4H2IH", raw, end + 4)
    need(end + 22 + comment == len(raw) and disk == first_disk == 0,
         "single-disk ZIP including the entire final comment through EOF")
    central_end = end
    if end >= 20 and raw[end - 20:end - 16] == b"PK\x06\x07":
        locator_disk, extended_at, disks = struct.unpack_from("<IQI", raw, end - 16)
        need(locator_disk == 0 and disks == 1 and extended_at + 56 <= end - 20
             and raw[extended_at:extended_at + 4] == b"PK\x06\x06", "whole single-disk ZIP64 locator")
        extended_size = int.from_bytes(raw[extended_at + 4:extended_at + 12], "little")
        need(extended_size >= 44 and extended_at + 12 + extended_size == end - 20,
             "complete ZIP64 end record and no unaccounted bytes")
        made, needed, zdisk, zfirst, zon_disk, zcount, zsize, zoffset = struct.unpack_from(
            "<2H2I4Q", raw, extended_at + 12)
        need(zdisk == zfirst == 0 and zon_disk == zcount
             and disk_count in (zcount, 65535) and count in (zcount, 65535)
             and size in (zsize, 4294967295) and offset in (zoffset, 4294967295),
             "ordinary and ZIP64 complete directory values agree")
        count, size, offset, central_end = zcount, zsize, zoffset, extended_at
    else:
        need(disk_count == count and count != 65535
             and size != 4294967295 and offset != 4294967295, "ordinary complete non-ZIP64 directory")
    need(len(expected_names) == len(set(expected_names)) == count
         and offset + size == central_end and 0 <= offset <= central_end,
         "the exact full member census and central-directory physical extent")
    rows, at, seen = [], offset, set()
    for index in range(count):
        need(at + 46 <= central_end and raw[at:at + 4] == b"PK\x01\x02",
             "every complete central-directory record in producer order")
        fields = struct.unpack_from("<6H3I5H2I", raw, at + 4)
        made, needed, flags, method, mtime, mdate, crc, compressed, expanded, n, x, c, disk0, internal, external, local = fields
        stop = at + 46 + n + x + c
        need(stop <= central_end, "complete central name, extra fields and comment")
        name_raw = raw[at + 46:at + 46 + n]
        name = name_raw.decode("utf-8" if flags & 2048 else "cp437", errors="strict")
        path = PurePosixPath(name)
        need(name and "\0" not in name and "\\" not in name and not path.is_absolute()
             and str(path) == name and not any(part in ("", ".", "..") for part in path.parts)
             and not name.endswith("/") and name not in seen and name in expected_names,
             "each exact original normalized ordinary filename once")
        need(flags & ~2062 == 0 and flags & 1 == 0 and method in (0, 8),
             "unencrypted stored or deflated bytes with only the original supported ZIP flags")
        mode = external >> 16
        need(stat.S_IFMT(mode) in (0, stat.S_IFREG) and not (external & 16),
             "no directory, symlink or special ZIP member")
        extra_raw = raw[at + 46 + n:at + 46 + n + x]
        extras = extra_fields(extra_raw)
        sizes = zip64_fields(extras, (("expanded", expanded, 32), ("compressed", compressed, 32),
                                     ("local", local, 32), ("disk", disk0, 16)))
        need(sizes["disk"] == 0 and 0 <= sizes["expanded"] <= maximum
             and 0 <= sizes["compressed"] <= len(raw) and 0 <= sizes["local"] < offset,
             "bounded complete member sizes on the one fixed ZIP disk")
        rows.append(dict(name=name, name_raw=name_raw, flags=flags, method=method,
            crc32=crc, compressed=sizes["compressed"], expanded=sizes["expanded"], local=sizes["local"],
            mode=mode, external_attributes=external, internal_attributes=internal,
            central_index=index, central_offset=at, central_bytes=stop-at,
            central_extra=extra_raw.hex(), central_comment=raw[at + 46 + n + x:stop].hex(),
            made=made, needed=needed, time=mtime, date=mdate))
        seen.add(name)
        at = stop
    need(at == central_end and seen == set(expected_names), "all central bytes and all exact original names")
    ordered = sorted(rows, key=lambda row: row["local"])
    need(ordered and ordered[0]["local"] == 0, "no bytes before the first original local file")
    for index, row in enumerate(ordered):
        at = row["local"]
        boundary = ordered[index + 1]["local"] if index + 1 < len(ordered) else offset
        need(at + 30 <= boundary and raw[at:at + 4] == b"PK\x03\x04",
             "complete nonoverlapping original local ZIP header")
        needed, flags, method, mtime, mdate, crc, compressed, expanded, n, x = struct.unpack_from(
            "<5H3I2H", raw, at + 4)
        start = at + 30 + n + x
        need(start <= boundary and raw[at + 30:at + 30 + n] == row["name_raw"]
             and (needed, flags, method, mtime, mdate) ==
                 (row["needed"], row["flags"], row["method"], row["time"], row["date"]),
             "entire local name and central method, flags, version and timestamps agree")
        local_extra = raw[at + 30 + n:start]
        sizes = zip64_fields(extra_fields(local_extra),
                             (("expanded", expanded, 32), ("compressed", compressed, 32)))
        finish = start + row["compressed"]
        need(finish <= boundary, "whole compressed member does not overlap another record")
        if flags & 8:
            need(crc in (0, row["crc32"]) and sizes["compressed"] in (0, row["compressed"])
                 and sizes["expanded"] in (0, row["expanded"]), "local streaming placeholders or complete sizes")
            descriptor = raw[finish:boundary]
            if len(descriptor) in (16, 24):
                need(descriptor[:4] == b"PK\x07\x08", "complete optional data-descriptor signature")
                descriptor = descriptor[4:]
            need(len(descriptor) in (12, 20), "one entire original 32-bit or ZIP64 data descriptor")
            actual = struct.unpack("<III" if len(descriptor) == 12 else "<IQQ", descriptor)
            need(actual == (row["crc32"], row["compressed"], row["expanded"]),
                 "complete original data descriptor CRC and both sizes")
        else:
            need(finish == boundary and crc == row["crc32"] and sizes["compressed"] == row["compressed"]
                 and sizes["expanded"] == row["expanded"], "all complete local sizes and CRC; no hidden inter-member bytes")
        row.update(data_start=start, data_end=finish, local_extra=local_extra.hex(),
                   complete_local_extent=boundary-at, descriptor_bytes=boundary-finish)
    return rows, dict(bytes=len(raw), entries=count, central_offset=offset,
        central_bytes=size, central_end=central_end, final_end_record=end,
        final_comment_bytes=comment, all_physical_ZIP_bytes_accounted_for=True)


def whole_zip(raw, expected_names, known_pins, maximum, output=None):
    rows, geometry = zip_directory(raw, expected_names, maximum)
    need(set(known_pins) <= set(expected_names), "every fixed member identity names an exact member")
    # This independent standard-library central reader executes no archived code or member payload.
    with zipfile.ZipFile(io.BytesIO(raw), "r") as independent:
        infos = independent.infolist()
        need(len(infos) == len(rows), "independent full standard-library central count")
        for info, row in zip(infos, rows):
            need(info.orig_filename == info.filename == row["name"] and not info.is_dir()
                 and (info.CRC, info.compress_size, info.file_size, info.header_offset,
                      info.flag_bits, info.compress_type, info.external_attr) ==
                     (row["crc32"], row["compressed"], row["expanded"], row["local"],
                      row["flags"], row["method"], row["external_attributes"]),
                 "every independent full central record agrees")
    complete = {}
    for row in rows:
        target = None
        if output is not None:
            destination = output / "complete-members" / row["name"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            need(destination.resolve() == destination and not destination.exists()
                 and not destination.is_symlink(), "one fresh normalized retained member")
            target = destination.open("xb")
        size, crc, sha = 0, 0, hashlib.sha256()
        decoder = zlib.decompressobj(-15) if row["method"] == 8 else None
        try:
            def consume(block):
                nonlocal size, crc
                size += len(block)
                need(size <= row["expanded"] <= maximum, "complete member never exceeds its exact original extent")
                sha.update(block)
                crc = binascii.crc32(block, crc)
                if target is not None:
                    target.write(block)
            for offset in range(row["data_start"], row["data_end"], 1 << 20):
                block = raw[offset:min(offset + (1 << 20), row["data_end"])]
                value = decoder.decompress(block, row["expanded"] - size + 1) if decoder is not None else block
                consume(value)
                if decoder is not None:
                    need(not decoder.unused_data and not decoder.unconsumed_tail,
                         "no unused or unconsumed bytes in the complete original raw-deflate member")
            if decoder is not None:
                consume(decoder.flush())
                need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
                     "complete original raw-deflate EOF without trailing data")
            need(size == row["expanded"] and crc & 4294967295 == row["crc32"],
                 "every uncompressed original byte, declared extent and CRC32 through EOF")
            fact = dict(bytes=size, sha256=sha.hexdigest())
            if row["name"] in known_pins:
                need(fact == known_pins[row["name"]], "one whole independently fixed member identity: " + row["name"])
            complete[row["name"]] = dict(identity=fact,
                original_ZIP_metadata={key: value for key, value in row.items() if key not in ("name_raw",)},
                complete_compressed_extent=True, raw_deflate_EOF_verified=decoder is not None,
                stored_payload_extent_verified=decoder is None,
                complete_uncompressed_extent_CRC32_and_SHA256=True)
        finally:
            if target is not None:
                target.close()
        if output is not None:
            need(read_stable(destination, fact)[0] is not None, "complete retained original member independently read through EOF")
    return dict(schema="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1",
        status="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY",
        ZIP=identity(raw), member_count=len(complete), geometry=geometry, complete_members=complete,
        complete_ZIP_received=True, all_member_names_modes_offsets_sizes_and_CRC_verified=True,
        every_compressed_member_through_deflate_EOF=True,
        every_retained_member_rehashed_in_full=output is not None,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, original_source_gate_reexecuted=False,
        original_join_reexecuted=False, original_failure_reclassified=False,
        original_guard_predicate_outcomes_inferred=False, public_qualification="HOLD")


def receiver_controls():
    fixtures = {"a.json": b"{}\n", "empty.stdout": b"", "sub/b.txt": b"complete bytes\n" * 7}
    names = sorted(fixtures)
    pins = {name: identity(raw) for name, raw in fixtures.items()}
    class NonSeekable(io.BytesIO):
        def seek(self, *args):
            raise io.UnsupportedOperation("deliberate streaming ZIP fixture")
    def build(streaming=False, force64=False):
        sink = NonSeekable() if streaming else io.BytesIO()
        with zipfile.ZipFile(sink, "w", compression=zipfile.ZIP_DEFLATED) as writer:
            for name in names:
                info = zipfile.ZipInfo(name, date_time=(2020, 1, 2, 3, 4, 6))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 384) << 16
                with writer.open(info, "w", force_zip64=force64) as member:
                    member.write(fixtures[name])
        return sink.getvalue()
    positives, negatives = [], []
    for name, raw in (("ordinary", build()), ("streaming-descriptors", build(True)),
                      ("streaming-ZIP64-local-and-descriptors", build(True, True))):
        report = whole_zip(raw, names, pins, 4096)
        positives.append(dict(name=name, ZIP=identity(raw), complete_members=report["complete_members"],
                              geometry=report["geometry"], fixture_not_actual_archive=True))
    raw = build()
    rows, geometry = zip_directory(raw, names, 4096)
    first = rows[0]
    def changed(offset, data):
        answer = bytearray(raw)
        answer[offset:offset + len(data)] = data
        return bytes(answer)
    trailing = bytearray(raw[:first["data_end"]] + b"\0" + raw[first["data_end"]:])
    struct.pack_into("<I", trailing, first["local"] + 18, first["compressed"] + 1)
    for row in rows:
        central = row["central_offset"] + 1
        if row is first:
            struct.pack_into("<I", trailing, central + 20, row["compressed"] + 1)
        struct.pack_into("<I", trailing, central + 42,
                         row["local"] + (row["local"] >= first["data_end"]))
    struct.pack_into("<I", trailing, geometry["final_end_record"] + 1 + 16, geometry["central_offset"] + 1)
    variants = [
        ("trailing-ZIP-byte", raw + b"\0", names, pins, 4096),
        ("wrong-complete-member-census", raw, names[:-1], {name: pins[name] for name in names[:-1]}, 4096),
        ("wrong-member-name", raw, ["different.json"] + names[1:], {}, 4096),
        ("duplicate-expected-name", raw, names + [names[0]], pins, 4096),
        ("encrypted-central-flag", changed(first["central_offset"] + 8, struct.pack("<H", first["flags"] | 1)), names, pins, 4096),
        ("symlink-central-mode", changed(first["central_offset"] + 38, struct.pack("<I", (stat.S_IFLNK | 384) << 16)), names, pins, 4096),
        ("overlapping-local-offset", changed(rows[1]["central_offset"] + 42, struct.pack("<I", 0)), names, pins, 4096),
        ("wrong-central-CRC", changed(first["central_offset"] + 16, struct.pack("<I", first["crc32"] ^ 1)), names, pins, 4096),
        ("reserved-raw-deflate-block", changed(first["data_start"], bytes([(raw[first["data_start"]] & 248) | 7])), names, pins, 4096),
        ("trailing-byte-inside-compressed-member", bytes(trailing), names, pins, 4096),
        ("wrong-fixed-whole-member-identity", raw, names, {**pins, names[0]: dict(bytes=pins[names[0]]["bytes"], sha256="0" * 64)}, 4096),
        ("complete-member-size-over-bound", raw, names, pins, 2),
    ]
    for name, mutated, expected, fixed, bound in variants:
        try:
            whole_zip(mutated, expected, fixed, bound)
        except (AssertionError, ValueError, zlib.error, zipfile.BadZipFile) as error:
            negatives.append(dict(name=name, input=identity(mutated), rejected=True,
                                  error_type=type(error).__name__, message=str(error),
                                  fixture_not_actual_archive=True))
        else:
            raise AssertionError("read-only ZIP receiver admitted negative control: " + name)
    need(len(positives) == 3 and len(negatives) == 12, "all complete generic structural controls")
    return dict(positive_count=3, rejection_count=12, complete_positive_fixtures=positives,
                complete_rejections=negatives, actual_fixed_artifact_executed_by_controls=False)


def source_proof(output):
    contract_raw, contract_physical = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = parse_json(contract_raw)
    ledger_raw, ledger_physical = read_stable(HERE / "source-edits.json")
    ledger = parse_json(ledger_raw)
    need(contract["schema"] == "heptatorch.guarded2487.pure-values.fixed-failed-diagnostic-artifact.contract.v1"
         and contract["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["zip_member_count"] == len(contract["zip_members"]) == 59
         and set(contract["required_original_value_roles"]) ==
             {"join_result", "source_preflight", "execution", "join_stdout", "join_stderr", "join_attempt"}
         and len(contract["export_streams"]) == 11
         and contract["execution"] == dict(archived_code=False, compiler=False, native=False, Torch=False,
             original_source_gate_reexecuted=False, original_join_reexecuted=False,
             original_90_minute_replay_reexecuted=False)
         and contract["limits"] == dict(source_and_export_job_minutes=30,
             maximum_complete_report_bytes=536870912, maximum_total_encoded_report_characters=16777216),
         "exact read-only fixed artifact, all six original values and unchanged diagnostic limits")
    need(ledger["source_contract"] == CONTRACT_ID
         and ledger["fixed_helper_inputs"] == contract["fixed_helper_inputs"]
         and set(ledger["fixed_helper_inputs"]) == {READER_PATH}, "whole unchanged transport helper dependency")
    expected_sources = {contract["current_namespace"] + "/" + name
                        for name in ("receive.py", "source-contract.json", "README.md", "actual-diagnostic-failure.json")}
    need(set(ledger["current_sources"]) == expected_sources, "complete exact current source population")
    pins = {**ledger["current_sources"], **ledger["fixed_helper_inputs"]}
    sources, states = {}, {}
    for relative, expected in sorted(pins.items()):
        path = ROOT / relative
        need(path.is_relative_to(ROOT), "complete input remains in the one checkout")
        raw, physical = read_stable(path, expected)
        sources[relative] = raw
        states[str(path)] = dict(identity=identity(raw), physical=physical)
        target = output / "complete-current-sources" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        need(read_stable(target)[0] == raw, "complete current source retained byte for byte")
        if relative.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    capsule = parse_json(sources[contract["actual_failure_capsule"]["path"]])
    need(identity(sources[contract["actual_failure_capsule"]["path"]]) == contract["actual_failure_capsule"]["identity"]
         and capsule["corrected_findings"]["invalid_witness_requirement_retracted"] is True
         and capsule["corrected_findings"]["tuple_list_causal_hypothesis_retracted"] is True
         and capsule["corrected_findings"]["original_six_value_stream_bytes_received"] is False,
         "complete actual failure and the explicit retraction are retained")
    own = sources[contract["current_namespace"] + "/receive.py"]
    original = capsule["complete_fixed_source_proof_inputs"][
        "tools/scoped_complete2487_binary_pure_failure_v1/diagnose.py"]["source"].encode("utf-8")
    current_defs, old_defs = definitions(own), definitions(original)
    need(set(ledger["copied_complete_helpers"]) ==
         {"need", "identity", "encoded", "parse_json", "read_stable", "save", "definitions", "official"},
         "all eight original complete read-only helper bodies")
    for name, pin in ledger["copied_complete_helpers"].items():
        need(current_defs[name] == old_defs[name] and identity(current_defs[name]) == pin,
             "one complete original helper body unchanged: " + name)
    need(identity(own) == ledger["current_receiver"]
         and sources[READER_PATH] == ledger["complete_unchanged_reader"].encode("utf-8"),
         "entire new receiver and unchanged original transport helper")
    helper = types.ModuleType("fixed_pure_values_original_transport")
    helper.__file__ = str(ROOT / READER_PATH)
    exec(compile(sources[READER_PATH], helper.__file__, "exec", dont_inherit=True, optimize=0), helper.__dict__)
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = parse_json(workflow_raw)
    need(workflow["permissions"] == {"contents": "read", "actions": "read"}
         and set(workflow["jobs"]) == {"recover"} and len(workflow["jobs"]["recover"]["steps"]) == 6
         and workflow["jobs"]["recover"]["timeout-minutes"] == 30, "one read-only bounded six-step workflow")
    controls = receiver_controls()
    states[str(HERE / "source-contract.json")] = dict(identity=identity(contract_raw), physical=contract_physical)
    states[str(HERE / "source-edits.json")] = dict(identity=identity(ledger_raw), physical=ledger_physical)
    states[str(ROOT / contract["current_workflow"])] = dict(identity=identity(workflow_raw), physical=workflow_physical)
    save(output / "complete-source-identities.json", states)
    for name, raw in (("source-edits.json", ledger_raw), ("current-workflow.json", workflow_raw)):
        with (output / name).open("xb") as stream:
            stream.write(raw)
    proof = dict(status="PASS_COMPLETE_FIXED_VALUES_RECEIVER_SOURCES_ONLY",
        source_contract=CONTRACT_ID, source_ledger=identity(ledger_raw), current_receiver=identity(own),
        complete_sources=states, copied_complete_helpers=ledger["copied_complete_helpers"],
        entire_unchanged_transport_helper=identity(sources[READER_PATH]), complete_structural_controls=controls,
        no_actual_ZIP_received_by_source_controls=True, original_guard_changed=False,
        original_source_gate_reexecuted=False, original_join_reexecuted=False,
        archived_code_executed=False, native_executed=False, actual_Torch_executed=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "source-proof.json", proof)
    return contract, helper, states, proof


def export_original_values(contract, helper, output, readback):
    values, streams = [], []
    for spec in contract["export_streams"]:
        member = spec["zip_member"]
        expected = readback["complete_members"][member]["identity"]
        raw, physical = read_stable(output / "complete-members" / member, expected)
        values.append(dict(**spec, identity=expected, physical=physical))
        streams.append((spec["stream_member"], helper.binary_chunks(spec["stream_member"], raw, spec["stream_role"])))
    report_path = output / "complete-59-member-ZIP-readback.json"
    report_raw = read_stable(report_path)[0]
    streams.append(("complete-59-member-ZIP-readback.json",
        helper.binary_chunks("complete-59-member-ZIP-readback.json", report_raw, "complete-fixed-pure-values-transport-proof")))
    inventory = dict(schema="heptatorch.guarded2487.pure-values.complete-export-inventory.v1",
        status="COMPLETE_ORIGINAL_VALUES_EXPORT_INVENTORY",
        fixed_original_diagnostic_run=contract["run_id"], fixed_original_diagnostic_job=contract["job_id"],
        fixed_original_diagnostic_head=contract["run_head"], fixed_artifact_id=contract["artifact_id"],
        fixed_ZIP=contract["zip"], exact_member_count=59,
        complete_original_value_roles=contract["required_original_value_roles"],
        complete_original_and_support_streams=values, complete_ZIP_readback=identity(report_raw),
        complete_stream_count_including_readback_and_inventory=13,
        complete_original_values_not_parsed_or_rewritten=True,
        missing_CodeType_records_synthesized=False, original_guard_predicate_outcomes_inferred=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    inventory_path = output / "complete-original-value-export-inventory.json"
    save(inventory_path, inventory)
    inventory_raw = read_stable(inventory_path)[0]
    streams.append(("complete-original-value-export-inventory.json",
        helper.binary_chunks("complete-original-value-export-inventory.json", inventory_raw, "complete-fixed-pure-values-transport-proof")))
    total = sum(len(row["encoded"]) for _, rows in streams for row in rows)
    save(output / "complete-inline-capacity.json", dict(complete_stream_count=len(streams),
        complete_encoded_characters=total, maximum_encoded_characters=16777216,
        all_original_member_bytes_retained=True, any_stream_truncated=False))
    need(len(streams) == 13 and total <= contract["limits"]["maximum_total_encoded_report_characters"],
         "all complete original values and support streams fit the unchanged complete inline bound")
    # The original formatter and all 12 original chunk fields are preserved without projection.
    for _, rows in streams:
        for row in rows:
            print(json.dumps(row, sort_keys=True, separators=(",", ":")), flush=True)
    return dict(complete_streams=len(streams), complete_encoded_characters=total,
        complete_readback=identity(report_raw), complete_export_inventory=identity(inventory_raw),
        all_six_original_values_exported_byte_for_byte=True, original_guard_changed=False,
        original_failure_reclassified=False, public_qualification="HOLD")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "actual unoptimized isolated CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(), "one fresh output under the actual runner temporary root")
    output.mkdir(parents=True)
    execution = dict(schema="heptatorch.guarded2487.pure-values.read-only-execution.v1",
        status="FAIL_FIXED_DIAGNOSTIC_VALUES_RECEIPT", source_only=args.check_only,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        fixed_failed_diagnostic_run=50199695199, fixed_failed_diagnostic_job=154817613683,
        original_failed_pure_run=50167447750, original_failed_pure_job=154730500518,
        whole_fixed_diagnostic_ZIP_received=False, all_59_original_members_received=False,
        all_six_original_values_exported=False, original_production_guard_changed=False,
        original_source_gate_reexecuted=False, original_join_reexecuted=False,
        original_90_minute_replay_reexecuted=False, archived_code_executed=False,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        original_failure_reclassified=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    failed = False
    try:
        source_output = output / "source-admission"
        source_output.mkdir()
        contract, helper, sources, proof = source_proof(source_output)
        execution["complete_source_proof"] = identity(read_stable(source_output / "source-proof.json")[0])
        if args.check_only:
            execution["status"] = "PASS_COMPLETE_FIXED_VALUES_RECEIVER_SOURCES_ONLY"
        else:
            token = os.environ.pop("GITHUB_TOKEN")
            try:
                before = official(helper, contract, token, output, "official-before")
                zip_path = output.parent / (output.name + ".fixed-diagnostic.zip")
                need(not zip_path.exists() and not zip_path.is_symlink(), "fresh exact fixed ZIP download destination")
                downloaded = helper.download(contract, token, zip_path)
                save(output / "whole-fixed-diagnostic-ZIP.json", downloaded)
                raw, zip_physical = read_stable(zip_path, contract["zip"])
                readback = whole_zip(raw, contract["zip_members"], contract["known_member_pins"],
                                     contract["limits"]["maximum_complete_report_bytes"], output)
                save(output / "complete-59-member-ZIP-readback.json", readback)
                execution["whole_fixed_diagnostic_ZIP_received"] = True
                execution["all_59_original_members_received"] = True
                after = official(helper, contract, token, output, "official-after")
                need(encoded(before) == encoded(after), "all complete official metadata unchanged through the entire receipt")
                need(read_stable(zip_path, contract["zip"])[1] == zip_physical, "whole ZIP physical input unchanged")
            finally:
                del token
            del raw
            zip_path.unlink()
            result = export_original_values(contract, helper, output, readback)
            execution.update(status="PASS_COMPLETE_FIXED_DIAGNOSTIC_VALUES_EXPORT_ONLY",
                all_six_original_values_exported=True, complete_export=result)
        for absolute, row in sources.items():
            raw, physical = read_stable(Path(absolute), row["identity"])
            need(physical == row["physical"], "every complete current source remains physically unchanged through EOF")
        print(json.dumps(execution, sort_keys=True, separators=(",", ":")), flush=True)
    except BaseException as error:
        failed = True
        execution["failure"] = dict(type=type(error).__name__, message=str(error), complete_traceback=traceback.format_exc())
        raise
    finally:
        try:
            save(output / "current-read-only-execution.json", execution)
        except BaseException:
            if not failed:
                raise
            traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
