#!/usr/bin/env python3
"""Read the complete fixed failed Owner69 artifact and export whole groups without replay."""
import argparse
import ast
import binascii
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import tarfile
import traceback
import types
import zipfile
import zlib

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":67266,"sha256":"f5f6382cdf3ef99b9af33c1f2dce83caf4096a81a6c3792b18ac0041cd7d570b"}
READER_PATH = "tools/explicit2492_short32_failure_recovery_v1/recover.py"
ORIGINAL_RECEIVER_PATH = "tools/scoped_complete2487_binary_pure_values_v1/receive.py"


def need(ok, reason):
    if not ok:
        raise AssertionError("fixed Owner69 read-only receipt: " + reason)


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
    need(type(raw) is bytes and len(raw) >= 22, "whole ordinary ZIP byte string")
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


class CompleteXZ:
    """Read one entire fixed XZ stream with a bounded decoder and no concatenation."""
    def __init__(self, path, expected, maximum, memory):
        self.path = Path(path)
        need(self.path.is_absolute() and self.path.resolve(strict=True) == self.path,
             "canonical complete XZ input")
        before = self.path.lstat()
        self.fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        self.physical = {key: getattr(before, key) for key in self.fields}
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and type(expected["bytes"]) is int and before.st_size == expected["bytes"],
             "one ordinary independent fixed whole XZ input")
        need(type(maximum) is int and maximum > 0 and type(memory) is int and memory > 0,
             "explicit complete TAR and XZ decoder bounds")
        self.stream = self.path.open("rb")
        need(all(getattr(os.fstat(self.stream.fileno()), key) == value
                 for key, value in self.physical.items()), "opened complete XZ physical input")
        self.expected, self.maximum = expected, maximum
        self.decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=memory)
        self.compressed_hash, self.raw_hash = hashlib.sha256(), hashlib.sha256()
        self.compressed_count = self.produced = self.delivered = 0
        self.pending, self.pending_at, self.history = b"", 0, b""
        self.ended = False

    def read(self, count):
        need(type(count) is int and 0 <= count <= 1 << 20, "bounded explicit complete XZ read request")
        result = bytearray()
        while len(result) < count:
            if self.pending_at < len(self.pending):
                amount = min(count - len(result), len(self.pending) - self.pending_at)
                result.extend(self.pending[self.pending_at:self.pending_at + amount])
                self.pending_at += amount
                continue
            self.pending, self.pending_at = b"", 0
            if self.ended:
                break
            block = b""
            if self.decoder.needs_input:
                block = self.stream.read(1 << 20)
                need(block, "complete original XZ stream reached decoder EOF before physical EOF")
                self.compressed_hash.update(block)
                self.compressed_count += len(block)
                need(self.compressed_count <= self.expected["bytes"], "no compressed byte beyond exact XZ extent")
            value = self.decoder.decompress(block, max_length=min(1 << 20, self.maximum - self.produced + 1))
            self.produced += len(value)
            need(self.produced <= self.maximum, "whole uncompressed original TAR remains within its fixed byte bound")
            self.pending = value
            if self.decoder.eof:
                need(not self.decoder.unused_data and not self.stream.read(1),
                     "one complete XZ stream without concatenated streams or trailing bytes")
                need(dict(bytes=self.compressed_count, sha256=self.compressed_hash.hexdigest()) == self.expected
                     and self.decoder.check == lzma.CHECK_CRC64,
                     "whole compressed identity and the original XZ CRC64 integrity check")
                need(all(getattr(os.fstat(self.stream.fileno()), key) == value
                         for key, value in self.physical.items())
                     and self.physical == {key: getattr(self.path.lstat(), key) for key in self.fields},
                     "complete compressed physical input unchanged through EOF")
                self.ended = True
        raw = bytes(result)
        self.delivered += len(raw)
        self.raw_hash.update(raw)
        self.history = (self.history + raw)[-32768:]
        return raw

    def finish(self, last_member_end):
        need(type(last_member_end) is int and 0 <= last_member_end <= self.delivered
             and last_member_end >= self.delivered - len(self.history),
             "all TAR read-ahead after the last complete member is retained")
        buffered_tail = self.history[last_member_end - (self.delivered - len(self.history)):]
        need(not any(buffered_tail), "only complete zero TAR records follow the final member")
        while block := self.read(1 << 20):
            need(not any(block), "every trailing original TAR byte is zero through full XZ EOF")
        need(self.ended and self.pending_at == len(self.pending) and self.delivered == self.produced
             and self.delivered - last_member_end >= 1024 and self.delivered % tarfile.RECORDSIZE == 0,
             "two complete zero TAR end records, original record padding, and whole decoder EOF")
        return dict(identity=dict(bytes=self.delivered, sha256=self.raw_hash.hexdigest()),
            compressed_identity=self.expected, compressed_physical=self.physical,
            complete_XZ_CRC64_and_EOF=True, concatenated_or_trailing_XZ_bytes=False,
            entire_TAR_including_end_records_and_padding_received=True,
            final_member_end=last_member_end, zero_tail_bytes=self.delivered - last_member_end)

    def close(self):
        self.stream.close()


def canonical_member(name):
    need(type(name) is str and name and "\0" not in name and "\\" not in name,
         "ordinary complete relative member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and not any(part in ("", ".", "..") for part in path.parts) and not name.endswith("/"),
         "canonical complete relative member path")
    return name


def whole_derivation(record, original, current):
    need(type(original) is bytes and type(current) is bytes
         and original.isascii() and current.isascii(), "whole ASCII source bytes and byte coordinates")
    need(record["input"] == identity(original) and record["output"] == identity(current)
         and record["complete_original_source"].encode("ascii") == original,
         "entire fixed original module and final receiving module identities")
    value, transactions = original, []
    for edit in record["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(before and after and before != after and value.count(before) == edit["count"]
             and identity(value) == edit["input"], "exact whole-source literal edit and original count")
        locations, cursor = [], 0
        while (at := value.find(before, cursor)) >= 0:
            locations.append(at)
            cursor = at + len(before)
        expected_positions = [{"before_byte_offset": at,
            "after_byte_offset": at + index * (len(after) - len(before))}
            for index, at in enumerate(locations)]
        need(expected_positions == edit["positions"], "all exact source byte coordinates")
        value = value.replace(before, after)
        need(identity(value) == edit["output"] and value.count(after) == edit["count"],
             "complete source edit output and unique whole reverse population")
        transactions.append((edit, before, after))
    need(value == current, "every final receiver byte follows the complete literal edit chain")
    by_position = current
    for edit, before, after in reversed(transactions):
        for pair in reversed(edit["positions"]):
            at = pair["after_byte_offset"]
            need(by_position[at:at + len(after)] == after, "exact receiving coordinate before whole reverse")
            by_position = by_position[:at] + before + by_position[at + len(after):]
        need(identity(by_position) == edit["input"], "each complete coordinate inverse identity")
    by_global = current
    for edit, before, after in reversed(transactions):
        need(by_global.count(after) == edit["count"], "exact complete global inverse population")
        by_global = by_global.replace(after, before)
        need(identity(by_global) == edit["input"], "each complete global inverse identity")
    need(by_global == by_position == original, "both complete source inverses restore every original byte")
    return dict(input=identity(original), output=identity(current), transactions=len(transactions),
        complete_forward_equal=True, complete_coordinate_inverse_equal=True,
        complete_global_inverse_equal=True)


def metadata_and_selection(contract, directory):
    metadata = {}
    for name in ("manifest.json", "checksums.json", "readback.json"):
        raw, physical = read_stable(directory / name, contract["known_zip_member_pins"].get(name))
        metadata[name] = dict(raw=raw, physical=physical, value=parse_json(raw), identity=identity(raw))
    manifest, checksums, readback = (metadata[name]["value"]
        for name in ("manifest.json", "checksums.json", "readback.json"))
    need(readback == contract["complete_actual_original_archive_readback"]
         and checksums == {"archive": contract["known_zip_member_pins"]["evidence.tar.xz"],
                           "manifest": metadata["manifest.json"]["identity"]}
         and metadata["checksums.json"]["identity"] == readback["checksums"]
         and metadata["manifest.json"]["identity"] == readback["manifest"],
         "complete original archived metadata and original whole-log readback agree")
    need(set(manifest) == {"schema", "root", "files", "file_count", "file_bytes"}
         and manifest["schema"] == contract["original_manifest_schema"]
         and manifest["root"] == contract["original_manifest_root"]
         and type(manifest["files"]) is dict
         and manifest["file_count"] == len(manifest["files"]) == contract["original_member_count"]
         and manifest["file_bytes"] == contract["original_regular_file_bytes"],
         "exact whole original ordinary-file manifest and original physical root")
    physical_fields = {"st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns"}
    total = 0
    for name, row in manifest["files"].items():
        canonical_member(name)
        need(set(row) == {"identity", "physical", "mode"}
             and set(row["identity"]) == {"bytes", "sha256"}
             and type(row["identity"]["bytes"]) is int and row["identity"]["bytes"] >= 0
             and type(row["identity"]["sha256"]) is str and len(row["identity"]["sha256"]) == 64
             and all(character in "0123456789abcdef" for character in row["identity"]["sha256"])
             and set(row["physical"]) == physical_fields
             and all(type(value) is int for value in row["physical"].values())
             and row["physical"]["st_size"] == row["identity"]["bytes"]
             and stat.S_ISREG(row["physical"]["st_mode"]) and row["physical"]["st_nlink"] == 1
             and type(row["mode"]) is int and row["mode"] == stat.S_IMODE(row["physical"]["st_mode"]),
             "every entire original manifest identity, mode and physical record")
        total += row["identity"]["bytes"]
    need(total == manifest["file_bytes"], "all original file bytes counted without a selected-only shortcut")
    for name, expected in contract["whole_original_stage_inputs"].items():
        need(name in manifest["files"] and manifest["files"][name]["identity"] == expected,
             "every complete archived original source retains its independently received fixed identity")
    groups, population, selected_total = {}, set(), 0
    for group, spec in sorted(contract["groups"].items()):
        need(spec["kind"] in ("tar", "zip")
             and len(spec["members"]) == len(set(spec["members"])), "whole fixed group population")
        values = {}
        for name in spec["members"]:
            canonical_member(name)
            key = spec["kind"] + ":" + name
            need(key not in population, "each entire selected original file appears in exactly one fixed group")
            population.add(key)
            if spec["kind"] == "tar":
                need(name in manifest["files"], "entire fixed requested original TAR member exists: " + name)
                row = manifest["files"][name]
                fact = row["identity"]
                values[name] = dict(identity=fact, original_physical=row["physical"], original_mode=row["mode"])
            else:
                need(name in metadata, "whole fixed original ZIP metadata selection")
                fact = metadata[name]["identity"]
                values[name] = dict(identity=fact, received_physical=metadata[name]["physical"])
            need(fact["bytes"] <= contract["limits"]["maximum_selected_member_bytes"],
                 "whole original selected member stays within its complete-byte bound")
            selected_total += fact["bytes"]
        groups[group] = dict(kind=spec["kind"], files=values,
                            file_count=len(values), file_bytes=sum(row["identity"]["bytes"] for row in values.values()))
    need(len(population) <= contract["limits"]["maximum_selected_files"]
         and selected_total <= contract["limits"]["maximum_all_group_raw_bytes"],
         "all fixed groups together retain the fixed file-count and complete raw-byte budgets")
    return manifest, groups, dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.group-census.v1",
        exact_original_manifest=metadata["manifest.json"]["identity"],
        original_file_count=manifest["file_count"], original_file_bytes=manifest["file_bytes"],
        entire_disjoint_group_population=groups, all_group_files=len(population), all_group_bytes=selected_total,
        selected_members_truncated=False, public_qualification="HOLD")


def complete_tar(path, manifest, selected, contract, output):
    rows, expected_names = manifest["files"], sorted(manifest["files"])
    need(set(selected) <= set(rows), "every full selected TAR member belongs to the original complete manifest")
    source = CompleteXZ(path, contract["known_zip_member_pins"]["evidence.tar.xz"],
        contract["limits"]["maximum_tar_bytes"], contract["limits"]["xz_decoder_memory_bytes"])
    seen, kept, total, last_end, custody = [], {}, 0, 0, None
    try:
        with tarfile.open(fileobj=source, mode="r|", bufsize=tarfile.RECORDSIZE) as archive:
            for member in archive:
                name = canonical_member(member.name)
                need(len(seen) < len(expected_names) and name == expected_names[len(seen)]
                     and member.offset == last_end and member.offset_data >= member.offset + 512
                     and member.offset_data % 512 == 0 and member.type == tarfile.REGTYPE
                     and member.sparse is None and not member.linkname and not archive.pax_headers
                     and set(member.pax_headers) <= {"mtime", "path"},
                     "every original ordinary TAR member, PAX header and physical extent in fixed producer order")
                row = rows[name]
                need(member.size == row["identity"]["bytes"] and member.mode == row["mode"],
                     "every whole original TAR declared length and original mode")
                extracted = archive.extractfile(member)
                need(extracted is not None, "one complete original ordinary TAR payload stream")
                destination = output / "selected" / name
                target = None
                chunks = [] if name == "stage/stage-custody.json" else None
                if name in selected:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    need(destination.resolve() == destination and not destination.exists()
                         and not destination.is_symlink(), "fresh complete selected TAR destination")
                    target = destination.open("xb")
                count, sha = 0, hashlib.sha256()
                try:
                    with extracted:
                        while block := extracted.read(1 << 20):
                            count += len(block)
                            need(count <= member.size, "no original TAR payload byte beyond its exact extent")
                            sha.update(block)
                            if target is not None:
                                target.write(block)
                            if chunks is not None:
                                need(count <= contract["limits"]["maximum_selected_member_bytes"],
                                     "bounded whole original stage custody report")
                                chunks.append(block)
                finally:
                    if target is not None:
                        target.close()
                fact = dict(bytes=count, sha256=sha.hexdigest())
                need(fact == row["identity"], "every original payload SHA256 and length through full member EOF: " + name)
                if name in selected:
                    destination.chmod(row["mode"])
                    saved, physical = read_stable(destination, fact)
                    need(len(saved) == count and stat.S_IMODE(physical["st_mode"]) == row["mode"],
                         "entire selected original payload independently read back with its original mode")
                    kept[name] = dict(identity=fact, received_physical=physical,
                                      original_physical=row["physical"], original_mode=row["mode"])
                if chunks is not None:
                    custody = b"".join(chunks)
                    need(identity(custody) == fact, "whole original staging custody payload")
                need(archive.fileobj.tell() == member.offset_data + member.size,
                     "entire ordinary TAR payload ended at its declared physical offset")
                padding = archive.fileobj.read((-member.size) % 512)
                need(len(padding) == (-member.size) % 512 and not any(padding),
                     "complete original zero payload padding before the next header")
                total += count
                seen.append(name)
                last_end = member.offset_data + ((member.size + 511) // 512) * 512
        whole = source.finish(last_end)
        need(seen == expected_names and total == manifest["file_bytes"] and set(kept) == set(selected),
             "every complete original member, all original payload bytes and all selected files through EOF")
    finally:
        source.close()
    return dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.whole-TAR-readback.v1",
        status="PASS_COMPLETE_FIXED_ORIGINAL_TAR_BYTES_ONLY", whole_TAR=whole,
        original_file_count=len(seen), original_regular_file_bytes=total,
        original_manifest_file_count=manifest["file_count"], all_original_payloads_whole_rehashed=True,
        all_original_names_modes_order_and_sizes_verified=True,
        complete_selected_files=kept, selected_file_count=len(kept),
        other_original_payloads_read_in_full_but_not_retained_in_current_output=True,
        original_live_paths_not_reopened_here=True, archived_code_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original_qualifier_reexecuted=False, original_failure_reclassified=False,
        public_qualification="HOLD"), custody


def staged_source_custody(raw, manifest, contract):
    need(type(raw) is bytes, "the entire original staging report was read from the actual TAR")
    stage = parse_json(raw)
    need(set(stage) == {"schema", "status", "baseline_commit", "files", "original_inputs_unchanged",
                        "native_executed", "Torch_executed"}
         and stage["schema"] == "heptatorch.current-f32-small-reduce.stage.v1"
         and stage["status"] == "PASS_EXACT_INDEPENDENT_STAGE"
         and stage["baseline_commit"] == contract["complete_original_application_contract"]["baseline_commit"]
         and stage["original_inputs_unchanged"] is True and stage["native_executed"] is False
         and stage["Torch_executed"] is False
         and {"stage/" + name for name in stage["files"]} == set(contract["whole_original_stage_inputs"]),
         "complete original independent staging report and exact source population")
    for relative, row in stage["files"].items():
        name = "stage/" + canonical_member(relative)
        saved = manifest["files"][name]
        need(set(row) == {"identity", "original_path", "original_physical", "current_path", "current_physical"}
             and row["identity"] == saved["identity"] == contract["whole_original_stage_inputs"][name]
             and row["current_physical"] == saved["physical"]
             and row["current_path"] == contract["original_manifest_root"] + "/" + name
             and set(row["original_physical"]) == set(row["current_physical"])
             and all(type(value) is int for value in row["original_physical"].values())
             and stat.S_ISREG(row["original_physical"]["st_mode"])
             and row["original_physical"]["st_nlink"] == 1
             and row["original_physical"]["st_size"] == row["identity"]["bytes"]
             and stat.S_IMODE(row["original_physical"]["st_mode"]) == saved["mode"]
             and (row["original_physical"]["st_dev"], row["original_physical"]["st_ino"]) !=
                 (row["current_physical"]["st_dev"], row["current_physical"]["st_ino"]),
             "all complete archived source identities and original independent stage-copy physical facts")
        need(type(row["original_path"]) is str and PurePosixPath(row["original_path"]).is_absolute()
             and row["original_path"].endswith("/" + relative), "exact original source path role")
    return dict(status="PASS_COMPLETE_ORIGINAL_ARCHIVED_STAGE_CUSTODY",
        original_stage_report=identity(raw), complete_fixed_source_count=len(stage["files"]),
        complete_fixed_source_identities=contract["whole_original_stage_inputs"],
        historical_original_paths_reopened_in_current_process=False,
        historical_original_code_executed=False, native_executed=False, Torch_executed=False)


def xz_controls(output):
    output.mkdir(parents=True, exist_ok=False)
    fixtures = {"a-empty.bin": b"", "sub/" + "x" * 104 + "/whole.json": b'{"whole":true}\n'}
    names = sorted(fixtures)
    manifest = dict(files={name: dict(identity=identity(raw), mode=0o400, physical={})
                          for name, raw in fixtures.items()},
                    file_count=len(fixtures), file_bytes=sum(map(len, fixtures.values())))
    def build(order=None, modes=None, values=None, kinds=None, local=False, global_pax=False):
        sink = io.BytesIO()
        with tarfile.open(fileobj=sink, mode="w", format=tarfile.PAX_FORMAT,
                          pax_headers={"comment": "unexpected global fixture"} if global_pax else None) as writer:
            for name in (names if order is None else order):
                raw = (fixtures if values is None else values)[name]
                member = tarfile.TarInfo(name)
                member.mode, member.mtime = (modes or {}).get(name, 0o400), 100.125
                member.uid = member.gid = 0
                member.uname = member.gname = "fixture"
                member.type = (kinds or {}).get(name, tarfile.REGTYPE)
                member.size = len(raw) if member.type == tarfile.REGTYPE else 0
                if member.type == tarfile.SYMTYPE:
                    member.linkname = "a-empty.bin"
                if local:
                    member.pax_headers = {"comment": "unexpected local fixture"}
                writer.addfile(member, io.BytesIO(raw) if member.type == tarfile.REGTYPE else None)
        return sink.getvalue()
    raw = build()
    compressed = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
    def attempt(label, data, expected=None, maximum=None, memory=None, retain=False):
        directory = output / label
        directory.mkdir()
        path = directory / "fixture.tar.xz"
        with path.open("xb") as stream:
            stream.write(data)
        spec = dict(known_zip_member_pins={"evidence.tar.xz": identity(data) if expected is None else expected},
            limits=dict(maximum_tar_bytes=len(raw) * 2 if maximum is None else maximum,
                        xz_decoder_memory_bytes=1 << 30 if memory is None else memory,
                        maximum_selected_member_bytes=1 << 20))
        return complete_tar(path, manifest, names if retain else [], spec, directory / "received")
    positive, custody = attempt("ordinary-whole-XZ-PAX", compressed, retain=True)
    need(custody is None and positive["whole_TAR"]["identity"] == identity(raw)
         and positive["original_file_count"] == len(names)
         and positive["selected_file_count"] == len(names),
         "complete generic empty/long-name/PAX TAR payloads and all original XZ bytes")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as reader:
        last = reader.getmembers()[-1]
    nonzero_padding = bytearray(raw)
    nonzero_padding[last.offset_data + last.size] = 1
    nonzero_tail = raw[:-1] + b"\1"
    last_end = last.offset_data + ((last.size + 511) // 512) * 512
    wrong_values = {**fixtures, names[-1]: b"x" * len(fixtures[names[-1]])}
    extra_values = {**fixtures, "z-extra.bin": b"extra"}
    def xz(value):
        return lzma.compress(value, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
    variants = [
        ("trailing-compressed-byte", compressed + b"\0", None, None, None),
        ("concatenated-XZ-stream", compressed + compressed, None, None, None),
        ("truncated-XZ-stream", compressed[:-1], None, None, None),
        ("corrupted-XZ-footer", compressed[:-1] + bytes([compressed[-1] ^ 1]), None, None, None),
        ("wrong-whole-XZ-SHA256", compressed, dict(bytes=len(compressed), sha256="0" * 64), None, None),
        ("complete-TAR-over-byte-bound", compressed, None, len(raw) - 1, None),
        ("XZ-decoder-over-memory-bound", compressed, None, None, 4096),
        ("missing-whole-member", xz(build(order=names[:1])), None, None, None),
        ("extra-whole-member", xz(build(order=names + ["z-extra.bin"], values=extra_values)), None, None, None),
        ("duplicate-whole-member", xz(build(order=[names[0], names[0], names[1]])), None, None, None),
        ("wrong-whole-member-order", xz(build(order=list(reversed(names)))), None, None, None),
        ("wrong-original-mode", xz(build(modes={names[-1]: 0o600})), None, None, None),
        ("wrong-complete-payload", xz(build(values=wrong_values)), None, None, None),
        ("symbolic-link-member", xz(build(kinds={names[-1]: tarfile.SYMTYPE})), None, None, None),
        ("unknown-TAR-member-type", xz(build(kinds={names[-1]: b"Z"})), None, None, None),
        ("nonzero-member-padding", xz(bytes(nonzero_padding)), None, None, None),
        ("nonzero-complete-TAR-tail", xz(nonzero_tail), None, None, None),
        ("missing-two-TAR-end-records", xz(raw[:last_end]), None, None, None),
        ("unexpected-global-PAX-record", xz(build(global_pax=True)), None, None, None),
        ("unexpected-local-PAX-field", xz(build(local=True)), None, None, None),
    ]
    rejections = []
    for label, value, expected, maximum, memory in variants:
        try:
            attempt(label, value, expected, maximum, memory)
        except (AssertionError, ValueError, lzma.LZMAError, tarfile.TarError, EOFError) as error:
            rejections.append(dict(name=label, fixture_XZ=identity(value), rejected=True,
                error_type=type(error).__name__, message=str(error), fixture_not_actual_archive=True))
        else:
            need(False, "whole XZ/TAR receiver admitted a negative control: " + label)
    need(len(rejections) == 20, "all complete XZ/TAR negative controls")
    return dict(positive_count=1, rejection_count=20,
        complete_positive_fixture=positive, complete_rejections=rejections,
        fixture_not_actual_archive=True, actual_original_archive_received_by_controls=False)


def source_proof(output):
    output.mkdir(parents=True, exist_ok=False)
    contract_raw, contract_physical = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = parse_json(contract_raw)
    ledger_raw, ledger_physical = read_stable(HERE / "source-edits.json")
    ledger = parse_json(ledger_raw)
    need(contract["schema"] == "heptatorch.current-f32-small-reduce.actual-owner69-read-only-contract.v1"
         and contract["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["run_id"] == 50216933501 and contract["job_id"] == 154874881037
         and contract["run_head"] == "a599037eb28f09fb4784434cb92ff89259f3d289"
         and contract["artifact_id"] == 17197086140
         and set(contract["zip_members"]) == {"evidence.tar.xz", "manifest.json", "checksums.json", "readback.json"}
         and set(contract["groups"]) == {"reports", "sources", "manifest"}
         and {name: len(value["members"]) for name, value in contract["groups"].items()} ==
             {"reports": 274, "sources": 36, "manifest": 3}
         and len(contract["whole_original_stage_inputs"]) == 35
         and contract["original_member_count"] == 60655
         and contract["original_regular_file_bytes"] == 3478850611
         and contract["execution"] == dict(archived_code=False, compiler=False, native=False,
                                           Torch=False, original_qualifier_reexecuted=False)
         and contract["original_predicates_changed"] is False
         and contract["original_failure_reclassified"] is False
         and contract["public_qualification"] == "HOLD",
         "one exact actual failed original artifact and complete disjoint read-only groups")
    need(contract["limits"] == dict(read_only_job_minutes=30, maximum_original_zip_bytes=2147483648,
         maximum_tar_bytes=8589934592, maximum_selected_files=384,
         maximum_selected_member_bytes=67108864, maximum_all_group_raw_bytes=201326592,
         maximum_group_encoded_characters=16777216, xz_decoder_memory_bytes=1073741824)
         and contract["zip"]["bytes"] <= contract["limits"]["maximum_original_zip_bytes"],
         "unchanged original execution budgets and explicit independent read-only bounds")
    need(ledger["source_contract"] == CONTRACT_ID
         and ledger["fixed_helper_inputs"] == contract["fixed_helper_inputs"]
         and set(ledger["fixed_helper_inputs"]) == {READER_PATH, ORIGINAL_RECEIVER_PATH},
         "two complete fixed original receiver dependencies")
    expected_sources = {contract["current_namespace"] + "/" + name
        for name in ("receive.py", "source-contract.json", "README.md", "actual-owner69-failure.json")}
    need(set(ledger["current_sources"]) == expected_sources, "exact whole current source population")
    pins = {**ledger["current_sources"], **ledger["fixed_helper_inputs"]}
    sources, states = {}, {}
    for relative, expected in sorted(pins.items()):
        canonical_member(relative)
        path = ROOT / relative
        need(path.is_relative_to(ROOT), "all complete current inputs remain in the fixed checkout")
        raw, physical = read_stable(path, expected)
        sources[relative] = raw
        states[str(path)] = dict(identity=identity(raw), physical=physical)
        target = output / "complete-current-sources" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        need(read_stable(target)[0] == raw, "entire current input independently retained byte for byte")
        if relative.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    capsule = parse_json(sources[contract["actual_failure_capsule"]["path"]])
    need(identity(sources[contract["actual_failure_capsule"]["path"]]) == contract["actual_failure_capsule"]["identity"]
         and capsule["run"] == contract["run_id"] and capsule["job"] == contract["job_id"]
         and capsule["head"] == contract["run_head"] and capsule["root_cause_not_guessed"] is True
         and capsule["predicates_budgets_and_sources_changed"] is False
         and capsule["original_failure_reclassified"] is False
         and capsule["actual_failure"]["function"] == "tensor_equal"
         and parse_json(capsule["complete_official"]["run"].encode("utf-8")) == contract["expected_run_metadata"]
         and parse_json(capsule["complete_official"]["jobs"].encode("utf-8"))["jobs"] == contract["expected_jobs"]
         and parse_json(capsule["complete_official"]["artifacts"].encode("utf-8"))["artifacts"] ==
             contract["expected_artifacts_metadata"],
         "complete actual original failure and all official terminal records remain retained")
    own, original = sources[contract["current_namespace"] + "/receive.py"], sources[ORIGINAL_RECEIVER_PATH]
    derivation = whole_derivation(ledger["complete_source_derivation"], original, own)
    current_defs, original_defs = definitions(own), definitions(original)
    need(set(ledger["copied_complete_helpers"]) ==
         {"identity", "encoded", "parse_json", "read_stable", "save", "definitions", "official",
          "extra_fields", "zip64_fields", "zip_directory", "whole_zip", "receiver_controls"},
         "all twelve complete original strict ZIP and custody helpers")
    for name, expected in ledger["copied_complete_helpers"].items():
        need(current_defs[name] == original_defs[name] and identity(current_defs[name]) == expected,
             "one entire original helper body unchanged: " + name)
    need(identity(own) == ledger["current_receiver"]
         and sources[READER_PATH] == ledger["complete_unchanged_reader"].encode("utf-8"),
         "complete current receiving module and unchanged original download/chunk formatter")
    helper = types.ModuleType("fixed_owner69_original_transport")
    helper.__file__ = str(ROOT / READER_PATH)
    exec(compile(sources[READER_PATH], helper.__file__, "exec", dont_inherit=True, optimize=0), helper.__dict__)
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = parse_json(workflow_raw)
    job = workflow["jobs"]["recover"]
    need(workflow["permissions"] == {"contents": "read", "actions": "read"}
         and set(workflow["jobs"]) == {"recover"} and job["runs-on"] == "ubuntu-24.04"
         and job["timeout-minutes"] == contract["limits"]["read_only_job_minutes"]
         and job["strategy"] == {"fail-fast": False, "max-parallel": 3,
                                 "matrix": {"group": ["reports", "sources", "manifest"]}}
         and len(job["steps"]) == 6 and "env" not in job
         and job["steps"][0]["uses"] == "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
         and job["steps"][0]["with"]["persist-credentials"] is False
         and all(job["steps"][index]["uses"] ==
             "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02" for index in (3, 4)),
         "three independent original-group jobs with fixed read-only scope and original 30-minute read budget")
    zip_controls, whole_controls = receiver_controls(), xz_controls(output / "generic-XZ-controls")
    states[str(HERE / "source-contract.json")] = dict(identity=identity(contract_raw), physical=contract_physical)
    states[str(HERE / "source-edits.json")] = dict(identity=identity(ledger_raw), physical=ledger_physical)
    states[str(ROOT / contract["current_workflow"])] = dict(identity=identity(workflow_raw), physical=workflow_physical)
    save(output / "complete-source-identities.json", states)
    for name, raw in (("source-edits.json", ledger_raw), ("current-workflow.json", workflow_raw)):
        with (output / name).open("xb") as stream:
            stream.write(raw)
        need(read_stable(output / name)[0] == raw, "whole final admission source copy")
    proof = dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.source-proof.v1",
        status="PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY",
        source_contract=CONTRACT_ID, source_ledger=identity(ledger_raw), current_receiver=identity(own),
        complete_current_sources=states, copied_complete_helpers=ledger["copied_complete_helpers"],
        whole_source_forward_and_both_inverses=derivation,
        entire_original_receiver=identity(original), entire_unchanged_transport=identity(sources[READER_PATH]),
        complete_generic_ZIP_controls=zip_controls, complete_generic_XZ_TAR_controls=whole_controls,
        actual_original_archive_received_by_source_controls=False,
        original_predicates_changed=False, original_qualifier_reexecuted=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "source-proof.json", proof)
    return contract, helper, states, proof


def export_group(contract, helper, output, group, groups, tar_readback):
    spec = contract["groups"][group]
    records, streams = [], []
    for name in spec["members"]:
        row = groups[group]["files"][name]
        path = output / ("selected" if spec["kind"] == "tar" else "complete-members") / name
        raw, physical = read_stable(path, row["identity"])
        expected_physical = (tar_readback["complete_selected_files"][name]["received_physical"]
            if spec["kind"] == "tar" else row["received_physical"])
        need(physical == expected_physical, "whole original selected file remains the same received physical input")
        member, role = "original-" + spec["kind"] + "/" + name, "owner69-original-" + group + "-whole-file"
        records.append(dict(original_archive=spec["kind"], original_path=name, stream_member=member,
            stream_role=role, identity=row["identity"], original_group_record=row, received_physical=physical))
        streams.append((member, helper.binary_chunks(member, raw, role)))
    proof_names = (
        "complete-fixed-ZIP-readback.json", "complete-fixed-TAR-readback.json",
        "complete-original-stage-custody.json", "complete-fixed-group-census.json",
        "complete-official-custody.json", "source-admission/source-proof.json")
    proofs = {}
    for name in proof_names:
        raw, physical = read_stable(output / name)
        member = "current-proof/" + name
        role = "owner69-whole-transport-proof"
        proofs[name] = dict(identity=identity(raw), received_physical=physical,
                           stream_member=member, stream_role=role)
        streams.append((member, helper.binary_chunks(member, raw, role)))
    inventory = dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.complete-group-inventory.v1",
        status="COMPLETE_ORIGINAL_OWNER69_GROUP_INVENTORY",
        group=group, fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
        fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
        complete_original_ZIP=contract["zip"],
        exact_original_TAR_file_count=contract["original_member_count"],
        exact_original_TAR_regular_file_bytes=contract["original_regular_file_bytes"],
        complete_original_files=records, complete_transport_proofs=proofs,
        complete_original_file_count=len(records),
        complete_stream_count_including_inventory=len(records) + len(proofs) + 1,
        all_fixed_groups_file_count=sum(len(value["members"]) for value in contract["groups"].values()),
        original_files_parsed_projected_rewritten_or_truncated=False,
        original_predicates_changed=False, original_failure_reclassified=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
        original_qualifier_reexecuted=False, numerical_qualification_inferred=False, public_qualification="HOLD")
    inventory_name = "complete-original-group-inventory.json"
    save(output / inventory_name, inventory)
    inventory_raw, inventory_physical = read_stable(output / inventory_name)
    member = "current-proof/" + inventory_name
    streams.append((member, helper.binary_chunks(member, inventory_raw, "owner69-whole-transport-proof")))
    total = sum(len(row["encoded"]) for _, rows in streams for row in rows)
    save(output / "complete-inline-capacity.json", dict(group=group,
        complete_stream_count=len(streams), complete_encoded_characters=total,
        maximum_encoded_characters=contract["limits"]["maximum_group_encoded_characters"],
        all_complete_original_group_members_retained=True,
        any_original_file_split_projected_or_truncated=False, any_binary_chunk_already_emitted=False))
    need(len(streams) == inventory["complete_stream_count_including_inventory"]
         and len({member for member, _ in streams}) == len(streams)
         and total <= contract["limits"]["maximum_group_encoded_characters"],
         "all complete original group files and full transport proofs fit the unchanged per-invocation inline bound")
    for _, rows in streams:
        for row in rows:
            print(json.dumps(row, sort_keys=True, separators=(",", ":")), flush=True)
    return dict(group=group, complete_original_files=len(records), complete_streams=len(streams),
        complete_encoded_characters=total, complete_export_inventory=identity(inventory_raw),
        all_original_group_files_exported_byte_for_byte=True,
        every_original_TAR_payload_read_in_full=True, complete_XZ_and_TAR_EOF=True,
        original_predicates_changed=False, original_failure_reclassified=False, public_qualification="HOLD")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "actual unoptimized isolated CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--group", choices=("reports", "sources", "manifest"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(), "one fresh output under the actual runner temporary root")
    output.mkdir(parents=True)
    execution = dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.execution.v1",
        status="FAIL_FIXED_OWNER69_READ_ONLY_RECEIPT", source_only=args.check_only, group=args.group,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        original_run=50216933501, original_job=154874881037, original_artifact=17197086140,
        whole_fixed_ZIP_received=False, whole_fixed_XZ_and_TAR_received=False,
        all_60655_original_files_rehashed=False, complete_original_group_exported=False,
        original_predicates_changed=False, original_qualifier_reexecuted=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
        original_failure_reclassified=False, numerical_qualification_inferred=False, public_qualification="HOLD")
    failed = False
    try:
        contract, helper, sources, proof = source_proof(output / "source-admission")
        if args.check_only:
            execution["status"] = "PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY"
        else:
            token = os.environ.pop("GITHUB_TOKEN")
            try:
                before = official(helper, contract, token, output, "official-before")
                zip_path = output.parent / (output.name + ".fixed-original.zip")
                need(not zip_path.exists() and not zip_path.is_symlink(), "fresh fixed whole ZIP download destination")
                downloaded = helper.download(contract, token, zip_path)
                save(output / "whole-fixed-original-ZIP.json", downloaded)
                raw, zip_physical = read_stable(zip_path, contract["zip"])
                zip_readback = whole_zip(raw, contract["zip_members"], contract["known_zip_member_pins"],
                                         contract["zip"]["bytes"], output)
                save(output / "complete-fixed-ZIP-readback.json", zip_readback)
                execution["whole_fixed_ZIP_received"] = True
                del raw
                manifest, groups, census = metadata_and_selection(contract, output / "complete-members")
                save(output / "complete-fixed-group-census.json", census)
                spec = contract["groups"][args.group]
                selected = spec["members"] if spec["kind"] == "tar" else []
                xz_path = output / "complete-members/evidence.tar.xz"
                tar_readback, stage_raw = complete_tar(xz_path, manifest, selected, contract, output)
                save(output / "complete-fixed-TAR-readback.json", tar_readback)
                stage_proof = staged_source_custody(stage_raw, manifest, contract)
                save(output / "complete-original-stage-custody.json", stage_proof)
                execution.update(whole_fixed_XZ_and_TAR_received=True, all_60655_original_files_rehashed=True)
                after = official(helper, contract, token, output, "official-after")
                need(encoded(before) == encoded(after), "all full official original metadata unchanged across whole receipt")
                save(output / "complete-official-custody.json", dict(
                    status="PASS_COMPLETE_ORIGINAL_OFFICIAL_METADATA_BEFORE_AND_AFTER",
                    before=before, after=after, every_original_record_unchanged=True,
                    original_failure_reclassified=False))
                again, final_zip_physical = read_stable(zip_path, contract["zip"])
                need(final_zip_physical == zip_physical, "entire original ZIP retained physically unchanged through final EOF")
                del again
            finally:
                del token
            zip_path.unlink()
            xz_path.unlink()
            result = export_group(contract, helper, output, args.group, groups, tar_readback)
            execution.update(status="PASS_COMPLETE_ORIGINAL_OWNER69_GROUP_EXPORT_ONLY",
                complete_original_group_exported=True, complete_group_export=result)
        for absolute, row in sources.items():
            raw, physical = read_stable(Path(absolute), row["identity"])
            need(physical == row["physical"], "every whole current source unchanged through complete receipt and export")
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
