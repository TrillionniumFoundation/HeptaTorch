#!/usr/bin/env python3
"""Cold-build opcode231 from the exact logical2322/options2317 HIA lineage."""
import argparse
import hashlib
import importlib.util
import json
import os
import signal
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--linker-image16", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(not output.exists(), "fresh build output directory required")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.rankn-logical231.build.v1", status="BUILDING",
                  started_epoch=time.time(), processes=[], native_executed=False,
                  actual_torch_executed=False, runtime_qualified=False,
                  full_pytorch_rewrite_complete=False)
    inputs = [Path(__file__).resolve(), HERE / "compose.py", HERE / "kernels.hepta",
              HERE / "command.hepta", HERE / "profile.json", args.parent_source.absolute(),
              HERE.parent / "rankn_logical_reduce230_v1/kernels.hepta",
              HERE.parent / "rankn_logical_reduce230_v1/command.hepta",
              ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
              ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
              ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
              ROOT / "tools/current_runtime/linker_image16_v1/portable.py",
              args.compiler.absolute(), args.linker_image16.absolute()]
    report["inputs"] = {str(path): digest(path) for path in inputs}

    def save():
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")

    def failed_child(label, receipt, stderr):
        limit = 16384
        print(json.dumps(dict(stage=label,receipt=receipt,
              stderr_prefix=stderr[:limit].decode("utf-8",errors="backslashreplace"),
              stderr_prefix_limit=limit,stderr_truncated=len(stderr)>limit,
              complete_streams_retained=True),sort_keys=True),file=sys.stderr,flush=True)

    def run(label, argv):
        started = time.time()
        process = subprocess.Popen([str(x) for x in argv], cwd=ROOT, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        try:
            stdout, stderr = process.communicate(timeout=600)
            result = subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)
        except subprocess.TimeoutExpired:
            # Stop only this owned build process group and drain both streams.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = process.communicate()
            (output / (label + ".stdout")).write_bytes(stdout)
            (output / (label + ".stderr")).write_bytes(stderr)
            report["processes"].append(dict(label=label, argv=[str(x) for x in argv],
                started_epoch=started, ended_epoch=time.time(), timeout=True,
                process_group_killed=True, stdout_EOF=True, stderr_EOF=True,
                stdout_bytes=len(stdout), stderr_bytes=len(stderr)))
            save()
            failed_child(label,report["processes"][-1],stderr)
            raise
        (output / (label + ".stdout")).write_bytes(result.stdout)
        (output / (label + ".stderr")).write_bytes(result.stderr)
        report["processes"].append(dict(label=label, argv=[str(x) for x in argv],
            started_epoch=started, ended_epoch=time.time(), exit_code=result.returncode,
            stdout=digest(output / (label + ".stdout")), stderr=digest(output / (label + ".stderr"))))
        save()
        if result.returncode != 0:
            failed_child(label,report["processes"][-1],result.stderr)
        need(result.returncode == 0, "failed child " + label + "; retained complete process streams")

    save()
    try:
        run("compose", [sys.executable, "-I", "-S", "-B", HERE / "compose.py",
                       "--parent", args.parent_source.absolute(), "--output", output / "composed"])
        admission = json.loads((output / "composed/source-admission.json").read_text())
        need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and admission["functions"] == 2332 and admission["complete_parent_inverse"],
             "complete fixed-parent source admission")
        target_count = admission["functions"]
        part = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
        run("partition", [sys.executable, "-I", "-S", "-B", part / "partition_portable.py",
            "--runtime", output / "composed/aggregate.hepta", "--rng", part / "rng03.hepta",
            "--owners", part / "owners.hepta", "--name", "rankn-logical231-"+admission["parent_name"],
            "--prefix", "logical231", "--output", output / "source"])
        run("native", [sys.executable, "-I", "-S", "-B",
            ROOT / "tools/current_runtime/linker_image16_v1/portable.py",
            "--manifest", output / "source/manifest.json", "--source-root", output / "source",
            "--compiler", args.compiler.absolute(), "--linker", args.linker_image16.absolute(),
            "--output", output / "native"])
        native = json.loads((output / "native/build.json").read_text())
        image = digest(output / "native/heptatorch")
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY"
             and native["functions"] == target_count and native["objects_reused"] is False
             and native["all_inputs_unchanged"] is True
             and native["source_sha256"] == admission["source_sha256"]
             and native["native_sha256"] == image["sha256"], "one complete freshly built source/image")
        for path, expected in report["inputs"].items():
            need(digest(Path(path)) == expected, "build input changed: " + path)
        report.update(status="PASS_NATIVE_BUILD_ONLY", functions=target_count, parent_name=admission["parent_name"],
                      source_sha256=admission["source_sha256"], native=image,
                      units=native["units_planned"], native_build=digest(output / "native/build.json"),
                      all_inputs_unchanged=True, complete_parent_inverse=True)
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report["ended_epoch"] = time.time()
        save()
    print(json.dumps({key: report[key] for key in
                     ("status", "functions", "source_sha256", "native", "units")}, sort_keys=True))


if __name__ == "__main__":
    main()
