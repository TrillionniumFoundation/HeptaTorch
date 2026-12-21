"""Rebuild the bounded alpha and int64 client from exact whole-function deltas."""
import argparse
import ast
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = {"bytes": 5099, "sha256": "f64718bb69959e7bf24f72d3b54b7e92066b9e4aea3f57900b2e718bd7586a92"}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {"physical": [s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                         s.st_size, s.st_mtime_ns, s.st_ctime_ns],
            **pin(path.read_bytes())}


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def functions(raw, klass=None):
    text = raw.decode("utf-8")
    tree = ast.parse(text)
    lines = text.splitlines(True)
    nodes = tree.body
    if klass is not None:
        classes = [node for node in nodes if isinstance(node, ast.ClassDef)
                   and node.name == klass]
        assert len(classes) == 1
        nodes = classes[0].body
    return {node.name: ("".join(lines[node.lineno - 1:node.end_lineno]).encode(),
                        ast.dump(node, include_attributes=False))
            for node in nodes if isinstance(node, ast.FunctionDef)}


def substitute(raw, old, new):
    assert old != new and raw.count(old) == 1
    return raw.replace(old, new, 1)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    profile_path = HERE / "profile.json"
    profile_raw = profile_path.read_bytes()
    assert pin(profile_raw) == PROFILE
    profile = json.loads(profile_raw)
    basis_root = HERE / "basis/heptatorch"
    assert {p.name for p in basis_root.iterdir()} == set(profile["before"])
    assert len(profile["before"]) == len(profile["after"]) == 11
    paths = [Path(__file__).resolve(), profile_path]
    basis = {}
    for name, expected in profile["before"].items():
        path = basis_root / name
        raw = path.read_bytes()
        assert pin(raw) == expected
        basis[name] = raw
        paths.append(path)
    deltas = {}
    for name, expected in profile["delta"].items():
        path = HERE / name
        raw = path.read_bytes()
        assert pin(raw) == expected
        deltas[name] = raw
        paths.append(path)
    before = {str(p): identity(p) for p in paths}

    old_tensor = basis["_tensor.py"]
    old_methods = functions(old_tensor, "Tensor")
    tensor = old_tensor
    for name in profile["changed_tensor_methods"]:
        old = deltas["delta/before/Tensor." + name + ".py"]
        new = deltas["delta/after/Tensor." + name + ".py"]
        assert old_methods[name][0] == old
        tensor = substitute(tensor, old, new)
    new_methods = functions(tensor, "Tensor")
    assert set(new_methods) == set(old_methods)
    assert {name for name in old_methods if old_methods[name][1] != new_methods[name][1]} == {
        "_binary", "add", "sub"}
    inverse = tensor
    for name in profile["changed_tensor_methods"]:
        inverse = substitute(inverse, deltas["delta/after/Tensor." + name + ".py"],
                             deltas["delta/before/Tensor." + name + ".py"])
    assert inverse == old_tensor
    for name in ("neg", "__neg__", "mul", "div", "matmul"):
        assert new_methods[name] == old_methods[name]

    old_functional = basis["_functional_binary.py"]
    old_functions = functions(old_functional)
    functional = old_functional
    imports_before = b"import numbers\nfrom ._tensor import Tensor\n"
    imports_after = (b"import numbers\nimport operator\n"
                     b"from ._tensor import Tensor, float32, float64, int64, bool_dtype, complex64, complex128\n")
    functional = substitute(functional, imports_before, imports_after)
    helper = deltas["delta/after/functional._alpha_binary.py"]
    before_add = deltas["delta/before/functional.add.py"]
    assert functional.count(before_add) == 1
    functional = functional.replace(before_add, helper + b"\n\n" + before_add, 1)
    for name in profile["changed_functional_methods"]:
        old = deltas["delta/before/functional." + name + ".py"]
        new = deltas["delta/after/functional." + name + ".py"]
        assert old_functions[name][0] == old
        functional = substitute(functional, old, new)
    new_functions = functions(functional)
    assert set(new_functions) - set(old_functions) == {"_alpha_binary"}
    assert set(old_functions) <= set(new_functions)
    assert {name for name in old_functions if old_functions[name][1] != new_functions[name][1]} == {"add", "sub"}
    inverse = functional
    for name in profile["changed_functional_methods"]:
        inverse = substitute(inverse, deltas["delta/after/functional." + name + ".py"],
                             deltas["delta/before/functional." + name + ".py"])
    assert inverse.count(helper + b"\n\n") == 1
    inverse = inverse.replace(helper + b"\n\n", b"", 1)
    inverse = substitute(inverse, imports_after, imports_before)
    assert inverse == old_functional

    result = dict(basis, **{"_tensor.py": tensor, "_functional_binary.py": functional})
    assert {name: pin(raw) for name, raw in result.items()} == profile["after"]
    assert {name for name in result if result[name] != basis[name]} == {"_tensor.py", "_functional_binary.py"}
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for name, raw in result.items():
        save(out / "bindings/python/heptatorch" / name, raw)
    assert before == {str(p): identity(p) for p in paths}
    report = {"status": "PASS_EXACT_SOURCE_MATERIALIZATION_AND_INVERSE",
              "modules": 11, "changed_modules": 2,
              "tensor_methods_changed": ["_binary", "add", "sub"],
              "functional_methods_changed": ["add", "sub"],
              "functional_helper_added": "_alpha_binary",
              "whole_inverse_to_neg83fed": True,
              "neg_and_other_three_named_methods_unchanged": True,
              "other_nine_modules_unchanged": True,
              "inputs_physically_unchanged": True,
              "native_executed": False, "Torch_executed": False,
              "native_source_changed": False, "new_cold_build": False,
              "source33_qualified": False, "original35_qualified": False,
              "default_promoted": False, "outputs": profile["after"]}
    save(out / "input-identities.json", encoded(before))
    save(out / "report.json", encoded(report))
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
