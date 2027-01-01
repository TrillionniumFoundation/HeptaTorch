#!/usr/bin/env python3
"""Read the complete fixed original ZIP and recover the exact 9d0b source package."""
import argparse, hashlib, json, os, resource, signal, stat, subprocess, sys, time, traceback, zipfile, zlib
from pathlib import Path

FIXED = {
    "archive": {"bytes": 53866778, "sha256": "344070d0ce3ae5eef946a8dbe82b979fc4f8ae78d4704818948244dfb38954bf"},
    "reference/REFERENCE_ARTIFACT_18382311829_READBACK.json": {
        "bytes": 198123, "sha256": "f408be684a29538014abb676b6ae32fa7a3a7c75ea3b10e174244b3f363bb840",
        "git_blob_sha": "04e075b9374848460649334804e4a64bc0417e4e"},
    "inputs/FIXED_INPUTS.json": {
        "bytes": 2827, "sha256": "a5f12dbdced6150d70c036896d5d8a3a3e388b662b1be6a6fb3a6e527a83c230",
        "git_blob_sha": "250c05e94e401e5f6914f9f0e055bf7df544def4"},
    "inputs/CANDIDATE_9D0B_INDEX.json": {
        "bytes": 32350, "sha256": "40fcf93d99cc4b958fb3d1deea0da5d559e6cbdd6e98d78fa1c0719109cb696b",
        "git_blob_sha": "f8fd28207148d83c9713dc0ab7c9260844908308"},
    "inputs/RECOVER_COMPLETE113_EXACT_9D0B.py": {
        "bytes": 17160, "sha256": "5cd3572b5abf0e694b27c4d041d3de50453cb52938c41803ef0451d554bebc44",
        "git_blob_sha": "ef058c9f056a944201f88b722e57213337500777"},
}
PREFIX = "candidate-preparation/package/"

def require(value, message):
    if not value:
        raise AssertionError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    git = hashlib.sha1()
    git.update(b"blob " + str(len(raw)).encode() + b"\0"); git.update(raw)
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha": git.hexdigest(), "CRC": zlib.crc32(raw) & 0xffffffff}

def match(raw, expected, label):
    actual = pin(raw)
    for key in ("bytes", "sha256", "git_blob_sha", "CRC"):
        if key in expected:
            require(actual[key] == expected[key], label + ": " + key)
    return actual

def physical(path):
    s = path.stat()
    return {k: getattr(s, "st_" + k) for k in
            ("dev", "ino", "size", "mtime_ns", "ctime_ns", "mode", "uid", "gid", "nlink")}

def safe_name(name):
    return isinstance(name, str) and bool(name) and not name.startswith("/") and \
        "\\" not in name and "\0" not in name and \
        all(x not in ("", ".", "..") for x in name.split("/"))

def whole_file(path, expected, watched):
    require(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
            "ordinary absolute input: " + str(path))
    before = physical(path)
    require(stat.S_ISREG(before["mode"]) and before["nlink"] == 1, "single regular input")
    raw = path.read_bytes()
    actual = match(raw, expected, str(path))
    require(physical(path) == before, "stable whole input read")
    watched[str(path)] = {"physical": before, "pin": actual}
    return raw

def hash_archive(path, expected, watched):
    require(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
            "ordinary fixed archive path")
    before = physical(path)
    require(stat.S_ISREG(before["mode"]) and before["nlink"] == 1, "single fixed archive")
    digest = hashlib.sha256(); total = 0
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk); digest.update(chunk)
    require(total == expected["bytes"] and digest.hexdigest() == expected["sha256"],
            "whole original ZIP bytes and SHA256")
    require(physical(path) == before, "fixed ZIP entity stable")
    watched[str(path)] = {"physical": before,
                         "pin": {"bytes": total, "sha256": digest.hexdigest()}}
    return before

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    require(path.read_bytes() == raw, "whole output readback: " + str(path))
    return {"path": str(path), **pin(raw)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--frozen", type=Path, required=True,
                    help="Installed current4483_exact9d0b_recovery_v1 directory")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    def alarm_handler(signum, frame):
        raise TimeoutError("complete ZIP/recovery wrapper 90-second alarm")
    signal.signal(signal.SIGALRM, alarm_handler); signal.alarm(90)
    started = time.monotonic(); cpu_started = time.process_time()
    root = args.output.absolute()
    root.mkdir(parents=True, exist_ok=False)
    watched = {}; child = None; child_out = b""; child_err = b""; captured = False
    report = {"schema": "heptatorch.ci.fixed-original-zip-to-exact9d0b.v1",
              "status": "FAIL", "artifact_id": 18382311829,
              "source_recovery_only": True, "H_process_started": False,
              "native_executed": False, "models_executed": False,
              "Core_gate_grant_issued": False, "full_SOURCE_admission": None,
              "new_physical_output_identity": True, "aggregate_cgroup_qualification": False,
              "download_performed_by_this_controller": False}
    try:
        frozen = args.frozen.absolute(); archive = args.archive.absolute()
        put(root / "REQUEST.json", encode({"archive": str(archive), "frozen": str(frozen),
                                         "output": str(root), "child_outer_seconds": 55}))
        raw_inputs = {}
        for name, expected in FIXED.items():
            if name != "archive":
                raw_inputs[name] = whole_file(frozen / name, expected, watched)
        reference = json.loads(raw_inputs["reference/REFERENCE_ARTIFACT_18382311829_READBACK.json"])
        require(reference["artifact_id"] == 18382311829 and reference["files"] == 873 and
                reference["member_bytes"] == 302774099 and
                reference["all_member_CRC_and_EOF_read"] is True and
                reference["archive"] == FIXED["archive"], "complete fixed original artifact census")
        expected = {r["path"]: r for r in reference["members"]}
        require(len(expected) == 873 and all(safe_name(n) for n in expected),
                "unique safe complete873 original member names")
        current = json.loads(raw_inputs["inputs/CANDIDATE_9D0B_INDEX.json"])
        current_paths = {r["path"] for r in current["members"]}
        require(len(current_paths) == 113, "exact target113 paths")
        baseline_names = {n[len(PREFIX):] for n in expected if n.startswith(PREFIX)}
        require(baseline_names == current_paths, "original complete113 package path roles")
        table = json.loads(raw_inputs["inputs/FIXED_INPUTS.json"])
        require(table["schema"] == "heptatorch.exact-9d0b-recovery.fixed-inputs.v1" and
                len(table["files"]) == 12 and len({r["name"] for r in table["files"]}) == 12,
                "entire original fixed-input table")
        for row in table["files"]:
            require(safe_name(row["name"]) and "/" not in row["name"], "fixed input basename")
            whole_file(frozen / "inputs" / row["name"], row, watched)
        archive_entity = hash_archive(archive, FIXED["archive"], watched)
        baseline = root / "baseline-package"; baseline.mkdir()
        member_rows = []; total_decoded = 0; extracted = 0
        with zipfile.ZipFile(archive, "r") as z:
            infos = z.infolist()
            require(len(infos) == 873 and len({i.filename for i in infos}) == 873,
                    "exact873 ZIP entries with no duplicates")
            require({i.filename for i in infos} == set(expected), "complete original ZIP name census")
            require(z.comment == b"", "original no-comment ZIP boundary")
            for info in infos:
                require(not info.is_dir() and safe_name(info.filename), "regular original member")
                require(info.flag_bits == 8 and info.compress_type == zipfile.ZIP_DEFLATED,
                        "original complete member compression/flags")
                require(stat.S_IFMT(info.external_attr >> 16) == stat.S_IFREG,
                        "original member regular-file mode")
                row = expected[info.filename]
                require(info.file_size == row["bytes"] and info.CRC == row["CRC"],
                        "central directory exact original bytes/CRC")
                dst = None
                if info.filename.startswith(PREFIX):
                    dst = baseline / info.filename[len(PREFIX):]
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    output_stream = dst.open("xb")
                else:
                    output_stream = None
                digest = hashlib.sha256(); crc = 0; count = 0
                try:
                    with z.open(info, "r") as stream:
                        while True:
                            chunk = stream.read(65536)
                            if not chunk:
                                break
                            count += len(chunk)
                            require(count <= row["bytes"], "decoded original member size bound")
                            digest.update(chunk); crc = zlib.crc32(chunk, crc)
                            if output_stream is not None:
                                output_stream.write(chunk)
                    if output_stream is not None:
                        output_stream.flush(); os.fsync(output_stream.fileno())
                finally:
                    if output_stream is not None:
                        output_stream.close()
                require(count == row["bytes"] and digest.hexdigest() == row["sha256"] and
                        (crc & 0xffffffff) == row["CRC"], "entire member SHA256/CRC/EOF")
                total_decoded += count
                member_rows.append({"path": info.filename, "bytes": count,
                                    "sha256": digest.hexdigest(), "CRC": crc & 0xffffffff,
                                    "whole_member_EOF": True})
                if dst is not None:
                    match(dst.read_bytes(), row, "whole extracted baseline source")
                    extracted += 1
        require(total_decoded == 302774099 and extracted == 113, "all873 bytes and all113 extracted")
        require(physical(archive) == archive_entity, "original ZIP unchanged after complete read")
        require({p.relative_to(baseline).as_posix() for p in baseline.rglob("*") if p.is_file()} == current_paths,
                "exact baseline output inventory")
        report["complete_original_ZIP"] = {"archive": FIXED["archive"], "files": 873,
                                         "member_bytes": total_decoded, "members": member_rows,
                                         "new_baseline_source_files": extracted,
                                         "all_CRC_SHA_EOF": True}
        argv = [sys.executable, str(frozen / "inputs/RECOVER_COMPLETE113_EXACT_9D0B.py"),
                "--inputs", str(frozen / "inputs"), "--baseline-package", str(baseline),
                "--artifact-readback", str(frozen / "reference/REFERENCE_ARTIFACT_18382311829_READBACK.json"),
                "--output", str(root / "recovered9d0b")]
        put(root / "RECOVERY_REQUEST.json", encode({"argv": argv, "outer_seconds": 55,
                                                   "original_inner_CPU_seconds": 30,
                                                   "original_inner_alarm_seconds": 45,
                                                   "original_inner_AS_bytes": 536870912}))
        before_child = time.monotonic()
        child = subprocess.Popen(argv, cwd="/", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 start_new_session=True)
        put(root / "RECOVERY_START.json", encode({"pid": child.pid, "monotonic": before_child}))
        timed_out = False
        try:
            child_out, child_err = child.communicate(timeout=55)
        except subprocess.TimeoutExpired:
            timed_out = True; os.killpg(child.pid, signal.SIGKILL)
            child_out, child_err = child.communicate()
        captured = True
        terminal = {"pid": child.pid, "exit_code": child.returncode, "outer_timeout": timed_out,
                    "elapsed_seconds": time.monotonic() - before_child, "wait_returned": True,
                    "stdout_EOF": True, "stderr_EOF": True,
                    "stdout": pin(child_out), "stderr": pin(child_err)}
        put(root / "RECOVERY.stdout", child_out); put(root / "RECOVERY.stderr", child_err)
        put(root / "RECOVERY_TERMINAL.json", encode(terminal))
        report["recovery_terminal"] = terminal
        require(child.returncode == 0 and not timed_out and child_err == b"",
                "original recovery process completed successfully")
        result_path = root / "recovered9d0b/REPORT.json"
        raw_result = result_path.read_bytes(); result = json.loads(raw_result)
        printed = json.loads(child_out)
        require(printed["status"] == result["status"] == "PASS_EXACT_9D0B_COMPLETE113_SOURCE_RECOVERY",
                "actual recovery result status roles")
        match(raw_result, printed["report"], "whole stdout-to-recovery report binding")
        require(printed["report"]["path"] == str(result_path), "exact owned result path")
        require(result["files"] == 113 and result["logical_bytes"] == 33004157 and
                result["unique_bodies"] == 102 and result["all_inputs_unchanged"] is True and
                result["whole_runtime_inverse_equal"] is True and
                result["whole_all64_unit_inverses_equal"] is True, "whole original source inverse report")
        final_root = root / "recovered9d0b/package"; final_rows = []
        require({p.relative_to(final_root).as_posix() for p in final_root.rglob("*") if p.is_file()} == current_paths,
                "complete final113 filesystem names")
        for row in current["members"]:
            final_rows.append({"path": row["path"],
                               **match((final_root / row["path"]).read_bytes(), row,
                                       "whole CI final source " + row["path"])})
        for path, observation in watched.items():
            p = Path(path)
            require(physical(p) == observation["physical"], "all original input entities unchanged")
            if p == archive:
                hash_archive(p, FIXED["archive"], {})
            else:
                match(p.read_bytes(), observation["pin"], "all original inputs whole reread")
        report.update(status="PASS_COMPLETE_ORIGINAL_ZIP_AND_EXACT_9D0B_113_SOURCE",
                      actual_input_entities=watched, recovery_report={"path": str(result_path), **pin(raw_result)},
                      final_package=str(final_root), final_files=113, final_logical_bytes=33004157,
                      complete_final_member_pins=final_rows, complete_fixed_inputs_unchanged=True)
    except BaseException as exc:
        report["exception"] = {"type": type(exc).__name__, "message": str(exc),
                               "traceback": traceback.format_exc()}
    finally:
        if child is not None and child.poll() is None:
            os.killpg(child.pid, signal.SIGKILL)
            child_out, child_err = child.communicate(); captured = True
            report["failure_owned_child_cleanup"] = {"pid": child.pid, "exit_code": child.returncode,
                                                    "wait_returned": True, "stdout_EOF": True,
                                                    "stderr_EOF": True,
                                                    "stdout": pin(child_out), "stderr": pin(child_err)}
        if child is not None and captured and not (root / "RECOVERY.stdout").exists():
            put(root / "RECOVERY.stdout", child_out); put(root / "RECOVERY.stderr", child_err)
        report.update(elapsed_seconds=time.monotonic() - started,
                      parent_CPU_seconds=time.process_time() - cpu_started,
                      reported_parent_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
                      reported_parent_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
                      original_recovery_outer_seconds=55, wrapper_alarm_seconds_requested=90)
        row = put(root / "REPORT.json", encode(report))
        print(json.dumps({"status": report["status"], "report": row,
                          "package": report.get("final_package"), "files": report.get("final_files"),
                          "elapsed_seconds": report["elapsed_seconds"],
                          "exception": report.get("exception")}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_ORIGINAL_ZIP_AND_EXACT_9D0B_113_SOURCE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
