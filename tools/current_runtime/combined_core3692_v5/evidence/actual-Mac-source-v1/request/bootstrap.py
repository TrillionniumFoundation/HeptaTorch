#!/usr/bin/env python3
"""Recover the exact shared source and run only the complete3692 Python source gate."""
import concurrent.futures
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import tarfile
import time
import urllib.request

ROOT = Path("/private/tmp/HeptaTorch-combined-core3692-source-Mac-v1")
SOURCE_REF = "99fa9186649799fb9c75cc3a929d4bbf2754e72f"
SOURCE_PREFIX = "tools/current_runtime/combined_core3692_v5"
ARCHIVE_REF = "6e94df382d445eabd55f434b248c2cfbd5b96aee"
ARCHIVE_PREFIX = "reports/weighted_ce_rmsprop_saved_geometry48_v1/complete-observations-v1"
REPO = "https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"
MANIFEST = dict(bytes=68346, sha256="930689915fc84af4da07776e8e81abb08fe5fbc179f9e822de0a27f01206584a")
ARCHIVE = dict(bytes=299324, sha256="9c101746a3f8a39e938b66577262e10d165666f41618832d7edf25ca45dbafbe")
XZ = dict(bytes=5585148, sha256="3b27659ff1124b344d83d44f9dbc5579dc223fbc120518154d7f94f1ea0ae0d3")
TAR = dict(bytes=103075840, sha256="3a20f9b1b034a0658df9f1deafcb9682cedfd0ab5082b1a4e5a9657120fac62c")
PARENT = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
RESTORE = dict(bytes=8480, sha256="236be8049f01a213474c0b9bc99de184479c55a62320e11c7c7850724fe2404f")
COUNTERS = dict(snapshots=3936, field_comparisons=47232, float32_words=17712,
    exact_float32_words=17576, within_frozen_tolerance_words=136, exact_float64_step_words=336,
    exact_i64_words=192, replayed_frames=16656, replayed_snapshots=3936)


def need(ok, why):
    if not ok:
        raise ValueError(why)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link output")
    need(path.read_bytes() == raw, "whole written byte readback")


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    write(path, raw)
    return pin(raw)


def fetch(ref, name, want):
    url = REPO + ref + "/" + name
    request = urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-complete-source-admission"})
    with urllib.request.urlopen(request, timeout=45) as response:
        raw = response.read(want["bytes"] + 1)
    need(pin(raw) == {"bytes": want["bytes"], "sha256": want["sha256"]}, "whole immutable download " + name)
    if "git_blob_sha" in want:
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        need(blob == want["git_blob_sha"], "whole original Git blob " + name)
    return raw


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
         sys.version_info >= (3, 10), "unchanged isolated Python source-gate requirements")
    need(platform.system() == "Darwin", "this request is explicitly a Mac source-only run")
    ROOT.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    source_root = ROOT / "source-package"
    source_root.mkdir()
    manifest_raw = fetch(SOURCE_REF, SOURCE_PREFIX + "/publication-manifest.json", MANIFEST)
    write(ROOT / "inputs/source-publication-manifest.json", manifest_raw)
    publication = json.loads(manifest_raw)
    prefix = SOURCE_PREFIX + "/source-package/"
    source_rows = [r for r in publication["files"] if r["path"].startswith(prefix)]
    need(publication["source_files"] == 216 and len(source_rows) == 216 and
         len({r["path"] for r in source_rows}) == 216, "entire frozen source package")
    def download_source(row):
        name = row["path"][len(prefix):]
        part = Path(name)
        need(not part.is_absolute() and ".." not in part.parts, "ordinary source path")
        raw = fetch(SOURCE_REF, row["path"], row)
        return name, raw
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        downloaded = list(pool.map(download_source, source_rows))
    source_pins = {}
    for name, raw in downloaded:
        write(source_root / name, raw)
        source_pins[name] = pin(raw)
    need(len({str(p.relative_to(source_root)) for p in source_root.rglob("*") if p.is_file()}) == 216,
         "all216 exact downloaded sources")
    save(ROOT / "inputs/source-readback.json", dict(files=source_pins, file_count=216,
        whole_bytes_SHA256_and_Git_blob_equal=True, immutable_ref=SOURCE_REF))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [
            pool.submit(fetch, ARCHIVE_REF, ARCHIVE_PREFIX + "/archive.json", ARCHIVE),
            pool.submit(fetch, ARCHIVE_REF, ARCHIVE_PREFIX + "/complete-observations.tar.xz", XZ),
            pool.submit(fetch, ARCHIVE_REF, ARCHIVE_PREFIX + "/restore.py", RESTORE),
        ]
        archive_raw, packed, restore_raw = [f.result() for f in futures]
    write(ROOT / "inputs/archive.json", archive_raw)
    write(ROOT / "inputs/complete-observations.tar.xz", packed)
    write(ROOT / "inputs/original-restore.py", restore_raw)
    archive = json.loads(archive_raw)
    need(archive["status"] == "PASS_ALL_ORIGINAL_FILES_PACKED" and archive["file_count"] == 448 and
         archive["total_original_bytes"] == 102757916 and archive["tar"] == TAR and
         archive["source"] == PARENT and archive["counters"] == COUNTERS,
         "entire original archive scope")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=1 << 30)
    tar_raw = decoder.decompress(packed, max_length=TAR["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64 and pin(tar_raw) == TAR,
         "single complete CRC64 XZ and whole original TAR")
    rows = archive["files"]
    need(len(rows) == len({r["member"] for r in rows}) == len({r["original_path"] for r in rows}) == 448,
         "all original unique file and member identities")
    verified = []
    parent_bytes = None
    selected = []
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode="r:") as tf:
        members = tf.getmembers()
        need(len(members) == 448 and [m.name for m in members] == [r["member"] for r in rows],
             "complete original TAR population and order")
        for member, row in zip(members, rows, strict=True):
            need(member.isfile() and not member.issym() and not member.islnk() and
                 member.mode == row["mode"] and 0 <= row["mode"] <= 0o777 and
                 member.size == row["pin"]["bytes"], "original regular member mode and extent")
            path = Path(row["original_path"])
            need(path.is_absolute() and ".." not in path.parts, "ordinary original absolute path")
            data = tf.extractfile(member).read()
            need(pin(data) == row["pin"], "all448 complete original file bytes")
            physical = row["physical_identity"]
            need(stat.S_ISREG(physical["st_mode"]) and physical["st_nlink"] == 1 and
                 physical["st_size"] == len(data), "original captured physical identity")
            verified.append(dict(member=row["member"], original_path=row["original_path"],
                                 pin=row["pin"], mode=row["mode"], whole_bytes_equal=True))
            if row["pin"] == PARENT:
                need(parent_bytes is None or data == parent_bytes, "both original runtime source copies equal")
                parent_bytes = data
                selected.append(dict(member=row["member"], original_path=row["original_path"], mode=row["mode"]))
    need(len(selected) == 2 and parent_bytes is not None and
         sum(r["pin"]["bytes"] for r in rows) == 102757916, "complete original archive and two equal parent copies")
    parent = ROOT / "parent3595/aggregate.hepta"
    write(parent, parent_bytes)
    os.chmod(parent, selected[0]["mode"])
    need(pin(parent.read_bytes()) == PARENT and stat.S_IMODE(parent.stat().st_mode) == selected[0]["mode"],
         "whole original parent bytes and mode")
    recovery = dict(schema="heptatorch.common3692.saved-parent-recovery.v1",
        status="PASS_COMPLETE_ARCHIVE_AND_EXACT_SAVED3595_SOURCE", archive=ARCHIVE, xz=XZ, tar=TAR,
        files_verified=448, original_bytes_verified=102757916, original_member_modes_verified=True,
        all_original_files=verified, selected_parent_copies=selected, recovered_parent=PARENT,
        original_H_physical_identity_not_projected_to_Mac=True,
        original_restore_program_not_executed=True, original_comparator_not_executed=True,
        native_executed=False, Torch_executed=False)
    recovery_pin = save(ROOT / "parent3595/recovery-report.json", recovery)
    command = [sys.executable, "-I", "-S", "-B", str(source_root / "compose.py"),
               "--parent", str(parent), "--output", str(ROOT / "source-v1")]
    request = dict(argv=command, cwd=str(ROOT), source_phase_timeout_seconds=1200,
        H_durable_outer_timeout_seconds=1200, original_Linux_pidfd_supervisor_executed=False,
        Mac_source_only_scope=True, native_execution_authorized_by_this_job=False)
    save(ROOT / "source-request.json", request)
    child_started = time.monotonic()
    completed = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1200, check=False,
        env={"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"})
    child_elapsed = time.monotonic() - child_started
    write(ROOT / "source.stdout", completed.stdout)
    write(ROOT / "source.stderr", completed.stderr)
    terminal = dict(exit_code=completed.returncode, elapsed_seconds=child_elapsed,
        stdout=pin(completed.stdout), stderr=pin(completed.stderr), stdout_EOF=True, stderr_EOF=True,
        timeout_seconds=1200, platform=platform.platform(), python_version=sys.version,
        python_executable=sys.executable, original_Linux_pidfd_supervisor_executed=False,
        H_durable_job_remains_authoritative=True)
    save(ROOT / "source-terminal.json", terminal)
    if completed.stdout:
        sys.stdout.buffer.write(completed.stdout); sys.stdout.buffer.flush()
    if completed.stderr:
        sys.stderr.buffer.write(completed.stderr); sys.stderr.buffer.flush()
    need(completed.returncode == 0, "actual complete new source gate")
    proof_raw = (ROOT / "source-v1/source-admission.json").read_bytes()
    proof = json.loads(proof_raw)
    aggregate = (ROOT / "source-v1/aggregate.hepta").read_bytes()
    need(proof["status"] == "PASS_COMPLETE_CORE3692_SOURCE_ONLY" and proof["functions"] == 3692 and
         proof["source"] == pin(aggregate) and len(proof["all_fifteen_whole_source_inverses"]) == 15 and
         all(row["complete_byte_inverse"] for row in proof["all_fifteen_whole_source_inverses"]) and
         proof["all_inputs_unchanged"], "complete actual source proof")
    for name, want in source_pins.items():
        need(pin((source_root / name).read_bytes()) == want, "all original frozen source files unchanged")
    need(pin(parent.read_bytes()) == PARENT, "complete parent unchanged")
    report = dict(schema="heptatorch.common3692.Mac-source-only.v1",
        status="PASS_ACTUAL_COMPLETE3692_MAC_SOURCE_ONLY", source=pin(aggregate),
        source_proof=pin(proof_raw), functions=3692, original_donor_files=209, source_files=216,
        complete_source_inverses=15, parent_recovery_report=recovery_pin,
        source_phase=terminal, elapsed_seconds=time.monotonic() - started,
        original_parser_ABI_SSA_gates_and_all_controls_unchanged=True,
        original_H_durable_budget_seconds=1200, original_Linux_pidfd_supervisor_executed=False,
        paired_native_build_executed=False, numeric_qualification_transferred=False,
        Torch_executed=False, old14_field_Owner_qualification_completed=False)
    save(ROOT / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
