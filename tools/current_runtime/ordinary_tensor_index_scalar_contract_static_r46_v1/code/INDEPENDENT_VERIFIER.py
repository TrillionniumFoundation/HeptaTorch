"""Independent complete-source preservation and index-method contract checks."""
import ast
import hashlib

EXPECTED_METHOD = "    def __index__(self):\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.dtype not in (int64, bool_dtype) or metadata.numel != 1:\n                raise TypeError(\n                    \"only integer tensors of a single element can be converted to an index\")\n            return int(self.item())\n\n"

def digest(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def verify(before, after, cpp):
    if not all(type(x) is bytes for x in (before, after, cpp)):
        raise TypeError("complete UTF-8 byte inputs are required")
    a, b = ast.parse(before), ast.parse(after)
    ac = [x for x in a.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    bc = [x for x in b.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    assert len(ac) == len(bc) == 1
    old = [x for x in ac[0].body if isinstance(x, ast.FunctionDef)]
    new = [x for x in bc[0].body if isinstance(x, ast.FunctionDef) and x.name == "__index__"]
    assert len(new) == 1 and all(x.name != "__index__" for x in old)
    expected = ast.parse("class Contract:\n" + EXPECTED_METHOD).body[0].body[0]
    assert ast.dump(new[0], include_attributes=False) == ast.dump(expected, include_attributes=False)
    lines = after.decode("utf-8").splitlines(keepends=True)
    added = "".join(lines[new[0].lineno-1:new[0].end_lineno]).encode("utf-8")
    assert added + b"\n" == EXPECTED_METHOD.encode("utf-8")
    assert after.count(added + b"\n") == 1
    assert after.replace(added + b"\n", b"", 1) == before
    bc[0].body.remove(new[0])
    assert ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)
    remaining = [x for x in bc[0].body if isinstance(x, ast.FunctionDef)]
    assert len(old) == len(remaining)
    for one, two in zip(old, remaining):
        assert one.name == two.name
        assert ast.get_source_segment(before.decode("utf-8"), one) == ast.get_source_segment(after.decode("utf-8"), two)
    contract = cpp.decode("utf-8")
    assert 'TORCH_CHECK_TYPE(isIntegralType(self_.scalar_type(), /*includeBool=*/true) && self_.sym_numel() == 1,' in contract
    assert '"only integer tensors of a single element can be converted to an index"' in contract
    assert "return wrap(dispatch_to<int64_t>(self_));" in contract
    return {"before": digest(before), "after": digest(after),
            "one_new_method": "__index__", "old_Tensor_methods_byte_identical": len(old),
            "whole_module_AST_after_removing_new_method_equals_before": True,
            "whole_text_exact_inverse": True, "no_HIA_changes": True,
            "native_and_PyTorch_executed": False}
