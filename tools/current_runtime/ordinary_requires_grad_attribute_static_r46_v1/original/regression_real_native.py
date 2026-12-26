"""Explicit finite public-API regression; not an upstream score or full qualification.

Run only against an explicitly supplied native image. No mock Tensor, metadata,
transport, memory witness, numerical fallback, compiler or source/cold gate exists
in this script. The whole original upstream methods are supplied separately.
"""
import argparse
import hashlib
import importlib
import json
import pathlib
import re
import sys
import traceback

BOOL_ERROR = "requires_grad must be a bool"
LEAF_TRUE_ERROR = "you can only change requires_grad flags of leaf variables."
LEAF_FALSE_ERROR = LEAF_TRUE_ERROR + " If you want to use a computed variable in a subgraph that doesn't require differentiation use var_no_grad = var.detach()."
DTYPE_ERROR = "only Tensors of floating point and complex dtype can require gradients"

def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--client-root", required=True)
    p.add_argument("--binary", required=True)
    p.add_argument("--binary-sha256", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    if re.fullmatch(r"[0-9a-f]{64}", args.binary_sha256) is None:
        p.error("--binary-sha256 must bind an actual image SHA256")
    root = pathlib.Path(args.client_root).resolve()
    manifest = json.loads((pathlib.Path(__file__).parent / "CLIENT14_MANIFEST.json").read_text())
    for rel, rec in manifest.items():
        f = root / rel
        assert f.is_file() and not f.is_symlink()
        assert f.stat().st_size == rec["bytes"] and sha(f) == rec["sha256"], rel
    binary = pathlib.Path(args.binary).resolve()
    assert binary.is_file() and sha(binary) == args.binary_sha256
    out = pathlib.Path(args.output)
    assert not out.exists()
    out.mkdir(parents=True)
    sys.path.insert(0, str(root))
    L = importlib.import_module("heptatorch._tensor")
    cases = []
    def record(name, value):
        cases.append({"name": name, "status": "PASS_REAL_NATIVE_FINITE_REGRESSION", "actual": value})
    def exact_error(name, action, message):
        try:
            action()
        except Exception as error:
            assert type(error) is RuntimeError, (name, type(error).__name__, str(error))
            assert str(error) == message, (name, str(error))
            record(name, {"error_type": type(error).__name__, "message": str(error)})
        else:
            raise AssertionError(name + " unexpectedly succeeded")
    report = {
        "status": "RUNNING_REAL_NATIVE_FINITE_REGRESSION",
        "binary": {"path": str(binary), "sha256": args.binary_sha256},
        "client_root": str(root),
        "cases": cases,
        "original_upstream_methods_executed": False,
        "full_source_or_cold_or_numeric_graph_GC_qualification": False
    }
    try:
        with L.TensorSession(str(binary)) as session:
            leaf = session.ones((2, 3), dtype=L.float32, requires_grad=True)
            original = leaf.to_bytes()
            states = []
            for flag in (True, False, True):
                leaf.requires_grad = flag
                actual = leaf.metadata()
                assert actual.requires_grad is flag and actual.is_leaf
                assert leaf.to_bytes() == original
                states.append({"requested": flag, "native_requires_grad": actual.requires_grad, "native_is_leaf": actual.is_leaf})
            record("leaf_true_false_true_native_state_and_data", states)
            node = leaf * 3
            assert node.requires_grad and not node.is_leaf
            node_bytes = node.to_bytes()
            for flag, message in ((True, LEAF_TRUE_ERROR), (False, LEAF_FALSE_ERROR)):
                exact_error("nonleaf_attribute_" + str(flag), lambda flag=flag: setattr(node, "requires_grad", flag), message)
                assert node.requires_grad and not node.is_leaf and node.to_bytes() == node_bytes
            assert node.requires_grad_(True) is node and node.requires_grad and not node.is_leaf
            record("unchanged_method_nonleaf_true_noop", True)
            exact_error("unchanged_method_nonleaf_false", lambda: node.requires_grad_(False), LEAF_FALSE_ERROR)
            assert node.requires_grad and not node.is_leaf
            for label, value in (("zero", 0), ("one", 1), ("none", None), ("float", 1.0), ("string", "True")):
                exact_error("non_bool_" + label, lambda value=value: setattr(leaf, "requires_grad", value), BOOL_ERROR)
                assert leaf.requires_grad and leaf.is_leaf and leaf.to_bytes() == original
            exact_error("attribute_deletion", lambda: delattr(leaf, "requires_grad"), BOOL_ERROR)
            assert leaf.requires_grad and leaf.is_leaf
            integer = session.ones((1,), dtype=L.int64)
            integer_bytes = integer.to_bytes()
            exact_error("non_differentiable_dtype_enable", lambda: setattr(integer, "requires_grad", True), DTYPE_ERROR)
            assert not integer.requires_grad and integer.is_leaf and integer.to_bytes() == integer_bytes
            integer.requires_grad = False
            assert not integer.requires_grad and integer.is_leaf and integer.to_bytes() == integer_bytes
            record("non_differentiable_dtype_false_original_native_noop", True)
        report["status"] = "PASS_REAL_NATIVE_FINITE_REQUIRES_GRAD_ATTRIBUTE_REGRESSIONS_ONLY"
    except BaseException as error:
        report["status"] = "FAIL_REAL_NATIVE_FINITE_REQUIRES_GRAD_ATTRIBUTE_REGRESSIONS"
        report["failure"] = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
        (out / "REPORT.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        raise
    (out / "REPORT.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(out / "REPORT.json")}, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
