"""Run original native query96/mode7/action2 after descriptor allocation churn."""
import argparse
import gc
import hashlib
import json
import os
from pathlib import Path
import resource
import statistics
import sys
import time


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def cpu(pid):
    # Fields 14 and 15 from proc(5), following the parenthesized comm field.
    fields = Path("/proc/%s/stat" % pid).read_text().rsplit(")", 1)[1].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client-root", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--churn", type=int, nargs="+", default=[0, 256, 3000])
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--queries", type=int, default=50)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    sys.path.insert(0, str(args.client_root))
    import heptatorch as ht
    report = {"schema": "heptatorch.query96-page-cache.native-benchmark.v1",
              "harness": pin(Path(__file__)), "argv": sys.argv,
              "observed_rlimit_as": resource.getrlimit(resource.RLIMIT_AS),
              "observed_cwd": os.getcwd(), "environment_keys": sorted(os.environ),
              "cpu_clock_ticks_per_second": os.sysconf("SC_CLK_TCK"),
              "loadavg_at_start": Path("/proc/loadavg").read_text().strip(),
              "binary": {"path": str(args.binary), **pin(args.binary)},
              "client_files": {str(p.relative_to(args.client_root)): pin(p)
                               for p in sorted(args.client_root.rglob("*.py"))},
              "churn_counts": args.churn, "samples": args.samples, "queries_per_sample": args.queries,
              "scope": "Targeted query timings and forward/backward/release controls; not full original3043 qualification.",
              "cases": []}
    session = ht.TensorSession(args.binary, timeout=120, trace_directory=args.output / "wire")
    report["native_observed_limits"] = Path("/proc/%s/limits" % session.native.pid).read_text()
    built = 0
    try:
        for churn in args.churn:
            assert churn >= built
            started = time.monotonic()
            for _ in range(churn - built):
                temporary = session.tensor([1.0])
                temporary.release()
            built = churn
            setup = time.monotonic() - started
            x = session.tensor([2.0, 3.0], requires_grad=True)
            y = x * x
            node = y.grad_fn
            assert node is not None and node._lease is not None
            assert y.tolist() == [4.0, 9.0]
            samples = []
            for i in range(args.samples):
                cpu_start = cpu(session.native.pid)
                start = time.monotonic_ns()
                observations = [session.native._graph_probe(node._lease, 2)
                                for _ in range(args.queries)]
                elapsed = time.monotonic_ns() - start
                cpu_seconds = cpu(session.native.pid) - cpu_start
                assert observations == [True] * args.queries
                samples.append({"ordinal": i, "elapsed_ns": elapsed,
                                "native_cpu_seconds": cpu_seconds, "observations": observations})
            loss = y.sum()
            loss.backward()
            gradient = x.grad
            assert loss.item() == 13.0
            assert gradient.tolist() == [4.0, 6.0]
            gradient.release()
            loss.release()
            y.release()
            released = session.native._graph_probe(node._lease, 2)
            assert released is False
            del node
            gc.collect()
            x.release()
            row = {"churn_constructions": churn, "setup_seconds": setup,
                   "forward": [4.0, 9.0], "loss": 13.0, "gradient": [4.0, 6.0],
                   "after_public_release": released, "samples": samples,
                   "median_ns_per_query": statistics.median(x["elapsed_ns"] for x in samples) / args.queries}
            report["cases"].append(row)
            print(json.dumps({k: row[k] for k in ("churn_constructions", "setup_seconds", "median_ns_per_query")}), flush=True)
    finally:
        session.close()
        report["native_exit_code"] = session.native._process.returncode
        report["completed_frames"] = session.native._completed
        report["cleanup_errors"] = session.native.cleanup_errors
        report["wire_files"] = {p.name: pin(p) for p in sorted((args.output / "wire").iterdir()) if p.is_file()}
        report["status"] = "PASS" if len(report["cases"]) == len(args.churn) and report["native_exit_code"] == 0 and not report["cleanup_errors"] else "FAIL"
        (args.output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    assert report["status"] == "PASS"


if __name__ == "__main__":
    main()
