#!/usr/bin/env python3
"""Strict original next_functions capture and original integer comparison."""
import argparse
import importlib
import inspect
import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from common import *
from selection import reference_class, direct_original_location
SUITE = Path(__file__).resolve().parent
ROOT = SUITE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import pinned_reference_custody as custody

def bind(path, expected=None):
    raw = Path(path).read_bytes()
    if expected is not None:
        require(sha(raw) == expected, "complete reference input")
    return raw

def snapshot(torch, value):
    require(type(value) is torch.Tensor and value.device.type == "cpu"
            and value.dtype is torch.float32 and tuple(value.shape) == (5, 5),
            "actual original default CPU F32 input")
    return {"raw": bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex(),
            "shape": list(value.shape), "stride": list(value.stride()),
            "storage_offset": value.storage_offset(), "dtype": str(value.dtype),
            "device": value.device.type, "requires_grad": bool(value.requires_grad),
            "is_leaf": bool(value.is_leaf)}

def observe(torch, cu, cls, path, selection):
    case = cls(METHOD)
    require(case.precision == 0 and case.rel_tol == 0 and cls.assertEqual is cu.TestCase.assertEqual,
            "original TestCase tolerance and comparer")
    contract = identity_assertion_contract(cls)
    samples, events = [], []
    original_randn = torch.randn
    codes = {getattr(unittest.TestCase, name).__code__: name for name in IDENTITY_ASSERTIONS}
    codes[cu.TestCase.assertEqual.__code__] = "assertEqual"
    def randn(*args, **kwargs):
        caller = inspect.currentframe().f_back
        require(direct_original_location(caller, path), "both actual draws originate in the original method")
        index = len(samples)
        require(index < 2 and caller.f_lineno == selection["factory_lines"][index],
                "original factory order and location")
        require(args == (5, 5) and kwargs == {"requires_grad": True},
                "forward exactly the original randn arguments, without a dtype/device override")
        before = bytes(torch.get_rng_state().tolist()).hex()
        result = original_randn(*args, **kwargs)
        after = bytes(torch.get_rng_state().tolist()).hex()
        samples.append({"index": index, "line": caller.f_lineno, "args": pack(args),
                        "kwargs": pack(kwargs), "rng_before": before, "rng_after": after,
                        "tensor": snapshot(torch, result)})
        return result
    def profile(frame, event, arg):
        if event != "call" or frame.f_code not in codes:
            return
        if not direct_original_location(frame.f_back, path):
            return
        require(frame.f_locals["self"] is case, "actual original TestCase instance")
        row = assertion_projection(codes[frame.f_code], frame.f_locals)
        row["line"] = frame.f_back.f_lineno
        events.append(row)
    result = {"method": METHOD, "status": "RUNNING", "samples": samples, "events": events,
              "identity_assertions": contract, "original_setup_seed": cu.SEED,
              "assertEqual_replaced": False, "identity_assertions_replaced": False,
              "observer_retains_tensor_or_node_or_frame": False}
    setup = False
    try:
        require(sys.byteorder == "little", "captured original little-endian bytes")
        case.setUp()
        setup = True
        require(cu.SEED == 1234 and torch.get_default_dtype() is torch.float32
                and torch.is_grad_enabled(), "actual original setup/defaults, without replacement")
        require(sys.getprofile() is None, "no prior profiler")
        torch.randn = randn
        sys.setprofile(profile)
        getattr(case, METHOD)()
        sys.setprofile(None)
        torch.randn = original_randn
        check_samples(samples)
        check_trace(events, selection["assertion_lines"])
        result["status"] = "PASS_ORIGINAL_TORCH_METHOD"
    except BaseException as error:
        sys.setprofile(None)
        result.update(status="FAIL_ORIGINAL_TORCH_METHOD", error=error_record(error))
    finally:
        torch.randn = original_randn
        try:
            if setup:
                case.tearDown()
            require(case.doCleanups(), "original cleanups")
        except BaseException as error:
            result.update(status="FAIL_ORIGINAL_TORCH_METHOD", cleanup_error=error_record(error))
    return result, case

def compare(case, reference, native, selection):
    require(reference["samples"] == native["samples"], "both actual original random input records")
    require(reference["identity_assertions"] == native["identity_assertions"],
            "same full original stdlib identity assertions and interpreter file")
    check_trace(native["events"], selection["assertion_lines"])
    require(reference["events"] == native["events"],
            "all nine actual assertion arguments, type names, identities, lines and order")
    records = []
    for index, event in enumerate(native["events"]):
        if event["kind"] == "assertEqual":
            case.assertEqual(event["x"], event["y"], **event["options"])
            records.append({"index": index, "line": event["line"],
                            "comparer": "original TestCase.assertEqual",
                            "options": event["options"]})
        else:
            require(event["relation"] is True, "actual backend identity assertion must have succeeded")
    require(len(records) == 4, "all four original integer assertions")
    return {"status": "PASS", "original_test_cases": 1, "original_assertions": 9,
            "original_native_identity_assertions": 5, "original_deferred_integer_assertions": 4,
            "records": records, "general_graph_structure_only": True,
            "mean_graph_qualified": False, "lifetime_or_saved_metadata_qualified": False,
            "cross_backend_trace_checks_counted_as_upstream_assertions": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    phase = json.loads(out.with_name(out.name + ".binding.json").read_bytes())
    q = phase["request"]
    fixed, files, source, cold = check_inputs(q, ROOT, SUITE)
    require(phase["phase"] in ("capture", "compare") and Path.cwd().resolve() == ROOT
            and not sys.flags.optimize and sys.flags.dont_write_bytecode,
            "exact reference phase, cwd and -B")
    require(not out.exists(), "fresh reference result")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.fixed-next-functions.reference.v1",
              "status": "RUNNING", "phase": phase["phase"], "methods": [], "calls": [],
              "Torch_executed": False, "native_executed": False, "compiler_executed": False,
              "actual_process": {"pid": os.getpid(), "argv": sys.orig_argv,
                                 "python": custody.identity(sys.executable)}}
    capture = None
    try:
        for path in custody.source_files(ROOT):
            files[str(path)] = custody.identity(path)
        for name in ("build/pytorch-install.json", "build/pytorch-reference-support-install.json"):
            p = ROOT / name
            files[str(p)] = custody.identity(p)
        dependency = SUITE / "dependencies/expecttest-0.3.0"
        require("expecttest" not in sys.modules and not os.environ.get("EXPECTTEST_ACCEPT"),
                "real fixed expecttest dependency, without acceptance mode")
        sys.path.insert(0, str(dependency))
        capture = custody.begin(ROOT, out, __file__, False)
        old_argv = sys.argv
        try:
            sys.argv = [str(ROOT / "tests/pytorch_oracle.py"), str(out / "NO_NATIVE_EXECUTION"),
                        str(out / "oracle-provenance.json"), str(ROOT / "compatibility/pytorch-oracle-lock.json")]
            oracle = runpy.run_path(str(ROOT / "tests/pytorch_oracle.py"), run_name="fixed_next_functions_reference_only")
        finally:
            sys.argv = old_argv
        torch, provenance = oracle["torch"], oracle["PROVENANCE"]
        require(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
                and all(provenance["checks"].values()), "all original strict Torch provenance checks")
        custody.finish_capture(capture)
        report.update(Torch_executed=True, oracle_provenance=provenance,
                      production_oracle_qualified=True)
        report["reference_custody"] = custody.capture(ROOT, out, __file__, torch, provenance, False, capture)
        import expecttest
        from torch.testing._internal import common_utils
        require(Path(expecttest.__file__).resolve() == dependency / "expecttest/__init__.py"
                and sha(Path(expecttest.__file__).read_bytes()) == fixed["expecttest"]["module_sha256"]
                and expecttest.ACCEPT is None, "actual unchanged fixed expecttest 0.3.0")
        for module_name, expected in fixed["original_Torch_module_files"].items():
            module = importlib.import_module(module_name)
            p = Path(module.__file__).resolve()
            require(pin(p.read_bytes()) == expected, "whole original framework module: " + module_name)
            files[str(p)] = {"path": str(p), **expected}
        require(common_utils.SEED == 1234 and common_utils.TestCase.__bases__ == (expecttest.TestCase,)
                and torch.backends.cpu.get_cpu_capability() == "AVX2"
                and torch.get_num_threads() == 1, "original seed, TestCase base and pinned CPU environment")
        path = SUITE / "original/test_autograd.py"
        cls, selection = reference_class(path.read_bytes(), path, torch, common_utils)
        observed, case = observe(torch, common_utils, cls, path, selection)
        report.update(selection=selection, original=observed)
        require(observed["status"] == "PASS_ORIGINAL_TORCH_METHOD", "complete original Torch method")
        if phase["phase"] == "compare":
            prior = json.loads(read_pin(phase["capture_report"]))
            native = json.loads(read_pin(phase["native_report"]))
            require(prior["status"] == "OBSERVED_ORIGINAL_NEXT_FUNCTIONS_REFERENCE"
                    and prior["original"] == observed and prior["selection"] == selection,
                    "exact original input RNG records and whole reference trace reproduced")
            require(native["status"] == "OBSERVED_NATIVE_NEXT_FUNCTIONS_METHOD"
                    and native["capture_report"] == phase["capture_report"] and native["source"] == q["source"]
                    and native["cold"] == q["cold"] and native["native"] == q["native"],
                    "same actual native capture")
            try:
                report["comparison"] = compare(case, observed, native["original"], selection)
            except BaseException as error:
                report["comparison"] = {"status": "FAIL", "error": error_record(error)}
        custody.finish_reference(capture)
        for row in files.values():
            require(pin(Path(row["path"]).read_bytes()) == content_identity(row), "all actual inputs unchanged")
        report["inputs"] = files
        report["status"] = ("OBSERVED_ORIGINAL_NEXT_FUNCTIONS_REFERENCE" if phase["phase"] == "capture"
                            else "OBSERVED_ORIGINAL_NEXT_FUNCTIONS_COMPARISON")
        report["mean_graph_qualified"] = False
        report["lifetime_or_saved_metadata_qualified"] = False
        report["prior_qualification_transferred"] = False
    except BaseException as error:
        if capture is not None:
            custody.finish_capture(capture)
        report.update(status="FAIL", error=error_record(error))
    put(out / "report.json", report)
    print(json.dumps({"status": report["status"], "phase": phase["phase"],
                      "original_status": report.get("original", {}).get("status"),
                      "comparison_status": report.get("comparison", {}).get("status"),
                      "error": report.get("error")}, sort_keys=True), flush=True)
    return 0 if report["status"] != "FAIL" else 1

if __name__ == "__main__":
    raise SystemExit(main())
