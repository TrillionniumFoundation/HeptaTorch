#!/usr/bin/env python3
"""Download one fixed failed-run artifact, then read every original member."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

ROOT = Path("/tmp/heptatorch-joint50235158158-f64-diagnostic-c10d-v1")
READER_SHA = "96ba1ebe5238943ad599226f7e4f68560f6a97668dd20568cf61dbdb2a858923"
ZIP_BYTES = 3555682195
ZIP_SHA = "d474aaeeb96413c8c4f0b83eb78ba96dfb0daa97c7ba00119ce77889d1b06815"


def need(ok, message):
    if not ok:
        raise ValueError("fixed joint failure diagnosis: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def birth(pid):
    raw = Path("/proc", str(pid), "stat").read_bytes()
    tail = raw[raw.rindex(b")") + 2:].split()
    return dict(pid=pid, start_ticks=int(tail[19]), proc_stat_sha256=sha(raw))


def stage(name, argv, timeout, binary_stdout=False):
    output = ROOT / (name + (".zip" if binary_stdout else ".stdout"))
    error = ROOT / (name + ".stderr")
    started = time.monotonic()
    record = dict(argv=argv, timeout_seconds=timeout, started=False, exit_code=None)
    with output.open("xb") as out, error.open("xb") as err:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                   cwd=ROOT, start_new_session=True)
        record.update(started=True, birth=birth(process.pid))
        try:
            record["exit_code"] = process.wait(timeout=timeout)
        except BaseException:
            import signal
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            record["exit_code"] = process.returncode
            record["forced_cleanup"] = True
            raise
        finally:
            out.flush()
            err.flush()
            os.fsync(out.fileno())
            os.fsync(err.fileno())
            record["elapsed_seconds"] = time.monotonic() - started
    for label, path in (("stdout", output), ("stderr", error)):
        with path.open("rb") as stream:
            record[label] = dict(bytes=path.stat().st_size,
                                 sha256=hashlib.file_digest(stream, "sha256").hexdigest())
        record[label + "_EOF"] = True
    save(ROOT / (name + ".process.json"), (json.dumps(record, indent=2, sort_keys=True) + "\n").encode())
    need(record["exit_code"] == 0 and not record.get("forced_cleanup"), "complete stage " + name)
    return record, output


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated Python flags")
    payload = json.loads(sys.stdin.buffer.read())
    need(ROOT.resolve() == ROOT and not ROOT.exists(), "fresh isolated artifact diagnostic root")
    ROOT.mkdir()
    result = dict(schema="heptatorch.failed-joint50235158158.readonly-diagnostic.v1",
                  original_run_id=50235158158, artifact_id=17200865572,
                  native_HIA_or_Torch_started=False, original_sources_executed=False,
                  original_workflow_replayed=False)
    try:
        reader = payload["reader"].encode()
        need(len(reader) == 10973 and sha(reader) == READER_SHA, "whole reviewed read-only consumer")
        save(ROOT / "read_failure_artifact.py", reader)
        save(ROOT / "original-artifact-metadata.json",
             (json.dumps(payload["artifact_metadata"], indent=2, sort_keys=True) + "\n").encode())
        need(payload["artifact_metadata"]["id"] == 17200865572
             and payload["artifact_metadata"]["size_in_bytes"] == ZIP_BYTES
             and payload["artifact_metadata"]["digest"] == "sha256:" + ZIP_SHA
             and payload["artifact_metadata"]["expired"] is False
             and payload["artifact_metadata"]["workflow_run"]["id"] == 50235158158,
             "whole fixed original artifact metadata")
        free = shutil.disk_usage(ROOT).free
        need(free >= 21 * 1024 ** 3, "20GiB floor plus1GiB transport reserve")
        gh = shutil.which("gh")
        need(gh is not None, "already configured normal gh executable")
        # gh uses its existing authorization; no credential content is read or recorded here.
        download, archive = stage("original-complete-artifact", [gh, "api", "--method", "GET",
            "repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17200865572/zip"], 600, True)
        need(download["stdout"] == dict(bytes=ZIP_BYTES, sha256=ZIP_SHA), "complete original ZIP")
        verify, _ = stage("complete-readback", [sys.executable, "-I", "-S", "-B",
            str(ROOT / "read_failure_artifact.py"), "--archive", str(archive),
            "--output", str(ROOT / "readback")], 240)
        report = json.loads((ROOT / "readback/readback.json").read_bytes())
        need(report["status"] == "PASS_COMPLETE_FIXED_FAILED_RUN_ARCHIVE_AND_SELECTED_DIAGNOSTICS",
             "whole original ZIP and all inner members consumed")
        need((ROOT / "read_failure_artifact.py").read_bytes() == reader, "consumer unchanged")
        result.update(status="PASS_COMPLETE_ORIGINAL_FAILED_JOINT_ARTIFACT_DIAGNOSTIC_ONLY",
                      download=download, complete_readback=verify,
                      original_ZIP_retained=True, original_sources_executed=False)
    except BaseException:
        result.update(status="FAIL_READONLY_ORIGINAL_FAILED_JOINT_ARTIFACT_DIAGNOSTIC",
                      error=traceback.format_exc())
        raise
    finally:
        save(ROOT / "report.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
        print(json.dumps(dict(status=result["status"], native_HIA_or_Torch_started=False)), flush=True)


if __name__ == "__main__":
    main()
