"""Local byte fixtures only; no H, native, model, or compiler execution."""
import ast
import base64
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import random
import resource
import tempfile
import time
import zlib

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bounded_archive", HERE / "ARCHIVE_PARTIAL_NATIVE.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
ast.parse((HERE / "ARCHIVE_PARTIAL_NATIVE.py").read_bytes())
started = time.monotonic()
cases = []

def fingerprint(root):
    return {str(p.relative_to(root)): M.pin(p.read_bytes()) for p in sorted(root.rglob("*")) if p.is_file() and not p.is_symlink()}

def refuse(name, function, fragment, unchanged=None):
    before = fingerprint(unchanged) if unchanged is not None else None
    try:
        function()
    except BaseException as exc:
        assert isinstance(exc, (ValueError, OSError)), (name, type(exc), str(exc))
        assert fragment in str(exc), (name, fragment, str(exc))
        if unchanged is not None:
            assert fingerprint(unchanged) == before
        cases.append({"name": name, "status": "PASS_EXPECTED_REJECTION", "exception": type(exc).__name__, "message": str(exc), "unchanged_tree": unchanged is not None})
    else:
        raise AssertionError("unexpected acceptance: " + name)

with tempfile.TemporaryDirectory(prefix="matching-native-archive-local-") as tmp:
    t = Path(tmp)
    src = t / "source"
    src.mkdir()
    data = random.Random(940120).randbytes(1048593)
    raw = {
        "a.bin": data,
        "sub/duplicate.bin": data,
        "empty.bin": b"",
        "sub/empty.bin": b"",
        "owners/example.owner.xz": lzma.compress((bytes(range(256)) + b"owner") * 4200, preset=1),
        "frames.jsonl": b'{"value":1}\n' * 38000 + b'{"partial":',
        "wire.bin": bytes(range(256)) * 513,
        "sub/repeated.bin": b"x" * 1100000,
    }
    for name, body in raw.items():
        p = src / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body)
    before = fingerprint(src)
    out = t / "archive"
    result = M.archive_tree(str(src), str(out), {"a.bin": M.pin(data)}, ["REPORT.json"])
    assert fingerprint(src) == before
    assert result["source_file_count"] == 8 and result["complete_final_whole_reads"] == 8
    assert result["source_logical_bytes"] == sum(map(len, raw.values()))
    assert result["exact_duplicate_files"] == 2 and result["unique_payload_members"] == 6
    index_raw = (out / "COMPLETE_INDEX.json").read_bytes()
    packed_index = (out / "COMPLETE_INDEX.json.zlib").read_bytes()
    assert zlib.decompress(packed_index) == index_raw
    index = json.loads(index_raw)
    payload = (out / "PAYLOAD.bin").read_bytes()
    decoded = []
    for member in index["unique_members"]:
        start = member["offset"]
        compressed = payload[start:start + member["compressed"]["bytes"]]
        dec = zlib.decompressobj()
        body = dec.decompress(compressed, member["decoded"]["bytes"] + 1)
        assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
        assert dec.flush() == b"" and M.pin(body) == member["decoded"]
        assert M.pin(compressed) == member["compressed"]
        decoded.append(body)
    for row in index["files"]:
        assert decoded[row["payload_member"]] == raw[row["relative_path"]]
    transport = json.loads((out / "PAYLOAD_TRANSPORT.json").read_bytes())
    assert b"".join(base64.b64decode((out / row["name"]).read_bytes(), validate=True) for row in transport["pages"]) == payload
    part_bytes = []
    for row in transport["parts"]:
        text = (out / row["name"]).read_bytes()
        assert M.pin(text) == {k: row[k] for k in ("bytes", "sha256")}
        envelope = json.loads(text)
        block = base64.b64decode(envelope["data_base64"], validate=True)
        assert M.pin(block) == envelope["chunk"]
        part_bytes.append(block)
    assert b"".join(part_bytes) == payload
    line = next(r for r in index["files"] if r["relative_path"] == "frames.jsonl")["raw"]["jsonl_byte_observation"]
    assert line["newline_count"] == 38000 and line["ends_with_newline"] is False
    assert line["incomplete_tail"] == M.pin(b'{"partial":')
    cases.append({"name": "complete_binary_fixture_and_all_archive_inverses", "status": "PASS", "source_files": 8, "source_bytes": result["source_logical_bytes"], "unique_members": 6, "duplicate_files": 2, "payload_bytes": len(payload), "pages": len(transport["pages"]), "parts": len(transport["parts"]), "all_original_bytes_equal": True})

    def simple(name, body=b"one"):
        s = t / name
        s.mkdir()
        (s / "file.bin").write_bytes(body)
        return s

    s = simple("hardlink")
    os.link(s / "file.bin", s / "alias.bin")
    refuse("hardlink_input", lambda: M.archive_tree(str(s), str(t / "hardlink-out"), {}, []), "hardlink", s)
    assert not (t / "hardlink-out").exists()

    s = simple("symlink_file")
    (s / "alias").symlink_to(src / "a.bin")
    refuse("symlink_file_input", lambda: M.archive_tree(str(s), str(t / "symlink-file-out"), {}, []), "symlink", s)
    s = simple("symlink_directory")
    (s / "alias").symlink_to(src, target_is_directory=True)
    refuse("symlink_directory_input", lambda: M.archive_tree(str(s), str(t / "symlink-dir-out"), {}, []), "symlink", s)

    s = simple("wrong_pin")
    refuse("wrong_required_entire_pin", lambda: M.archive_tree(str(s), str(t / "wrong-pin-out"), {"file.bin": {"bytes": 3, "sha256": "0" * 64}}, []), "pinned actual file", s)
    assert not (t / "wrong-pin-out").exists()
    refuse("missing_required_file", lambda: M.archive_tree(str(s), str(t / "missing-out"), {"missing.bin": M.pin(b"")}, []), "all fixed actual", s)
    refuse("changed_observed_source_version", lambda: M.archive_tree(str(s), str(t / "version-out"), {"file.bin": dict(M.pin(b"one"), version="1:2:3:4:5")}, []), "previously read source version", s)
    refuse("unexpected_final_report", lambda: M.archive_tree(str(s), str(t / "present-out"), {}, ["file.bin"]), "missing final outputs", s)

    existing = t / "existing"
    existing.mkdir()
    (existing / "sentinel").write_bytes(b"keep complete prior evidence")
    refuse("existing_output_untouched", lambda: M.archive_tree(str(s), str(existing), {}, []), "File exists", existing)
    assert sorted(p.name for p in existing.iterdir()) == ["sentinel"]
    refuse("output_inside_source", lambda: M.archive_tree(str(s), str(s / "bad-output"), {}, []), "outside source tree", s)

    s = simple("replacement")
    fd = M.directory(str(s))
    try:
        row = M.census(fd)["files"][0]
        (s / "file.bin").unlink()
        (s / "file.bin").write_bytes(b"one")
        refuse("same_bytes_new_entity_rejected", lambda: M.measure(fd, row), "initial complete source identity")
        current = M.census(fd)["files"][0]
        def swap_open_file():
            with M.regular(fd, "file.bin", current["identity"]) as (opened, _):
                assert os.read(opened, 99) == b"one"
                (s / "file.bin").unlink()
                (s / "file.bin").write_bytes(b"one")
        refuse("path_entry_replacement_during_read", swap_open_file, "nine-field source stability")
        refuse("relative_path_escape", lambda: M.measure(fd, {"relative_path": "../file.bin", "identity": {}}), "canonical path")
    finally:
        os.close(fd)

    s = simple("new_member")
    original_measure = M.measure
    invoked = [False]
    def insert_after_read(fd, row):
        result = original_measure(fd, row)
        if not invoked[0]:
            invoked[0] = True
            (s / "inserted.bin").write_bytes(b"new member")
        return result
    M.measure = insert_after_read
    try:
        refuse("complete_census_detects_new_member", lambda: M.archive_tree(str(s), str(t / "new-member-out"), {}, []), "census after initial")
    finally:
        M.measure = original_measure
    assert not (t / "new-member-out").exists()

    s = simple("limits", b"abc")
    (s / "other.bin").write_bytes(b"def")
    old_limit = M.MAX_FILES
    M.MAX_FILES = 1
    try:
        refuse("bounded_file_population", lambda: M.archive_tree(str(s), str(t / "limit-file-out"), {}, []), "bounded", s)
    finally:
        M.MAX_FILES = old_limit
    old_limit = M.MAX_BYTES
    M.MAX_BYTES = 1
    try:
        refuse("bounded_raw_bytes", lambda: M.archive_tree(str(s), str(t / "limit-byte-out"), {}, []), "bounded", s)
    finally:
        M.MAX_BYTES = old_limit
    s = simple("special")
    os.mkfifo(s / "fifo")
    refuse("special_file_never_opened", lambda: M.archive_tree(str(s), str(t / "fifo-out"), {}, []), "special file", s)

    s = simple("member_inverse", b"z" * 1100000)
    sourcefd = M.directory(str(s))
    try:
        representative = M.census(sourcefd)["files"][0]
        representative["raw"] = M.measure(sourcefd, representative)
        for kind in ("trailing_byte", "truncated_stream", "decoded_limit"):
            payloadpath = t / (kind + ".bin")
            payloadfd = os.open(payloadpath, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                member = M.encode_member(sourcefd, representative, payloadfd)
                if kind == "trailing_byte":
                    os.write(payloadfd, b"X")
                    body = os.pread(payloadfd, member["compressed"]["bytes"] + 1, 0)
                    member["compressed"] = M.pin(body)
                    fragment = "trailing"
                elif kind == "truncated_stream":
                    os.ftruncate(payloadfd, member["compressed"]["bytes"] - 1)
                    body = os.pread(payloadfd, member["compressed"]["bytes"] - 1, 0)
                    member["compressed"] = M.pin(body)
                    fragment = "zlib EOF"
                else:
                    member["decoded"]["bytes"] -= 1
                    fragment = "bounded decoded"
                refuse("strict_zlib_" + kind, lambda: M.verify_member(sourcefd, representative, payloadfd, member), fragment)
            finally:
                os.close(payloadfd)
    finally:
        os.close(sourcefd)

    s = simple("different_equal_length", b"abc")
    (s / "other.bin").write_bytes(b"xyz")
    fd = M.directory(str(s))
    try:
        rows = M.census(fd)["files"]
        for row in rows:
            row["raw"] = M.measure(fd, row)
        equal, compared = M.equal_files(fd, rows[0], rows[1])
        assert equal is False and compared == 3
        cases.append({"name": "dedup_requires_complete_byte_equality", "status": "PASS", "equal": False, "whole_bytes_compared": 3})
    finally:
        os.close(fd)

report = {"schema": M.SCHEMA + ".local-controls", "status": "PASS_LOCAL_BYTE_ARCHIVE_CONTROLS", "code": M.pin((HERE / "ARCHIVE_PARTIAL_NATIVE.py").read_bytes()), "driver": M.pin(Path(__file__).read_bytes()), "cases": cases, "case_count": len(cases), "negative_count": sum(c["status"] == "PASS_EXPECTED_REJECTION" for c in cases), "H_process_started": False, "native_or_model_rerun": False, "elapsed_seconds": time.monotonic() - started, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
(HERE / "LOCAL_CONTROLS_ACTUAL.json").write_bytes(M.encode(report))
print(json.dumps({k: v for k, v in report.items() if k != "cases"}, sort_keys=True))
