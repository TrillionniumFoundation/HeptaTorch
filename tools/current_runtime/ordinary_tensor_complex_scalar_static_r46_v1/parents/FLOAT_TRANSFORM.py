"""Exact additive Tensor scalar-float protocol; existing native item owns all reads."""
import ast
HELPER = "_SCALAR_REQUIRES_GRAD_WARNED = False\n_SCALAR_REQUIRES_GRAD_WARNING_LOCK = threading.Lock()\n\n\ndef _warn_scalar_requires_grad_once():\n    global _SCALAR_REQUIRES_GRAD_WARNED\n    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:\n        if _SCALAR_REQUIRES_GRAD_WARNED:\n            return\n        _SCALAR_REQUIRES_GRAD_WARNED = True\n    warnings.warn(\n        \"Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\\n\"\n        \"Consider using tensor.detach() first.\",\n        UserWarning, stacklevel=3)\n\n\n".encode("utf-8")
METHOD = "    def __float__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                if value.imag != 0:\n                    raise RuntimeError(\"value cannot be converted to type double without overflow\")\n                value = value.real\n            return float(value)\n\n".encode("utf-8")
TOP_ANCHOR = "_REDUCTION_UNSPECIFIED = object()\n".encode("utf-8")
METHOD_ANCHOR = "    def __bool__(self):\n        return bool(self.item())\n".encode("utf-8")
def transform(raw):
    if type(raw) is not bytes:
        raise TypeError("complete source bytes required")
    tree = ast.parse(raw)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor"]
    if len(classes) != 1 or any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "__float__" for n in classes[0].body):
        raise ValueError("one original Tensor without a scalar-float method required")
    if raw.count(TOP_ANCHOR) != 1 or raw.count(METHOD_ANCHOR) != 1 or b"_SCALAR_REQUIRES_GRAD_WARNED" in raw or b"_warn_scalar_requires_grad_once" in raw:
        raise ValueError("unique original anchors and no warning-state collision required")
    return raw.replace(TOP_ANCHOR, HELPER + TOP_ANCHOR, 1).replace(METHOD_ANCHOR, METHOD + METHOD_ANCHOR, 1)
def inverse(raw):
    if raw.count(HELPER) != 1 or raw.count(METHOD) != 1:
        raise ValueError("complete scalar-float additions required")
    return raw.replace(HELPER, b"", 1).replace(METHOD, b"", 1)
