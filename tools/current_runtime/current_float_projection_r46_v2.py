"""Restore the frozen float insertion anchor without dropping current truth code."""
import ast
import hashlib
from pathlib import Path

LEGACY = (1549, "9786d8e4b22bad62c99d1c682910351151cf93f2b0d1db0ee412940aff81a736")
CURRENT_TRUTH = b"    def __bool__(self):\n        return self.is_nonzero()\n"
LEGACY_TRUTH = b"    def __bool__(self):\n        return bool(self.item())\n"
LEGACY_FLOAT_METHOD = "    def __float__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                if value.imag != 0:\n                    raise RuntimeError(\"value cannot be converted to type double without overflow\")\n                value = value.real\n            return float(value)\n\n".encode("utf-8")

def legacy_float_source(tensor, package):
    """Project only the exact newer truth anchor after the original scalar inverse."""
    tree = ast.parse(tensor)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor"]
    if len(classes) != 1:
        raise ValueError("one complete current Tensor class is required")
    methods = [n for n in classes[0].body
               if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "__bool__"]
    if len(methods) != 1:
        raise ValueError("one current truth method is required")
    lines = tensor.splitlines(keepends=True)
    actual = b"".join(lines[methods[0].lineno - 1:methods[0].end_lineno])
    if actual != CURRENT_TRUTH or tensor.count(CURRENT_TRUTH) != 1 or LEGACY_TRUTH in tensor:
        raise ValueError("the exact reviewed native truth delegation is required")
    path = Path(package) / "code/CURRENT_FLOAT_PROJECTION.py"
    code = path.read_bytes()
    if (len(code), hashlib.sha256(code).hexdigest()) != LEGACY:
        raise ValueError("unchanged original scalar projection")
    module = {}
    exec(compile(code, str(path), "exec"), module)
    current_float, facts = module["legacy_float_source"](tensor, package)
    if current_float.count(CURRENT_TRUTH) != 1 or LEGACY_TRUTH in current_float:
        raise ValueError("scalar inverse must preserve the complete current truth method")
    truth_projected = current_float.replace(CURRENT_TRUTH, LEGACY_TRUTH, 1)
    if truth_projected.count(LEGACY_FLOAT_METHOD) != 1:
        raise ValueError("one complete frozen floating scalar method is required")
    original_offset = truth_projected.index(LEGACY_FLOAT_METHOD)
    without_float = truth_projected.replace(LEGACY_FLOAT_METHOD, b"", 1)
    prior = without_float.replace(LEGACY_TRUTH, LEGACY_FLOAT_METHOD + LEGACY_TRUTH, 1)
    restored = prior.replace(LEGACY_FLOAT_METHOD, b"", 1)
    restored = restored[:original_offset] + LEGACY_FLOAT_METHOD + restored[original_offset:]
    if restored != truth_projected or restored.replace(LEGACY_TRUTH, CURRENT_TRUTH, 1) != current_float:
        raise ValueError("whole current truth and float placement forward and inverse")
    return prior, {
        "scalar_stages": facts,
        "only_current_truth_anchor_projected": True,
        "whole_current_truth_roundtrip": True,
        "whole_current_source_roundtrip": True,
        "float_method_placement": {
            "original_offset": original_offset,
            "historical_offset": prior.index(LEGACY_FLOAT_METHOD),
            "bytes": len(LEGACY_FLOAT_METHOD),
            "sha256": hashlib.sha256(LEGACY_FLOAT_METHOD).hexdigest(),
        },
        "all_bytes_outside_truth_anchor_retained": True,
        "truth_anchor": {
            "current_bytes": len(CURRENT_TRUTH),
            "current_sha256": hashlib.sha256(CURRENT_TRUTH).hexdigest(),
            "legacy_bytes": len(LEGACY_TRUTH),
            "legacy_sha256": hashlib.sha256(LEGACY_TRUTH).hexdigest(),
        },
    }
