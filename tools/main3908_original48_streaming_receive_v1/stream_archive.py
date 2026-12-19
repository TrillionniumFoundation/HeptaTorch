"""Bounded, complete reads of the fixed original ZIP, gzip and TAR; no payload is executed."""
import binascii
import hashlib
import json
import mmap
import os
from pathlib import Path
import stat
import zipfile
import zlib

IO = 1048576
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
MAX_TAR = 8589934592

def need(ok, why):
    if not ok:
        raise ValueError("Main3908 complete streaming archive: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical whole file path")
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, "ordinary independent whole file")
    return {key: getattr(value, key) for key in FIELDS}

def fd_equal(stream, state):
    need({key: getattr(os.fstat(stream.fileno()), key) for key in FIELDS} == state,
         "all seven physical fields on the opened whole file")

def digest_file(path, expected=None, maximum=MAX_TAR, previous=None):
    path = Path(path)
    before = physical(path)
    need(before["st_size"] <= maximum and (previous is None or previous == before),
         "whole size and previous physical custody")
    digest, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        fd_equal(stream, before)
        while True:
            block = stream.read(IO)
            if not block:
                break
            count += len(block)
            need(count <= before["st_size"], "bounded whole input extent")
            digest.update(block)
        fd_equal(stream, before)
    actual = dict(bytes=count, sha256=digest.hexdigest())
    need(count == before["st_size"] and physical(path) == before
         and (expected is None or actual == expected), "all whole bytes, physical EOF and exact SHA256")
    return actual, before

def write_all(stream, block):
    view = memoryview(block)
    while view:
        count = stream.write(view)
        need(type(count) is int and 0 < count <= len(view), "complete ordinary write makes progress")
        view = view[count:]

def sync(stream):
    stream.flush()
    os.fsync(stream.fileno())

def write_bytes(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent
         and not path.exists() and not path.is_symlink(), "one fresh contained output")
    with path.open("xb") as stream:
        write_all(stream, raw)
        sync(stream)
    return digest_file(path, identity(raw))

def write_json(path, value, maximum=64 << 20):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent
         and not path.exists() and not path.is_symlink(), "one fresh complete JSON proof")
    digest, length = hashlib.sha256(), 0
    encoder = json.JSONEncoder(sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    with path.open("xb") as stream:
        for token in encoder.iterencode(value):
            block = token.encode("utf-8")
            length += len(block)
            need(length <= maximum, "bounded generated proof, streamed without one aggregate JSON byte string")
            digest.update(block)
            write_all(stream, block)
        write_all(stream, b"\n")
        digest.update(b"\n")
        length += 1
        need(length <= maximum, "complete generated proof final LF")
        sync(stream)
    expected = dict(bytes=length, sha256=digest.hexdigest())
    return digest_file(path, expected, maximum)

def read_small(path, expected=None, maximum=16 << 20):
    actual, before = digest_file(path, expected, maximum)
    with Path(path).open("rb") as stream:
        fd_equal(stream, before)
        raw = stream.read(maximum + 1)
        need(stream.read(1) == b"", "small whole input physical EOF")
        fd_equal(stream, before)
    need(physical(path) == before and identity(raw) == actual, "small input independently read again in full")
    return raw, before

def exact(stream, size):
    need(type(size) is int and 0 <= size <= IO, "one bounded physical read")
    result = bytearray()
    while len(result) < size:
        block = stream.read(size - len(result))
        need(block, "complete original byte interval")
        result.extend(block)
    return bytes(result)

def complete_zip(Z, path, expected_zip, names, known, maximum_expanded, output):
    path, output = Path(path), Path(output)
    whole, state = digest_file(path, expected_zip, expected_zip["bytes"])
    need(set(names) == set(known) and len(names) == len(set(names)),
         "all original ZIP members have independently fixed whole identities")
    output.mkdir(parents=True, exist_ok=False)
    header_rows = []
    with path.open("rb") as source:
        fd_equal(source, state)
        with mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ) as mapped:
            rows, geometry = Z.zip_directory(mapped, names, maximum_expanded)
            need(sum(row["expanded"] for row in rows) <= maximum_expanded,
                 "combined original ZIP expansion bound")
            for row in rows:
                local_end = row["data_start"]
                header_rows.append(dict(name=row["name"],
                    complete_central_hex=mapped[row["central_offset"]:
                        row["central_offset"] + row["central_bytes"]].hex(),
                    complete_local_hex=mapped[row["local"]:local_end].hex(),
                    complete_descriptor_hex=mapped[row["data_end"]:
                        row["data_end"] + row["descriptor_bytes"]].hex(),
                    original_name_hex=row["name_raw"].hex()))
            final_records = mapped[geometry["central_end"]:].hex()
        fd_equal(source, state)
        with zipfile.ZipFile(path, "r") as independent:
            infos = independent.infolist()
            need(len(infos) == len(rows), "independent complete standard-library central census")
            for info, row in zip(infos, rows):
                need(info.orig_filename == info.filename == row["name"] and not info.is_dir()
                     and (info.CRC, info.compress_size, info.file_size, info.header_offset,
                          info.flag_bits, info.compress_type, info.external_attr) ==
                         (row["crc32"], row["compressed"], row["expanded"], row["local"],
                          row["flags"], row["method"], row["external_attributes"]),
                     "all independent central fields equal the original complete directory")
        complete = {}
        for row in rows:
            need(row["expanded"] == known[row["name"]]["bytes"], "fixed complete member size before inflation")
            destination = output.joinpath(*Path(row["name"]).parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            need(destination.parent.resolve(strict=True) == destination.parent and not destination.exists(),
                 "fresh contained original ZIP member")
            source.seek(row["data_start"])
            left, count, crc, digest = row["compressed"], 0, 0, hashlib.sha256()
            decoder = zlib.decompressobj(-15) if row["method"] == 8 else None
            with destination.open("xb") as target:
                while left:
                    piece = exact(source, min(IO, left))
                    left -= len(piece)
                    if decoder is None:
                        blocks = [piece]
                    else:
                        blocks = None
                    if blocks is not None:
                        count += len(piece)
                        need(count <= row["expanded"], "stored complete member extent")
                        digest.update(piece)
                        crc = binascii.crc32(piece, crc)
                        write_all(target, piece)
                        continue
                    while piece:
                        previous = len(piece)
                        block = decoder.decompress(piece, min(IO, row["expanded"] - count + 1))
                        piece = decoder.unconsumed_tail
                        count += len(block)
                        need(count <= row["expanded"] and not decoder.unused_data,
                             "bounded raw-DEFLATE output with no concatenated/trailing member")
                        digest.update(block)
                        crc = binascii.crc32(block, crc)
                        write_all(target, block)
                        if decoder.eof:
                            need(not piece and left == 0, "raw-DEFLATE EOF exactly at original compressed end")
                            break
                        need(block or len(piece) < previous, "bounded raw-DEFLATE progress")
                if decoder is not None:
                    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                         and decoder.flush() == b"", "complete raw-DEFLATE final EOF without latent output")
                fact = dict(bytes=count, sha256=digest.hexdigest())
                need(fact == known[row["name"]] and (crc & 4294967295) == row["crc32"],
                     "every complete expanded member SHA256, size and CRC32")
                sync(target)
            fd_equal(source, state)
            retained, retained_physical = digest_file(destination, fact, maximum_expanded)
            complete[row["name"]] = dict(identity=retained, current_physical=retained_physical,
                original_ZIP_metadata={k: v for k, v in row.items() if k != "name_raw"},
                raw_deflate_EOF_verified=decoder is not None,
                stored_payload_extent_verified=decoder is None, complete_independent_readback=True)
        need(source.tell() <= state["st_size"], "all compressed original intervals within whole ZIP")
        fd_equal(source, state)
    final, _ = digest_file(path, expected_zip, expected_zip["bytes"], state)
    return dict(schema="heptatorch.main3908.original48.streaming-complete-ZIP.v1",
        status="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY", ZIP=whole, final_ZIP=final,
        complete_ZIP_physical=state, geometry=geometry, complete_members=complete,
        complete_original_header_bytes=header_rows, complete_final_records_hex=final_records,
        all_original_member_bytes_CRC_SHA_and_EOF=True, whole_ZIP_heap_buffer_used=False,
        raw_read_and_inflate_block_limit=IO, readonly_mapped_ZIP_extent=whole["bytes"],
        archived_code_executed=False, native_executed=False, qualification="HOLD")

def materialize_gzip(path, expected_gzip, target, expected_tar):
    path, target = Path(path), Path(target)
    need(type(expected_tar) is int and 0 <= expected_tar <= MAX_TAR, "exact original TAR extent")
    _, state = digest_file(path, expected_gzip, expected_gzip["bytes"])
    need(not target.exists() and target.parent.resolve(strict=True) == target.parent,
         "fresh complete original TAR destination")
    digest, count, consumed = hashlib.sha256(), 0, 0
    decoder = zlib.decompressobj(31)
    with path.open("rb") as source, target.open("xb") as output:
        fd_equal(source, state)
        while consumed < expected_gzip["bytes"]:
            piece = exact(source, min(IO, expected_gzip["bytes"] - consumed))
            consumed += len(piece)
            while piece:
                previous = len(piece)
                block = decoder.decompress(piece, min(IO, expected_tar - count + 1))
                piece = decoder.unconsumed_tail
                count += len(block)
                need(count <= expected_tar and not decoder.unused_data,
                     "one bounded gzip stream and exact original TAR size")
                digest.update(block)
                write_all(output, block)
                if decoder.eof:
                    need(not piece and consumed == expected_gzip["bytes"],
                         "gzip EOF agrees with complete fixed compressed EOF")
                    break
                need(block or len(piece) < previous, "bounded gzip decoder progress")
        need(source.read(1) == b"" and decoder.eof and not decoder.unused_data
             and not decoder.unconsumed_tail and decoder.flush() == b"" and count == expected_tar,
             "complete gzip CRC/ISIZE, no trailing or concatenated bytes, exact output EOF")
        fd_equal(source, state)
        sync(output)
    digest_file(path, expected_gzip, expected_gzip["bytes"], state)
    expected = dict(bytes=count, sha256=digest.hexdigest())
    return digest_file(target, expected, MAX_TAR)

def complete_tar(A, archive, count, gzip_path, expected_gzip, selected, cache, output):
    rows, headers, payload_end, total = A.rows_and_extent(archive, count)
    need(archive["archive"] == expected_gzip, "entire original gzip identity in full manifest")
    del headers
    tar_path = Path(cache) / "complete-original.tar"
    tar_identity, state = materialize_gzip(gzip_path, expected_gzip, tar_path, total)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    with tar_path.open("rb") as source:
        fd_equal(source, state)
        proof = A.consume_tar(source, archive, count, selected, output)
        fd_equal(source, state)
    digest_file(tar_path, tar_identity, MAX_TAR, state)
    rowmap = {row["path"]: row for row in rows}
    independent = []
    for name, expected in proof["selected_complete_originals"].items():
        target = output.joinpath(*Path(name).parts)
        os.chmod(target, rowmap[name]["mode"])
        whole, current = digest_file(target, expected, MAX_TAR)
        need(stat.S_IMODE(current["st_mode"]) == rowmap[name]["mode"],
             "selected original mode independently retained")
        independent.append(dict(path=name, identity=whole, current_physical=current))
    proof.update(complete_gzip_identity=expected_gzip,
        complete_materialized_TAR_identity=tar_identity, complete_materialized_TAR_physical=state,
        complete_selected_independent_readbacks=independent,
        uncompressed_identity_previously_known=False,
        uncompressed_identity_bound_by_fixed_complete_gzip=True,
        gzip_and_TAR_block_limit=IO, whole_selected_bytes_in_memory=False,
        selected_original_body_bytes_received_here=True, native_or_application_qualified=False)
    return proof
