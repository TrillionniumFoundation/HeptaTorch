#!/usr/bin/env python3
"""Fixed ordinary ZIP custody using bounded disk reads and bounded raw-DEFLATE output."""
import binascii
import hashlib
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import zipfile
import zlib

BLOCK = 1 << 20
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")

def need(value, why):
    if not value:
        raise ValueError("Tensor3908 bounded original ZIP: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(info):
    return {key: getattr(info, key) for key in FIELDS}

class FileBytes:
    def __init__(self, path, expected, maximum):
        self.path = Path(path)
        need(self.path.is_absolute() and self.path.resolve(strict=True) == self.path,
             "one canonical original ZIP path")
        before = self.path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and type(expected["bytes"]) is int and 22 <= expected["bytes"] <= maximum
             and before.st_size == expected["bytes"], "fixed whole ZIP size and regular inode")
        self.physical = physical(before)
        self.expected = dict(expected)
        self.stream = None
        self.maximum_read = 0
        self.read_calls = 0

    def __enter__(self):
        self.stream = self.path.open("rb", buffering=0)
        try:
            self.check()
            need(self.whole_identity() == self.expected,
                 "all original ZIP bytes streamed and hashed through EOF before parsing")
            return self
        except BaseException:
            self.stream.close()
            self.stream = None
            raise

    def __exit__(self, kind, error, traceback):
        primary, own_failure = error, False
        try:
            self.check()
        except BaseException as closing:
            if primary is None:
                primary, own_failure = closing, True
            else:
                primary.add_note("original ZIP custody check at close also failed: " + repr(closing))
        try:
            if self.stream is not None:
                self.stream.close()
        except BaseException as closing:
            if primary is None:
                primary, own_failure = closing, True
            else:
                primary.add_note("original ZIP file close also failed: " + repr(closing))
        finally:
            self.stream = None
        if own_failure:
            raise primary

    def __len__(self):
        return self.expected["bytes"]

    def check(self):
        need(self.stream is not None and
             physical(os.fstat(self.stream.fileno())) == self.physical and
             self.path.resolve(strict=True) == self.path and
             physical(self.path.lstat()) == self.physical,
             "same entire independent ZIP physical identity")

    def read_at(self, offset, size):
        need(type(offset) is int and type(size) is int and 0 <= size <= BLOCK
             and 0 <= offset <= len(self) and offset + size <= len(self),
             "one bounded in-range original ZIP read")
        self.check()
        result = bytearray()
        while len(result) < size:
            part = os.pread(self.stream.fileno(), size - len(result), offset + len(result))
            need(bool(part), "complete bounded ZIP read without early EOF")
            result.extend(part)
        self.check()
        self.maximum_read = max(self.maximum_read, size)
        self.read_calls += 1
        return bytes(result)

    def __getitem__(self, key):
        need(isinstance(key, slice) and key.step in (None, 1),
             "only explicit bounded original ZIP slices")
        start = 0 if key.start is None else key.start
        end = len(self) if key.stop is None else key.stop
        need(type(start) is int and type(end) is int and 0 <= start <= end <= len(self),
             "complete original ZIP slice extent")
        return self.read_at(start, end - start)

    def rfind(self, value, start):
        need(value == b"PK\x05\x06" and type(start) is int
             and start == max(0, len(self) - 65557), "original bounded EOCD search only")
        result = self.read_at(start, len(self) - start).rfind(value)
        return -1 if result < 0 else start + result

    def whole_identity(self):
        digest = hashlib.sha256()
        for offset in range(0, len(self), BLOCK):
            digest.update(self.read_at(offset, min(BLOCK, len(self) - offset)))
        self.check()
        need(os.pread(self.stream.fileno(), 1, len(self)) == b"",
             "complete original ZIP physical EOF")
        return dict(bytes=len(self), sha256=digest.hexdigest())

def unpack_from(format, raw, offset):
    if isinstance(raw, FileBytes):
        return struct.unpack(format, raw.read_at(offset, struct.calcsize(format)))
    return struct.unpack_from(format, raw, offset)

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
    need(isinstance(raw, FileBytes) and len(raw) >= 22, "whole ordinary ZIP through bounded disk reads")
    end = raw.rfind(b"PK\x05\x06", max(0, len(raw) - 65557))
    need(end >= 0 and end + 22 <= len(raw), "complete ZIP end-of-central-directory record")
    disk, first_disk, disk_count, count, size, offset, comment = unpack_from("<4H2IH", raw, end + 4)
    need(end + 22 + comment == len(raw) and disk == first_disk == 0,
         "single-disk ZIP including the entire final comment through EOF")
    central_end = end
    if end >= 20 and raw[end - 20:end - 16] == b"PK\x06\x07":
        locator_disk, extended_at, disks = unpack_from("<IQI", raw, end - 16)
        need(locator_disk == 0 and disks == 1 and extended_at + 56 <= end - 20
             and raw[extended_at:extended_at + 4] == b"PK\x06\x06", "whole single-disk ZIP64 locator")
        extended_size = int.from_bytes(raw[extended_at + 4:extended_at + 12], "little")
        need(extended_size >= 44 and extended_at + 12 + extended_size == end - 20,
             "complete ZIP64 end record and no unaccounted bytes")
        made, needed, zdisk, zfirst, zon_disk, zcount, zsize, zoffset = unpack_from(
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
        fields = unpack_from("<6H3I5H2I", raw, at + 4)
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
        needed, flags, method, mtime, mdate, crc, compressed, expanded, n, x = unpack_from(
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
    need(isinstance(raw, FileBytes) and output is None,
         "only bounded read-only original ZIP verification")
    rows, geometry = zip_directory(raw, expected_names, maximum)
    need(set(known_pins) == set(expected_names) and sum(row["expanded"] for row in rows) <= maximum,
         "every fixed original member identity and the complete expanded ZIP total")
    raw.check()
    with zipfile.ZipFile(raw.path, "r") as independent:
        infos = independent.infolist()
        need(len(infos) == len(rows), "independent full standard-library central count")
        for info, row in zip(infos, rows):
            need(info.orig_filename == info.filename == row["name"] and not info.is_dir()
                 and (info.CRC, info.compress_size, info.file_size, info.header_offset,
                      info.flag_bits, info.compress_type, info.external_attr) ==
                     (row["crc32"], row["compressed"], row["expanded"], row["local"],
                      row["flags"], row["method"], row["external_attributes"]),
                 "every independent full central record agrees")
    raw.check()
    complete = {}
    maximum_output = 0
    for row in rows:
        size, crc, sha = 0, 0, hashlib.sha256()
        decoder = zlib.decompressobj(-15) if row["method"] == 8 else None
        def consume(block):
            nonlocal size, crc, maximum_output
            need(len(block) <= BLOCK, "one bounded expanded ZIP block")
            size += len(block)
            need(size <= row["expanded"] <= maximum,
                 "complete member never exceeds its exact original extent")
            maximum_output = max(maximum_output, len(block))
            sha.update(block)
            crc = binascii.crc32(block, crc)
        for offset in range(row["data_start"], row["data_end"], BLOCK):
            block = raw[offset:min(offset + BLOCK, row["data_end"])]
            if decoder is None:
                consume(block)
                continue
            pending = block
            while pending:
                before = len(pending)
                value = decoder.decompress(pending, min(BLOCK, row["expanded"] - size + 1))
                tail = decoder.unconsumed_tail
                need(not decoder.unused_data,
                     "no trailing bytes after the original raw-DEFLATE EOF")
                consume(value)
                need(len(tail) < before or bool(value),
                     "bounded decoder makes progress on every complete compressed block")
                pending = tail
        if decoder is not None:
            while not decoder.eof:
                value = decoder.decompress(b"", min(BLOCK, row["expanded"] - size + 1))
                need(not decoder.unused_data and not decoder.unconsumed_tail,
                     "bounded final decoder has no unexplained compressed bytes")
                consume(value)
                need(bool(value) or decoder.eof,
                     "complete original raw-DEFLATE EOF, not a truncated stream")
            need(not decoder.unused_data and not decoder.unconsumed_tail,
                 "complete original raw-DEFLATE EOF without trailing data")
        need(size == row["expanded"] and crc & 4294967295 == row["crc32"],
             "every uncompressed original byte, declared extent and CRC32 through EOF")
        fact = dict(bytes=size, sha256=sha.hexdigest())
        need(fact == known_pins[row["name"]],
             "one whole independently fixed original member identity: " + row["name"])
        complete[row["name"]] = dict(identity=fact,
            original_ZIP_metadata={key: value for key, value in row.items() if key != "name_raw"},
            complete_compressed_extent=True, raw_deflate_EOF_verified=decoder is not None,
            stored_payload_extent_verified=decoder is None,
            complete_uncompressed_extent_CRC32_and_SHA256=True)
    final = raw.whole_identity()
    need(final == raw.expected, "whole fixed ZIP unchanged after all member streams")
    return dict(schema="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1",
        status="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY",
        ZIP=final, member_count=len(complete), geometry=geometry, complete_members=complete,
        complete_ZIP_received=True, all_member_names_modes_offsets_sizes_and_CRC_verified=True,
        every_compressed_member_through_deflate_EOF=True,
        every_retained_member_rehashed_in_full=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, original_source_gate_reexecuted=False,
        original_join_reexecuted=False, original_failure_reclassified=False,
        original_guard_predicate_outcomes_inferred=False, public_qualification="HOLD",
        bounded_disk_readback=dict(raw_ZIP_memory_mapped=False, raw_ZIP_read_into_one_buffer=False,
            maximum_input_block_bytes=BLOCK, maximum_expanded_block_bytes=BLOCK,
            actual_largest_disk_request=raw.maximum_read,
            actual_largest_expanded_block=maximum_output,
            complete_read_calls=raw.read_calls))
