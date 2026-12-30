"""Bounded byte archive of a terminated run. No native/model/compiler execution."""
import base64
import contextlib
import hashlib
import json
import os
from pathlib import PurePosixPath
import resource
import signal
import stat
import sys
import time
import traceback
import zlib

ROOT = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
SOURCE = ROOT + "/r54-c8fd-original3043-preparation-v1/native/matching"
OPERATOR = ROOT + "/r54-c8fd-original3043-preparation-v1/operator-actual/matching"
OUTPUT = ROOT + "/r54-c8fd-original3043-matching-timeout-complete-archive-v1"
SCHEMA = "r54.c8fd.original3043.matching-timeout-whole-archive.v1"
CHUNK = 262144
PAGE = 46080
PART = 524288
MAX_FILES = 20000
MAX_BYTES = 1073741824
MAX_DEPTH = 12
OUTPUT_CREATED_BY_THIS_PROCESS = False
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns")
DFLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
FFLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC

def need(value, message):
    if not value:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def identity(s):
    return {k: getattr(s, k) for k in FIELDS}

def pieces(path, absolute=False):
    need(type(path) is str and path and "\x00" not in path, "path text")
    p = PurePosixPath(path)
    need(p.is_absolute() == absolute and str(p) == path and all(x not in (".", "..") for x in p.parts), "canonical path")
    return p.parts[1:] if absolute else p.parts

def directory(path):
    names = pieces(path, True)
    fd = os.open("/", DFLAGS)
    try:
        for name in names:
            nxt = os.open(name, DFLAGS, dir_fd=fd)
            os.close(fd)
            fd = nxt
        return fd
    except BaseException:
        os.close(fd)
        raise

@contextlib.contextmanager
def regular(rootfd, relative, expected=None):
    names = pieces(relative)
    parent = os.dup(rootfd)
    fd = None
    try:
        for name in names[:-1]:
            nxt = os.open(name, DFLAGS, dir_fd=parent)
            os.close(parent)
            parent = nxt
        fd = os.open(names[-1], FFLAGS, dir_fd=parent)
        before = identity(os.fstat(fd))
        need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "single-link regular source " + relative)
        need(before == identity(os.stat(names[-1], dir_fd=parent, follow_symlinks=False)), "source entry points to opened file " + relative)
        if expected is not None:
            need(before == expected, "initial complete source identity " + relative)
        yield fd, before
        need(before == identity(os.fstat(fd)) == identity(os.stat(names[-1], dir_fd=parent, follow_symlinks=False)), "nine-field source stability " + relative)
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)

def census(rootfd):
    directories = []
    files = []
    total = 0
    def walk(fd, prefix, depth):
        nonlocal total
        need(depth <= MAX_DEPTH, "bounded directory depth")
        before = identity(os.fstat(fd))
        with os.scandir(fd) as it:
            names = sorted(e.name for e in it)
        need(len(directories) + len(files) + len(names) <= MAX_FILES * 2, "bounded total directory entries")
        for name in names:
            need(name not in (".", "..") and "/" not in name and "\x00" not in name, "directory member name")
            name.encode("utf-8", "strict")
            rel = prefix + name
            s = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if stat.S_ISDIR(s.st_mode):
                child = os.open(name, DFLAGS, dir_fd=fd)
                try:
                    need(identity(os.fstat(child)) == identity(s), "directory entry opened exactly")
                    walk(child, rel + "/", depth + 1)
                    need(identity(os.fstat(child)) == identity(os.stat(name, dir_fd=fd, follow_symlinks=False)), "directory entry retained")
                finally:
                    os.close(child)
            else:
                need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "no symlink, special file, or hardlink " + rel)
                need(s.st_size >= 0, "nonnegative source length")
                files.append({"relative_path": rel, "identity": identity(s)})
                total += s.st_size
                need(len(files) <= MAX_FILES and total <= MAX_BYTES, "bounded complete source population")
        need(before == identity(os.fstat(fd)), "unchanged directory during census")
        directories.append({"relative_path": prefix[:-1], "identity": before})
    walk(rootfd, "", 0)
    return {"directories": sorted(directories, key=lambda r: r["relative_path"]), "files": sorted(files, key=lambda r: r["relative_path"]), "file_count": len(files), "logical_bytes": total}

def measure(rootfd, row):
    digest = hashlib.sha256()
    count = 0
    newlines = 0
    last = None
    first_line = bytearray()
    first_done = False
    last_line = b""
    is_lines = row["relative_path"].endswith(".jsonl")
    with regular(rootfd, row["relative_path"], row["identity"]) as (fd, _):
        while True:
            raw = os.read(fd, CHUNK)
            if not raw:
                break
            count += len(raw)
            digest.update(raw)
            if is_lines:
                newlines += raw.count(b"\n")
                last = raw[-1]
                if not first_done:
                    at = raw.find(b"\n")
                    fragment = raw if at < 0 else raw[:at]
                    need(len(first_line) + len(fragment) <= 1048576, "bounded first JSONL record")
                    first_line.extend(fragment)
                    first_done = at >= 0
                last_line = (last_line + raw).rsplit(b"\n", 1)[-1]
                need(len(last_line) <= 1048576, "bounded incomplete last JSONL record")
    need(count == row["identity"]["st_size"], "whole source byte length")
    result = {"bytes": count, "sha256": digest.hexdigest()}
    if is_lines:
        result["jsonl_byte_observation"] = {"newline_count": newlines, "ends_with_newline": last == 10 if count else True, "first_line": pin(bytes(first_line)), "incomplete_tail": pin(last_line)}
    return result

def equal_files(rootfd, a, b):
    with regular(rootfd, a["relative_path"], a["identity"]) as (fa, _), regular(rootfd, b["relative_path"], b["identity"]) as (fb, _):
        count = 0
        equal = True
        while True:
            xa, xb = read_block(fa, CHUNK), read_block(fb, CHUNK)
            count += max(len(xa), len(xb))
            if xa != xb:
                equal = False
            if not xa and not xb:
                break
        need(count == max(a["raw"]["bytes"], b["raw"]["bytes"]), "whole duplicate comparison length")
        return equal, count

def write_all(fd, raw):
    view = memoryview(raw)
    while view:
        done = os.write(fd, view)
        need(done > 0, "output write progress")
        view = view[done:]

def read_block(fd, limit):
    result = bytearray()
    while len(result) < limit:
        block = os.read(fd, limit - len(result))
        if not block:
            break
        result.extend(block)
    return bytes(result)

def create_file(outfd, name, raw):
    need(len(pieces(name)) == 1, "one-component output file")
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=outfd)
    try:
        write_all(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    got = hashlib.sha256()
    count = 0
    with regular(outfd, name) as (fd, _):
        while True:
            block = os.read(fd, CHUNK)
            if not block:
                break
            got.update(block)
            count += len(block)
    need(count == len(raw) and got.hexdigest() == hashlib.sha256(raw).hexdigest(), "whole output readback " + name)
    return {"name": name, "bytes": count, "sha256": got.hexdigest()}

def encode_member(rootfd, representative, payloadfd):
    start = os.lseek(payloadfd, 0, os.SEEK_CUR)
    compressor = zlib.compressobj(1)
    raw_hash = hashlib.sha256()
    packed_hash = hashlib.sha256()
    raw_count = packed_count = 0
    with regular(rootfd, representative["relative_path"], representative["identity"]) as (fd, _):
        while True:
            raw = os.read(fd, CHUNK)
            if not raw:
                break
            raw_hash.update(raw)
            raw_count += len(raw)
            packed = compressor.compress(raw)
            write_all(payloadfd, packed)
            packed_hash.update(packed)
            packed_count += len(packed)
        packed = compressor.flush()
        write_all(payloadfd, packed)
        packed_hash.update(packed)
        packed_count += len(packed)
    need({"bytes": raw_count, "sha256": raw_hash.hexdigest()} == {k: representative["raw"][k] for k in ("bytes", "sha256")}, "full representative source compression read")
    need(os.lseek(payloadfd, 0, os.SEEK_CUR) == start + packed_count <= MAX_BYTES, "bounded packed payload")
    return {"offset": start, "compressed": {"bytes": packed_count, "sha256": packed_hash.hexdigest()}, "decoded": {"bytes": raw_count, "sha256": raw_hash.hexdigest()}}

def verify_member(rootfd, representative, payloadfd, member):
    decoder = zlib.decompressobj()
    compressed_hash = hashlib.sha256()
    decoded_hash = hashlib.sha256()
    compressed_count = decoded_count = 0
    with regular(rootfd, representative["relative_path"], representative["identity"]) as (sourcefd, _):
        remaining = member["compressed"]["bytes"]
        position = member["offset"]
        while remaining:
            block = os.pread(payloadfd, min(CHUNK, remaining), position)
            need(bool(block), "complete compressed member")
            remaining -= len(block)
            position += len(block)
            compressed_count += len(block)
            compressed_hash.update(block)
            pending = block
            while pending:
                decoded = decoder.decompress(pending, CHUNK)
                pending = decoder.unconsumed_tail
                decoded_count += len(decoded)
                need(decoded_count <= member["decoded"]["bytes"], "bounded decoded member")
                decoded_hash.update(decoded)
                expected = bytearray()
                while len(expected) < len(decoded):
                    piece = os.read(sourcefd, len(decoded) - len(expected))
                    need(bool(piece), "complete original comparison during decode")
                    expected.extend(piece)
                need(decoded == expected, "complete decoded bytes equal original source")
                need(not decoder.unused_data, "no trailing or concatenated compressed data")
            need(not decoder.eof or remaining == 0, "member ends at exact compressed boundary")
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, "complete zlib EOF")
        need(decoder.flush() == b"" and os.read(sourcefd, 1) == b"", "no omitted decoded or original tail")
    need({"bytes": compressed_count, "sha256": compressed_hash.hexdigest()} == member["compressed"], "complete compressed member identity")
    need({"bytes": decoded_count, "sha256": decoded_hash.hexdigest()} == member["decoded"], "complete decoded member identity")
    return {"complete_original_byte_comparison": True, "zlib_eof": True, "no_tail": True, "compressed": member["compressed"], "decoded": member["decoded"]}

def read_small_absolute(row):
    p = PurePosixPath(row["path"])
    parent = directory(str(p.parent))
    try:
        with regular(parent, p.name) as (fd, ident):
            need(ident["st_size"] <= 1048576, "small authority input limit")
            blocks = []
            while True:
                block = os.read(fd, CHUNK)
                if not block:
                    break
                blocks.append(block)
            raw = b"".join(blocks)
        need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "complete authority identity")
        current_parent = directory(str(p.parent))
        try:
            need(identity(os.fstat(current_parent)) == identity(os.fstat(parent)), "authority parent path still bound")
        finally:
            os.close(current_parent)
        return raw, ident
    finally:
        os.close(parent)

def paged_payload(outfd, name):
    page_rows = []
    part_rows = []
    whole_hash = hashlib.sha256()
    whole_size = 0
    with regular(outfd, name) as (fd, _):
        index = 0
        while True:
            block = read_block(fd, PAGE)
            if not block:
                break
            encoded = base64.b64encode(block)
            need(base64.b64decode(encoded, validate=True) == block, "complete page round trip")
            row = create_file(outfd, "payload.page%05d.b64" % index, encoded)
            row.update(offset=whole_size, decoded=pin(block))
            page_rows.append(row)
            whole_hash.update(block)
            whole_size += len(block)
            index += 1
    with regular(outfd, name) as (fd, _):
        at = index = 0
        while True:
            block = read_block(fd, PART)
            if not block:
                break
            part = {"schema": SCHEMA + ".exact-part", "encoding": "base64", "index": index, "offset": at, "whole": {"bytes": whole_size, "sha256": whole_hash.hexdigest()}, "chunk": pin(block), "data_base64": base64.b64encode(block).decode("ascii")}
            raw = encode(part)
            restored = base64.b64decode(json.loads(raw)["data_base64"], validate=True)
            need(restored == block, "complete original part envelope inverse")
            row = create_file(outfd, "PAYLOAD.part%04d.json" % index, raw)
            row.update(index=index, offset=at, decoded=pin(block))
            part_rows.append(row)
            at += len(block)
            index += 1
        need(at == whole_size, "complete part coverage")
    return {"payload": {"name": name, "bytes": whole_size, "sha256": whole_hash.hexdigest()}, "pages": page_rows, "parts": part_rows}

def archive_tree(source, output, required, expected_absent):
    global OUTPUT_CREATED_BY_THIS_PROCESS
    need(source != output and not output.startswith(source + "/"), "archive output outside source tree")
    rootfd = directory(source)
    outparent = directory(str(PurePosixPath(output).parent))
    outfd = payloadfd = None
    try:
        initial = census(rootfd)
        reopened = directory(source)
        try:
            need(identity(os.fstat(reopened)) == identity(os.fstat(rootfd)), "initial source root path binding")
        finally:
            os.close(reopened)
        names = {r["relative_path"]: r for r in initial["files"]}
        need(all(p not in names for p in expected_absent), "original missing final outputs stay missing")
        need(set(required).issubset(names), "all fixed actual source files are present")
        measured = []
        for row in initial["files"]:
            current = dict(row, raw=measure(rootfd, row))
            if row["relative_path"] in required:
                expected = required[row["relative_path"]]
                need({k: current["raw"][k] for k in ("bytes", "sha256")} == {k: expected[k] for k in ("bytes", "sha256")}, "pinned actual file " + row["relative_path"])
                if "version" in expected:
                    observed_version = ":".join(str(row["identity"][k]) for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"))
                    need(observed_version == expected["version"], "exact previously read source version " + row["relative_path"])
            measured.append(current)
        need(census(rootfd) == initial, "complete census after initial whole reads")
        os.mkdir(PurePosixPath(output).name, 0o700, dir_fd=outparent)
        OUTPUT_CREATED_BY_THIS_PROCESS = True
        outfd = os.open(PurePosixPath(output).name, DFLAGS, dir_fd=outparent)
        representatives = []
        candidates = {}
        comparisons = []
        for row in measured:
            key = (row["raw"]["bytes"], row["raw"]["sha256"])
            matched = None
            for index in candidates.get(key, []):
                equal, count = equal_files(rootfd, row, representatives[index])
                comparisons.append({"source": row["relative_path"], "representative": representatives[index]["relative_path"], "whole_bytes_compared": count, "equal": equal})
                if equal:
                    matched = index
                    break
            if matched is None:
                matched = len(representatives)
                representatives.append(row)
                candidates.setdefault(key, []).append(matched)
            row["payload_member"] = matched
        payloadfd = os.open("PAYLOAD.bin", os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=outfd)
        members = []
        for i, representative in enumerate(representatives):
            member = encode_member(rootfd, representative, payloadfd)
            member.update(index=i, representative=representative["relative_path"])
            members.append(member)
        os.fsync(payloadfd)
        for member, representative in zip(members, representatives):
            member["whole_inverse"] = verify_member(rootfd, representative, payloadfd, member)
        os.close(payloadfd)
        payloadfd = None
        transport = paged_payload(outfd, "PAYLOAD.bin")
        transport_row = create_file(outfd, "PAYLOAD_TRANSPORT.json", encode(transport))
        final = []
        for row in measured:
            observed = measure(rootfd, row)
            need(observed == row["raw"], "independent final whole source reread " + row["relative_path"])
            final.append({"relative_path": row["relative_path"], "identity": row["identity"], "raw": observed})
        need(census(rootfd) == initial, "complete final directory census")
        reopened = directory(source)
        try:
            need(identity(os.fstat(reopened)) == identity(os.fstat(rootfd)), "final source root path binding")
        finally:
            os.close(reopened)
        index = {"schema": SCHEMA + ".index", "source_root": source, "complete_initial_census": initial, "files": measured, "unique_members": members, "full_byte_deduplication_comparisons": comparisons, "complete_final_readback": final, "complete_final_census_equal": True, "expected_absent": expected_absent, "native_qualification": False, "all_original_bytes_retained": True}
        index_raw = encode(index)
        index_row = create_file(outfd, "COMPLETE_INDEX.json", index_raw)
        packed_index = zlib.compress(index_raw, 1)
        decoder = zlib.decompressobj()
        restored = decoder.decompress(packed_index, len(index_raw) + 1)
        need(restored == index_raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush() == b"", "complete bounded index round trip")
        del restored, index_raw, index
        index_packed = create_file(outfd, "COMPLETE_INDEX.json.zlib", packed_index)
        del packed_index
        os.fsync(outfd)
        return {"schema": SCHEMA + ".result", "status": "PASS_COMPLETE_BYTES_ARCHIVE_OF_FAILED_NATIVE_RUN", "source_root": source, "output_root": output, "source_file_count": initial["file_count"], "source_logical_bytes": initial["logical_bytes"], "unique_payload_members": len(members), "exact_duplicate_files": len(measured) - len(members), "unique_decoded_bytes": sum(m["decoded"]["bytes"] for m in members), "complete_initial_and_final_census_equal": True, "complete_final_whole_reads": len(final), "index": index_row, "compressed_index": {"compressed": index_packed, "decoded": index_row}, "transport": transport_row, "payload": transport["payload"], "page_count": len(transport["pages"]), "part_count": len(transport["parts"]), "original_missing_outputs": expected_absent, "original_native_timeout_seconds": 1200, "original_native_memory_max_bytes": 4294967296, "native_rerun": False, "model_run": False, "compiler_run": False, "native_qualification": False, "SOURCE_qualification": False}
    finally:
        if payloadfd is not None:
            os.close(payloadfd)
        if outfd is not None:
            os.close(outfd)
        os.close(outparent)
        os.close(rootfd)

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (1073741824, 1073741824))
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("archive 90-second alarm")))
    signal.alarm(90)
    started, cpu = time.monotonic(), time.process_time()
    raw = sys.stdin.buffer.read(1048577)
    need(len(raw) <= 1048576, "bounded request stdin")
    q = json.loads(raw)
    need(set(q) == {"schema", "source_root", "output_root", "authority", "required_files", "expected_absent"}, "exact archive request fields")
    need(q["schema"] == SCHEMA and q["source_root"] == SOURCE and q["output_root"] == OUTPUT, "fixed archive namespace")
    need(q["expected_absent"] == ["REPORT.json"], "preserve exactly the observed missing final report")
    expected_required = {"NEW_EXECUTION_CONTRACT.json", "ORIGINAL_FUNCTION_CUSTODY.json", "REQUEST.raw.json"}
    expected_required.update("batches/%04d/native/transport.json" % i for i in range(4))
    expected_required.update("batches/%04d/replay/%s" % (i, name) for i in range(3) for name in ("transport.json", "full-owner-replay.json"))
    need(set(q["required_files"]) == expected_required, "all thirteen fixed actual native small files")
    need(all(set(row) == {"bytes", "sha256", "version"} for row in q["required_files"].values()), "exact original byte and version bindings")
    expected_authority = {"RECEIPT.json", "UNIT_AFTER.json", "FINAL_REPORT.json", "ALL_ARTIFACTS.json", "stdout.log"}
    need(set(q["authority"]) == expected_authority, "fixed original authority inputs")
    inputs = {}
    for name in sorted(expected_authority):
        row = q["authority"][name]
        need(row["path"] == OPERATOR + "/" + name, "authority fixed original directory")
        body, ident = read_small_absolute(row)
        inputs[name] = {"row": row, "identity": ident, "raw": body}
    receipt = json.loads(inputs["RECEIPT.json"]["raw"])
    unit = json.loads(inputs["UNIT_AFTER.json"]["raw"])
    status = dict(line.split("=", 1) for line in unit["stdout"].splitlines())
    need(receipt["output_complete"] is True and receipt["timeout_seconds"] == 1200 and receipt["memory_max_bytes"] == 4294967296 and receipt["supervisor_timeout"] is False, "actual original completed supervision")
    need(status["Result"] == "timeout" and status["MainPID"] == "0" and status["ExecMainCode"] == "2" and status["ExecMainStatus"] == "15", "actual terminated original native service")
    need(json.loads(inputs["FINAL_REPORT.json"]["raw"])["status"] == "FAIL_LOCAL_TASK_PREPARATION_OR_SUPERVISION", "preserve original failure")
    result = archive_tree(SOURCE, OUTPUT, q["required_files"], q["expected_absent"])
    authority_readback = []
    for name in sorted(inputs):
        old = inputs[name]
        body, ident = read_small_absolute(old["row"])
        need(body == old["raw"] and ident == old["identity"], "complete final original authority readback")
        authority_readback.append({"name": name, **old["row"], "identity": ident, "whole_bytes_unchanged": True})
    result["authority_full_initial_final_readback"] = authority_readback
    result["request"] = pin(raw)
    result["resources"] = {"cpu_limit_seconds": 60, "alarm_seconds": 90, "address_space_bytes": 1073741824, "elapsed_seconds": time.monotonic() - started, "cpu_seconds": time.process_time() - cpu, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    outfd = directory(OUTPUT)
    try:
        report = create_file(outfd, "REPORT.json", encode(result))
        os.fsync(outfd)
    finally:
        os.close(outfd)
    signal.alarm(0)
    print(json.dumps({"status": result["status"], "report": {"path": OUTPUT + "/REPORT.json", **{k: report[k] for k in ("bytes", "sha256")}}, "source_files": result["source_file_count"], "source_logical_bytes": result["source_logical_bytes"], "unique_members": result["unique_payload_members"], "payload": result["payload"], "pages": result["page_count"], "parts": result["part_count"], "native_qualification": False}, sort_keys=True), flush=True)

if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:
        failure = {"schema": SCHEMA + ".failure", "status": "FAIL_COMPLETE_ARCHIVE", "error_type": type(exc).__name__, "error": str(exc), "traceback": traceback.format_exc(), "native_rerun": False, "native_qualification": False}
        try:
            need(OUTPUT_CREATED_BY_THIS_PROCESS, "failure output only in this process's newly created namespace")
            fd = directory(OUTPUT)
            try:
                create_file(fd, "FAILURE.json", encode(failure))
            finally:
                os.close(fd)
        except BaseException:
            pass
        print(json.dumps(failure, sort_keys=True), file=sys.stderr, flush=True)
        sys.exit(1)
