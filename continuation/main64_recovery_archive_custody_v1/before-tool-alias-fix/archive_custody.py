#!/usr/bin/env python3
"""Independent retained archive custody. No HIA execution or old restore invocation."""
import argparse
import base64
import contextlib
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import sys
import tarfile
import time

PREFIX = "continuation/main64_recovery_archive_custody_v1"
PROFILE = "main64-retained-archive-custody-v1"
INPUT_SCHEMA = "heptatorch.retained-r46.archive-custody-input.v1"
REPORT_SCHEMA = "heptatorch.retained-r46.archive-backed-custody.v1"
REPORT_STATUS = "PASS_COMPLETE_ARCHIVE_LOGICAL_AND_SELECTED_ORIGINAL_CUSTODY_ONLY"
SAVED_STATUS = "PASS_ARCHIVE_CUSTODY_SAVED_REQUIRING_INDEPENDENT_READ"
READ_STATUS = "PASS_COMPLETE_ARCHIVE_CUSTODY_READBACK"
FILE_LIMIT = 64 << 20
TREE_LIMIT = 1 << 30
CAP_SECONDS = 600
OUTER_RETAINED_SECONDS = 2040
RECOVERY_WORKER_SECONDS = 900
CHUNK = 65536
OUTPUT_RELATIVE = "recovery/recovered/original-restore"
ARCHIVE = "complete-evidence.tar.xz"
MANIFEST = "ORIGINAL_FILES.json"
LEDGER = "ARCHIVE_MEMBERS.json"
SELECTION = "SELECTED_ORIGINAL_FILES.json"
REPORT = "REPORT.json"
FAILURE = "FAILURE.json"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
ORIGINAL_RECOVERY_INPUT = {
    "path": "continuation/retained_r46_hardsigmoid_source_v1/recovery-input.json",
    "blob_sha": "fb88c198b157e29f4fb35192c63645e95b31cae3",
    "bytes": 38984,
    "sha256": "389dd353a2f8abf675005356958030a6fcfb942d46f7aa4205cb2c8be3d5782d"}
ORIGINAL_INDEX = {
    "path": "tools/current_runtime/hardsigmoid_inplace_r46_v1/archives/public/INDEX.json",
    "blob_sha": "60dab6662f5b4ff18c45bee8b78aa432fa8f1b71",
    "bytes": 23483,
    "sha256": "99e4e50b1fad6e7e46094932539e691f5c356aea833b058a44ced7c449f5f458"}
ORIGINAL_RESTORE = {
    "path": "tools/current_runtime/hardsigmoid_inplace_r46_v1/restore.py",
    "blob_sha": "a4991359b3179bc8e7e06586fe253c41afdb2963",
    "bytes": 4899,
    "sha256": "51494bbc7e67f36680cb8528bdde0c8f89b1e791147efd4925821c6baf50beb0"}
EXPECTED_COUNTS = dict(files=5771, raw_bytes=213102862,
                       unique_contents=2708, unique_bytes=136045862)
ORIGINAL_PREFIXES = {
    "source70": "public/public-source-v2/generated/candidate",
    "client14": "public/public-source-v2/generated/client14",
    "toolchain": "public/public-cold-v1/native/toolchain"}
LIMITS = dict(file_bytes=FILE_LIMIT, output_tree_bytes=TREE_LIMIT,
              component_seconds=CAP_SECONDS,
              outer_retained_seconds=OUTER_RETAINED_SECONDS,
              recovery_worker_seconds=RECOVERY_WORKER_SECONDS)

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON number: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=constant)

def identity(raw):
    one = hashlib.sha1()
    one.update(b"blob " + str(len(raw)).encode() + b"\0")
    one.update(raw)
    return dict(blob_sha=one.hexdigest(), bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest())

def pin2(value):
    need(type(value) is dict and type(value.get("bytes")) is int
         and 0 <= value["bytes"] <= FILE_LIMIT
         and type(value.get("sha256")) is str
         and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
         "complete bounded original byte identity")
    return dict(bytes=value["bytes"], sha256=value["sha256"])

def expected(raw_identity, wanted):
    need(raw_identity["bytes"] == wanted["bytes"]
         and raw_identity["sha256"] == wanted["sha256"], "whole bytes/SHA256 identity")
    if wanted.get("blob_sha") is not None:
        need(raw_identity["blob_sha"] == wanted["blob_sha"], "whole Git-content identity")

def safe(name):
    need(type(name) is str and name and "\0" not in name and "\\" not in name,
         "nonempty POSIX member path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and p.parts and "." not in p.parts
         and ".." not in p.parts and str(p) == name, "safe canonical member path")
    return name

def no_links(path):
    path = Path(path)
    need(path.is_absolute() and str(path) == os.path.abspath(path),
         "absolute normalized physical path")
    need(not any(p.is_symlink() for p in (path, *path.parents)),
         "no symlink in physical path")

def physical(st):
    return {name: str(getattr(st, name)) for name in FIELDS}

class Budget:
    def __init__(self):
        self.end = time.monotonic() + CAP_SECONDS
    def check(self):
        need(time.monotonic() <= self.end, "original600-second component budget")

@contextlib.contextmanager
def opened(path, budget):
    path = Path(path)
    no_links(path)
    budget.check()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f:
        before = os.fstat(f.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and before.st_size <= FILE_LIMIT, "bounded regular nlink1 physical file")
        before = physical(before)
        need(before == physical(path.lstat()), "descriptor and path are the same file")
        yield f, before
        budget.check()
        need(before == physical(os.fstat(f.fileno()))
             == physical(path.lstat()), "all nine physical fields unchanged")

def read_file(path, budget, wanted=None):
    with opened(path, budget) as (f, before):
        pieces, total = [], 0
        while True:
            budget.check()
            block = f.read(CHUNK)
            if not block:
                break
            total += len(block)
            need(total <= FILE_LIMIT, "original64MiB single-file limit")
            pieces.append(block)
        raw = b"".join(pieces)
        need(len(raw) == int(before["st_size"]), "complete physical file length")
    ident = identity(raw)
    if wanted is not None:
        expected(ident, wanted)
    return raw, dict(path=str(path), identity=ident, physical=before,
                     git_blob_locator_available=False)

def fact_file(path, budget, wanted=None):
    with opened(path, budget) as (f, before):
        length = int(before["st_size"])
        one = hashlib.sha1(b"blob " + str(length).encode() + b"\0")
        two, total = hashlib.sha256(), 0
        while True:
            budget.check()
            block = f.read(CHUNK)
            if not block:
                break
            total += len(block)
            need(total <= FILE_LIMIT, "original64MiB single-file limit")
            one.update(block)
            two.update(block)
        need(total == length, "complete physical file length")
    ident = dict(blob_sha=one.hexdigest(), bytes=total, sha256=two.hexdigest())
    if wanted is not None:
        expected(ident, wanted)
    return dict(path=str(path), identity=ident, physical=before,
                git_blob_locator_available=False)

def write_new(path, raw, budget, mode=0o600):
    need(len(raw) <= FILE_LIMIT, "original64MiB single-file limit before write")
    path = Path(path)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    no_links(path.parent)
    budget.check()
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                           mode), "wb") as f:
        need(f.write(raw) == len(raw), "whole exclusive write")
        f.flush()
        os.fchmod(f.fileno(), mode)
        os.fsync(f.fileno())
    return fact_file(path, budget, identity(raw))

def inventory(root, budget):
    no_links(root)
    need(root.is_dir(), "physical component root")
    names, total = [], 0
    for directory, ds, fs in os.walk(root, followlinks=False):
        budget.check()
        for name in ds:
            path = Path(directory) / name
            need(not path.is_symlink() and path.is_dir(), "real output subdirectory")
        for name in fs:
            path = Path(directory) / name
            no_links(path)
            st = path.lstat()
            need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1
                 and 0 <= st.st_size <= FILE_LIMIT, "all output files regular and bounded")
            total += st.st_size
            need(total <= TREE_LIMIT, "original1GiB component output limit")
            names.append(path.relative_to(root).as_posix())
    return sorted(names), total

class _XZChunks:
    """Single or concatenated complete XZ streams, with legal4-byte stream padding."""
    def __init__(self, file, budget):
        self.file, self.budget = file, budget
        self.compressed_bytes = 0
        self.decoded_bytes = 0
        self.check_types = []
        self.compressed_one = None
        self.compressed_two = hashlib.sha256()
    def chunks(self):
        pending, source_eof, decoder, padding = b"", False, None, 0
        streams = 0
        while True:
            self.budget.check()
            if decoder is None:
                while True:
                    while pending.startswith(b"\0") and streams:
                        pending = pending[1:]
                        padding += 1
                    if pending or source_eof:
                        break
                    block = self.file.read(CHUNK)
                    if not block:
                        source_eof = True
                    else:
                        self.compressed_bytes += len(block)
                        self.compressed_two.update(block)
                        self.compressed_one.update(block)
                        pending = block
                if not pending and source_eof:
                    need(streams > 0 and padding % 4 == 0, "complete XZ stream EOF/padding")
                    return
                need(padding % 4 == 0, "XZ padding is a multiple of four")
                padding = 0
                while len(pending) < 6 and not source_eof:
                    block = self.file.read(CHUNK)
                    if not block:
                        source_eof = True
                    else:
                        self.compressed_bytes += len(block)
                        self.compressed_two.update(block)
                        self.compressed_one.update(block)
                        pending += block
                need(pending.startswith(b"\xfd7zXZ\0"), "no unbound compressed tail")
                decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                streams += 1
            if decoder.needs_input:
                if not pending:
                    block = self.file.read(CHUNK)
                    need(block, "complete XZ stream, not truncated")
                    self.compressed_bytes += len(block)
                    self.compressed_two.update(block)
                    self.compressed_one.update(block)
                    pending = block
                data, pending = pending, b""
            else:
                data = b""
            output = decoder.decompress(data, max_length=CHUNK)
            self.decoded_bytes += len(output)
            need(self.decoded_bytes <= TREE_LIMIT, "bounded decoded tar stream")
            if output:
                yield output
            if decoder.eof:
                need(decoder.check >= 0 and lzma.is_check_supported(decoder.check),
                     "actual XZ integrity check supported and completed")
                self.check_types.append(decoder.check)
                pending = decoder.unused_data + pending
                decoder = None

class _ForwardTar(io.RawIOBase):
    """Bounded forward-only file interface: tarfile performs its original header checks."""
    def __init__(self, chunks, budget):
        super().__init__()
        self.generator = iter(chunks)
        self.budget = budget
        self.buffer = b""
        self.position = 0
        self.eof = False
    def readable(self):
        return True
    def seekable(self):
        return True
    def tell(self):
        return self.position
    def readinto(self, target):
        raw = self.read(len(target))
        target[:len(raw)] = raw
        return len(raw)
    def read(self, size=-1):
        need(type(size) is int and 0 <= size <= FILE_LIMIT, "bounded tar read")
        while len(self.buffer) < size and not self.eof:
            self.budget.check()
            try:
                self.buffer += next(self.generator)
            except StopIteration:
                self.eof = True
        result, self.buffer = self.buffer[:size], self.buffer[size:]
        self.position += len(result)
        return result
    def seek(self, offset, whence=0):
        need(whence == 0 and type(offset) is int and offset >= self.position,
             "only forward tar seeking")
        while self.position < offset:
            block = self.read(min(CHUNK, offset - self.position))
            need(block and not any(block), "all skipped tar padding bytes are zero")
        return self.position
    def finish(self):
        count = 0
        while True:
            block = self.read(CHUNK)
            if not block:
                break
            need(not any(block), "only complete zero tar end padding after final member")
            count += len(block)
        need(count >= 512, "second complete tar EOF block")
        return count


def complete_roots(files, expected_group):
    need(type(expected_group) is dict and expected_group, "nonempty expected source group")
    anchor = sorted(expected_group)[0]
    roots = []
    for rel, row in files.items():
        if rel.endswith("/" + anchor) and pin2(row) == pin2(expected_group[anchor]):
            root = rel[:-(len(anchor) + 1)]
            actual = {name[len(root) + 1:]: pin2(item) for name, item in files.items()
                      if name.startswith(root + "/")}
            if actual == {name: pin2(item) for name, item in expected_group.items()}:
                roots.append(root)
    return sorted(set(roots))

def selected_contract(recovery, manifest_files=None):
    selected = {}
    groups = (("source70", recovery["source70"]),
              ("client14", recovery["hardsigmoid_client14"]))
    for group, expected_group in groups:
        root = ORIGINAL_PREFIXES[group]
        if manifest_files is not None:
            roots = complete_roots(manifest_files, expected_group)
            need(roots and roots[0] == root, "original complete-root lexicographic selection")
        for name, row in expected_group.items():
            rel = safe(root + "/" + safe(name))
            need(rel not in selected, "disjoint selected original paths")
            selected[rel] = dict(group=group, output_name=name, **pin2(row))
    for tool, row in recovery["toolchain"].items():
        name = row["file"]
        rel = safe(ORIGINAL_PREFIXES["toolchain"] + "/" + safe(name))
        if manifest_files is not None:
            matches = sorted(p for p, item in manifest_files.items()
                             if p.endswith("/" + name) and pin2(item) == pin2(row))
            need(matches and matches[0] == rel, "original first complete tool alias")
        need(rel not in selected, "disjoint tool original path")
        selected[rel] = dict(group="toolchain", output_name=name, **pin2(row))
    need(len(selected) == 86 and sum(x["bytes"] for x in selected.values()) == 31367337,
         "exact original selected86 bytes")
    return dict(sorted(selected.items()))

def _manifest_plan(raw, index, selection, production):
    expected(identity(raw), index["manifest"])
    value = decode(raw)
    need(type(value) is dict and type(value.get("files")) is dict
         and type(value.get("contents")) is dict
         and type(value.get("directories")) in (list, dict),
         "original complete manifest structure")
    files, contents = value["files"], value["contents"]
    need(type(value.get("files_count")) is int and type(value.get("total_file_bytes")) is int
         and type(value.get("unique_contents")) is int
         and value["files_count"] == index["files"] == len(files)
         and value["total_file_bytes"] == index["raw_bytes"]
         and value["unique_contents"] == index["unique_contents"] == len(contents),
         "original manifest complete count gates")
    directories = list(value["directories"])
    need(len(directories) == len(set(directories)), "unique original directory paths")
    for rel in directories:
        safe(rel)
    directory_set = set(directories)
    byhash = {}
    for rel, row in files.items():
        safe(rel)
        wanted = pin2(row)
        need(type(row.get("physical")) is dict and all(name in row["physical"] for name in FIELDS),
             "all original nine historical physical fields preserved")
        for name in FIELDS:
            token = row["physical"][name]
            need(type(token) in (int, str) and re.fullmatch(r"-?[0-9]+", str(token)) is not None,
                 "historical physical integer precision")
        mode = int(row["physical"]["st_mode"])
        need(int(row["physical"]["st_size"]) == row["bytes"],
             "original historical file-size metadata")
        need(rel not in directory_set, "no original file/directory collision")
        for parent in PurePosixPath(rel).parents:
            if str(parent) != ".":
                need(str(parent) in directory_set and str(parent) not in files,
                     "all logical ancestor directories are explicit")
        need(wanted["sha256"] in contents
             and contents[wanted["sha256"]] == wanted,
             "original alias points to complete unique content")
        byhash.setdefault(wanted["sha256"], []).append(rel)
    for rel in directories:
        need(rel not in files, "directory is not a logical file")
        for parent in PurePosixPath(rel).parents:
            if str(parent) != ".":
                need(str(parent) in directory_set, "complete original directory hierarchy")
    need(set(byhash) == set(contents)
         and sum(row["bytes"] for row in files.values()) == index["raw_bytes"]
         and sum(pin2(row)["bytes"] for row in contents.values()) == index["unique_bytes"],
         "all logical and unique content totals")
    for sha, row in contents.items():
        need(type(sha) is str and sha == pin2(row)["sha256"], "content key is exact SHA256")
    need(type(selection) is dict and set(selection) <= set(files), "selected original subset")
    for rel, row in selection.items():
        need(pin2(row) == pin2(files[rel]), "selected original full content identity")
    if production is not None:
        need(selection == selected_contract(production, files),
             "complete original selection recomputed from manifest")
    return value, byhash

def _hashers(length):
    return hashlib.sha1(b"blob " + str(length).encode() + b"\0"), hashlib.sha256()

def _hash_identity(pair, length):
    return dict(blob_sha=pair[0].hexdigest(), bytes=length, sha256=pair[1].hexdigest())

def _consume_archive(output, index, selection, budget, writing, production=None):
    """Fully decode current archive on every call; no validation-result cache."""
    selected_facts, logical, members = {}, {}, []
    archive_path = output / ARCHIVE
    manifest_raw = None
    with opened(archive_path, budget) as (archive_file, archive_physical):
        length = int(archive_physical["st_size"])
        need(length == index["archive"]["bytes"], "current archive physical length")
        decoder = _XZChunks(archive_file, budget)
        decoder.compressed_one = hashlib.sha1(b"blob " + str(length).encode() + b"\0")
        forward = _ForwardTar(decoder.chunks(), budget)
        with tarfile.open(fileobj=forward, mode="r:") as tar:
            first = tar.next()
            need(first is not None and first.name == "MANIFEST.json" and first.isfile()
                 and first.mode == 0o600 and first.size == index["manifest"]["bytes"],
                 "original first whole regular manifest member")
            source = tar.extractfile(first)
            need(source is not None, "manifest body stream")
            with source:
                manifest_raw = source.read(FILE_LIMIT + 1)
                need(len(manifest_raw) <= FILE_LIMIT and source.read(1) == b"",
                     "whole bounded manifest EOF")
            forward.seek(first.offset_data + ((first.size + 511) // 512) * 512)
            manifest, byhash = _manifest_plan(manifest_raw, index, selection, production)
            if writing:
                manifest_fact = write_new(output / MANIFEST, manifest_raw, budget)
            else:
                saved_manifest, manifest_fact = read_file(output / MANIFEST, budget, index["manifest"])
                need(saved_manifest == manifest_raw, "physical original manifest equals archive bytes")
            members.append(dict(ordinal=0, name=first.name, bytes=first.size,
                                mode=first.mode, type=first.type.hex(),
                                header_offset=first.offset, data_offset=first.offset_data,
                                identity=identity(manifest_raw)))
            seen = set()
            while True:
                budget.check()
                member = tar.next()
                if member is None:
                    break
                need(member.isfile() and member.mode == 0o600
                     and member.name.startswith("contents/"), "original regular content member")
                sha = member.name[len("contents/"):]
                need(re.fullmatch(r"[0-9a-f]{64}", sha) is not None
                     and sha in manifest["contents"] and sha not in seen
                     and member.size == manifest["contents"][sha]["bytes"],
                     "all unique content names/types/size/no duplicate")
                seen.add(sha)
                aliases = byhash[sha]
                hashers = {rel: _hashers(member.size) for rel in aliases}
                total = 0
                with contextlib.ExitStack() as stack:
                    streams, original_physical = {}, {}
                    for rel in aliases:
                        if rel not in selection:
                            continue
                        path = output / "restored" / rel
                        mode = int(manifest["files"][rel]["physical"]["st_mode"]) & 0o777
                        if writing:
                            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                            no_links(path)
                            f = stack.enter_context(os.fdopen(os.open(
                                path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                mode), "wb"))
                        else:
                            f, before = stack.enter_context(opened(path, budget))
                            need(int(before["st_mode"]) & 0o777 == mode,
                                 "selected original actual mode equals historical mode")
                            original_physical[rel] = before
                        streams[rel] = f
                    source = stack.enter_context(tar.extractfile(member))
                    need(source is not None, "complete original content body")
                    while True:
                        budget.check()
                        block = source.read(CHUNK)
                        if not block:
                            break
                        total += len(block)
                        need(total <= member.size <= FILE_LIMIT, "complete bounded content payload")
                        for pair in hashers.values():
                            pair[0].update(block)
                            pair[1].update(block)
                        for rel, f in streams.items():
                            if writing:
                                need(f.write(block) == len(block), "whole selected original chunk write")
                            else:
                                need(f.read(len(block)) == block,
                                     "selected original bytes equal freshly decoded payload")
                    need(total == member.size, "complete content EOF")
                    for rel, f in streams.items():
                        mode = int(manifest["files"][rel]["physical"]["st_mode"]) & 0o777
                        if writing:
                            f.flush()
                            os.fchmod(f.fileno(), mode)
                            os.fsync(f.fileno())
                        else:
                            need(f.read(1) == b"", "selected original physical EOF")
                forward.seek(member.offset_data + ((member.size + 511) // 512) * 512)
                for rel in aliases:
                    observed = _hash_identity(hashers[rel], total)
                    expected(observed, manifest["files"][rel])
                    record = dict(
                        logical_path=rel, archive_member=member.name,
                        archive_member_ordinal=len(members),
                        observed_complete_identity=observed,
                        immutable_git_blob_locator=None,
                        historical_metadata=manifest["files"][rel],
                        storage=("selected-original-physical-and-archive"
                                 if rel in selection else "archive-logical-only"),
                        original_physical_file_qualification_transferred=False)
                    if rel in selection:
                        current = fact_file(output / "restored" / rel, budget, observed)
                        if not writing:
                            need(current["physical"] == original_physical[rel],
                                 "selected original stable through full reread")
                        selected_facts[rel] = current
                        record["current_selected_physical"] = current
                    logical[rel] = record
                member_identity = _hash_identity(hashers[aliases[0]], total)
                members.append(dict(ordinal=len(members), name=member.name, bytes=member.size,
                                    mode=member.mode, type=member.type.hex(),
                                    header_offset=member.offset, data_offset=member.offset_data,
                                    identity=member_identity, logical_aliases=list(aliases)))
            need(seen == set(manifest["contents"]), "every unique payload actually decoded")
            need(set(logical) == set(manifest["files"]) and set(selected_facts) == set(selection),
                 "every original logical member and every selected original read")
            zero_tail_bytes = forward.finish()
        need(decoder.compressed_bytes == length, "complete physical compressed EOF")
        archive_identity = dict(blob_sha=decoder.compressed_one.hexdigest(),
                                bytes=decoder.compressed_bytes,
                                sha256=decoder.compressed_two.hexdigest())
        expected(archive_identity, index["archive"])
        archive_fact = dict(path=str(archive_path), identity=archive_identity,
                            physical=archive_physical, git_blob_locator_available=False)
    ledger = dict(
        schema="heptatorch.retained-r46.archive-logical-members.v1",
        profile=PROFILE, original_manifest_identity=identity(manifest_raw),
        original_manifest_raw_preserved=True,
        original_directories=manifest["directories"],
        original_member_order=list(manifest["files"]),
        tar_member_order=members,
        logical_members=logical,
        logical_file_count=len(logical), logical_bytes=sum(v["bytes"] for v in manifest["files"].values()),
        unique_payload_count=len(seen), unique_payload_bytes=index["unique_bytes"],
        all_logical_payload_bytes_processed=True,
        selected_original_count=len(selected_facts),
        archive_only_count=len(logical) - len(selected_facts),
        xz_integrity_checks=decoder.check_types,
        decoded_tar_bytes=decoder.decoded_bytes, trailing_zero_bytes=zero_tail_bytes,
        original_5771_independent_physical_contract_satisfied=False,
        selected_output_entities_created_or_verified=False)
    selection_value = dict(schema="heptatorch.retained-r46.selected-original-files.v1",
                           files=dict(sorted(selected_facts.items())),
                           current_physical_count=len(selected_facts),
                           selected_output_entities_created_or_verified=False)
    return archive_fact, manifest_fact, ledger, selection_value

def _exact_paths(output, selection, include_report, budget):
    paths, total = inventory(output, budget)
    expected_paths = {ARCHIVE, MANIFEST, LEDGER, SELECTION}
    expected_paths.update("restored/" + name for name in selection)
    if include_report:
        expected_paths.add(REPORT)
    need(paths == sorted(expected_paths), "exact new physical custody file membership")
    return total

def _report_value(authority, archive_fact, manifest_fact, ledger_fact, selection_fact,
                  ledger, selection_value):
    return dict(
        schema=REPORT_SCHEMA, profile=PROFILE, status=REPORT_STATUS,
        scope="original archive, all logical members, selected-original86 only",
        authority=authority, limits=LIMITS,
        archive=archive_fact, original_manifest=manifest_fact,
        complete_logical_members=ledger_fact, selected_original_files=selection_fact,
        logical_files=ledger["logical_file_count"], logical_bytes=ledger["logical_bytes"],
        unique_payloads=ledger["unique_payload_count"],
        unique_payload_bytes=ledger["unique_payload_bytes"],
        selected_original_files_count=len(selection_value["files"]),
        selected_original_bytes=sum(row["identity"]["bytes"] for row in selection_value["files"].values()),
        archive_only_logical_files=ledger["archive_only_count"],
        all_archive_payloads_fully_decoded=True,
        all_logical_aliases_hashed_from_actual_payload=True,
        complete_original_manifest_raw_preserved=True,
        complete_member_order_and_alias_mapping_retained=True,
        selected_original_bytes_modes_and_nine_physical_fields_verified=True,
        archive_and_all_custody_outputs_inside_same_counted_root=True,
        future_Q_complete_count_root_gate_executed=False,
        original_5771_independent_physical_contract_satisfied=False,
        old_restore_report_status_reused=False,
        selected_output86_created_or_verified=False,
        future_selected_output_worker_connected=False,
        source_recovery_driver_connected=False,
        Q_provider_connected=False,
        HIA_executed=False, native_execution=False, cold_build_executed=False,
        numerical_qualification=False, previous_qualification_transferred=False,
        performance_measurement_available=False,
        report_is_fresh_recomputable_custody_evidence_only=True)

def _save_or_compare(output, authority, index, selection, budget, writing, production=None):
    archive_fact, manifest_fact, ledger, selected = _consume_archive(
        output, index, selection, budget, writing, production)
    if writing:
        ledger_fact = write_new(output / LEDGER, encode(ledger), budget)
        selection_fact = write_new(output / SELECTION, encode(selected), budget)
    else:
        ledger_raw, ledger_fact = read_file(output / LEDGER, budget)
        selection_raw, selection_fact = read_file(output / SELECTION, budget)
        need(ledger_raw == encode(ledger), "independent full logical ledger equality")
        need(selection_raw == encode(selected), "independent selected-original full equality")
    value = _report_value(authority, archive_fact, manifest_fact, ledger_fact,
                          selection_fact, ledger, selected)
    if writing:
        _exact_paths(output, selection, False, budget)
        report_fact = write_new(output / REPORT, encode(value), budget)
    else:
        report_raw, report_fact = read_file(output / REPORT, budget)
        need(report_raw == encode(value), "independent exact complete report recomputation")
    total = _exact_paths(output, selection, True, budget)
    # Last full current-byte pass is independent of the observations made while decoding.
    for fact in (archive_fact, manifest_fact, ledger_fact, selection_fact,
                 *selected["files"].values(), report_fact):
        need(fact_file(Path(fact["path"]), budget, fact["identity"]) == fact,
             "all complete current custody files unchanged at final reread")
    need(_exact_paths(output, selection, True, budget) == total,
         "stable exact output inventory and total bytes")
    return dict(
        status=SAVED_STATUS if writing else READ_STATUS, profile=PROFILE,
        report=dict(fact=report_fact, value=value),
        independent_read_completed=not writing,
        independent_read_required=writing,
        output_tree_bytes=total, custody_output=str(output),
        selected_output86_created_or_verified=False,
        original5771_physical_file_contract_claimed=False,
        SOURCE_or_native_or_numerical_qualification=False)

def _assemble_archive(output, retained, recovery, index, budget):
    path = output / ARCHIVE
    sha, size = hashlib.sha256(), 0
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                           0o600), "wb") as f:
        for row in index["parts"]:
            budget.check()
            encoded, _ = read_file(retained / recovery["retained_prefix"] / safe(row["file"]),
                                   budget, row["encoded"])
            raw = base64.b64decode(encoded, validate=True)
            expected(identity(raw), row["raw"])
            size += len(raw)
            need(size <= FILE_LIMIT, "same64MiB physical archive bound")
            need(f.write(raw) == len(raw), "complete ordered archive part write")
            sha.update(raw)
        f.flush()
        os.fchmod(f.fileno(), 0o600)
        os.fsync(f.fileno())
    need(dict(bytes=size, sha256=sha.hexdigest()) == index["archive"],
         "whole original compressed archive identity")
    return fact_file(path, budget, index["archive"])

def bind(repository, retained_root, count_root, input_path, input_sha256, budget):
    repository, retained_root, count_root = (
        Path(item).absolute() for item in (repository, retained_root, count_root))
    for root in (repository, retained_root, count_root):
        no_links(root)
        need(root.is_dir(), "existing real repository/retained/count roots")
    need(len({repository, retained_root, count_root}) == 3
         and not any(a in b.parents for a in (repository, retained_root, count_root)
                     for b in (repository, retained_root, count_root) if a != b),
         "disjoint repository, retained checkout, and counted output root")
    input_path = Path(input_path).absolute()
    need(input_path == repository / PREFIX / "input.json",
         "explicit production component input path")
    raw, input_fact = read_file(input_path, budget)
    need(type(input_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", input_sha256)
         and identity(raw)["sha256"] == input_sha256, "caller-bound complete input")
    I = decode(raw)
    need(raw == encode(I) and I["schema"] == INPUT_SCHEMA and I["profile"] == PROFILE
         and I["limits"] == LIMITS and I["output_relative"] == OUTPUT_RELATIVE,
         "new explicit production custody schema, canonical input and original limits")
    need(I["original_recovery_input"] == ORIGINAL_RECOVERY_INPUT
         and I["original_index"] == ORIGINAL_INDEX and I["original_restore"] == ORIGINAL_RESTORE,
         "fixed original authorities, never an alternate fixture")
    need(I["expected_counts"] == EXPECTED_COUNTS
         and I["selected_output86_created_or_verified"] is False,
         "fixed5771/2708 production scope")
    need(I["program"]["path"] == PREFIX + "/archive_custody.py"
         and Path(__file__).absolute() == repository / I["program"]["path"],
         "complete actual component program")
    program_raw, program_fact = read_file(Path(__file__).absolute(), budget, I["program"])
    original_raw, original_fact = read_file(
        repository / ORIGINAL_RECOVERY_INPUT["path"], budget, ORIGINAL_RECOVERY_INPUT)
    recovery = decode(original_raw)
    need(I["retained_commit"] == recovery["retained_commit"]
         and I["retained_files"] == recovery["retained_files"]
         and I["fixed_selected_original"] == selected_contract(recovery)
         and I["runtime_files"] == sorted([I["program"], ORIGINAL_RECOVERY_INPUT],
                                         key=lambda row: row["path"]),
         "complete production runtime and retained file authority")
    need(recovery["fixed"]["index"] == ORIGINAL_INDEX
         and recovery["fixed"]["restore"] == ORIGINAL_RESTORE
         and recovery["complete_original_files"] == EXPECTED_COUNTS["files"]
         and recovery["complete_original_file_bytes"] == EXPECTED_COUNTS["raw_bytes"]
         and recovery["complete_unique_contents"] == EXPECTED_COUNTS["unique_contents"]
         and recovery["complete_unique_content_bytes"] == EXPECTED_COUNTS["unique_bytes"]
         and recovery["retained_restore_timeout_seconds"] == CAP_SECONDS
         and recovery["source_recovery_parent_timeout_seconds"] == RECOVERY_WORKER_SECONDS,
         "same original archive population and component/worker budgets")
    head_raw, head_fact = read_file(retained_root / ".git" / "HEAD", budget)
    need(head_raw == (recovery["retained_commit"] + "\n").encode(),
         "exact original detached retained checkout")
    retained_facts = {}
    need(len(recovery["retained_files"]) == 68, "all original retained68 files")
    for row in recovery["retained_files"]:
        rel = safe(row["path"])
        need(rel not in retained_facts, "unique retained file path")
        retained_facts[rel] = fact_file(retained_root / rel, budget, row)
    index_raw, index_fact = read_file(retained_root / ORIGINAL_INDEX["path"], budget, ORIGINAL_INDEX)
    index = decode(index_raw)
    need(index["schema"] == "heptatorch.complete-evidence-archive-index.r46.v1"
         and {name: index[name] for name in EXPECTED_COUNTS} == EXPECTED_COUNTS
         and index["archive"] == recovery["archive"]
         and index["manifest"] == recovery["manifest"]
         and len(index["parts"]) == 65, "fixed original complete archive index")
    part_paths = [recovery["retained_prefix"] + safe(row["file"]) for row in index["parts"]]
    need(len(part_paths) == len(set(part_paths))
         and set(part_paths) | {ORIGINAL_INDEX["path"], ORIGINAL_RESTORE["path"],
                               recovery["fixed"]["contract"]["path"]} == set(retained_facts),
         "65 ordered parts and three original controls are all retained68")
    for row, path in zip(index["parts"], part_paths):
        expected(retained_facts[path]["identity"], row["encoded"])
    need(sum(row["raw"]["bytes"] for row in index["parts"]) == index["archive"]["bytes"],
         "all ordered archive parts accounted")
    output = count_root / OUTPUT_RELATIVE
    no_links(output)
    authority = dict(
        component_input=input_fact, component_program=program_fact,
        original_recovery_input=original_fact, original_index=index_fact,
        retained_checkout_head=head_fact,
        retained_files=dict(sorted(retained_facts.items())),
        retained_restore_source_verified_but_not_executed=True,
        count_root=str(count_root), custody_output=str(output),
        original_population=dict(EXPECTED_COUNTS),
        selected_original_plan=I["fixed_selected_original"])
    return dict(input=I, recovery=recovery, index=index,
                selection=I["fixed_selected_original"], output=output,
                retained_root=retained_root, authority=authority)

def _recheck_authority(authority, budget):
    facts = [authority["component_input"], authority["component_program"],
             authority["original_recovery_input"], authority["original_index"],
             authority["retained_checkout_head"], *authority["retained_files"].values()]
    for item in facts:
        need(fact_file(Path(item["path"]), budget, item["identity"]) == item,
             "all bound inputs complete bytes and nine physical fields unchanged")

def run(repository, retained_root, count_root, input_path, input_sha256):
    budget = Budget()
    B = bind(repository, retained_root, count_root, input_path, input_sha256, budget)
    output = B["output"]
    need(not output.exists(), "fresh archive custody output")
    output.mkdir(parents=True, mode=0o700)
    no_links(output)
    _assemble_archive(output, B["retained_root"], B["recovery"], B["index"], budget)
    result = _save_or_compare(output, B["authority"], B["index"], B["selection"],
                              budget, True, B["recovery"])
    _recheck_authority(B["authority"], budget)
    budget.check()
    return result

def read(repository, retained_root, count_root, input_path, input_sha256):
    budget = Budget()
    B = bind(repository, retained_root, count_root, input_path, input_sha256, budget)
    need(B["output"].is_dir(), "existing custody output for independent read")
    result = _save_or_compare(B["output"], B["authority"], B["index"], B["selection"],
                              budget, False, B["recovery"])
    _recheck_authority(B["authority"], budget)
    budget.check()
    return result

def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("mode", choices=("run", "read"))
    ap.add_argument("--repository", required=True)
    ap.add_argument("--retained-root", required=True)
    ap.add_argument("--count-root", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--input-sha256", required=True)
    args = ap.parse_args(argv)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "original isolated no-site no-bytecode interpreter contract")
    need(signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0), "no inherited alarm to replace")
    old_handler = signal.getsignal(signal.SIGALRM)
    def timeout(signum, frame):
        raise TimeoutError("archive custody original600-second component limit")
    try:
        signal.signal(signal.SIGALRM, timeout)
        signal.setitimer(signal.ITIMER_REAL, CAP_SECONDS)
        result = (run if args.mode == "run" else read)(
            args.repository, args.retained_root, args.count_root, args.input, args.input_sha256)
        packet = dict(status=result["status"], profile=result["profile"],
                      report=result["report"]["fact"],
                      independent_read_completed=result["independent_read_completed"],
                      independent_read_required=result["independent_read_required"],
                      selected_output86_created_or_verified=False,
                      output_tree_bytes=result["output_tree_bytes"])
        raw = encode(packet)
        need(len(raw) <= 2 << 20, "original2MiB console bound")
        sys.stdout.buffer.write(raw)
        sys.stdout.buffer.flush()
    except Exception as exc:
        # No fabricated old restore PASS, no INDEX substitution, no evidence deletion.
        packet = dict(status="FAIL_ARCHIVE_CUSTODY", profile=PROFILE,
                      error_type=type(exc).__name__, error=str(exc)[:4096],
                      selected_output86_created_or_verified=False)
        raw = encode(packet)
        need(len(raw) <= 2 << 20, "original2MiB failure console bound")
        sys.stderr.buffer.write(raw)
        sys.stderr.buffer.flush()
        raise SystemExit(1)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)

if __name__ == "__main__":
    main()
