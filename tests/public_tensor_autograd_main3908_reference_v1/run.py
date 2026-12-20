#!/usr/bin/env python3
"""Run one original-supervised fixed Torch process and re-read every result."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "66f28c4abba0fc4749a05865605cced4e3e21b7496c3fa15abcf4786009f6ecc":
        raise ValueError("complete finite reference helper")
    spec = importlib.util.spec_from_file_location("public_autograd_fixed_reference_runner", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "original isolated supervision host")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    contract, fixture, observed = c.sources()
    stage_raw, stage_file = c.whole(c.ROOT / "source-staging.json")
    stage = c.decode(stage_raw)
    c.need(stage["schema"] == "heptatorch.public.tensor-autograd-reference-staging.v1"
           and stage["status"] == "PASS_COMPLETE_REFERENCE_SOURCE_STAGING_UNEXECUTED"
           and stage["reference_root"] == str(c.ROOT)
           and stage["reference_contract"] == c.whole(HERE / "source-contract.json")[1]
           and stage["native_executed"] is False and stage["Torch_executed"] is False,
           "complete source-owned reference staging")
    python_raw, python_file = c.whole(Path(sys.executable).resolve(strict=True))
    c.need(python_file == stage["private_reference_python"] and python_raw[:4] == b"\x7fELF",
           "same complete private interpreter in parent and child")
    for relative, fact in stage["complete_staged_files"].items():
        c.need(c.whole(c.ROOT / relative, fact["identity"])[1] == fact, "all staged source and dynamic raw inputs")
        observed[fact["path"]] = fact
    observed[stage_file["path"]] = stage_file
    observed[python_file["path"]] = python_file
    supervisor = c.module(c.ROOT / "tests/current_runtime_process.py", "public_autograd_original_process_tree",
        contract["complete_original_sources"]["tests/current_runtime_process.py"])
    custodian = c.module(c.ROOT / "tests/pinned_reference_custody.py", "public_autograd_reference_process_custody",
        contract["complete_original_sources"]["tests/pinned_reference_custody.py"])
    pure = c.module(HERE / "read.py", "public_autograd_reference_pure",
        contract["complete_reference_files"]["tests/public_tensor_autograd_main3908_reference_v1/read.py"])
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh reference application directory")
    execution, actual = output / "process", output / "actual"
    execution.mkdir(parents=True)
    reads = c.Reads()
    argv = [str(Path(sys.executable).resolve(strict=True)), "-B", str(HERE / "reference.py"),
            "--output", str(actual)]
    report = dict(schema="heptatorch.public.tensor-autograd-reference-execution.v1",
        status="FAIL_INCOMPLETE_FINITE_REFERENCE_APPLICATION",
        argv=argv, cwd=str(c.ROOT), output=str(output), execution_directory=str(execution),
        actual_directory=str(actual), timeout_seconds=300, expected_reference_children=1,
        attempted_reference_children=0, actual=None, complete_readback=None,
        fixture=contract["fixture"], native_executed=False, full_frontend_qualified=False,
        canonical_default_changed=False, global_coverage_counts_changed=False)
    def save():
        c.dump(output / "report.json", report)
    save()
    try:
        report["attempted_reference_children"] = 1
        save()
        try:
            receipt = custodian.supervise(supervisor, argv, execution, 300, c.ROOT, reads.bind)
            report["actual"] = receipt
        finally:
            source = execution / "runner.json"
            if source.exists():
                raw, fact = c.whole(source)
                with (execution / "process.json").open("xb") as stream:
                    stream.write(raw)
                c.need(c.whole(execution / "process.json", c.identity(raw))[0] == raw,
                       "complete unchanged original process receipt copied")
                report["original_process_file"] = fact
            save()
        conclusion = pure.read(actual, execution)
        c.dump(output / "readback.json", conclusion)
        report["complete_readback"] = c.whole(output / "readback.json")[1]
        c.recheck(observed)
        report["complete_source_inputs"] = observed
        report["complete_supervisor_inputs"] = reads.unchanged()
        report["status"] = "PASS_COMPLETE_FINITE_PUBLIC_AUTOGRAD_REFERENCE_APPLICATION"
        save()
        print(report["status"], flush=True)
    except BaseException as error:
        report["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        save()
        raise


if __name__ == "__main__":
    main()
