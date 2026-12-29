"""Run an identity-pinned ABBA comparison under the same per-run limits."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--before-sha256", required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--after-sha256", required=True)
    parser.add_argument("--client-root", type=Path, required=True)
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--queries", type=int, default=200)
    args = parser.parse_args()
    assert pin(args.before)["sha256"] == args.before_sha256
    assert pin(args.after)["sha256"] == args.after_sha256
    assert args.samples > 0 and args.queries > 0
    args.output.mkdir(exist_ok=False)
    report = {"schema": "heptatorch.query96-fused-page-scan.abba.v2",
              "wrapper": pin(Path(__file__)), "harness": pin(args.harness),
              "argv": sys.argv, "churn_constructions": [0, 256, 3000],
              "samples": args.samples, "queries_per_sample": args.queries,
              "per_process_wall_seconds": 240, "rlimit_as_bytes": 4294967296,
              "containment_profile": "POSIX RLIMIT_AS inherited by native child; native /proc limits observed; no cgroup claim",
              "rows": [], "status": "RUNNING"}
    def limited():
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    def publish():
        (args.output / "BATCH.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    publish()
    for ordinal, which in enumerate(("before", "after", "after", "before")):
        label = "%02d-%s" % (ordinal, which)
        result_root = args.output / label
        stdout_path = args.output / (label + ".stdout")
        stderr_path = args.output / (label + ".stderr")
        command = [sys.executable, "-B", str(args.harness), "--client-root", str(args.client_root),
                   "--binary", str(getattr(args, which)), "--output", str(result_root),
                   "--churn", "0", "256", "3000", "--samples", str(args.samples),
                   "--queries", str(args.queries)]
        started = time.monotonic()
        timed_out = False
        with stdout_path.open("xb") as out, stderr_path.open("xb") as err:
            process = subprocess.Popen(command, stdout=out, stderr=err, env={},
                                       preexec_fn=limited, start_new_session=True)
            try:
                process.wait(timeout=240)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        row = {"ordinal": ordinal, "which": which, "command": command,
               "elapsed_seconds": time.monotonic() - started, "exit_code": process.returncode,
               "timed_out": timed_out, "stdout": pin(stdout_path), "stderr": pin(stderr_path)}
        result_path = result_root / "REPORT.json"
        if result_path.exists():
            row["report"] = json.loads(result_path.read_text())
            row["report_pin"] = pin(result_path)
        report["rows"].append(row)
        report["status"] = "FAIL" if timed_out or process.returncode != 0 or row.get("report", {}).get("status") != "PASS" else "RUNNING"
        publish()
        print(json.dumps({"ordinal": ordinal, "which": which, "exit_code": process.returncode,
                          "elapsed_seconds": row["elapsed_seconds"],
                          "cases": [{"churn_constructions": c["churn_constructions"],
                                     "median_ns_per_query": c["median_ns_per_query"],
                                     "native_cpu_seconds": [s["native_cpu_seconds"] for s in c["samples"]]}
                                    for c in row.get("report", {}).get("cases", [])]}), flush=True)
        if report["status"] == "FAIL":
            return 1
    report["status"] = "PASS"
    publish()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
