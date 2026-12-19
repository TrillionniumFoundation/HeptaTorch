"""Read a single CRC64 XZ stream and every regular PAX TAR member without executing archived bytes."""
import hashlib
import io
import lzma
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile

CHUNK = 1 << 20
FIELDS = {"st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns"}
PAX_KEYS = {"path", "mtime", "uid", "gid", "uname", "gname", "size"}

def need(value, message):
    if not value:
        raise ValueError("complete application XZ/PAX receipt: " + message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def safe_name(value):
    need(isinstance(value, str) and value and "\0" not in value
         and not value.startswith("/") and "\\" not in value
         and PurePosixPath(value).as_posix() == value
         and all(x not in ("", ".", "..") for x in value.split("/")),
         "one normalized relative member name")
    value.encode("utf-8", errors="strict")
    return value

def pin(value):
    need(type(value) is dict and set(value) == {"bytes", "sha256"}
         and type(value["bytes"]) is int and 0 <= value["bytes"] <= 8 << 30
         and type(value["sha256"]) is str
         and re.fullmatch("[0-9a-f]{64}", value["sha256"]) is not None,
         "whole byte extent and SHA256 identity")
    return value

def inflate_xz(stream, target, expected, maximum):
    pin(expected)
    need(type(maximum) is int and 0 < maximum <= 8 << 30, "fixed complete TAR extent bound")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128 << 20)
    incoming, outgoing = hashlib.sha256(), hashlib.sha256()
    compressed = expanded = 0
    while True:
        block = stream.read(CHUNK)
        if not block:
            break
        need(not decoder.eof, "no second XZ stream or trailing compressed byte")
        compressed += len(block)
        need(compressed <= expected["bytes"], "no byte beyond the fixed entire XZ extent")
        incoming.update(block)
        while True:
            piece = decoder.decompress(block, max_length=CHUNK)
            block = b""
            expanded += len(piece)
            need(expanded <= maximum, "complete TAR expansion stays within its independent bound")
            outgoing.update(piece)
            target.write(piece)
            need(not decoder.unused_data, "single XZ stream without unused or concatenated bytes")
            if decoder.eof or decoder.needs_input:
                break
    need(decoder.eof and not decoder.unused_data
         and decoder.check == lzma.CHECK_CRC64,
         "complete original CRC64 XZ EOF and integrity check")
    need(dict(bytes=compressed, sha256=incoming.hexdigest()) == expected,
         "entire original compressed bytes including header and footer")
    return dict(compressed=expected, expanded=dict(bytes=expanded, sha256=outgoing.hexdigest()),
                single_stream=True, complete_CRC64=True, complete_EOF=True, unused_bytes=0,
                memory_limit_bytes=128 << 20)

def exact(stream, size):
    raw = stream.read(size)
    need(len(raw) == size, "complete declared TAR byte interval")
    return raw

def pax_records(raw):
    result, cursor = {}, 0
    while cursor < len(raw):
        end = raw.find(b" ", cursor)
        need(end > cursor and raw[cursor:end].isdigit()
             and raw[cursor:end][:1] != b"0", "canonical PAX decimal record length")
        length = int(raw[cursor:end])
        need(length > end - cursor + 3 and cursor + length <= len(raw),
             "complete bounded PAX record")
        record = raw[end + 1:cursor + length]
        need(record.endswith(b"\n") and b"=" in record, "complete key/value PAX record")
        key, value = record[:-1].split(b"=", 1)
        key = key.decode("ascii", errors="strict")
        value = value.decode("utf-8", errors="strict")
        need(key in PAX_KEYS and key not in result and "\0" not in value,
             "one supported original local PAX field")
        result[key] = value
        cursor += length
    need(cursor == len(raw), "all original PAX bytes consumed exactly")
    return result

def headers(stream, member, start):
    need(member.offset == start and member.offset_data >= start + 512,
         "no skipped or unaccounted original TAR header")
    cursor, found, local = start, 0, {}
    while cursor < member.offset_data:
        stream.seek(cursor)
        block = exact(stream, 512)
        info = tarfile.TarInfo.frombuf(block, "utf-8", "surrogateescape")
        need(info.linkname == "" and info.devmajor == info.devminor == 0,
             "ordinary header has no link or device payload")
        if info.type == tarfile.XHDTYPE:
            need(found == 0 and not local and 0 < info.size <= 65536,
                 "at most one complete original local PAX header")
            payload = exact(stream, info.size)
            local = pax_records(payload)
            pad = (-info.size) % 512
            need(exact(stream, pad) == bytes(pad), "all local PAX padding bytes are zero")
            cursor += 512 + info.size + pad
            found += 1
        else:
            need(info.type == tarfile.REGTYPE and cursor + 512 == member.offset_data,
                 "one final regular file header without other extension types")
            cursor += 512
    need(cursor == member.offset_data and dict(member.pax_headers) == local,
         "complete original PAX fields equal the independent standard parser")
    need(member.type == tarfile.REGTYPE and member.sparse is None and member.linkname == "",
         "only complete ordinary files; no sparse or link entries")
    return found

def validate_manifest(manifest, expected_count, expected_bytes):
    need(type(manifest) is dict
         and manifest.get("schema") == "heptatorch.current-f32-small-reduce.whole-native-evidence.v1"
         and type(manifest.get("files")) is dict
         and manifest.get("file_count") == expected_count
         and manifest.get("file_bytes") == expected_bytes
         and 0 < expected_count <= 65536 and 0 <= expected_bytes <= 8 << 30,
         "exact fixed complete application manifest population")
    rows = manifest["files"]
    need(len(rows) == expected_count and list(rows) == sorted(rows),
         "all complete original manifest names in original archive order")
    total = 0
    for name, row in rows.items():
        safe_name(name)
        need(type(row) is dict and set(row) == {"identity", "physical", "mode"},
             "complete original manifest row")
        pin(row["identity"])
        physical = row["physical"]
        need(type(physical) is dict and set(physical) == FIELDS
             and all(type(x) is int and x >= 0 for x in physical.values())
             and physical["st_nlink"] == 1 and stat.S_ISREG(physical["st_mode"])
             and physical["st_size"] == row["identity"]["bytes"]
             and type(row["mode"]) is int
             and row["mode"] == stat.S_IMODE(physical["st_mode"]),
             "all seven original physical fields, mode and complete size")
        total += row["identity"]["bytes"]
    need(total == expected_bytes, "sum of every original complete file extent")
    return rows

def consume_tar(stream, manifest, expected_count, expected_bytes, selected_names, output=None):
    rows = validate_manifest(manifest, expected_count, expected_bytes)
    selected = set(selected_names)
    need(len(selected) == len(selected_names) and selected <= set(rows),
         "complete selected original member population")
    stream.seek(0, 2)
    extent = stream.tell()
    need(10240 <= extent <= 8 << 30 and extent % 10240 == 0,
         "whole original TAR record alignment and extent")
    stream.seek(0)
    expected_names = tuple(rows)
    verified, selected_rows, cursor, count, byte_count, pax_count = {}, {}, 0, 0, 0, 0
    with tarfile.open(fileobj=stream, mode="r:", encoding="utf-8", errors="surrogateescape") as reader:
        for member in reader:
            name = safe_name(member.name)
            need(count < len(expected_names) and name == expected_names[count],
                 "every original member once in complete manifest order")
            need(name not in verified, "no repeated original TAR member")
            row = rows[name]
            need(member.isfile() and member.size == row["identity"]["bytes"]
                 and member.mode == row["mode"],
                 "exact original member kind, size and mode")
            pax_count += headers(stream, member, cursor)
            digest, size = hashlib.sha256(), 0
            target = None
            if name in selected and output is not None:
                destination = output / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                need(destination.resolve() == destination and not destination.exists()
                     and not destination.is_symlink(), "fresh normalized selected report file")
                target = destination.open("xb")
            try:
                stream.seek(member.offset_data)
                remaining = member.size
                while remaining:
                    block = exact(stream, min(CHUNK, remaining))
                    remaining -= len(block)
                    size += len(block)
                    digest.update(block)
                    if target is not None:
                        target.write(block)
                fact = dict(bytes=size, sha256=digest.hexdigest())
                need(fact == row["identity"], "every original TAR member full SHA256 and extent")
                padding = (-member.size) % 512
                need(exact(stream, padding) == bytes(padding), "every original file padding byte is zero")
            finally:
                if target is not None:
                    target.close()
            cursor = member.offset_data + member.size + padding
            verified[name] = fact
            if name in selected:
                selected_rows[name] = dict(identity=fact, original_mode=member.mode,
                                          original_physical=row["physical"])
            count += 1
            byte_count += size
    need(count == expected_count and byte_count == expected_bytes
         and set(verified) == set(rows) and set(selected_rows) == selected,
         "complete original TAR population and all selected whole bytes")
    stream.seek(cursor)
    tail = stream.read(10753)
    need(1024 <= len(tail) <= 10752 and cursor + len(tail) == extent
         and not any(tail) and not stream.read(1),
         "two complete zero EOF blocks and only original record padding")
    return dict(schema="heptatorch.application.complete-xz-pax-tar-readback.v1",
                status="PASS_EVERY_ORIGINAL_TAR_MEMBER_BYTES_ONLY",
                original_file_count=count, original_file_bytes=byte_count,
                original_PAX_headers=pax_count, TAR_bytes=extent,
                original_manifest_row_order_preserved=True,
                every_header_checksum_and_PAX_byte_checked=True,
                every_member_SHA256_size_and_mode_checked=True,
                every_padding_and_final_EOF_byte_checked=True,
                selected_original_rows=selected_rows,
                archived_code_executed=False, native_executed=False, Torch_executed=False,
                qualification="HOLD")

def controls():
    checks = []
    def check(ok, name):
        need(ok, name)
        checks.append(dict(name=name, pass_=True))
    def refuse(name, fn):
        try:
            fn()
        except (ValueError, lzma.LZMAError, tarfile.TarError, EOFError):
            checks.append(dict(name=name, rejected=True))
            return
        raise AssertionError("control incorrectly accepted: " + name)
    payloads = {"a.txt": b"first complete payload\n", "sub/b.txt": b"second\n" * 7}
    target = io.BytesIO()
    with tarfile.open(fileobj=target, mode="w:", format=tarfile.PAX_FORMAT) as writer:
        for name, payload in payloads.items():
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(payload), 0o400, 0.25
            writer.addfile(info, io.BytesIO(payload))
    raw = target.getvalue()
    physical = lambda payload: dict(st_dev=1, st_ino=2, st_mode=stat.S_IFREG | 0o400,
        st_nlink=1, st_size=len(payload), st_mtime_ns=250000000, st_ctime_ns=250000000)
    manifest = dict(schema="heptatorch.current-f32-small-reduce.whole-native-evidence.v1",
        files={name:dict(identity=identity(payload), mode=0o400, physical=physical(payload))
               for name,payload in payloads.items()}, file_count=2,
        file_bytes=sum(map(len,payloads.values())))
    read = lambda value, m=manifest: consume_tar(io.BytesIO(value), m, 2,
        sum(map(len,payloads.values())), list(payloads))
    valid = read(raw)
    check(valid["original_file_count"] == 2 and valid["original_PAX_headers"] == 2,
          "complete ordinary PAX TAR fixture")
    compressed = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
    def xz(value, expected=None, maximum=8 << 30):
        out = io.BytesIO()
        report = inflate_xz(io.BytesIO(value), out, expected or identity(value), maximum)
        return out.getvalue(), report
    restored, report = xz(compressed)
    check(restored == raw and report["expanded"] == identity(raw), "entire CRC64 XZ fixture")
    refuse("trailing XZ byte", lambda:xz(compressed+b"\0"))
    refuse("second XZ stream", lambda:xz(compressed+compressed))
    refuse("truncated XZ footer", lambda:xz(compressed[:-1]))
    damaged = bytearray(compressed)
    damaged[-8] ^= 1
    refuse("changed XZ footer CRC", lambda:xz(bytes(damaged)))
    refuse("fixed compressed SHA mismatch", lambda:xz(compressed, dict(bytes=len(compressed),sha256="0"*64)))
    refuse("bounded expanded extent", lambda:xz(compressed, maximum=len(raw)-1))
    damaged = bytearray(raw)
    damaged[0] ^= 1
    refuse("changed original header checksum", lambda:read(bytes(damaged)))
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as reader:
        first = reader.next()
    damaged = bytearray(raw)
    damaged[first.offset_data] ^= 1
    refuse("changed complete original payload", lambda:read(bytes(damaged)))
    damaged = bytearray(raw)
    damaged[first.offset_data + first.size] = 1
    refuse("nonzero original file padding", lambda:read(bytes(damaged)))
    refuse("nonzero trailing TAR bytes", lambda:read(raw[:-1]+b"\1"))
    refuse("missing final TAR record", lambda:read(raw[:-512]))
    wrong = {**manifest, "files":{**manifest["files"],"a.txt":{**manifest["files"]["a.txt"],"mode":0o600}}}
    refuse("changed complete original mode", lambda:read(raw, wrong))
    wrong = {**manifest, "file_count":3}
    refuse("changed complete original census", lambda:read(raw, wrong))
    duplicate = io.BytesIO()
    with tarfile.open(fileobj=duplicate, mode="w:", format=tarfile.PAX_FORMAT) as writer:
        for _ in range(2):
            info = tarfile.TarInfo("a.txt")
            info.size, info.mode = len(payloads["a.txt"]),0o400
            writer.addfile(info,io.BytesIO(payloads["a.txt"]))
    refuse("repeated original TAR name", lambda:read(duplicate.getvalue()))
    return dict(schema="heptatorch.application.xz-pax-reader-controls.v1",
        status="PASS_COMPLETE_XZ_PAX_READER_CONTROLS_ONLY", check_count=len(checks),
        complete_checks=checks, synthetic_parser_fixtures_only=True,
        original_artifact_received=False, native_executed=False, Torch_executed=False,
        qualification="HOLD")
