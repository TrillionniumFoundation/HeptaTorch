#!/usr/bin/env python3
"""Add native complex32 storage and fill to a current96 source assembly."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
SOURCE = "tools/current_runtime/source/"


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("source anchor is missing or ambiguous: " + before[:100])
    return text.replace(before, after, 1)


def function(raw, name):
    expression = (rb"^fn " + re.escape(name.encode())
                  + rb"\([^\n]* entry\([^\n]*\n.*?^end\n")
    matches = list(re.finditer(expression, raw, re.M | re.S))
    if len(matches) != 1:
        raise ValueError("expected one complete HIA function: " + name)
    return matches[0].group()


def instruction_count(raw):
    return sum(bool(re.match(rb"  [^\s].* = ", line))
               for line in raw.splitlines())


def transform_source(files):
    spec = json.loads((ROOT / "SPEC.json").read_text())
    result = dict(files)
    changed = []
    instruction_delta = 0
    block_delta = 0
    for name, row in spec["functions"].items():
        unit = SOURCE + "units/" + row["owner"] + ".hepta"
        before = function(files[unit], name)
        after = (ROOT / "native" / (name + ".hepta")).read_bytes()
        if identity(before)["sha256"] != row["before_sha256"]:
            raise ValueError("HIA function preimage differs: " + name)
        if (ROOT / "native_before" / (name + ".hepta")).read_bytes() != before:
            raise ValueError("whole-function inverse differs: " + name)
        if identity(after)["sha256"] != row["after_sha256"]:
            raise ValueError("HIA replacement differs: " + name)
        if function(files[SOURCE + "runtime.hepta"], name) != before:
            raise ValueError("whole runtime and owning unit disagree: " + name)
        instruction_delta += instruction_count(after) - instruction_count(before)
        block_delta += after.count(b"\nblock ") - before.count(b"\nblock ")
        for path in (unit, SOURCE + "runtime.hepta"):
            if result[path].count(before) != 1:
                raise ValueError("ambiguous full-function replacement: " + name)
            result[path] = result[path].replace(before, after, 1)
        changed.append(name)
    path = SOURCE + "manifest.json"
    manifest = json.loads(files[path])
    manifest["name"] += "_complex32_storage_r47_v1"
    manifest["runtime"]["instructions"] += instruction_delta
    manifest["runtime"]["blocks"] += block_delta
    manifest["runtime"]["sha256"] = identity(result[SOURCE + "runtime.hepta"])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(result[SOURCE + unit["path"]])["sha256"]
    # Rank-N creation asks the existing dtype-width function. The audit probe
    # adds two domain-selection blocks; original validators remain unchanged.
    # Function/import sets and all original resource limits stay fixed.
    result[path] = encoded(manifest)
    return result, changed


COMPLEX_PACKER = '''def _pack_complex32(values, native, numel=1):
    """Encode both components through the existing native half converter."""
    components = []
    for value in values:
        if not isinstance(value, numbers.Complex):
            raise TypeError("complex32 input must be a numeric scalar")
        if isinstance(value, numbers.Real):
            components.extend((value, 0))
        else:
            value = complex(value)
            components.extend((value.real, value.imag))
    return _pack_reduced(components, float16, native, numel)


'''


def transform_tensor(raw):
    text = raw.decode()
    text = replace_once(text, "    int32 = 12\n", "    int32 = 12\n    complex32 = 13\n")
    text = replace_once(text, '12: "i"}', '12: "i", 13: "ee"}')
    text = replace_once(text, "complex64, complex128 = DType.complex64, DType.complex128\n",
                        "complex64, complex128 = DType.complex64, DType.complex128\n"
                        "complex32 = chalf = DType.complex32\n")
    text = replace_once(text, "def _decode_bfloat16(raw):\n",
                        COMPLEX_PACKER + "def _decode_bfloat16(raw):\n")
    text = replace_once(
        text,
        "raw = (_pack_reduced(values, dtype, self.native) if dtype in (float16, bfloat16)\n"
        "                   else _pack(values, dtype, literal=True))",
        "raw = (_pack_complex32(values, self.native) if dtype is complex32 else\n"
        "                   _pack_reduced(values, dtype, self.native) if dtype in (float16, bfloat16)\n"
        "                   else _pack(values, dtype, literal=True))")
    text = replace_once(
        text,
        "raw = (_pack_reduced([fill_value], dtype, self.native, count)\n"
        "                       if dtype in (float16, bfloat16) else _pack([fill_value], dtype))",
        "raw = (_pack_complex32([fill_value], self.native, count) if dtype is complex32 else\n"
        "                       _pack_reduced([fill_value], dtype, self.native, count)\n"
        "                       if dtype in (float16, bfloat16) else _pack([fill_value], dtype))")
    text = replace_once(
        text,
        "            if dtype in (complex64, complex128):\n"
        "                raw = _pack([value], dtype)\n",
        "            if dtype is complex32:\n"
        "                raw = _pack_complex32([value], self._session.native, self.numel())\n"
        "                word = int.from_bytes(raw, \"little\")\n"
        "                row = self._session.native.command(163, 1, 1, handle, word)\n"
        "            elif dtype in (complex64, complex128):\n"
        "                raw = _pack([value], dtype)\n")
    # This branch always uses the regular no-autograd fill protocol, including
    # within no_grad(). Its result is the existing public Tensor handle.
    text = replace_once(text, "            if row.value != expected or row.payload:\n",
                        "            if dtype is complex32:\n"
                        "                expected = handle\n"
                        "            if row.value != expected or row.payload:\n")
    text = replace_once(text, "        return self.dtype in (complex64, complex128)\n",
                        "        return self.dtype in (complex32, complex64, complex128)\n")
    text = replace_once(text, "        if meta.dtype in (complex64, complex128):\n",
                        "        if meta.dtype in (complex32, complex64, complex128):\n")
    text = replace_once(text,
                        "return complex(*values) if meta.dtype in (complex64, complex128) else values[0]",
                        "return complex(*values) if meta.dtype in (complex32, complex64, complex128) else values[0]")
    # Existing real/conjugate identity paths assume every other dtype is real.
    # Keep the new storage dtype from silently taking those paths.
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    tensor = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Tensor")
    insertions = []
    for node in tensor.body:
        if isinstance(node, ast.FunctionDef) and node.name in ("real", "imag", "conj_physical"):
            first = node.body[1] if (isinstance(node.body[0], ast.Expr)
                                    and isinstance(node.body[0].value, ast.Constant)
                                    and isinstance(node.body[0].value.value, str)) else node.body[0]
            insertions.append((first.lineno - 1,
                               "        if self.dtype is complex32:\n"
                               f"            raise NotImplementedError(\"complex32 {node.name} is not implemented\")\n"))
    for at, content in sorted(insertions, reverse=True):
        lines.insert(at, content)
    result = "".join(lines).encode()
    ast.parse(result)
    return result


def transform_clients(files):
    result = dict(files)
    result["heptatorch/_tensor.py"] = transform_tensor(files["heptatorch/_tensor.py"])
    init = files["heptatorch/__init__.py"].decode()
    init += '\nfrom ._tensor import complex32, chalf\n__all__ += ["complex32", "chalf"]\n'
    result["heptatorch/__init__.py"] = init.encode()
    rankn = files["heptatorch/_rankn.py"].decode()
    rankn = replace_once(rankn, "    if dtype.value in (1, 2):\n",
                         "    if dtype.value in (1, 2, 9, 10, 11, 12, 13):\n")
    result["heptatorch/_rankn.py"] = rankn.encode()
    return result


def read_tree(root, expected):
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    if actual != set(expected):
        raise ValueError("assembly membership mismatch: " + str(root))
    result = {}
    for name, pin in expected.items():
        path = root / name
        if path.is_symlink() or ".." in Path(name).parts or Path(name).is_absolute():
            raise ValueError("invalid assembly member: " + name)
        raw = path.read_bytes()
        if identity(raw) != {k: pin[k] for k in ("bytes", "sha256")}:
            raise ValueError("assembly input differs: " + name)
        result[name] = raw
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-assembly", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    base, out = args.base_assembly.resolve(strict=True), args.output.resolve()
    if out.exists():
        raise ValueError("output directory must be new")
    if base in out.parents or out in base.parents:
        raise ValueError("base and output must be disjoint")
    pins = json.loads((base / "ASSEMBLED_FILES.json").read_text())
    original = {"source82": read_tree(base / "source82", pins["source82"]),
                "client14": read_tree(base / "client14", pins["client14"])}
    if "canonical_client14" in pins:
        original["canonical-client14"] = read_tree(base / "canonical-client14", pins["canonical_client14"])
    source, changed = transform_source(original["source82"])
    output = {"source82": source, "client14": transform_clients(original["client14"])}
    if "canonical-client14" in original:
        output["canonical-client14"] = transform_clients(original["canonical-client14"])
    assembled = {}
    for folder, files in output.items():
        assembled[folder.replace("-", "_")] = {}
        for name, raw in files.items():
            path = out / folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            assembled[folder.replace("-", "_")][name] = identity(raw)
    report = {"schema": "heptatorch.current96.complex32-storage.assembly.v1",
              "status": "PASS_COMPLEX32_STORAGE_SOURCE_ASSEMBLY",
              "base": str(base), "native_dtype_code": 13, "native_width_bytes": 4,
              "changed_hia_functions": changed, "compiler_executed": False,
              "native_executed": False, "torch_executed": False,
              "full_pytorch_qualification": False,
              "changes": {folder: [name for name in files if files[name] != original[folder][name]]
                          for folder, files in output.items()}}
    (out / "ASSEMBLED_FILES.json").write_bytes(encoded(assembled))
    (out / "REPORT.json").write_bytes(encoded(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
