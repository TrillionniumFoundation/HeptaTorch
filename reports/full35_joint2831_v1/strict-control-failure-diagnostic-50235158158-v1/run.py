#!/usr/bin/env python3
"""Read an existing failed-run artifact; never execute its contents."""
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import time
import traceback
import zipfile

ROOT = Path(os.environ["DIAGNOSTIC_OUTPUT"]).absolute()
ARTIFACT_ID = 17200865572
ARCHIVE_BYTES = 3555682195
ARCHIVE_SHA = "d474aaeeb96413c8c4f0b83eb78ba96dfb0daa97c7ba00119ce77889d1b06815"
STEM = "complete-controller-reference-and-F64.tar.gz"
INNER_SHA = "9b99699921e62a2f5cdfb74a5acad9515c432e92c711e1996a4e7e7ae5e346fb"
INNER_BYTES = 3076433000
MANIFEST_SHA = "f149d1e2eb02eb9d89a3aa844b28e99db55382c18ab2c2d659e83a14b444a5fb"
EXACT = {
    "report.json",
    "original-F64/report.json",
    "original-F64-argv.json",
    "complete-full35-inputs/candidate/tools/current_runtime/successor_admission/run-config.json",
    "complete-full35-inputs/candidate/tools/current_runtime/successor_admission/derivations.json",
    "complete-full35-inputs/candidate/tools/current_runtime/successor_admission/actual-profile.json",
}
PREFIXES = (
    "stages/06-original-F64-under-fixed-V5-ancestor/",
    "original-F64/strict-two-control-reference/",
    "original-F64/strict-two-controls/",
    "complete-full35-inputs/candidate/tests/f64_half_controls/",
)
CHUNK = 1024 * 1024

def need(value, message):
    if not value:
        raise ValueError(message)

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())

def safe_name(name):
    value = PurePosixPath(name)
    need(not value.is_absolute() and ".." not in value.parts and "\x00" not in name, "safe original member path")
    return name

def selected(name):
    return name in EXACT or any(name.startswith(prefix) for prefix in PREFIXES)

class FullRead:
    def __init__(self, stream):
        self.stream = stream
        self.h = hashlib.sha256()
        self.n = 0
    def read(self, size=-1):
        raw = self.stream.read(size)
        self.h.update(raw)
        self.n += len(raw)
        return raw

def main():
    need(not ROOT.exists(), "fresh independent diagnostic result")
    need(shutil.disk_usage(ROOT.parent).free >= ARCHIVE_BYTES + 20 * 1024 ** 3, "20 GiB free floor after complete original ZIP")
    ROOT.mkdir()
    producer = globals().get("_transport_source")
    if producer is not None:
        (ROOT / "download_and_extract.py").write_text(producer)
    report = dict(schema="heptatorch.joint50235158158.read-existing-failure.v1",
        status="RUNNING", artifact_id=ARTIFACT_ID, original_run_id=50235158158,
        original_native_or_Torch_reexecution=False, original_sources_modified=False,
        credential_values_read=False, archive_uri_or_credentials_logged=False,
        diagnostic_execution_run_id=os.environ.get("GITHUB_RUN_ID"),
        diagnostic_execution_run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),
        diagnostic_execution_commit=os.environ.get("GITHUB_SHA"))
    start = time.monotonic()
    try:
        gh = shutil.which("gh")
        need(gh is not None, "existing authenticated gh required")
        archive = ROOT / "HeptaTorch_Joint50235158158_CompleteFailure_Original.zip"
        stderr = ROOT / "download.stderr"
        argv = [gh, "api", "repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/" + str(ARTIFACT_ID) + "/zip"]
        save(ROOT / "download.request.json", dict(argv=argv, timeout_seconds=900))
        with archive.open("xb") as output, stderr.open("xb") as errors:
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output, stderr=errors)
            try:
                code = p.wait(timeout=900)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
                raise
        receipt = dict(argv=argv, pid=p.pid, exit_code=code, elapsed_seconds=time.monotonic()-start,
            stdout=dict(path=str(archive), bytes=archive.stat().st_size, sha256=digest(archive)),
            stderr=dict(path=str(stderr), bytes=stderr.stat().st_size, sha256=digest(stderr)),
            stdout_EOF=True, stderr_EOF=True)
        save(ROOT / "download.receipt.json", receipt)
        need(code == 0 and receipt["stdout"]["bytes"] == ARCHIVE_BYTES
            and receipt["stdout"]["sha256"] == ARCHIVE_SHA, "entire fixed artifact ZIP size and SHA256")
        zip_rows = {}
        chosen = {}
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                name = safe_name(info.filename)
                need(name not in zip_rows, "unique original ZIP member")
                h = hashlib.sha256(); n = 0
                with z.open(info) as stream:
                    while True:
                        block = stream.read(CHUNK)
                        if not block: break
                        h.update(block); n += len(block)
                need(n == info.file_size, "full original ZIP member CRC/EOF/size")
                zip_rows[name] = dict(bytes=n, sha256=h.hexdigest(), crc32=format(info.CRC, "08x"),
                    mode=(info.external_attr >> 16) & 0o7777, is_directory=info.is_dir())
            save(ROOT / "zip-members-full-readback.json", zip_rows)
            def unique_basename(base):
                values = [name for name in zip_rows if PurePosixPath(name).name == base]
                need(len(values) == 1, "exact unique original archive member: " + base)
                return values[0]
            inner_name = unique_basename(STEM)
            manifest_name = unique_basename(STEM + ".manifest.jsonl.gz")
            need(zip_rows[inner_name]["bytes"] == INNER_BYTES
                 and zip_rows[inner_name]["sha256"] == INNER_SHA
                 and zip_rows[manifest_name]["sha256"] == MANIFEST_SHA,
                 "fixed original controller archive and its complete manifest")
            manifest_raw = gzip.decompress(z.read(manifest_name))
            need(len(manifest_raw) <= 64 * CHUNK, "bounded complete original manifest")
            original = {}
            for line in manifest_raw.splitlines():
                row = json.loads(line)
                name = safe_name(row.pop("path"))
                need(name not in original, "unique original manifest entry")
                original[name] = row
            (ROOT / "original-controller-manifest.jsonl").write_bytes(manifest_raw)
            observed = {}
            total_selected = 0
            with z.open(inner_name) as zipped, gzip.GzipFile(fileobj=zipped) as uncompressed:
                whole_tar = FullRead(uncompressed)
                with tarfile.open(fileobj=whole_tar, mode="r|") as t:
                    for member in t:
                        name = safe_name(member.name)
                        need(name in original and name not in observed, "whole original TAR population")
                        row = dict(mode=member.mode)
                        if member.isfile():
                            h = hashlib.sha256(); n = 0
                            keep = selected(name)
                            target = None
                            if keep:
                                need(member.size <= 64 * CHUNK and total_selected + member.size <= 256 * CHUNK,
                                    "complete selected diagnostic bytes fit declared bound")
                                target = ROOT / "selected" / name
                                target.parent.mkdir(parents=True, exist_ok=True)
                                target = target.open("xb")
                            try:
                                with t.extractfile(member) as stream:
                                    while True:
                                        block = stream.read(CHUNK)
                                        if not block: break
                                        n += len(block); h.update(block)
                                        if target is not None: target.write(block)
                            finally:
                                if target is not None:
                                    target.flush(); os.fsync(target.fileno()); target.close()
                            need(n == member.size, "every original regular member fully read")
                            row.update(type="file", bytes=n, sha256=h.hexdigest())
                            if keep:
                                dest = ROOT / "selected" / name
                                os.chmod(dest, member.mode)
                                need(dest.stat().st_size == n and digest(dest) == h.hexdigest(),
                                    "selected original bytes independently read back")
                                chosen[name] = row
                                total_selected += n
                        elif member.isdir():
                            row.update(type="directory")
                        elif member.issym():
                            row.update(type="symlink", target=member.linkname)
                        else:
                            raise ValueError("unexpected original TAR member type: " + name)
                        need(row == original[name], "complete original member hash/mode/type: " + name)
                        observed[name] = row
                while whole_tar.read(CHUNK):
                    pass
                report["whole_tar"] = dict(bytes=whole_tar.n, sha256=whole_tar.h.hexdigest(),
                    full_gzip_CRC_and_EOF=True)
            need(observed == original, "all complete controller original entries verified")
            need("report.json" in chosen and
                 "original-F64/report.json" in chosen and
                 "original-F64/strict-two-control-reference/runner.stderr" in chosen and
                 "original-F64/strict-two-control-reference/runner.stdout" in chosen and
                 "stages/06-original-F64-under-fixed-V5-ancestor/runner.json" in chosen and
                 "stages/06-original-F64-under-fixed-V5-ancestor/request.json" in chosen,
                 "all original failure process artifacts")
            report.update(status="PASS_COMPLETE_ORIGINAL_ZIP_AND_CONTROLLER_TAR_WITH_SELECTED_FAILURE_BYTES",
                zip=dict(path=str(archive), bytes=ARCHIVE_BYTES, sha256=ARCHIVE_SHA),
                zip_members=len(zip_rows), controller_members=len(observed),
                controller_regular_files=sum(row["type"] == "file" for row in observed.values()),
                selected=chosen, selected_bytes=total_selected, total_elapsed_seconds=time.monotonic()-start,
                numerical_qualification_added=False)
            save(ROOT / "selected-files-manifest.json", chosen)
            with zipfile.ZipFile(ROOT / "Selected_Joint50235158158_Failure_Originals.zip", "x",
                                 compression=zipfile.ZIP_DEFLATED, compresslevel=9) as small:
                for name in sorted(chosen):
                    small.write(ROOT / "selected" / name, "selected/" + name)
                small.write(ROOT / "selected-files-manifest.json", "selected-files-manifest.json")
                small.write(ROOT / "download.receipt.json", "download.receipt.json")
                small.write(ROOT / "zip-members-full-readback.json", "zip-members-full-readback.json")
            report["selected_zip"] = dict(path=str(ROOT / "Selected_Joint50235158158_Failure_Originals.zip"),
                bytes=(ROOT / "Selected_Joint50235158158_Failure_Originals.zip").stat().st_size,
                sha256=digest(ROOT / "Selected_Joint50235158158_Failure_Originals.zip"))
            err = (ROOT / "selected/original-F64/strict-two-control-reference/runner.stderr").read_text()
            need(len(err.encode()) <= 256 * 1024, "original failure stderr remains bounded for stdout")
            print(json.dumps(dict(status=report["status"], selected_zip=report["selected_zip"],
                selected_bytes=total_selected, original_strict_control_stderr=err), sort_keys=True), flush=True)
    except BaseException:
        report["status"] = "FAIL_DIAGNOSTIC_TRANSPORT_OR_FULL_READBACK"
        report["error"] = traceback.format_exc()
        raise
    finally:
        save(ROOT / "report.json", report)

if __name__ == "__main__":
    main()
