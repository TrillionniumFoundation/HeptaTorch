"""Complete fixed ordinary application ZIP/XZ/TAR readers; no archived code is executed.\nThis module has no CLI. The caller separately binds the finalized official artifact and source lock.\n"""
import binascii
import hashlib
import io
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import tarfile
import zipfile
import zlib

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed Owner69 read-only receipt: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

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

def canonical_member(name):
    need(type(name) is str and name and "\0" not in name and "\\" not in name,
         "ordinary complete relative member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and not any(part in ("", ".", "..") for part in path.parts) and not name.endswith("/"),
         "canonical complete relative member path")
    return name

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

def stream_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete streaming file")
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one ordinary complete streamed file")
    count, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        need(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in fields}, "same opened streaming file")
        while block := stream.read(1048576):
            count += len(block)
            need(count <= before.st_size, "bounded exact entire original extent")
            digest.update(block)
        need(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in fields}, "same streaming file at EOF")
    fact = dict(bytes=count, sha256=digest.hexdigest())
    need(count == before.st_size and physical == {key: getattr(path.lstat(), key) for key in fields}, "complete stable streaming EOF")
    if expected is not None:
        need(fact == expected, "whole streamed identity")
    return fact, physical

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

def application_complete_tar(path, manifest, selected, contract, output):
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
                chunks = [] if name == "staged-repository/stage-custody.json" else None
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
                    saved, physical = stream_stable(destination, fact)
                    need(saved["bytes"] == count and stat.S_IMODE(physical["st_mode"]) == row["mode"],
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

