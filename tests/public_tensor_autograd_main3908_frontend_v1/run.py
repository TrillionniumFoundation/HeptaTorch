#!/usr/bin/env python3
"""Run the finite Tensor observations in two real isolated CPython processes."""
import argparse
import importlib.util
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_tensor_runner_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def run(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "the isolated original supervision host")
    contract, installed, observed = c.installation(args.installation)
    build = args.build.resolve(strict=True)
    upstream = args.upstream.resolve(strict=True)
    owner_path = upstream / "tools/hia_selfhost_process_owner.py"
    owner = c.module(owner_path, "public_tensor_fixed_process_owner", contract["process_owner"])
    unused, owner_fact = c.whole(owner_path, contract["process_owner"])
    observed[str(owner_path)] = owner_fact
    pure = c.module(HERE / "readback.py", "public_tensor_finite_pure",
                    contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/readback.py"])
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh whole application directory")
    output.mkdir(parents=True)
    result = dict(schema="heptatorch.public.tensor-autograd-two-cold-execution.v1",
        status="FAIL_INCOMPLETE_PUBLIC_TENSOR_AUTOGRAD_APPLICATION", source=contract["source"], native=contract["native"],
        build=str(build), installation=str(args.installation.resolve()), output=str(output),
        expected_owned_processes=2, actual_owned_processes_started=0, records=[], complete_readback=[],
        qualification_seconds=180, cleanup_seconds=3, environment=contract["environment"],
        original_dtype_gate_unchanged=True, original_HIA_source_unchanged=False,
        native_variant="main3908-exp", old_image_qualification_transferred=False,
        full_frontend_qualified=False, canonical_default_changed=False,
        global_coverage_counts_changed=False)
    def save():
        c.dump(output / "report.json", result)
    save()
    try:
        for side in ("a", "b"):
            parent = output / side
            process = parent / "process"
            process.mkdir(parents=True)
            selected = parent / "actual"
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / "observe.py"),
                "--installation", str(args.installation.resolve()), "--build", str(build),
                "--side", side, "--output", str(selected)]
            record = dict(side=side, output=str(selected), process_directory=str(process),
                actual_argv=argv, actual_cwd=installed["package_root"], status="STARTING")
            result["records"].append(record)
            result["actual_owned_processes_started"] += 1
            save()
            receipt = owner.run_owned(argv, cwd=installed["package_root"], env=contract["environment"],
                stdout_path=process / "stdout.raw", stderr_path=process / "stderr.raw",
                receipt_path=process / "owner.json", qualification_seconds=180, cleanup_seconds=3)
            record.update(actual=receipt, stdout=c.whole(process / "stdout.raw")[1],
                          stderr=c.whole(process / "stderr.raw")[1], status="ORIGINAL_RECEIPT_RECEIVED")
            save()
            pure.process_receipt(record, c, contract)
            conclusion = pure.review_observation(contract, installed, selected, side)
            result["complete_readback"].append(conclusion)
            record["status"] = "PASS_FINITE_NATIVE_APPLICATION"
            save()
        c.need(len(result["complete_readback"]) == 2 and result["actual_owned_processes_started"] == 2,
               "both full finite actual applications")
        c.recheck(observed)
        result["complete_inputs"] = observed
        result["status"] = "PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_BOTH_COLD_APPLICATIONS"
        save()
        print(result["status"], flush=True)
        return result
    except BaseException:
        result["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("installation", "build", "upstream", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
