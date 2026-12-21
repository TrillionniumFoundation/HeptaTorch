"""Reconstruct the complete eleven-module neg client and its exact inverse."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--baseline", type=Path, required=True)
    ap.add_argument("--candidate", type=Path, required=True)
    ap.add_argument("--delta", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    inputs = {}

    def read(path):
        before = path.lstat()
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink()
        data = path.read_bytes()
        keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        physical = [getattr(before, k) for k in keys]
        assert physical == [getattr(path.lstat(), k) for k in keys]
        inputs[str(path)] = {"physical": physical, **pin(data)}
        return data

    read(Path(__file__).resolve())
    specification = json.loads(read(a.delta / "binding-report.json"))
    before = read(a.baseline / "_tensor.py")
    after = read(a.candidate / "_tensor.py")
    old_method = read(a.delta / "neg-method.before.py")
    new_methods = read(a.delta / "neg-method.after.py")
    assert pin(before) == {"bytes": 40040, "sha256": "e533b08dd3acede18071e1b1f3f13a8ac293d76eb6c6a1fb22662fed80cfa611"}
    assert pin(after) == {"bytes": 40259, "sha256": "83fedb2da73689a889ec9c7628ddf22a081a1106337cd2c4177389eb8548c970"}
    assert before.count(old_method) == after.count(new_methods) == 1
    assert before.replace(old_method, new_methods, 1) == after
    assert after.replace(new_methods, old_method, 1) == before
    old_ast = ast.parse(before)
    new_ast = ast.parse(after)
    old_tensor = next(x for x in old_ast.body if isinstance(x, ast.ClassDef) and x.name == "Tensor")
    new_tensor = next(x for x in new_ast.body if isinstance(x, ast.ClassDef) and x.name == "Tensor")
    old_neg = next(x for x in old_tensor.body if isinstance(x, ast.FunctionDef) and x.name == "__neg__")
    assert sum(isinstance(x, ast.FunctionDef) and x.name == "neg" for x in new_tensor.body) == 1
    new_tensor.body = [old_neg if isinstance(x, ast.FunctionDef) and x.name == "__neg__" else x
                       for x in new_tensor.body if not (isinstance(x, ast.FunctionDef) and x.name == "neg")]
    assert ast.dump(new_ast, include_attributes=False) == ast.dump(old_ast, include_attributes=False)
    assert len(specification["binding_files"]) == 11
    assert sorted(p.name for p in a.baseline.glob("*.py")) == sorted(p.name for p in a.candidate.glob("*.py")) == sorted(x["name"] for x in specification["binding_files"])
    target = a.output / "bindings/python/heptatorch"
    target.mkdir(parents=True)
    products = []
    for row in specification["binding_files"]:
        name = row["name"]
        old = read(a.baseline / name)
        new = read(a.candidate / name)
        assert pin(old) == {"bytes": row["before_bytes"], "sha256": row["before_sha256"]}
        assert pin(new) == {"bytes": row["after_bytes"], "sha256": row["after_sha256"]}
        assert name == "_tensor.py" or old == new
        compile(new, name, "exec")
        with (target / name).open("xb") as f:
            f.write(new)
            f.flush()
            os.fsync(f.fileno())
        assert (target / name).read_bytes() == new
        products.append({"name": name, **pin(new)})
    for path, row in inputs.items():
        p = Path(path)
        s = p.lstat()
        assert [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns] == row["physical"]
        assert pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    report = {"status": "PASS_COMPLETE_NEG_BINDING_REBUILD", "products": products,
              "whole_file_inverse": True, "whole_module_AST_inverse": True,
              "other_modules_unchanged": 10, "inputs": inputs, "all_inputs_unchanged": True,
              "native_executed": False, "Torch_executed": False, "default_promoted": False}
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    with (a.output / "report.json").open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({"status": report["status"], "modules": len(products), "report": pin(raw)}))


if __name__ == "__main__":
    main()
