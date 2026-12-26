"""Retain complete present reference-only originals without executing a reader.

The tar.gz is the full raw-byte carrier, including complete wheel/snapshot and
all available original reference files and streams. The console record is only
a bounded index receipt and explicitly does not stand for those original bytes.
This source candidate has not downloaded, executed, or restored any evidence.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import tarfile
import time
import types

PREFIX = "continuation/nll252_fixed_reference_only_v1/"
CONTRACT = {
  "path": "continuation/nll252_fixed_reference_only_v1/contract.py",
  "blob_sha": "1a4caa8b38b2f02cf2742941b90f096809d4529e",
  "bytes": 14780,
  "sha256": "5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"
}
CHUNK = 1048576
CONSOLE_BYTES = 2097152

def need(value, message):
    if not value:
        raise ValueError("fixed reference retention: " + message)

def regular(path):
    p = Path(path)
    need(p.is_absolute() and p.resolve(strict=True) == p and not p.is_symlink(), "canonical original file")
    before = p.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary original file")
    return before

def stable(before, after):
    fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need(tuple(getattr(before,k) for k in fields) == tuple(getattr(after,k) for k in fields),
         "whole original entity unchanged while copied or hashed")

def fingerprint(path):
    path = Path(path); before = regular(path)
    sha = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(before.st_size).encode("ascii") + b"\0")
    size = 0
    with path.open("rb") as stream:
        while True:
            raw = stream.read(CHUNK)
            if not raw: break
            sha.update(raw); git.update(raw); size += len(raw)
    stable(before, path.lstat())
    need(size == before.st_size, "whole original bytes read")
    return dict(path=str(path), blob_sha=git.hexdigest(), bytes=size, sha256=sha.hexdigest(),
                mode=stat.S_IMODE(before.st_mode), device=before.st_dev, inode=before.st_ino,
                uid=before.st_uid, gid=before.st_gid)

def physical_files(root, exclude_environment=False):
    root = Path(root)
    if not root.exists(): return []
    need(root.is_dir() and not root.is_symlink() and root.resolve(strict=True) == root,
         "canonical ordinary retained root")
    result = []
    for directory, dirs, files in os.walk(root, topdown=True, followlinks=False):
        parent = Path(directory)
        if exclude_environment and parent == root:
            dirs[:] = [n for n in dirs if n != "environment"]
        for name in dirs:
            p = parent / name
            need(not p.is_symlink() and p.is_dir(), "no linked directory in retained originals")
        for name in files:
            p = parent / name
            regular(p); result.append(p)
    return sorted(result)

class CheckedStream:
    def __init__(self, stream, expected):
        self.stream, self.expected = stream, expected
        self.size = 0
        self.sha = hashlib.sha256()
        self.git = hashlib.sha1(b"blob " + str(expected["bytes"]).encode("ascii") + b"\0")
    def read(self, size=-1):
        raw = self.stream.read(size)
        self.size += len(raw); self.sha.update(raw); self.git.update(raw)
        return raw
    def finish(self):
        need(self.size == self.expected["bytes"] and self.sha.hexdigest() == self.expected["sha256"]
             and self.git.hexdigest() == self.expected["blob_sha"], "complete archive member equals original bytes")

def add_member(archive, path, name, fact):
    before = regular(path)
    need((before.st_dev, before.st_ino, before.st_size, stat.S_IMODE(before.st_mode), before.st_uid, before.st_gid)
         == (fact["device"], fact["inode"], fact["bytes"], fact["mode"], fact["uid"], fact["gid"]),
         "the complete byte and physical-mode source is unchanged before archiving")
    info = tarfile.TarInfo(name)
    info.size = fact["bytes"]; info.mode = fact["mode"]
    info.uid = fact["uid"]; info.gid = fact["gid"]; info.mtime = 0
    with path.open("rb") as original:
        stream = CheckedStream(original, fact)
        archive.addfile(info, stream); stream.finish()
    stable(before, path.lstat())

def validate_archive(path, records, index_raw):
    expected = {record["member"]: record for record in records}
    expected["INDEX.json"] = dict(blob_sha=hashlib.sha1(b"blob "+str(len(index_raw)).encode("ascii")+b"\0"+index_raw).hexdigest(),
                                bytes=len(index_raw), sha256=hashlib.sha256(index_raw).hexdigest(), mode=0o600)
    seen = set()
    with Path(path).open("rb") as compressed:
        with gzip.GzipFile(fileobj=compressed, mode="rb") as zipped:
            with tarfile.open(fileobj=zipped, mode="r|") as archive:
                for info in archive:
                    need(info.name in expected and info.name not in seen and info.isfile()
                         and not info.issym() and not info.islnk(), "exact ordinary archive member roster")
                    value = expected[info.name]
                    need(info.size == value["bytes"] and info.mode == value["mode"], "whole original member size and mode")
                    source = archive.extractfile(info)
                    need(source is not None, "member body exists")
                    checked = CheckedStream(source, value)
                    while checked.read(CHUNK): pass
                    checked.finish(); seen.add(info.name)
            # Drain through the actual gzip trailer/CRC and physical EOF, even
            # though the tar member iterator can stop at its zero end marker.
            while zipped.read(CHUNK): pass
        need(compressed.read(1) == b"", "complete compressed carrier EOF")
    need(seen == set(expected), "all original members and full index physically in archive")

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--retention", required=True, type=Path)
    args = parser.parse_args()
    started = time.monotonic()
    def alarm(signum, frame):
        raise TimeoutError("fixed reference full original retention exceeded 210 seconds")
    need(signal.getitimer(signal.ITIMER_REAL) == (0.0,0.0), "no inherited timeout")
    prior = signal.getsignal(signal.SIGALRM); signal.signal(signal.SIGALRM, alarm)
    # The new task's 270-second emission+retention allocation is split into
    # 210 seconds here and one 60-second upload-artifact step; it is not enlarged.
    signal.setitimer(signal.ITIMER_REAL, 210)
    try:
        repo = args.repository.resolve(strict=True)
        need(args.repository == repo and Path.cwd().resolve(strict=True) == repo, "actual repository cwd")
        contract_raw = (repo / CONTRACT["path"]).read_bytes()
        need(len(contract_raw) == CONTRACT["bytes"] and hashlib.sha256(contract_raw).hexdigest() == CONTRACT["sha256"],
             "complete fixed contract")
        K = types.ModuleType("nll252_reference_retention_contract"); K.__file__ = str(repo / CONTRACT["path"])
        exec(compile(contract_raw, K.__file__, "exec", dont_inherit=True, optimize=0), K.__dict__)
        K.complete(repo / CONTRACT["path"], {k:CONTRACT[k] for k in ("blob_sha","bytes","sha256")})
        input_raw, input_fact = K.complete(args.input)
        need(input_fact["sha256"] == args.input_sha256, "whole immutable retention input")
        I = json.loads(input_raw)
        need(I["schema"] == "heptatorch.nll252.fixed-reference-only.input.v1"
             and I["reference_only"] is True and I["native_qualification"] is False
             and I["retention"]["path"] == PREFIX+"retain.py"
             and I["bounds"]["emission_and_retention_seconds"] == 270
             and I["bounds"]["full_payload_console_limit_bytes"] == CONSOLE_BYTES,
             "explicit source-only full retention task and original console bound")
        K.complete(repo / I["retention"]["path"], {k:I["retention"][k] for k in ("blob_sha","bytes","sha256")})
        output, retained = args.output, args.retention
        need(output.is_absolute() and output.resolve() == output
             and retained.is_absolute() and retained.resolve() == retained
             and not retained.is_relative_to(output) and not output.is_relative_to(retained),
             "independent original-output and archive destinations")
        retained.mkdir(parents=True, exist_ok=False)
        selected = [(args.input, "package/input.json")]
        for pin in I["files"]:
            K.complete(repo / pin["path"], {k:pin[k] for k in ("blob_sha","bytes","sha256")})
            selected.append((repo / pin["path"], "source/"+pin["path"]))
        for path in physical_files(output, exclude_environment=True):
            selected.append((path, "runtime/"+path.relative_to(output).as_posix()))
        for relative in ("pytorch-install.json","pytorch-reference-support-install.json","pytorch-reference-wheel.whl"):
            path = repo / "build" / relative
            if path.exists(): selected.append((path, "installation/"+relative))
        for path in physical_files(repo / "build/pytorch-reference-installed"):
            selected.append((path, "installation/pytorch-reference-installed/"
                             +path.relative_to(repo / "build/pytorch-reference-installed").as_posix()))
        records = []
        for path, member in selected:
            need(not member.startswith("/") and ".." not in PurePosixPath(member).parts, "fixed relative raw member")
            records.append(dict(member=member, **fingerprint(path)))
        need(len(records) == len({r["member"] for r in records}), "unique complete original carrier names")
        required = ["runtime/READBACK.json","runtime/reference/REFERENCE.json","runtime/reference/worker/REPORT.json",
                    "installation/pytorch-install.json","installation/pytorch-reference-support-install.json",
                    "installation/pytorch-reference-wheel.whl"]
        present = {r["member"] for r in records}; missing = [n for n in required if n not in present]
        readback_status = None
        if "runtime/READBACK.json" in present:
            readback_raw, _ = K.complete(output / "READBACK.json")
            readback = json.loads(readback_raw)
            need(readback["schema"] == K.READBACK_SCHEMA and readback["native_qualification"] is False
                 and readback["numerical_comparison_performed"] is False, "unmodified saved independent reader record")
            readback_status = readback["status"]
        index = dict(schema="heptatorch.nll252.reference-only.complete-retention-index.v1",
            status="RETAINED_ALL_PRESENT_ORIGINAL_BYTES", input=input_fact, files=records,
            file_count=len(records), full_file_bytes=sum(r["bytes"] for r in records),
            required_top_level_missing=missing, saved_independent_reader_status=readback_status,
            original_bytes_reencoded=False, snapshot_modes_preserved=True,
            installed_environment_directory_duplicated=False,
            installed_environment_relation="Actual live entities were checked before/after by original custody; the complete original snapshot, wheel and raw maps/records are retained.",
            console_is_complete_payload=False, native_qualification=False,
            numerical_comparison_performed=False, full_PyTorch_qualification=False)
        index_raw = K.encoded(index)
        index_fact = K.save_raw(retained / "INDEX.json", index_raw)
        archive_path = retained / "reference-originals.tar.gz"
        with archive_path.open("xb") as target:
            with gzip.GzipFile(fileobj=target, mode="wb", mtime=0, compresslevel=1) as zipped:
                with tarfile.open(fileobj=zipped, mode="w|", format=tarfile.PAX_FORMAT) as archive:
                    for (path, member), record in zip(selected, records):
                        add_member(archive, path, member, record)
                    info = tarfile.TarInfo("INDEX.json"); info.size=len(index_raw); info.mode=0o600; info.mtime=0
                    archive.addfile(info, io.BytesIO(index_raw))
            target.flush(); os.fsync(target.fileno())
        validate_archive(archive_path, records, index_raw)
        archive_fact = fingerprint(archive_path)
        complete = not missing and readback_status == "COMPLETE_STOPPED_FIXED_REFERENCE_ORIGINALS_ONLY"
        receipt = dict(schema="heptatorch.nll252.reference-only.retention-receipt.v1",
            status="SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER" if complete else "SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER",
            archive=archive_fact, complete_member_index=index_fact,
            file_count=len(records), full_original_bytes=index["full_file_bytes"],
            required_top_level_missing=missing, saved_independent_reader_status=readback_status,
            entire_archive_readback_verified=True, console_is_complete_payload=False,
            original_qualification_STATUS_reused=False, original_member_bytes_reencoded=False,
            native_qualification=False, numerical_comparison_performed=False, full_PyTorch_qualification=False)
        K.save_json(retained / "RETENTION.json", receipt)
        console = K.encoded(receipt)
        need(len(console) <= CONSOLE_BYTES, "console index receipt fits unchanged 2MiB; no INDEX substitutes for a body")
        need(time.monotonic()-started < 210, "complete retention remains inside allocated sub-budget")
        print(console.decode(), end="", flush=True)
        return 0 if complete else 1
    finally:
        signal.setitimer(signal.ITIMER_REAL,0); signal.signal(signal.SIGALRM,prior)

if __name__ == "__main__":
    raise SystemExit(main())
