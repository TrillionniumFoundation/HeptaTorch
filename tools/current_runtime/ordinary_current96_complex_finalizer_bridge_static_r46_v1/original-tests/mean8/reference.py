#!/usr/bin/env python3
"""Run only the two fixed upstream CPU F32 mean methods, with original assertions."""
import argparse
import ast
import copy
import importlib
import inspect
import json
import os
from pathlib import Path
import runpy
import sys
import types
import unittest

from common import (METHODS, EXPECTED_CALLS, check_inputs, content_identity, enc, error_record,
                    pack, pin, put, read_pin, require, sha, unpack, verify_call)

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
    require(value.device.type == "cpu" and value.dtype == torch.float32
            and not value.requires_grad and value.ndim <= 4
            and value.numel() <= 262144, "selected original CPU F32 no-grad tensor")
    raw = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
    return {"raw": raw.hex(), "shape": list(value.shape), "dtype": str(value.dtype),
            "requires_grad": bool(value.requires_grad)}

def restore_native_result(torch, row):
    require(row["dtype"] == "torch.float32" and row["requires_grad"] is False,
            "native result retains actual F32 no-grad identity")
    shape = row["shape"]
    require(isinstance(shape, list) and len(shape) <= 4
            and all(type(x) is int and x >= 0 for x in shape), "actual native result shape")
    count = 1
    for size in shape:
        count *= size
    raw = bytes.fromhex(row["raw"])
    require(len(raw) == count * 4, "complete actual native F32 result bytes")
    if raw:
        return torch.frombuffer(bytearray(raw), dtype=torch.float32).clone().reshape(shape)
    return torch.empty(shape, dtype=torch.float32, device="cpu")

def original_test_class(torch, common_utils, ReductionOpInfo):
    source = (SUITE / "original/test_reductions.py").read_bytes()
    tree = ast.parse(source)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "TestReductions"]
    require(len(classes) == 1, "single complete original TestReductions class")
    original = classes[0]
    require(ast.dump(original.bases[0], include_attributes=False) == "Name(id='TestCase', ctx=Load())"
            and len(original.bases) == 1 and not original.keywords and not original.decorator_list,
            "unchanged original TestCase inheritance")
    selected = ("_test_ref",) + METHODS
    functions = {}
    adaptations = []
    for name in selected:
        rows = [n for n in original.body if isinstance(n, ast.FunctionDef) and n.name == name]
        require(len(rows) == 1, "unique original selected method")
        node = copy.deepcopy(rows[0])
        old = ast.dump(node, include_attributes=False)
        decorators = [ast.dump(x, include_attributes=False) for x in node.decorator_list]
        node.decorator_list = []
        check = copy.deepcopy(node)
        check.decorator_list = copy.deepcopy(rows[0].decorator_list)
        require(ast.dump(check, include_attributes=False) == old, "only fixed-device selection removes decorators")
        functions[name] = node
        adaptations.append({"method": name, "removed_selection_decorators": decorators,
                            "original_body_AST_unchanged": True,
                            "original_line": rows[0].lineno, "original_end_line": rows[0].end_lineno})
    selected_class = copy.deepcopy(original)
    selected_class.body = [functions[name] for name in selected]
    module = ast.fix_missing_locations(ast.Module(body=[selected_class], type_ignores=[]))
    module_name = "fixed_upstream_mean_cpu_selection"
    require(module_name not in sys.modules, "fresh selected original-method module")
    selected_module = types.ModuleType(module_name)
    selected_module.__file__ = str(SUITE / "original/test_reductions.py")
    namespace = selected_module.__dict__
    namespace.update(torch=torch, ReductionOpInfo=ReductionOpInfo,
                     TestCase=common_utils.TestCase, make_tensor=torch.testing.make_tensor)
    sys.modules[module_name] = selected_module
    exec(compile(module, selected_module.__file__, "exec"), namespace)
    cls = namespace["TestReductions"]
    require(cls.assertEqual is common_utils.TestCase.assertEqual
            and cls.setUp is common_utils.TestCase.setUp
            and cls.tearDown is common_utils.TestCase.tearDown,
            "original assertEqual and setup/teardown, with no replacement")
    return cls, adaptations

def original_mean_op(torch, np, core, reference_reduction_numpy, floating_and_complex_types_and):
    namespace = {"torch": torch, "np": np, "unittest": unittest,
                 "ReductionOpInfo": core.ReductionOpInfo, "DecorateInfo": core.DecorateInfo,
                 "ErrorInput": core.ErrorInput, "SampleInput": core.SampleInput,
                 "make_tensor": torch.testing.make_tensor,
                 "floating_and_complex_types_and": floating_and_complex_types_and,
                 "reference_reduction_numpy": reference_reduction_numpy}
    error_source = (SUITE / "original/error_inputs_mean.py.txt").read_bytes()
    error_tree = ast.parse(error_source)
    require(len(error_tree.body) == 1 and isinstance(error_tree.body[0], ast.FunctionDef)
            and error_tree.body[0].name == "error_inputs_mean", "exact unused original error generator definition")
    exec(compile(error_tree, str(SUITE / "original/error_inputs_mean.py.txt"), "exec"), namespace)
    expression = ast.parse((SUITE / "original/mean_OpInfo_excerpt.py.txt").read_bytes(), mode="eval")
    value = eval(compile(expression, str(SUITE / "original/mean_OpInfo_excerpt.py.txt"), "eval"), namespace)
    require(type(value) is tuple and len(value) == 1, "original single mean OpInfo expression")
    op = value[0]
    require(type(op) is core.ReductionOpInfo and op.name == "mean" and op.op is torch.mean
            and op.identity is None and op.promotes_int_to_float is True
            and op.supports_multiple_dims is True and op.nan_policy == "propagate",
            "unchanged original mean reduction contract")
    for method in METHODS:
        active = [x for x in op.decorators
                  if isinstance(x, core.DecorateInfo)
                  and x.is_active("TestReductions", method, "cpu", torch.float32, {})]
        require(not active, "no original skip or tolerance override applies to the CPU F32 selection")
    return op

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    out = args.output.resolve()
    phase = json.loads(out.with_name(out.name + ".binding.json").read_bytes())
    q = phase["request"]
    fixed, files, source, cold = check_inputs(q, ROOT, SUITE)
    require(phase["phase"] in ("capture", "compare") and Path.cwd().resolve() == ROOT
            and not sys.flags.optimize and sys.flags.dont_write_bytecode,
            "exact reference phase, cwd and -B")
    require(not out.exists(), "fresh reference result")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.fixed-mean-original-methods.reference.v1",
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
            oracle = runpy.run_path(str(ROOT / "tests/pytorch_oracle.py"), run_name="fixed_mean_reference_only")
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
        import numpy as np
        from torch.testing._internal import common_utils
        from torch.testing._internal.opinfo import core
        from torch.testing._internal.opinfo.utils import reference_reduction_numpy
        from torch.testing._internal.common_dtype import floating_and_complex_types_and
        require(Path(expecttest.__file__).resolve() == dependency / "expecttest/__init__.py"
                and sha(Path(expecttest.__file__).read_bytes()) == fixed["expecttest"]["module_sha256"]
                and expecttest.ACCEPT is None, "actual unchanged fixed expecttest 0.3.0")
        for module_name, expected in fixed["original_Torch_module_files"].items():
            module = importlib.import_module(module_name)
            p = Path(module.__file__).resolve()
            require(pin(p.read_bytes()) == expected, "whole original comparison/argument module: " + module_name)
            files[str(p)] = {"path": str(p), **expected}
        creation = importlib.import_module("torch.testing._creation")
        require(torch.testing.make_tensor is creation.make_tensor, "original make_tensor callable")
        require(common_utils.SEED == 1234 and common_utils.TestCase.__bases__ == (expecttest.TestCase,)
                and torch.backends.cpu.get_cpu_capability() == "AVX2"
                and torch.get_num_threads() == 1, "original setup seed, TestCase base and pinned CPU environment")
        cls, adaptations = original_test_class(torch, common_utils, core.ReductionOpInfo)
        op = original_mean_op(torch, np, core, reference_reduction_numpy, floating_and_complex_types_and)
        report["selection_adapter"] = adaptations
        report["expecttest_source"] = custody.identity(expecttest.__file__)
        report["original_TestCase"] = custody.identity(common_utils.__file__)
        expected_capture = actual = None
        if phase["phase"] == "compare":
            expected_capture = json.loads(read_pin(phase["capture_report"]))
            actual = json.loads(read_pin(phase["native_report"]))
            require(expected_capture["status"] == "OBSERVED_ORIGINAL_MEAN_REFERENCE"
                    and expected_capture["total_calls"] == 8
                    and actual["status"] == "OBSERVED_NATIVE_MEAN_CALLS"
                    and actual["capture_report"] == phase["capture_report"]
                    and actual["native"] == q["native"], "same complete captured inputs and actual native result")
        original_callable = op.op
        for method in METHODS:
            group = {"method": method, "status": "RUNNING", "calls": []}
            instance = cls(method)
            require(instance.precision == 0 and instance.rel_tol == 0,
                    "no custom comparison tolerance or precision override")
            setup_done = False
            current_input = None
            def dispatch(value, *positional, **keywords):
                nonlocal current_input
                index = len(group["calls"])
                verify_call(method, index, positional, keywords)
                before = snapshot(torch, value)
                if current_input is None:
                    current_input = value
                require(value is current_input, "the original method reuses its one input tensor")
                rng = bytes(torch.get_rng_state().tolist())
                call = {"method": method, "index": index, "input": before,
                        "args": pack(positional), "kwargs": pack(keywords)}
                if phase["phase"] == "capture":
                    result = original_callable(value, *positional, **keywords)
                else:
                    old_group = next(x for x in expected_capture["methods"] if x["method"] == method)
                    old = old_group["calls"][index]
                    require({k: old[k] for k in call} == call,
                            "all original make_tensor bytes and generated arguments reproduced exactly")
                    native_group = next(x for x in actual["methods"] if x["method"] == method)
                    native_call = native_group["calls"][index]
                    require(native_call["input"] == before and native_call["args"] == call["args"]
                            and native_call["kwargs"] == call["kwargs"], "native call consumed exact original input")
                    if native_call["status"] != "RETURNED":
                        raise RuntimeError("native original mean call failed: " + json.dumps(native_call["error"], sort_keys=True))
                    result = restore_native_result(torch, native_call["result"])
                call["result"] = snapshot(torch, result)
                require(snapshot(torch, value) == before and bytes(torch.get_rng_state().tolist()) == rng,
                        "one mean dispatch preserves original input and RNG")
                group["calls"].append(call)
                report["calls"].append(call)
                return result
            op.op = dispatch
            try:
                instance.setUp()
                setup_done = True
                if method == "test_ref_small_input":
                    getattr(instance, method)("cpu", torch.float32, op)
                else:
                    getattr(instance, method)("cpu", op)
                require(len(group["calls"]) == len(EXPECTED_CALLS[method]), "complete original method calls")
                group["status"] = "PASS"
            except BaseException as error:
                group["status"] = "FAIL"
                group["error"] = error_record(error)
            finally:
                op.op = original_callable
                try:
                    if setup_done:
                        instance.tearDown()
                    require(instance.doCleanups(), "all original TestCase cleanups completed")
                except BaseException as error:
                    group["status"] = "FAIL"
                    group["cleanup_error"] = error_record(error)
            report["methods"].append(group)
            put(out / (method + ".json"), group)
        report["total_calls"] = len(report["calls"])
        report["passed_methods"] = sum(g["status"] == "PASS" for g in report["methods"])
        report["expected_methods"] = 2
        report["expected_calls"] = 8
        if phase["phase"] == "capture":
            require(report["passed_methods"] == 2 and report["total_calls"] == 8,
                    "both original Torch reference methods must capture all eight calls")
        report["comparison_status"] = ("PASS" if report["passed_methods"] == 2
                                       and report["total_calls"] == 8 else "FAIL")
        custody.finish_reference(capture)
        for record in files.values():
            require(pin(Path(record["path"]).read_bytes()) == content_identity(record),
                    "every original test/framework/dependency input remains unchanged")
        report["inputs"] = files
        report["status"] = ("OBSERVED_ORIGINAL_MEAN_REFERENCE" if phase["phase"] == "capture"
                            else "OBSERVED_ORIGINAL_MEAN_COMPARISON")
        report["original_assertEqual_and_method_bodies_unchanged"] = True
        report["no_other_test_or_qualification_inherited"] = True
    except BaseException as error:
        if capture is not None:
            custody.finish_capture(capture)
        report.update(status="FAIL", error=error_record(error))
    put(out / "report.json", report)
    print(json.dumps({k: report.get(k) for k in ("status", "phase", "passed_methods", "total_calls", "comparison_status", "error")},
                     sort_keys=True), flush=True)
    return 0 if report["status"] != "FAIL" else 1

if __name__ == "__main__":
    raise SystemExit(main())
