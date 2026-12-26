"""Independent whole-source preservation and exact scalar-float protocol verification."""
import ast, copy, hashlib
EXPECTED_HELPER = "_SCALAR_REQUIRES_GRAD_WARNED = False\n_SCALAR_REQUIRES_GRAD_WARNING_LOCK = threading.Lock()\n\n\ndef _warn_scalar_requires_grad_once():\n    global _SCALAR_REQUIRES_GRAD_WARNED\n    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:\n        if _SCALAR_REQUIRES_GRAD_WARNED:\n            return\n        _SCALAR_REQUIRES_GRAD_WARNED = True\n    warnings.warn(\n        \"Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\\n\"\n        \"Consider using tensor.detach() first.\",\n        UserWarning, stacklevel=3)\n\n\n".encode("utf-8")
EXPECTED_METHOD = "    def __float__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                if value.imag != 0:\n                    raise RuntimeError(\"value cannot be converted to type double without overflow\")\n                value = value.real\n            return float(value)\n\n".encode("utf-8")
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def verify(before, after, cpp, typecast, overflows):
    assert all(type(raw) is bytes for raw in (before, after, cpp, typecast, overflows))
    a, b = ast.parse(before), ast.parse(after)
    ac = [n for n in a.body if isinstance(n, ast.ClassDef) and n.name == "Tensor"]
    bc = [n for n in b.body if isinstance(n, ast.ClassDef) and n.name == "Tensor"]
    assert len(ac) == len(bc) == 1
    old_names = [n.name for n in ac[0].body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    methods = [n for n in bc[0].body if isinstance(n, ast.FunctionDef) and n.name == "__float__"]
    assert "__float__" not in old_names and len(methods) == 1
    expected_method = ast.parse(b"class Contract:\n" + EXPECTED_METHOD).body[0].body[0]
    assert ast.dump(methods[0], include_attributes=False) == ast.dump(expected_method, include_attributes=False)
    lines = after.splitlines(keepends=True)
    whole_method = b"".join(lines[methods[0].lineno-1:methods[0].end_lineno]) + b"\n"
    assert whole_method == EXPECTED_METHOD
    helper_nodes = ast.parse(EXPECTED_HELPER).body
    expected = [ast.dump(n, include_attributes=False) for n in helper_nodes]
    locations = []
    for n in helper_nodes:
        name = n.name if isinstance(n, ast.FunctionDef) else n.targets[0].id
        matched = [x for x in b.body if (isinstance(x, ast.FunctionDef) and x.name == name)
            or (isinstance(x, ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0], ast.Name) and x.targets[0].id == name)]
        assert len(matched) == 1
        locations.append(matched[0])
    assert [ast.dump(x, include_attributes=False) for x in locations] == expected
    assert after.count(EXPECTED_HELPER) == after.count(EXPECTED_METHOD) == 1
    assert after.replace(EXPECTED_HELPER,b"",1).replace(EXPECTED_METHOD,b"",1) == before
    bc[0].body.remove(methods[0])
    for n in locations:b.body.remove(n)
    assert ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)
    old = [n for n in ac[0].body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    current = [n for n in bc[0].body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    assert len(old) == len(current)
    for x, y in zip(old, current):
        assert x.name == y.name
        assert ast.get_source_segment(before.decode(),x) == ast.get_source_segment(after.decode(),y)
    assert b"maybe_warn_requires_grad(self_);" in cpp
    assert b"only one element tensors can be converted to Python scalars" in cpp
    assert b"dispatch_to<double>(self_)" in cpp
    assert b"Consider using tensor.detach() first." in cpp
    assert b"checked_convert" in typecast and b"overflows" in typecast
    assert b"imag()" in overflows
    return dict(before=pin(before),after=pin(after),helper=pin(EXPECTED_HELPER),method=pin(EXPECTED_METHOD),
        existing_Tensor_methods_unchanged=len(old),all_other_module_AST_unchanged=True,complete_inverse=True,
        warning_once_marked_before_python_warning_dispatch=True,warning_lock_released_before_dispatch=True,
        grad_mode_observed_before_numel_error=True,native_item_is_only_value_source=True,HIA_changed=False)
