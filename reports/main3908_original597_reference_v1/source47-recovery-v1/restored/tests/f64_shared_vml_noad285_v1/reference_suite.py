#!/usr/bin/env python3
"""Hold the shared private lock across complete before/after custody and fresh actual collection."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import population

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "private-prefix", "copied-manifest", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "isolated non-reference supervisor")
    repo, prefix, manifest = [p.resolve(strict=True) for p in (args.repository, args.private_prefix, args.copied_manifest)]
    out = args.output.absolute()
    binding.need(all(not out.is_relative_to(p) and not p.is_relative_to(out) for p in (repo, prefix, HERE)), "fresh separate output")
    out.mkdir(parents=True, exist_ok=False)
    (out / "processes").mkdir()
    inputs, stages = binding.Inputs(), []
    result = dict(schema="heptatorch.rankn-f64-math2449.reference-suite.v1", status="FAIL_INCOMPLETE", stages=stages)
    try:
        binding.bind_sources(repo, inputs)
        inputs.bind(manifest)
        raw = population.json_bytes(population.make())
        binding.need(binding.identity(raw)["sha256"] == binding.POPULATION, "frozen complete population")
        (out / "population.json").write_bytes(raw)
        inputs.bind(out / "population.json", binding.POPULATION)
        process = binding.module(repo / "tests/current_runtime_process.py", "f64_wide_original_process", inputs)
        python = prefix / "bin/python3.12"
        custodian = repo / "tests/rankn_float_copysign_v1/reference_environment.py"
        os.environ.update(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        def run(label, argv):
            directory = out / "processes" / label
            directory.mkdir()
            argv = [str(x) for x in argv]
            binding.save(directory / "request.json", dict(argv=argv, cwd=str(repo), timeout_seconds=1800))
            receipt = process.execute(argv, directory, 1800, cwd=repo)
            binding.save(directory / "process.json", receipt)
            stages.append(dict(stage=label, receipt=receipt))
            for name in ("request.json", "runner.json", "process.json"):
                inputs.bind(directory / name)
            binding.need(json.loads(inputs.bind(directory / "runner.json")) == receipt, "whole actual process record")
            for channel in ("stdout", "stderr"):
                binding.need(len(inputs.bind(directory / ("runner." + channel), receipt[channel + "_sha256"])) == receipt[channel + "_bytes"],
                             "whole actual process stream")
            binding.need(receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"] == 0
                and not receipt["forced_cleanup"] and not receipt.get("timed_out") and not receipt.get("execution_error")
                and not receipt.get("error") and not receipt["cleanup_errors"]
                and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
                "clean actual process and both EOFs: " + label)
        def custody(phase):
            destination = out / ("private-" + phase + ".json")
            run("private-" + phase, [python, "-I", "-B", custodian, "--prefix", prefix,
                "--wheel", prefix / "pytorch-reference-wheel.whl", "--copied-manifest", manifest, "--output", destination])
            value = json.loads(inputs.bind(destination))
            binding.need(value["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                and value["wheel_members"] == 12567 and value["installation_files"] == 17482
                and value["complete_wheel_member_bytes_and_modes_verified"] is True,
                "entire fixed wheel and complete independent private installation")
            return value
        with (prefix / "strict-oracle.lock").open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = custody("before")
            try:
                run("reference", [python, "-I", "-B", HERE / "reference.py", "--repository", repo,
                    "--private-prefix", prefix, "--population", out / "population.json", "--output", out / "reference"])
            finally:
                after = custody("after")
                binding.need(before == after, "whole private installation unchanged")
                result["private_before_after_equal"] = True
        actual = json.loads(inputs.bind(out / "reference/report.json"))
        binding.need(actual["status"] == "OBSERVED_COMPLETE_FIXED_TORCH_RANKN_F64_MATH285" and actual["cases"] == 285,
                     "all frozen actual reference observations")
        result.update(status="PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE",
            reference_report=binding.identity(inputs.bind(out / "reference/report.json")),
            reference_inventory=binding.census(out / "reference", inputs), private_environment=before,
            repository=str(repo), private_prefix=str(prefix), copied_manifest=str(manifest),
            population=actual["population"], Torch_executed=True, native_executed=False)
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            inputs.recheck()
            result["all_inputs_unchanged"] = True
        except BaseException as error:
            result.update(status="FAIL", input_error=repr(error))
        result["inputs"] = inputs.records
        binding.save(out / "report.json", result)
    print(json.dumps({k: result.get(k) for k in ("status", "population", "error")}), flush=True)
    return 0 if result["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
