#!/usr/bin/env python3
"""Strict original variable traversal GC execution and independent trace comparison."""
import argparse
import gc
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
            and value.dtype is torch.float32 and tuple(value.shape) == (10,),
            "actual original default CPU F32 input")
    return {"raw": bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex(),
            "shape": list(value.shape), "stride": list(value.stride()),
            "storage_offset": value.storage_offset(), "dtype": str(value.dtype),
            "device": value.device.type, "requires_grad": bool(value.requires_grad),
            "is_leaf": bool(value.is_leaf)}

def observe(torch, cu, cls, path, selection):
    case = cls(METHOD)
    require(case.precision == 0 and case.rel_tol == 0 and cls.assertEqual is cu.TestCase.assertEqual,
            "original TestCase and tolerance")
    samples, events = [], []
    original_randn, original_collect = torch.randn, gc.collect
    backward_code = torch.Tensor.backward.__code__
    def randn(*args, **kwargs):
        caller = inspect.currentframe().f_back
        require(direct_original_location(caller, path), "original outer/nested factory location")
        index = len(samples)
        require(index < 2 and caller.f_lineno == selection["factory_lines"][index],
                "original factory order and source line")
        expected = ((10,), {"requires_grad": True}) if index == 0 else (((10,),), {})
        require(args == expected[0] and kwargs == expected[1], "forward the exact original factory arguments")
        before = bytes(torch.get_rng_state().tolist()).hex()
        value = original_randn(*args, **kwargs)
        after = bytes(torch.get_rng_state().tolist()).hex()
        samples.append({"index":index, "line":caller.f_lineno, "args":pack(args), "kwargs":pack(kwargs),
                        "rng_before":before, "rng_after":after, "tensor":snapshot(torch,value)})
        return value
    def profile(frame, event, arg):
        if event == "c_call" and direct_original_location(frame, path):
            if arg is original_collect:
                events.append({"operation":"gc.collect", "line":frame.f_lineno})
            elif getattr(arg, "__name__", None) == "view":
                require(type(arg.__self__) is torch.Tensor, "actual original Tensor.view")
                events.append({"operation":"view", "line":frame.f_lineno})
        elif (event == "call" and frame.f_code is backward_code
              and direct_original_location(frame.f_back, path)):
            require(type(frame.f_locals["self"]) is torch.Tensor, "actual original Tensor.backward")
            events.append({"operation":"backward", "line":frame.f_back.f_lineno})
    result = {"method":METHOD, "status":"RUNNING", "samples":samples, "events":events,
              "original_setup_seed":cu.SEED, "original_method_assertions":0,
              "original_nested_cycle_and_gc_call_unchanged":True,
              "observer_retains_tensor_or_node_or_frame":False}
    setup = False
    try:
        require(sys.byteorder == "little", "original little-endian input bytes")
        case.setUp()
        setup = True
        require(cu.SEED == 1234 and torch.get_default_dtype() is torch.float32 and torch.is_grad_enabled(),
                "actual original seed and defaults")
        require(sys.getprofile() is None, "no existing profile hook")
        torch.randn = randn
        sys.setprofile(profile)
        getattr(case, METHOD)()
        sys.setprofile(None)
        torch.randn = original_randn
        require(gc.collect is original_collect, "original GC function unchanged")
        check_samples(samples)
        check_trace(events, selection)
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
    require(native["status"] == "OBSERVED_COMPLETE_NATIVE_METHOD", "completed original native method")
    check_samples(native["samples"])
    check_trace(native["events"], selection)
    case.assertEqual(reference["samples"], native["samples"], **ASSERT_DEFAULTS)
    case.assertEqual(reference["events"], native["events"], **ASSERT_DEFAULTS)
    return {"status":"PASS", "original_test_cases":1, "original_method_assertions":0,
            "original_view_calls":2, "original_GC_calls":1, "original_backward_calls":1,
            "independent_transport_comparisons":2, "transport_checks_are_original_assertions":False,
            "generic_variable_traversal_GC_only":True, "mean_graph_qualified":False,
            "all_Node_lifetime_contracts_qualified":False}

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
    report = {"schema": "heptatorch.fixed-variable-traverse.reference.v1",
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
            oracle = runpy.run_path(str(ROOT / "tests/pytorch_oracle.py"), run_name="fixed_variable_traverse_reference_only")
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
            require(prior["status"] == "OBSERVED_ORIGINAL_VARIABLE_TRAVERSE_REFERENCE"
                    and prior["original"] == observed and prior["selection"] == selection,
                    "exact original input RNG records and whole reference trace reproduced")
            require(native["status"] == "OBSERVED_NATIVE_VARIABLE_TRAVERSE_METHOD"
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
        report["status"] = ("OBSERVED_ORIGINAL_VARIABLE_TRAVERSE_REFERENCE" if phase["phase"] == "capture"
                            else "OBSERVED_ORIGINAL_VARIABLE_TRAVERSE_COMPARISON")
        report["mean_graph_qualified"] = False
        report["all_Node_lifetime_contracts_qualified"] = False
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
