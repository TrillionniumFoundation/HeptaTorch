"""Read every original gzip/TAR byte without extracting or executing archived code."""
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import tempfile
import zlib

FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
NORMAL = "truncate or extend with zero bytes"
MAXIMUM_TAR_BYTES = 8589934592


def require(ok, reason):
    if not ok:
        raise AssertionError("complete original attempted-evidence archive: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def pin(value):
    require(isinstance(value, dict) and set(value) == {"bytes", "sha256"}
            and type(value["bytes"]) is int and 0 <= value["bytes"] <= MAXIMUM_TAR_BYTES
            and isinstance(value["sha256"], str)
            and re.fullmatch("[0-9a-f]{64}", value["sha256"]) is not None,
            "complete canonical payload identity")
    return value


def name(value):
    require(isinstance(value, str) and value and "\\" not in value and "\0" not in value,
            "ordinary relative original name")
    path = PurePosixPath(value)
    require(not path.is_absolute() and str(path) == value and "." not in path.parts
            and ".." not in path.parts and len(value.encode()) <= 4096,
            "canonical contained relative original name")
    return value


def rows_and_extent(archive, count):
    require(archive["schema"] == "heptatorch.main3884-original-adam16.complete-application-archive.v1"
            and archive["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
            and archive["independent_every_payload_readback"] is True
            and archive["all_original_payloads_unchanged"] is True
            and archive["earlier_failure_conclusions_changed"] is False
            and archive["original_application_status"] == "PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES"
            and archive["original_application_qualification"] == "ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"
            and archive["application_execution_attempted"] is True
            and archive["actual_Torch_reexecuted"] is False
            and archive["qualification"] == "TRANSPORT_ONLY",
            "exact successful current3884 original16 custody preserves its reported application scope")
    rows = archive["complete_files"]
    require(isinstance(rows, list) and type(count) is int and count > 0 and len(rows) == count,
            "exact complete original archive census")
    names, headers, length = [], [], 0
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"path", "identity", "mode", "physical"},
                "original complete file record fields")
        names.append(name(row["path"]))
        expected = pin(row["identity"])
        mode, physical = row["mode"], row["physical"]
        require(type(mode) is int and 0 <= mode <= 0o7777 and isinstance(physical, dict)
                and all(type(value) is int for value in physical.values())
                and type(physical.get("st_mode")) is int
                and stat.S_ISREG(physical["st_mode"])
                and stat.S_IMODE(physical["st_mode"]) == mode
                and physical.get("st_size") == expected["bytes"],
                "original ordinary physical file and permission metadata")
        member = tarfile.TarInfo("evidence/" + row["path"])
        member.size = expected["bytes"]
        member.mode = mode
        member.uid = member.gid = member.mtime = 0
        member.uname = member.gname = ""
        header = member.tobuf(tarfile.PAX_FORMAT, "utf-8", "surrogateescape")
        require(header and len(header) % 512 == 0, "complete original default PAX header")
        headers.append(header)
        length += len(header) + ((expected["bytes"] + 511) // 512) * 512
        require(length <= MAXIMUM_TAR_BYTES - 1024, "original bounded complete TAR extent")
    require(names == sorted(set(names)), "exact sorted unique original file census")
    total = ((length + 1024 + 10239) // 10240) * 10240
    require(total <= MAXIMUM_TAR_BYTES, "complete TAR record padding within original recovery bound")
    return rows, headers, length, total


def inflate_gzip(raw, target, expected):
    require(type(expected) is int and 0 <= expected <= MAXIMUM_TAR_BYTES,
            "exact complete uncompressed extent")
    decoder, digest, total, cursor = zlib.decompressobj(31), hashlib.sha256(), 0, 0
    while cursor < len(raw):
        piece = raw[cursor:cursor + 1048576]
        cursor += len(piece)
        while piece:
            previous = len(piece)
            block = decoder.decompress(piece, min(1048576, expected - total + 1))
            piece = decoder.unconsumed_tail
            total += len(block)
            require(total <= expected, "gzip cannot exceed its exact metadata-derived TAR extent")
            digest.update(block)
            target.write(block)
            require(not decoder.unused_data, "one gzip stream only, with no trailing bytes")
            if decoder.eof:
                require(not piece and cursor == len(raw), "gzip end coincides with complete input EOF")
                break
            require(block or len(piece) < previous, "bounded gzip decoder makes progress")
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
            and total == expected, "complete gzip CRC/ISIZE and exact output EOF")
    tail = decoder.flush()
    require(tail == b"", "no unaccounted gzip tail")
    return dict(bytes=total, sha256=digest.hexdigest())


def read_exact(stream, length):
    result = bytearray()
    while len(result) < length:
        block = stream.read(min(1048576, length - len(result)))
        require(block, "complete exact TAR byte interval")
        result.extend(block)
    return bytes(result)


def consume_tar(stream, archive, count, selected_names, output=None):
    rows, headers, payload_end, total = rows_and_extent(archive, count)
    selected_names = list(selected_names)
    require(selected_names == sorted(set(selected_names))
            and set(selected_names) <= {row["path"] for row in rows},
            "exact unique selected originals exist in complete archive")
    if output is not None:
        output = Path(output)
        require(output.is_absolute() and output.resolve(strict=True) == output
                and stat.S_ISDIR(output.lstat().st_mode), "canonical fresh selected output root")
    cursor, receipts, selections = 0, [], {}
    for row, expected_header in zip(rows, headers):
        at = cursor
        actual_header = read_exact(stream, len(expected_header))
        require(actual_header == expected_header, "whole original header, including all PAX records: " + row["path"])
        cursor += len(actual_header)
        size, digest, handle = row["identity"]["bytes"], hashlib.sha256(), None
        if output is not None and row["path"] in selected_names:
            path = output.joinpath(*PurePosixPath(row["path"]).parts)
            path.parent.mkdir(parents=True, exist_ok=True)
            require(path.parent.resolve(strict=True) == path.parent and not path.exists(),
                    "fresh canonical ordinary selected payload")
            handle = path.open("xb")
        try:
            left = size
            while left:
                block = read_exact(stream, min(1048576, left))
                digest.update(block)
                if handle is not None:
                    handle.write(block)
                left -= len(block)
            if handle is not None:
                handle.flush()
                require(os.fstat(handle.fileno()).st_size == size, "complete selected physical write")
        finally:
            if handle is not None:
                handle.close()
        observed = dict(bytes=size, sha256=digest.hexdigest())
        require(observed == row["identity"], "every original payload, including unselected bytes: " + row["path"])
        padding = (-size) % 512
        require(read_exact(stream, padding) == bytes(padding), "complete zero payload alignment")
        cursor += size + padding
        receipts.append(dict(path=row["path"], original_identity=row["identity"], original_mode=row["mode"],
            original_physical=row["physical"], archive_header_offset=at,
            complete_header_hex=actual_header.hex(), payload_offset=at + len(actual_header),
            payload_bytes=size, alignment_bytes=padding, next_offset=cursor))
        if row["path"] in selected_names:
            selections[row["path"]] = observed
    require(cursor == payload_end, "all original payload intervals consumed exactly")
    end = total - cursor
    require(end >= 1024 and read_exact(stream, end) == bytes(end)
            and stream.read(1) == b"", "two zero end records, full record padding and physical EOF")
    return dict(schema="heptatorch.main3870.actual48-8.complete-tar-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_TAR_BYTES",
        original_archive_identity=archive["archive"], original_file_count=len(rows),
        exact_uncompressed_tar_bytes=total, complete_original_files=receipts,
        selected_complete_originals=selections, complete_zero_end_and_record_padding_bytes=end,
        whole_payloads_read=count, all_headers_and_PAX_bytes_equal=True,
        all_payload_SHA256_equal=True, complete_TAR_EOF=True,
        compiler_executed=False, native_executed=False, original_failure_changed=False,
        first_linker_refusal_proven=False, qualification="HOLD")


def materialize_and_receive(P, archive, gzip_path, gzip_pin, count, selected_names, cache, output):
    rows, headers, payload_end, expected = rows_and_extent(archive, count)
    require(archive["archive"] == pin(gzip_pin), "original gzip identity equals the pinned official log")
    gzip_raw = P.read_stable(Path(gzip_path), gzip_pin)[0]
    cache, output = Path(cache), Path(output)
    require(cache.is_absolute() and cache.resolve(strict=True) == cache, "canonical receiver cache")
    raw_path = cache / "complete-original.tar"
    require(not raw_path.exists(), "fresh materialized original TAR")
    with raw_path.open("xb") as target:
        inflated = inflate_gzip(gzip_raw, target, expected)
    del gzip_raw
    before = raw_path.lstat()
    physical = {key: getattr(before, key) for key in FIELDS}
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and before.st_size == expected and raw_path.resolve(strict=True) == raw_path,
            "complete ordinary materialized TAR")
    output.mkdir(parents=True, exist_ok=False)
    with raw_path.open("rb") as stream:
        require(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in FIELDS},
                "same complete materialized TAR opened")
        proof = consume_tar(stream, archive, count, selected_names, output)
        require(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in FIELDS},
                "complete TAR unchanged during all selected and unselected reads")
        stream.seek(0)
        digest = hashlib.sha256()
        length = 0
        for chunk in iter(lambda: stream.read(1048576), b""):
            length += len(chunk)
            digest.update(chunk)
        require(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in FIELDS},
                "same entire physical TAR during independent hash readback")
    require(physical == {key: getattr(raw_path.lstat(), key) for key in FIELDS}
            and dict(bytes=length, sha256=digest.hexdigest()) == inflated,
            "entire independently reread materialized TAR agrees with strict gzip output")
    for selected_name, selected_pin in proof["selected_complete_originals"].items():
        P.read_stable(output.joinpath(*PurePosixPath(selected_name).parts), selected_pin)
    proof["complete_gzip_identity"] = gzip_pin
    proof["complete_materialized_TAR_identity"] = inflated
    proof["complete_materialized_TAR_physical"] = physical
    proof["complete_selected_independent_readbacks"] = True
    proof["uncompressed_identity_previously_known"] = False
    proof["uncompressed_identity_bound_by_fixed_complete_gzip"] = True
    return proof


def controls():
    payloads = [("a.json", b"{}\n"), ("long/" + "q" * 110 + ".bin", bytes(range(256))), ("zero.bin", b"")]
    rows = [dict(path=path, identity=identity(raw), mode=0o644,
                 physical=dict(st_mode=stat.S_IFREG | 0o644, st_size=len(raw)))
            for path, raw in payloads]
    archive = dict(schema="heptatorch.main3884-original-adam16.complete-application-archive.v1",
        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",
        independent_every_payload_readback=True, all_original_payloads_unchanged=True,
        earlier_failure_conclusions_changed=False,
        original_application_status="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES",
        original_application_qualification="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY",
        application_execution_attempted=True, actual_Torch_reexecuted=False,
        qualification="TRANSPORT_ONLY", complete_files=rows)
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w", format=tarfile.PAX_FORMAT) as out:
        for row, (_, raw) in zip(rows, payloads):
            member = tarfile.TarInfo("evidence/" + row["path"])
            member.size, member.mode = len(raw), row["mode"]
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ""
            out.addfile(member, io.BytesIO(raw))
    tar_raw = stream.getvalue()
    encoder = zlib.compressobj(9, zlib.DEFLATED, 31)
    gzip_raw = encoder.compress(tar_raw) + encoder.flush()
    archive["archive"] = identity(gzip_raw)
    positives, refusals = [], []
    positive = consume_tar(io.BytesIO(tar_raw), archive, 3, sorted(path for path, raw in payloads))
    require(positive["whole_payloads_read"] == 3, "finite complete TAR positive")
    positives.append("all three complete PAX, binary and empty TAR payloads")
    restored = io.BytesIO()
    require(inflate_gzip(gzip_raw, restored, len(tar_raw)) == identity(tar_raw)
            and restored.getvalue() == tar_raw, "finite one-stream gzip positive")
    positives.append("one complete gzip CRC/ISIZE, exact full TAR bytes")
    def reject(label, operation):
        try:
            operation()
        except (AssertionError, ValueError, zlib.error) as error:
            refusals.append(dict(label=label, error_type=type(error).__name__, error=str(error)))
        else:
            raise AssertionError("negative archive control accepted: " + label)
    changed_header = bytearray(tar_raw)
    changed_header[0] ^= 1
    reject("changed original header", lambda: consume_tar(io.BytesIO(changed_header), archive, 3, []))
    changed_payload = bytearray(tar_raw)
    changed_payload[512] ^= 1
    reject("changed complete original payload", lambda: consume_tar(io.BytesIO(changed_payload), archive, 3, []))
    changed_end = bytearray(tar_raw)
    changed_end[-1] = 1
    reject("nonzero complete final padding", lambda: consume_tar(io.BytesIO(changed_end), archive, 3, []))
    reject("one trailing TAR byte", lambda: consume_tar(io.BytesIO(tar_raw + b"x"), archive, 3, []))
    reject("truncated TAR", lambda: consume_tar(io.BytesIO(tar_raw[:-1]), archive, 3, []))
    reject("one trailing gzip byte", lambda: inflate_gzip(gzip_raw + b"x", io.BytesIO(), len(tar_raw)))
    reject("concatenated gzip member", lambda: inflate_gzip(gzip_raw + gzip_raw, io.BytesIO(), len(tar_raw)))
    reject("wrong exact gzip output extent", lambda: inflate_gzip(gzip_raw, io.BytesIO(), len(tar_raw) - 1))
    require(len(positives) == 2 and len(refusals) == 8, "all finite archive controls executed")
    return dict(status="PASS_COMPLETE_FINITE_ARCHIVE_READER_CONTROLS",
        positives=positives, refusals=refusals, synthetic_controls_only=True,
        original_artifact_received=False, compiler_executed=False, native_executed=False)
