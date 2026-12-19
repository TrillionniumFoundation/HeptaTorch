#!/usr/bin/env python3
"""Execute only complete standalone and common MSE-rank Python source gates on Mac."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import time
import urllib.request

ROOT = Path("/private/tmp/HeptaTorch-mse-rank3619-core3692-source-Mac-v1")
PRIOR = Path("/private/tmp/HeptaTorch-combined-core3692-source-Mac-v1")
REF = "7daefd349dba399c2af32e7581ae0e668656f2b1"
PREFIX = "tools/current_runtime/combined_core3692_v6"
MANIFEST = dict(bytes=115284, sha256="f256b77459d53fb5ea153e02d1420c5920f9e073788e1f712e44e45905c66237")
MSE_REF = "97ee5e1466577d7fb10ada13d100b88579779b8a"
MSE_PREFIX = "tools/current_runtime/mse_native_node3619_v5"
MSE_MANIFEST = dict(bytes=41426, sha256="dd923f0db33753e94f23219385586fecd87ea1dd74dd20e655bad817f2a9878d")
PARENT = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
L1 = dict(bytes=11625678, sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
OLD_PROOF = dict(bytes=418244, sha256="7390e755eebe7d29b8a2f224261f2b0dc25dcb7aef133883aa2268746d67cb22")
RECOVERY = dict(bytes=160880, sha256="14a02d53552b544509eb96fc92aa00dafc65197311ffc8e3f8b26bbceb92b707")
REPO = "https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete input")
    return raw


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete output readback")
    return pin(raw)


def save(path, value):
    return write(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


def fetch(ref, name, want):
    request = urllib.request.Request(REPO + ref + "/" + name,
                                    headers={"User-Agent": "HeptaTorch-complete-source-admission"})
    with urllib.request.urlopen(request, timeout=45) as response:
        raw = response.read(want["bytes"] + 1)
    need(pin(raw) == {key: want[key] for key in ("bytes", "sha256")},
         "whole immutable source download: " + name)
    if "git_blob_sha" in want:
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() ==
             want["git_blob_sha"], "whole Git blob: " + name)
    return raw


def phase(name, command):
    directory = ROOT / "phases" / name
    directory.mkdir(parents=True, exist_ok=False)
    request = dict(command=command, cwd=str(ROOT), timeout_seconds=1200, shell=False,
                   pure_Python_source_only=True, Linux_pidfd_supervisor_executed=False)
    save(directory / "request.json", request)
    started = time.monotonic()
    with (directory / "stdout").open("xb") as stdout, (directory / "stderr").open("xb") as stderr:
        try:
            completed = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                       stdout=stdout, stderr=stderr, timeout=1200, check=False)
            returncode = completed.returncode
            timed_out = False
        except subprocess.TimeoutExpired:
            returncode = None
            timed_out = True
    terminal = dict(command=command, returncode=returncode, timed_out=timed_out,
                    elapsed_seconds=time.monotonic()-started, timeout_seconds=1200,
                    stdout=pin(read(directory / "stdout")), stderr=pin(read(directory / "stderr")),
                    complete_closed_output_files=True, pure_Python_source_only=True,
                    Linux_pidfd_supervisor_executed=False)
    save(directory / "terminal.json", terminal)
    need(returncode == 0 and not timed_out, "source phase succeeded: " + name)
    return terminal


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
         sys.version_info >= (3, 10), "original isolated Python source requirements")
    need(platform.system() == "Darwin" and platform.machine() == "arm64",
         "explicit Mac arm64 source-only execution")
    started = time.monotonic()
    ROOT.mkdir(parents=True, exist_ok=False)
    source = ROOT / "source-package"
    source.mkdir()
    manifest_raw = fetch(REF, PREFIX + "/publication-manifest.json", MANIFEST)
    mse_manifest_raw = fetch(MSE_REF, MSE_PREFIX + "/publication-manifest.json", MSE_MANIFEST)
    write(ROOT / "inputs/common-publication-manifest.json", manifest_raw)
    write(ROOT / "inputs/MSE-publication-manifest.json", mse_manifest_raw)
    manifest = json.loads(manifest_raw)
    mse_manifest = json.loads(mse_manifest_raw)
    need(manifest["source_files"] == 353 and len(manifest["files"]) == 353 and
         manifest["source_root"] == PREFIX + "/source-package" and
         mse_manifest["source_files"] == 133 and len(mse_manifest["files"]) == 133,
         "exact complete source manifests")
    rows = manifest["files"]
    prefix = PREFIX + "/source-package/"
    need(all(row["path"].startswith(prefix) for row in rows), "source-only manifest population")
    wanted = {row["path"][len(prefix):]: row for row in rows}
    need(len(wanted) == 353 and all(not Path(name).is_absolute() and ".." not in Path(name).parts
                                  for name in wanted), "unique ordinary relative source paths")
    downloaded = {}

    def download(item):
        name, row = item
        raw = fetch(REF, row["path"], row)
        write(source / name, raw)
        return name, raw

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for name, raw in pool.map(download, wanted.items()):
            downloaded[name] = raw
    need({str(p.relative_to(source)) for p in source.rglob("*") if p.is_file()} == set(wanted),
         "exact complete353-file materialization")
    mse_prefix = MSE_PREFIX + "/source-package/"
    for row in mse_manifest["files"]:
        need(row["path"].startswith(mse_prefix), "standalone source-only manifest")
        relative = row["path"][len(mse_prefix):]
        raw = downloaded["basis-mse3619-v5/" + relative]
        need(pin(raw) == {key: row[key] for key in ("bytes", "sha256")} and
             hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() ==
             row["git_blob_sha"], "entire standalone133 source copied unchanged")
    source_readback = [dict(path=name, **pin(downloaded[name]),
        git_blob_sha=wanted[name]["git_blob_sha"], complete_file_readback_equal=True)
        for name in sorted(downloaded)]
    save(ROOT / "inputs/source-readback.json", dict(files=source_readback, count=353,
         standalone_MSE_files_identical=133, immutable_ref=REF, standalone_ref=MSE_REF))
    parents = (
        ("saved3595", PRIOR / "parent3595/aggregate.hepta", PARENT),
        ("l1_3602", PRIOR / "source-v1/l1_3602/aggregate.hepta", L1),
    )
    parent_rows = []
    parent_raw = {}
    for name, path, expected in parents:
        raw = read(path)
        need(pin(raw) == expected, "entire existing qualified source parent: " + name)
        copied = ROOT / "parents" / (name + ".hepta")
        write(copied, raw)
        parent_rows.append(dict(name=name, original_path=str(path), copied_path=str(copied),
                                pin=expected, complete_copy_equal=True))
        parent_raw[name] = raw
    old_proof_raw = read(PRIOR / "source-v1/source-admission.json")
    recovery_raw = read(PRIOR / "parent3595/recovery-report.json")
    need(pin(old_proof_raw) == OLD_PROOF and pin(recovery_raw) == RECOVERY,
         "complete prior source and parent recovery documentary records")
    write(ROOT / "inputs/previous-common-source-admission.json", old_proof_raw)
    write(ROOT / "inputs/previous-parent-recovery-report.json", recovery_raw)
    save(ROOT / "inputs/parents.json", dict(parents=parent_rows, prior_source_proof=OLD_PROOF,
         prior_parent_recovery_report=RECOVERY, original_448_archive_not_reexecuted=True,
         all_current_parent_bytes_independently_read=True))
    python = sys.executable
    standalone = phase("mse3619-v5", [python, "-I", "-S", "-B",
        str(source / "basis-mse3619-v5/compose.py"),
        "--parent", str(ROOT / "parents/l1_3602.hepta"),
        "--output", str(ROOT / "mse-v5-source")])
    mse_proof_raw = read(ROOT / "mse-v5-source/source-admission.json")
    mse_proof = json.loads(mse_proof_raw)
    mse_source = pin(read(ROOT / "mse-v5-source/aggregate.hepta"))
    need(mse_source == mse_proof["source"] and mse_source["bytes"] == 11677464 and
         mse_proof["status"] == "PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY" and
         mse_proof["functions"] == 3619 and mse_proof["unchanged_previous_functions"] == 3618 and
         mse_proof["whole_previous_v4_source_inverse"] and
         mse_proof["whole_gradient_direct_body_inverse"] and
         len(mse_proof["all_five_whole_source_inverses"]) == 5 and
         all(r["complete_byte_inverse"] for r in mse_proof["all_five_whole_source_inverses"]) and
         mse_proof["complete_v4_source_proof"] ==
             json.loads(old_proof_raw)["complete_MSE_source_proof"] and
         mse_proof["original_source_control_count"] == 18 and
         len(mse_proof["negative_controls"]) == 4 and
         all(r["status"] == "REJECTED" for r in mse_proof["negative_controls"]),
         "complete actual standalone proof")
    combined = phase("common3692-v6", [python, "-I", "-S", "-B", str(source / "compose.py"),
        "--parent", str(ROOT / "parents/saved3595.hepta"),
        "--output", str(ROOT / "common-v6-source")])
    common_proof_raw = read(ROOT / "common-v6-source/source-admission.json")
    common_proof = json.loads(common_proof_raw)
    common_source = pin(read(ROOT / "common-v6-source/aggregate.hepta"))
    need(common_source == common_proof["source"] and common_source["bytes"] == 11877133 and
         common_proof["status"] == "PASS_COMPLETE_CORE3692_DIRECT_RANK_SOURCE_ONLY" and
         common_proof["functions"] == 3692 and common_proof["unchanged_previous_functions"] == 3691 and
         common_proof["whole_previous_core_source_inverse"] and
         common_proof["whole_gradient_direct_body_inverse"] and
         len(common_proof["all_seventeen_whole_source_inverses"]) == 17 and
         all(r["complete_byte_inverse"] for r in common_proof["all_seventeen_whole_source_inverses"]) and
         common_proof["complete_previous_core_source_proof"] == json.loads(old_proof_raw) and
         common_proof["complete_MSE_v5_source_proof"] == mse_proof and
         read(ROOT / "common-v6-source/mse3619-v5/source-admission.json") == mse_proof_raw and
         pin(read(ROOT / "common-v6-source/mse3619-v5/aggregate.hepta")) == mse_source and
         len(common_proof["negative_controls"]) == 4 and
         all(r["status"] == "REJECTED" for r in common_proof["negative_controls"]),
         "complete common proof and identical standalone reconstruction")
    for name, raw in downloaded.items():
        need(read(source / name) == raw, "every complete source input unchanged")
    for name, path, expected in parents:
        need(read(path) == parent_raw[name] and
             read(ROOT / "parents" / (name + ".hepta")) == parent_raw[name],
             "both original and copied complete parent bytes unchanged")
    need(read(PRIOR / "source-v1/source-admission.json") == old_proof_raw and
         read(PRIOR / "parent3595/recovery-report.json") == recovery_raw,
         "all original documentary inputs unchanged")
    need(standalone["stderr"]["bytes"] == combined["stderr"]["bytes"] == 0,
         "complete empty source phase stderr")
    result = dict(
        schema="heptatorch.MSE-rank-dual-source.Mac.v1",
        status="PASS_COMPLETE_MSE_RANK_BOTH_SOURCE_GATES_MAC_ONLY",
        host="mac", platform=platform.platform(), machine=platform.machine(),
        python=dict(executable=python, version=sys.version),
        root=str(ROOT), source_ref=REF, standalone_ref=MSE_REF,
        common_source_package_files=353, standalone_source_package_files=133,
        complete_source_inputs_unchanged=True, all_parent_bytes_unchanged=True,
        complete_original_MSEv4_proof_reproduced=mse_proof["v4_source_proof_identity"],
        complete_original_common3692_proof_reproduced=OLD_PROOF,
        standalone=dict(source=mse_source, source_proof=pin(mse_proof_raw),
                        functions=3619, unchanged_functions=3618, whole_source_inverses=5,
                        original_controls=18, new_controls=4, phase=standalone),
        combined=dict(source=common_source, source_proof=pin(common_proof_raw),
                      functions=3692, unchanged_functions=3691, whole_source_inverses=17,
                      new_controls=4, phase=combined),
        exact_standalone_proof_reproduced_in_combined=True,
        durable_process_timeout_seconds=1200, each_source_phase_timeout_seconds=1200,
        elapsed_seconds=time.monotonic()-started,
        pure_Python_source_gate_executed=True, Linux_pidfd_supervisor_executed=False,
        compiler_executed=False, linker_executed=False, native_runtime_executed=False,
        fixed_torch_reference_executed=False, numerical_qualification_transferred=False,
        original_14_field_Owner_qualified=False, full_PyTorch_rewrite_complete=False,
        original_six_signed_zero_differences_retained=True,
        previous_448_member_archive_documentation_reused=True,
        original_448_archive_not_reexecuted=True,
    )
    report = save(ROOT / "report.json", result)
    print(json.dumps(dict(status=result["status"], report=report,
        standalone_source=mse_source, standalone_proof=pin(mse_proof_raw),
        combined_source=common_source, combined_proof=pin(common_proof_raw),
        original_controls=18, standalone_new_controls=4, combined_new_controls=4,
        whole_source_inverses=[5,17], unchanged_functions=[3618,3691],
        Linux_pidfd_supervisor_executed=False, native_runtime_executed=False,
        elapsed_seconds=result["elapsed_seconds"])), flush=True)


if __name__ == "__main__":
    main()
