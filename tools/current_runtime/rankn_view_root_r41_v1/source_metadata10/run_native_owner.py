#!/usr/bin/env python3
"""Run the complete original metadata10 worker and physical qualifier on root64."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def context(args):
    here = Path(__file__).absolute().parent
    B = load(here / "bind_owner.py", "_root64_native_metadata_binding")
    assert B.pin((here / "bind_owner.py").read_bytes()) == {
        "bytes": 8518, "sha256": "3752cb57fca6a14634822e887844cd0940b02ea9bba86177ffeade090ea9fa66"}
    qpath = here.parent / "source_parameter125127/qualify.py"
    assert B.pin(qpath.read_bytes()) == dict(bytes=B.PARAMETER_QUALIFIER[0], sha256=B.PARAMETER_QUALIFIER[1])
    Q = load(qpath, "_root64_native_metadata_inputs")
    inputs = Q.Inputs()
    inputs.bind(Path(__file__).absolute())
    inputs.bind(here / "bind_owner.py")
    inputs.bind(qpath)
    inputs.bind(Path(sys.executable).resolve(strict=True))
    return B, Q, inputs


def controller(args, B, Q, inputs):
    out = args.output / "controller"
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.root64.metadata10.complete-native-controller.v1",
                  status="RUNNING", native_executed=False, Torch_executed=False,
                  original_worker_and_qualifier_unchanged=True,
                  original_comparison_and_reference_unchanged=True,
                  numerical_qualified=False, default_promotion_qualified=False)
    try:
        proof = B.derive(args.consumer, args.native, out / "metadata10-current", inputs)
        Q.save(out / "product-binding.json", proof)
        scripts = out / "metadata10-current"
        ppath = args.consumer / "tests/current_runtime_process.py"
        original_process = inputs.bind(ppath, "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        assert len(original_process) == 9586
        process = Q.module(ppath, original_process, "_root64_metadata_original_process")
        execution = out / "execution"
        execution.mkdir()
        worker_result = out / "actual"
        argv = [sys.executable, "-I", "-S", "-B", str(scripts / "worker.py"),
                "--repository", str(args.consumer),
                "--build-directory", str(args.native),
                "--expected-build-sha256", proof["actual_build_sha256"],
                "--output", str(worker_result)]
        Q.save(out / "worker-request.json", dict(argv=argv, timeout_seconds=args.timeout,
                                                original_process_source=B.pin(original_process)))
        receipt = process.execute(argv, execution, args.timeout, cwd=args.consumer, mirror_stderr=False)
        Q.save(out / "worker-receipt-copy.json", receipt)
        report["worker_exit_code"] = receipt.get("exit_code")
        assert (worker_result / "report.json").is_file(), "original worker did not produce its report"
        original_report = json.loads(inputs.bind(worker_result / "report.json"))
        report["worker_status"] = original_report["status"]
        report["native_executed"] = original_report.get("native_executed")
        report["worker_error"] = original_report.get("error")
        qualifier_path = scripts / "qualify.py"
        qualifier = Q.module(qualifier_path, inputs.bind(qualifier_path), "_root64_original_metadata_physical_qualifier")
        try:
            counts = qualifier.qualify_metadata10(
                original_report, args.consumer, args.native,
                proof["actual_build_sha256"], worker_result, inputs, execution)
        except BaseException:
            report["physical_qualification_error"] = traceback.format_exc()
            raise
        assert receipt["exit_code"] == 0 and counts["cases"] == counts["native_sessions"] == 10
        assert counts["native_EOF_observations"] == 20
        assert original_report["native_executed"] is True
        Q.save(out / "physical-readback.json", counts)
        report.update(status="PASS_ALL10_ORIGINAL_METADATA_AND_PHYSICAL_READBACK",
                      counts=counts, numerical_qualified=True, all_ten_original_recipes=True,
                      original_versions_without_offsets=True,
                      product_binding=B.pin((out / "product-binding.json").read_bytes()))
    except BaseException:
        report.update(status="FAIL_ORIGINAL_METADATA10_PRESERVED", error=traceback.format_exc())
    try:
        inputs.recheck()
        report["all_inputs_unchanged"] = True
    except BaseException:
        report.update(status="FAIL_ORIGINAL_METADATA10_PRESERVED",
                      input_recheck_error=traceback.format_exc(), all_inputs_unchanged=False)
    Q.save(out / "inputs-after.json", inputs.records)
    report["inputs_after"] = B.pin((out / "inputs-after.json").read_bytes())
    Q.save(out / "report.json", report)
    print(json.dumps(dict(status=report["status"], native_executed=report["native_executed"],
                          numerical_qualified=report["numerical_qualified"])), flush=True)
    return 0 if report["status"] == "PASS_ALL10_ORIGINAL_METADATA_AND_PHYSICAL_READBACK" else 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "consumer", "native", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--timeout", type=int, default=1200)
    p.add_argument("--internal-controller", action="store_true")
    args = p.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    assert all(x.is_absolute() for x in (args.repository, args.consumer, args.native, args.output))
    assert not args.output.is_relative_to(args.consumer) and not args.output.is_relative_to(args.native)
    assert args.timeout > 0
    B, Q, inputs = context(args)
    if args.internal_controller:
        return controller(args, B, Q, inputs)
    args.output.mkdir(parents=True, exist_ok=False)
    adapter_path = args.repository / "tools/current_runtime/rankn_f64_entry_r41_v1/proc_supervisor_adapter.py"
    supervisor_path = args.repository / "tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py"
    raw_adapter = inputs.bind(adapter_path, "7a183f0651a53e02ffea888f372fb5eb01118e9daa336be623ac306ba8333cff")
    assert len(raw_adapter) == 17111
    raw_supervisor = inputs.bind(supervisor_path, "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39")
    assert len(raw_supervisor) == 29904
    adapter = Q.module(adapter_path, raw_adapter, "_root64_metadata_explicit_proc_stat")
    supervisor, binding = adapter.prepare(supervisor_path, raw_supervisor)
    argv = [sys.executable, "-I", "-S", "-B", str(Path(__file__).absolute()),
            "--repository", str(args.repository), "--consumer", str(args.consumer),
            "--native", str(args.native), "--output", str(args.output),
            "--timeout", str(args.timeout), "--internal-controller"]
    Q.save(args.output / "outer-request.json", dict(argv=argv, timeout_seconds=args.timeout+60,
                                                   explicit_supervisor_children="proc-stat",
                                                   process_source_binding=binding))
    with (args.output / "controller.stdout").open("xb") as stdout:
        with (args.output / "controller.stderr").open("xb") as stderr:
            receipt = supervisor.supervise(argv, stdout, stderr, args.timeout+60)
            stdout.flush()
            stderr.flush()
            os.fsync(stdout.fileno())
            os.fsync(stderr.fileno())
    Q.save(args.output / "outer-supervision.json", receipt)
    verified = adapter._verify_receipt(supervisor, receipt)
    inputs.recheck()
    Q.save(args.output / "outer-inputs-after.json", inputs.records)
    summary = dict(schema="heptatorch.root64.metadata10.outer-supervision.v1",
                   status="PASS" if receipt["status"] == "PASS" and receipt["exit_code"] == 0 else "FAIL_PRESERVED",
                   exit_code=receipt["exit_code"], cleanup_identity_validation=verified,
                   all_owned_children_reaped=True, actual_subreaper=True,
                   explicit_supervisor_children="proc-stat", all_inputs_unchanged=True,
                   controller_stdout=B.pin((args.output / "controller.stdout").read_bytes()),
                   controller_stderr=B.pin((args.output / "controller.stderr").read_bytes()),
                   physical_native_result="controller/report.json",
                   default_promotion_qualified=False)
    Q.save(args.output / "supervision-summary.json", summary)
    print(json.dumps(dict(status=summary["status"], exit_code=summary["exit_code"],
                          original_metadata_report="controller/report.json")), flush=True)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
