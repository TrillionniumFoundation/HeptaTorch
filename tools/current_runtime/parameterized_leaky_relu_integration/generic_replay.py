#!/usr/bin/env python3
"""Execute the unchanged582-case view-gradient observer through its existing callback."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "strided_view_grad_accumulation/qualify.py"
ORIGINAL_SHA256 = "5fd7d8a662cdc2529810b1f072832710a1a14b9cd468cd6ae1895b893775f92e"

def original_bytes():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular complete582 observer required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the complete original582 observer changed")
    compile(raw, str(ORIGINAL), "exec")
    return raw

def original_api_proof():
    raw = original_bytes()
    tree = ast.parse(raw)
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    result = {}
    for name in ("run", "qualify"):
        node = functions[name]
        assert [arg.arg for arg in node.args.args] == ["args", "source_admission"]
        assert len(node.args.defaults) == 1 and isinstance(node.args.defaults[0], ast.Constant)
        assert node.args.defaults[0].value is None and node.args.vararg is node.args.kwarg is None
        result[name] = hashlib.sha256(ast.get_source_segment(raw.decode(), node).encode()).hexdigest()
    assert raw.count(b"(source_admission or project.verify)") == 1
    return {"original_qualifier_sha256": ORIGINAL_SHA256, "original_qualifier_bytes_unchanged": True,
            "existing_run_callback_api_preserved": True, "source_admission_callback_sites": 1,
            "function_source_sha256": result, "expected_cases": 582,
            "expected_backwards": 582, "expected_retained_gradients": 582, "expected_frames": 4074,
            "original326_preserved": True, "appended_cases": [144, 16, 96],
            "comparison_predicates_replaced": False, "native_execution_performed": False}

def run(args):
    proof = original_api_proof()
    raw = original_bytes()
    spec = importlib.util.spec_from_file_location("full32_generic_complete_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    original = types.ModuleType("full32_preserved_view_gradient_observer")
    original.__file__ = str(ORIGINAL)
    sys.modules[original.__name__] = original
    exec(compile(raw, str(ORIGINAL), "exec"), original.__dict__)
    receipt = dict(proof, schema="heptatorch.full32-generic-source-admission.v1",
                   source_admission="parameterized_leaky_relu_integration.project.verify",
                   only_existing_source_admission_callback_supplied=True,
                   oracle_lock_owned_by_outer_coordinator=True)
    with (args.output / "source-admission-overlay.json").open("x") as stream:
        stream.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    result = original.run(args, source_admission=project.verify)
    assert original_bytes() == raw
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repository", "build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + key, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--second-build", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = run(args)
        print(json.dumps({key: report[key] for key in ("status", "cases", "native_sha256")}), flush=True)
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(
            {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False},
            indent=2, sort_keys=True) + "\n")
        raise

if __name__ == "__main__":
    main()
