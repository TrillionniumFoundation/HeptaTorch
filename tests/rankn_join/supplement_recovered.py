#!/usr/bin/env python3
"""New native/replay wrapper for the surviving independent 56 Bool observations.

Only record schema is adapted. Expected shape, stride, offset, physical and
logical bytes are copied from the actual original Torch observations unchanged.
"""
import argparse
import gzip
import importlib.util
import json
import math
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("supplement_recovered_archive", HERE / "replay_recovered.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
s = r.s
REF = "0cf89827896597b2f7e98bfff130adb9c1e82edb31255ee03efae304b556e278"
REPORT = "14022e64aca2c5a4a224f62a8120ccfd8c4ed07a80d458a4d5e1032eadedc19f"
PRODUCER = "068943cdbdf8d2abec33b60280800d98d9566d11ccb2f09ff22154664dd2f2c1"


def samples():
    base = HERE.parent / "rankn_kernel_integration"
    path = base / "evidence/join-supplement"
    report_raw = (path / "report.json").read_bytes(); report = json.loads(report_raw)
    raw = (path / "observations.jsonl.gz").read_bytes()
    s.need(s.sha(raw) == REF == report["observations_sha256"] and s.sha(report_raw) == REPORT,
           "exact surviving independent Torch records")
    s.need(s.sha((base / "probe_join_supplement.py").read_bytes()) == PRODUCER == report["source_sha256"]
           and report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["cpu_capability"] == "AVX2"
           and report["package_files_before"] == report["package_files_after"], "unchanged original reference identity")
    status = json.loads((path / "status.json").read_text()); streams = json.loads((path / "streams.json").read_text())
    s.need(status["state"] == "succeeded" and status["exit_code"] == 0 and status["output_complete"]
           and not status["timed_out"] and status["job_id"] == streams["job_id"]
           and streams["stdout"]["eof"] and streams["stderr"]["eof"] and streams["stderr"]["size"] == 0
           and json.loads(streams["stdout"]["text"].splitlines()[-1]) == report,
           "actual original remote reference process and complete terminal output")
    original = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    s.need(len(original) == report["cases"] == 56, "complete independent regression population")
    def normalize(value):
        s.need(value["dtype"] == "torch.bool", "independent Bool scope")
        return dict(value, width=1, numel=math.prod(value["shape"]), storage_bytes=len(bytes.fromhex(value["physical_hex"])))
    result = []
    for i, row in enumerate(original):
        actual = [normalize(value) for value in row["inputs"]]
        sources = [dict(value, dtype=1, storage_elements=value["storage_bytes"]) for value in actual]
        result.append(dict(input=dict(id=f"independent-bool-{i:03d}", group="independent-empty-and-singleton",
                                      tensors=sources, action={"cat": 1, "stack": 2}[row["operation"]], dim=row["axis"]),
                           tensors=actual, result=normalize(row["result"]), status="success"))
    return result


def run(binary, build_report, destination):
    d = s.module(HERE / "run_recovered.py", "independent_supplement_new_driver")
    rows = samples(); s.pin_helpers(); bound = d.binder.bind_build(build_report, binary)
    destination.mkdir(parents=True, exist_ok=False)
    producers = d.save_producers(destination)
    raw = Path(__file__).read_bytes(); (destination / "producer/supplement_recovered.py").write_bytes(raw)
    producers["supplement_recovered.py"] = s.sha(raw)
    report = dict(status="PREPARED_SUPPLEMENT_NOT_RUN", controller_provenance="new post-executor-reset schema adapter",
                  former_controller_byte_equality=False, build=bound, reference_sha256=REF,
                  source_files=producers, full_pytorch_rewrite_complete=False)
    native = d.Run(d.wire, d.observe, binary, destination / "numerical")
    try:
        for row in rows:d.execute(native, row)
        native.finish()
        s.need(d.binder.bind_build(build_report, binary) == bound, "complete cold build unchanged")
        s.need(native.session.frames == 168 and len(native.owners) == 168, "all56 cases and whole snapshots")
        report.update(status="PASS_RECOVERED_INDEPENDENT_BOOL_SUPPLEMENT", cases=56, frames=168,
                      complete_owner_observations=168, native_executed=True, native_exit=native.session.exit_code)
    except BaseException:
        native.failure(); report.update(status="FAIL_RECOVERED_INDEPENDENT_BOOL_SUPPLEMENT", traceback=traceback.format_exc())
        raise
    finally:
        (destination / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    return report


def replay(path):
    rows = samples(); s.pin_helpers()
    report = json.loads((path / "report.json").read_text())
    s.need(report["status"] == "PASS_RECOVERED_INDEPENDENT_BOOL_SUPPLEMENT" and report["reference_sha256"] == REF
           and report["build"]["source_sha256"] == r.SOURCE and report["build"]["native_sha256"] == r.ELF,
           "exact independent native execution binding")
    for name, digest in report["source_files"].items():
        s.need(s.sha((path / "producer" / name).read_bytes()) == s.sha((HERE / name).read_bytes()) == digest,
               "exact new producer " + name)
    archive = r.Archive(path / "numerical")
    labels = []
    for sample in rows:labels += r.case(archive, sample)
    s.need(list(archive.frames) == labels and len(labels) == report["frames"] == 168
           and len(archive.owners) == report["complete_owner_observations"] == 168 and archive.refusals == 0,
           "all independent56 literal cases and complete observations")
    return dict(status="PASS_RECOVERED_INDEPENDENT_BOOL_SUPPLEMENT_REPLAY", cases=56, frames=168,
                complete_owner_observations=168, complete_owner_bytes=archive.owner_bytes,
                source_sha256=r.SOURCE, native_sha256=r.ELF, reference_sha256=REF,
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="mode", required=True)
    execute = sub.add_parser("run")
    for name in ("binary", "build-report", "output"):execute.add_argument("--" + name, type=Path, required=True)
    read = sub.add_parser("replay")
    for name in ("native", "output"):read.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "run":result = run(args.binary, args.build_report, args.output)
    else:
        result = replay(args.native)
        with args.output.open("x") as stream:stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":main()
