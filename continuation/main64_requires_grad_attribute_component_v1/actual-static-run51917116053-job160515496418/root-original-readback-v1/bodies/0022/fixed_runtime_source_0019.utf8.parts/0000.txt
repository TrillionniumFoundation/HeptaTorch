"""Finite source-structure verification, with no synthetic Tensor or native state."""
import ast
import copy

BOOL_ERROR = "requires_grad must be a bool"
LEAF_TRUE_ERROR = "you can only change requires_grad flags of leaf variables."
LEAF_FALSE_ERROR = LEAF_TRUE_ERROR + " If you want to use a computed variable in a subgraph that doesn't require differentiation use var_no_grad = var.detach()."
DTYPE_ERROR = "only Tensors of floating point and complex dtype can require gradients"

def tensor_class(tree):
    return next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor")

def decorated(c, suffix):
    return [n for n in c.body if isinstance(n, ast.FunctionDef) and n.name == "requires_grad"
            and any(ast.unparse(d) == suffix for d in n.decorator_list)]

def segment(text, n):
    lines = text.splitlines(True)
    start = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", ())])
    return "".join(lines[start-1:n.end_lineno])

def exact(node, expression):
    assert ast.dump(node, include_attributes=False) == ast.dump(ast.parse(expression, mode="eval").body, include_attributes=False)

def verify(before, after, addition, upstream_setter, upstream_errors):
    b, a = ast.parse(before), ast.parse(after)
    bc, ac = tensor_class(b), tensor_class(a)
    assert not decorated(bc, "requires_grad.setter")
    assert not decorated(bc, "requires_grad.deleter")
    setters, deleters = decorated(ac, "requires_grad.setter"), decorated(ac, "requires_grad.deleter")
    assert len(setters) == len(deleters) == 1
    setter, deleter = setters[0], deleters[0]
    reduced = copy.deepcopy(a)
    rc = tensor_class(reduced)
    rc.body = [n for n in rc.body if not (
        isinstance(n, ast.FunctionDef) and n.name == "requires_grad"
        and any(ast.unparse(d) in ("requires_grad.setter", "requires_grad.deleter") for d in n.decorator_list))]
    assert ast.dump(reduced, include_attributes=False) == ast.dump(b, include_attributes=False)
    assert after.count(addition) == 1 and after.replace(addition, "", 1) == before
    for name in ("requires_grad_", "metadata", "is_leaf"):
        old = [n for n in bc.body if isinstance(n, ast.FunctionDef) and n.name == name]
        new = [n for n in ac.body if isinstance(n, ast.FunctionDef) and n.name == name]
        assert len(old) == len(new) == 1 and segment(before, old[0]) == segment(after, new[0])
    bg = decorated(bc, "property")
    ag = decorated(ac, "property")
    assert len(bg) == len(ag) == 1 and segment(before, bg[0]) == segment(after, ag[0])
    assert len(setter.body) == 2 and isinstance(setter.body[0], ast.If) and isinstance(setter.body[1], ast.With)
    exact(setter.body[0].test, "type(value) is not bool")
    assert isinstance(setter.body[0].body[0], ast.Raise)
    assert len(setter.body[0].body) == 1 and not setter.body[0].orelse
    exact(setter.body[0].body[0].exc, 'RuntimeError("requires_grad must be a bool")')
    assert ast.literal_eval(setter.body[0].body[0].exc.args[0]) == BOOL_ERROR
    exact(setter.body[1].items[0].context_expr, "self._session._gate")
    body = setter.body[1].body
    assert len(body) == 8
    exact(body[0].value, "self._session._handle(self)")
    exact(body[1].test, "self._rankn")
    exact(body[2].value, "self.metadata()")
    exact(body[3].test, "len(metadata.shape) > 4")
    exact(body[4].test, "metadata.dtype.value not in (0, 1, 2, 9)")
    for guard in (body[1], body[3], body[4]):
        assert isinstance(guard, ast.If) and not guard.orelse
        assert len(guard.body) == 1 and isinstance(guard.body[0], ast.Raise)
        assert isinstance(guard.body[0].exc, ast.Call) and isinstance(guard.body[0].exc.func, ast.Name)
        assert guard.body[0].exc.func.id == "NotImplementedError"
    exact(body[5].test, "not self.is_leaf")
    assert len(body[5].body) == 3 and not body[5].orelse
    exact(body[5].body[2].exc, "RuntimeError(message)")
    assert ast.literal_eval(body[5].body[0].value) == LEAF_TRUE_ERROR
    exact(body[5].body[1].test, "not value")
    assert LEAF_TRUE_ERROR + ast.literal_eval(body[5].body[1].body[0].value) == LEAF_FALSE_ERROR
    exact(body[6].test, "value and metadata.dtype is not float32")
    assert len(body[6].body) == 1 and not body[6].orelse
    assert isinstance(body[6].body[0].exc.func, ast.Name) and body[6].body[0].exc.func.id == "RuntimeError"
    assert ast.literal_eval(body[6].body[0].exc.args[0]) == DTYPE_ERROR
    exact(body[7].value, "self.requires_grad_(value)")
    assert len(deleter.body) == 1 and isinstance(deleter.body[0], ast.Raise)
    exact(deleter.body[0].exc, 'RuntimeError("requires_grad must be a bool")')
    assert ast.literal_eval(deleter.body[0].exc.args[0]) == BOOL_ERROR
    for n in ast.walk(setter):
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            assert all(isinstance(t, ast.Name) and t.id in ("metadata", "message") for t in targets)
    assert 'TORCH_CHECK(obj && PyBool_Check(obj), "requires_grad must be a bool")' in upstream_setter
    assert "if (!var.is_leaf())" in upstream_setter
    assert "requires_grad_leaf_error(Py_IsTrue(obj))" in upstream_setter
    assert DTYPE_ERROR in upstream_setter and "var.set_requires_grad(requires_grad)" in upstream_setter
    assert LEAF_TRUE_ERROR in upstream_errors and "requires_grad == false" in upstream_errors
    assert "If you want to use a computed variable in a subgraph " in upstream_errors
    assert "var_no_grad = var.detach()." in upstream_errors
    compile(after, "<complete-candidate-client>", "exec")
    return {
        "status": "PASS_FINITE_CLIENT_SOURCE_STRUCTURE_AND_WHOLE_BYTE_INVERSE",
        "new_methods": ["Tensor.requires_grad.setter", "Tensor.requires_grad.deleter"],
        "all_original_module_AST_and_original_getter_and_method_bytes_unchanged": True,
        "strict_bool_checked_before_any_session_access": True,
        "nonleaf_both_values_rejected_before_native_write": True,
        "nonleaf_true_and_false_error_texts_match_fixed_upstream": True,
        "dtype_error_after_leaf_check_and_before_native_write": True,
        "entire_check_and_native_command90_call_under_same_session_gate": True,
        "original_public_is_leaf_refresh_used_before_native_write": True,
        "only_original_requires_grad_method_writes_native_state": True,
        "no_Python_requires_grad_cache_or_numeric_fallback": True,
        "positive_F32_rank0_through4_and_existing_nondifferentiable_false_route": True,
        "F64_complex_and_highrank_assignment_not_enabled": True,
        "native_execution": False,
        "upstream_method_execution": False,
        "full_qualification": False
    }
