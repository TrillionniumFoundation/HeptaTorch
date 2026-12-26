#!/usr/bin/env python3
"""Add the Python iteration protocol to both fixed Mish/P1 native clients.

Tensor selection, aliases, and differentiation remain native operations.  This
entry copies the fixed source/client assembly into a fresh directory and changes
only the two Tensor.__iter__ methods.  It neither modifies the frozen parent nor
claims a new native compilation.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path


PARENT_PATCH_SHA256 = "bba2e9bfc00870b1b7732ad761a21322e45618ac8a6d365c8205ee947758d0ec"
TENSOR = "heptatorch/_tensor.py"
ANCHOR = "    def __len__(self):\n"
ITERATION_METHOD = '''    def __iter__(self):
        """Iterate over native views along the first dimension."""
        with self._session._gate:
            if not self.metadata().shape:
                raise TypeError("iteration over a 0-d tensor")
            return iter(self.unbind(0))

'''


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read_tree(root, expected):
    require(root.is_dir() and not root.is_symlink(), "regular input tree required")
    paths = list(root.rglob("*"))
    require(not any(p.is_symlink() for p in paths), "symlink input is unsupported")
    actual = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
    require(actual == set(expected), "complete input membership: " + str(root))
    result = {}
    for name, pin in expected.items():
        relative = Path(name)
        require(not relative.is_absolute() and ".." not in relative.parts,
                "relative input path required")
        raw = (root / relative).read_bytes()
        require(identity(raw) == {k: pin[k] for k in ("bytes", "sha256")},
                "complete input identity: " + name)
        result[name] = raw
    return result


def add_iteration(raw):
    text = raw.decode("utf-8")
    parsed = ast.parse(text)
    tensors = [node for node in parsed.body
               if isinstance(node, ast.ClassDef) and node.name == "Tensor"]
    require(len(tensors) == 1, "one Tensor class required")
    require(not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and node.name == "__iter__" for node in tensors[0].body),
            "parent already implements Tensor.__iter__")
    require(text.count(ANCHOR) == 1, "one original Tensor.__len__ anchor required")
    changed = text.replace(ANCHOR, ITERATION_METHOD + ANCHOR, 1)
    ast.parse(changed)
    require(changed.replace(ITERATION_METHOD, "", 1) == text,
            "complete client inverse failed")
    return changed.encode("utf-8")


def write_tree(root, files):
    for name, raw in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    parent_path = Path(__file__).resolve().parent.parent / (
        "ordinary_current96_mish_saved_history_r46_v1/PATCH.json")
    parent_raw = parent_path.read_bytes()
    require(hashlib.sha256(parent_raw).hexdigest() == PARENT_PATCH_SHA256,
            "fixed Mish parent patch required")
    parent = json.loads(parent_raw)
    base = args.base_assembly.resolve(strict=True)
    output = args.output.resolve()
    require(not output.exists(), "output must be a new directory")
    require(base not in output.parents and output not in base.parents,
            "source and output trees must be disjoint")
    groups = {
        "source82": parent["after_source82"],
        "client14": parent["client14"]["matching"],
        "canonical-client14": parent["client14"]["canonical"],
    }
    before = {name: read_tree(base / name, pins) for name, pins in groups.items()}
    after = {name: dict(files) for name, files in before.items()}
    changes = {}
    for name in ("client14", "canonical-client14"):
        changed = add_iteration(before[name][TENSOR])
        after[name][TENSOR] = changed
        changes[name + "/" + TENSOR] = {
            "before": identity(before[name][TENSOR]),
            "after": identity(changed),
            "complete_inverse": True,
        }
    output.mkdir(parents=True)
    for name, files in after.items():
        write_tree(output / name, files)
    assembled = {
        ("canonical_client14" if name == "canonical-client14" else name):
        {relative: identity(raw) for relative, raw in files.items()}
        for name, files in after.items()
    }
    (output / "ASSEMBLED_FILES.json").write_text(
        json.dumps(assembled, indent=2, sort_keys=True) + "\n")
    report = {
        "schema": "heptatorch.current96.iteration.r47.v1",
        "status": "PASS_ITERATION_CLIENT_ASSEMBLY",
        "changes": changes,
        "source_files_unchanged": len(after["source82"]),
        "unchanged_client_files": 26,
        "native": parent["native"],
        "compiler_executed": False,
        "native_executed": False,
        "full_PyTorch_qualification": False,
    }
    (output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    for name, pins in groups.items():
        require(read_tree(base / name, pins) == before[name], "parent changed during assembly")
        expected = {relative: identity(raw) for relative, raw in after[name].items()}
        require(read_tree(output / name, expected) == after[name], "output readback mismatch")
    print(json.dumps({"status": report["status"], "changed_clients": 2,
                      "native_source_unchanged": True}, sort_keys=True))


if __name__ == "__main__":
    main()
