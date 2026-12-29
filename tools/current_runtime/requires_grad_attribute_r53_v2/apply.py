#!/usr/bin/env python3
"""Compose requires_grad attribute admission over a complete pinned native source."""
import argparse
import hashlib
import json
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]
CLIENTS = ("canonical-client14", "client14")
START = "    @requires_grad.setter\n"
END = "    @requires_grad.deleter\n"
ORIGINAL = '''    @requires_grad.setter
    def requires_grad(self, value):
        if type(value) is not bool:
            raise RuntimeError("requires_grad must be a bool")
        with self._session._gate:
            self._session._handle(self)
            if self._rankn:
                raise NotImplementedError(
                    "requires_grad attribute assignment is limited to ordinary rank-0..4 tensors")
            metadata = self.metadata()
            if len(metadata.shape) > 4:
                raise NotImplementedError(
                    "requires_grad attribute assignment is limited to ordinary rank-0..4 tensors")
            if metadata.dtype.value not in (0, 1, 2, 9):
                raise NotImplementedError(
                    "requires_grad attribute assignment is admitted for float32 and non-differentiable dtypes")
            if not self.is_leaf:
                message = "you can only change requires_grad flags of leaf variables."
                if not value:
                    message += (
                        " If you want to use a computed variable in a subgraph "
                        "that doesn't require differentiation use var_no_grad = var.detach().")
                raise RuntimeError(message)
            if value and metadata.dtype is not float32:
                raise RuntimeError(
                    "only Tensors of floating point and complex dtype can require gradients")
            self.requires_grad_(value)

'''
REPLACEMENT = '''    @requires_grad.setter
    def requires_grad(self, value):
        if type(value) is not bool:
            raise RuntimeError("requires_grad must be a bool")
        with self._session._gate:
            self._session._handle(self)
            metadata = self.metadata()
            if not metadata.is_leaf:
                message = "you can only change requires_grad flags of leaf variables."
                if not value:
                    message += (
                        " If you want to use a computed variable in a subgraph "
                        "that doesn't require differentiation use var_no_grad = var.detach().")
                raise RuntimeError(message)
            differentiable = (float32, float64, float16, bfloat16,
                              complex32, complex64, complex128) + _FLOAT8_DTYPES
            if value and metadata.dtype not in differentiable:
                raise RuntimeError(
                    "only Tensors of floating point and complex dtype can require gradients")
            self.requires_grad_(value)

'''


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def transform(source):
    if source.count(START) != 1 or source.count(END) != 1:
        raise ValueError("one existing requires_grad attribute setter required")
    if source[source.index(START):source.index(END)] != ORIGINAL:
        raise ValueError("exact original attribute setter required")
    result = source.replace(ORIGINAL, REPLACEMENT, 1)
    if result.replace(REPLACEMENT, ORIGINAL, 1) != source:
        raise ValueError("attribute setter inverse failed")
    compile(result, "heptatorch/_tensor.py", "exec")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--base-assembly", type=Path, required=True)
    p.add_argument("--source-index", type=Path,
                   default=REPOSITORY / "runtime/retained_cast_r51/SOURCE_INDEX.json")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    base, output = a.base_assembly.absolute(), a.output.absolute()
    if output.exists() or base == output or base in output.parents:
        raise ValueError("fresh output outside the input assembly required")
    if any(x.is_symlink() for x in (base, *base.parents, output, *output.parents)):
        raise ValueError("symlinked assembly paths refused")
    index_raw = a.source_index.read_bytes()
    index = json.loads(index_raw)
    files = index["files"]
    if len(files) != 110:
        raise ValueError("complete 110-file native and two-client identity required")
    source = {}
    for name, identity in files.items():
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("invalid indexed relative path")
        path = base / relative
        if any(x.is_symlink() for x in (path, *path.parents)):
            raise ValueError("symlinked source refused")
        raw = path.read_bytes()
        if pin(raw) != identity:
            raise ValueError("source identity mismatch: " + name)
        source[name] = raw
    if (sum(name.startswith("source82/") for name in source) != 82
            or any(sum(name.startswith(role + "/") for name in source) != 14
                   for role in CLIENTS)):
        raise ValueError("82 native source files and both fourteen-file clients required")
    successor = dict(source)
    changed = [role + "/heptatorch/_tensor.py" for role in CLIENTS]
    for name in changed:
        successor[name] = transform(source[name].decode()).encode()
    if sorted(name for name in source if source[name] != successor[name]) != sorted(changed):
        raise ValueError("exactly the two client attribute setters must change")
    if any((base / name).read_bytes() != raw for name, raw in source.items()):
        raise ValueError("input changed while composing source")
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in successor.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    if any((output / name).read_bytes() != raw for name, raw in successor.items()):
        raise ValueError("complete output readback mismatch")
    report = {"schema": "heptatorch.requires-grad-attribute.source.r53.v2",
              "status": "PASS_SOURCE_ASSEMBLY", "files": {n: pin(r) for n, r in successor.items()},
              "input_index": pin(index_raw), "changed_files": changed,
              "before": {n: pin(source[n]) for n in changed},
              "native_source_files_unchanged": 82, "other_client_files_unchanged": 26,
              "native_image": index.get("native", index.get("native_image")),
              "runtime_qualified": False, "whole_pytorch_rewrite_complete": False}
    (output / "COMPOSITION.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "report": str(output / "COMPOSITION.json")}))


if __name__ == "__main__":
    main()
