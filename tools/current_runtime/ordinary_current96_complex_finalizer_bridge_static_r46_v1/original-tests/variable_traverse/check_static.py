#!/usr/bin/env python3
"""Check package bytes, unchanged method selection and unbound refusal; run no backend."""
import argparse
import ast
import copy
import hashlib
import itertools
import json
from pathlib import Path
import sys
import types
sys.dont_write_bytecode = True
SUITE = Path(__file__).resolve().parent
ROOT = SUITE.parents[1]
sys.path.insert(0, str(SUITE))
import common as C
import selection as SEL

def source_segment(raw, node):
    lines = raw.splitlines(keepends=True)
    start = min([node.lineno] + [x.lineno for x in getattr(node, "decorator_list", [])])
    return b"".join(lines[start - 1:node.end_lineno])

def verify():
    manifest = json.loads((SUITE / "PACKAGE_FILES.json").read_bytes())
    actual = {str(p.relative_to(SUITE)) for p in SUITE.rglob("*") if p.is_file()}
    C.require(actual == set(manifest["files"]) | {"PACKAGE_FILES.json"}
              and not any(p.is_symlink() for p in SUITE.rglob("*")), "exact package members")
    for rel, expected in manifest["files"].items():
        C.require(not Path(rel).is_absolute() and ".." not in Path(rel).parts
                  and C.pin((SUITE / rel).read_bytes()) == expected, "complete package bytes: " + rel)
    fixed = json.loads((SUITE / "FIXED_INPUTS.json").read_bytes())
    mapping = json.loads((SUITE / "FIXED_UPSTREAM_GRAPH_MAPPING.json").read_bytes())
    C.require(fixed["graph_mapping"] == {"path": "FIXED_UPSTREAM_GRAPH_MAPPING.json",
              **C.pin((SUITE / "FIXED_UPSTREAM_GRAPH_MAPPING.json").read_bytes())}, "whole relative mapping")
    for rel, expected in fixed["framework"].items():
        C.require(C.pin((ROOT / rel).read_bytes()) == expected, "original framework: " + rel)
    for rel, expected in fixed["unchanged_entry_support"].items():
        C.require(C.pin((SUITE / rel).read_bytes()) == expected, "unchanged Owner/dependency: " + rel)
    parsed = {}
    for p in sorted(SUITE.rglob("*.py")):
        raw = p.read_bytes()
        tree = ast.parse(raw, filename=str(p))
        compile(tree, str(p), "exec")
        parsed[str(p.relative_to(SUITE))] = C.pin(raw)
    original = (SUITE / "original/test_autograd.py").read_bytes()
    C.require(C.pin(original) == {k: mapping["method"]["source"][k] for k in ("bytes", "sha256")},
              "complete fixed upstream source")
    cls, method, teardown, attrs, selected = SEL.selected_nodes(original)
    method_raw = source_segment(original, method)
    C.require(method_raw == (SUITE / "original/TestAutograd.test_variable_traverse.py.txt").read_bytes()
              and C.pin(method_raw) == {"bytes": 601,
              "sha256": "77abe36747465110ac499142af686729400dfa8212f654e55435d3c26c27a6ae"},
              "all 601 original method bytes including the complete nested cycle")
    C.require(selected["assertion_lines"] == selected["assertion_names"] == []
              and selected["factory_lines"] == [5369, 5384]
              and selected["operation_locations"] == [
                  {"operation":"view", "line":5370}, {"operation":"view", "line":5371},
                  {"operation":"gc.collect", "line":5382}, {"operation":"backward", "line":5384}],
              "whole original two-view GC/backward method without added self.assert calls")
    C.require(method_raw == original[189350:189951], "original byte interval")
    context = json.loads((SUITE / "original/ORIGINAL_CLASS_CONTEXT.json").read_bytes())
    C.require(source_segment(original, teardown).decode() == context["tearDown_whole_original_utf8"]
              and [ast.unparse(x) for x in attrs] == context["class_level_assignments"]
              and cls.decorator_list == method.decorator_list == [], "original class/setup/teardown scope")
    native_function, native_selection = SEL.native_method(original, SUITE / "original/test_autograd.py", None)
    C.require(native_selection == selected, "native selection compiles the whole same original method")
    fresh = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(method)], type_ignores=[])),
                 str(SUITE / "original/test_autograd.py"), "exec"), fresh)
    C.require(native_function.__code__.co_code == fresh[C.METHOD].__code__.co_code
              and native_function.__code__.co_consts == fresh[C.METHOD].__code__.co_consts
              and native_function.__code__.co_names == fresh[C.METHOD].__code__.co_names,
              "unmodified selected method code; neither callable has been invoked")
    # The complete source remains present. Replacing the selected original members
    # back into their exact original slots must reconstruct the whole original AST.
    reinstated = copy.deepcopy(cls)
    replacement = {C.METHOD: method, "tearDown": teardown}
    for index, node in enumerate(reinstated.body):
        if isinstance(node, ast.FunctionDef) and node.name in replacement:
            reinstated.body[index] = copy.deepcopy(replacement[node.name])
    C.require(ast.dump(reinstated, include_attributes=True) == ast.dump(cls, include_attributes=True),
              "complete class selection inverse including every omitted original member")
    binder = types.ModuleType("static_only_variable_traverse_binder")
    binder.__file__ = str(SUITE / "bind_request.py")
    exec(compile((SUITE / "bind_request.py").read_bytes(), binder.__file__, "exec"), binder.__dict__)
    calls = []
    original_file = binder.ordinary_file
    def forbidden(*args, **kwargs):
        calls.append("unexpected bound read")
        raise AssertionError("unbound validation attempted file access")
    binder.ordinary_file = forbidden
    rejections = []
    try:
        for present in itertools.product((False, True), repeat=4):
            if all(present):
                continue
            q = {"schema": C.SCHEMA}
            for key, yes in zip(C.ACTUAL_FIELDS, present):
                q[key] = {"path": "/not-opened-placeholder", "bytes": 0, "sha256": "0" * 64} if yes else None
            try:
                C.check_ready(q)
            except ValueError as error:
                C.require(str(error).startswith("execution unbound:"), "exact early request rejection")
            else:
                raise AssertionError("unbound request accepted")
            kwargs = {key: "/not-opened-placeholder" if yes else None for key, yes in zip(
                ("source", "cold", "client_root", "reference_python"), present)}
            try:
                binder.prepare_request(**kwargs)
            except ValueError as error:
                C.require(str(error).startswith("binding inputs required:"), "exact early binder rejection")
            else:
                raise AssertionError("unbound binder accepted")
            rejections.append({"present_mask": list(present), "request_rejected": True,
                               "binder_rejected_before_bound_IO": True})
    finally:
        binder.ordinary_file = original_file
    C.require(calls == [], "no missing-input probe touched a bound file")
    native_tree = ast.parse((SUITE / "native.py").read_bytes())
    native_classes = [n.name for n in native_tree.body if isinstance(n, ast.ClassDef)]
    C.require(native_classes == [], "entry defines no Tensor, Node, graph or replacement assertion class")
    calls = [n for n in ast.walk(native_tree) if isinstance(n, ast.Call)]
    C.require(not any(isinstance(n.func, ast.Attribute) and n.func.attr in ("release","collect")
                      for n in calls), "no manual Tensor release or extra GC in the entry")
    C.require(not any(isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)
                      and n.attr in ("_wrap","view","backward") for n in ast.walk(native_tree)),
              "native wrapping/view/backward methods remain unchanged")
    C.require(not any(isinstance(n, ast.Name) and n.id == "ledger" for n in ast.walk(native_tree)),
              "no strong Tensor cleanup ledger")
    C.require("torch" not in sys.modules and "heptatorch" not in sys.modules
              and "numpy" not in sys.modules, "static validation imports no test backend")
    return {"status": "PASS_STATIC_ENTRY_NOT_EXECUTED", "original_test_cases": 1,
            "original_method_bytes": C.pin(method_raw), "original_method_assertions": 0,
            "original_randn_calls": 2, "original_view_calls": 2, "original_GC_calls": 1,
            "original_backward_calls": 1,
            "complete_source": C.pin(original), "selection": selected,
            "whole_class_selection_inverse": True, "AST_and_syntax": parsed,
            "missing_binding_rejections": rejections,
            "actual_source": None, "actual_cold": None, "actual_native": None,
            "actual_reference_python": None, "backend_test_executed": False,
            "generic_variable_traversal_GC_score": None, "mean_graph_qualified": False,
            "all_Node_lifetime_contracts_qualified": False,
            "no_compiler_source_cold_or_Torch_native_execution": True}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C.require(sys.flags.dont_write_bytecode and not sys.flags.optimize, "run with -B and without -O")
    out = args.output.absolute().resolve()
    C.require(not out.exists() and not out.is_relative_to(ROOT)
              and not any(p.is_symlink() for p in (out, *out.parents)), "fresh outside static output")
    result = verify()
    out.parent.mkdir(parents=True, exist_ok=True)
    identity = C.put(out, result)
    print(json.dumps({"status": result["status"], "report": identity,
                      "backend_test_executed": False}, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
