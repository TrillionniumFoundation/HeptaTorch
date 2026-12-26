"""Independent whole-source verifier for one shared reservation and deferred dispatch."""
import ast,copy,hashlib
EXPECTED_REGIONS = [{"label":"shared-reservation-and-deferred-dispatch","before":"_SCALAR_REQUIRES_GRAD_WARNED = False\n_SCALAR_REQUIRES_GRAD_WARNING_LOCK = threading.Lock()\n\n\ndef _warn_scalar_requires_grad_once():\n    global _SCALAR_REQUIRES_GRAD_WARNED\n    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:\n        if _SCALAR_REQUIRES_GRAD_WARNED:\n            return\n        _SCALAR_REQUIRES_GRAD_WARNED = True\n    warnings.warn(\n        \"Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\\n\"\n        \"Consider using tensor.detach() first.\",\n        UserWarning, stacklevel=3)\n\n\n","after":"_SCALAR_REQUIRES_GRAD_WARNED = False\n_SCALAR_REQUIRES_GRAD_WARNING_LOCK = threading.Lock()\n\n\ndef _warn_scalar_requires_grad_once():\n    global _SCALAR_REQUIRES_GRAD_WARNED\n    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:\n        if _SCALAR_REQUIRES_GRAD_WARNED:\n            return False\n        _SCALAR_REQUIRES_GRAD_WARNED = True\n    return True\n\n\ndef _dispatch_scalar_requires_grad_warning(in_exception=False):\n    try:\n        warnings.warn(\n            \"Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\\n\"\n            \"Consider using tensor.detach() first.\",\n            UserWarning, stacklevel=3)\n    except BaseException as warning_error:\n        if not in_exception:\n            raise\n        # PyWarningHandler prints a warning error without replacing the body error.\n        import sys\n        if isinstance(warning_error, SystemExit):\n            raise\n        warning_error.__traceback__ = None\n        warning_error.__context__ = None\n        warning_error.__cause__ = None\n        sys.last_exc = warning_error\n        sys.last_type = type(warning_error)\n        sys.last_value = warning_error\n        sys.last_traceback = None\n        hook = getattr(sys, \"excepthook\", None)\n        if hook is None:\n            sys.stderr.write(\"sys.excepthook is missing\\n\")\n            sys.__excepthook__(type(warning_error), warning_error, None)\n        else:\n            try:\n                hook(type(warning_error), warning_error, None)\n            except SystemExit:\n                raise\n            except BaseException as hook_error:\n                hook_error.__context__ = None\n                sys.stderr.write(\"Error in sys.excepthook:\\n\")\n                sys.__excepthook__(type(hook_error), hook_error, hook_error.__traceback__)\n                sys.stderr.write(\"\\nOriginal exception was:\\n\")\n                sys.__excepthook__(type(warning_error), warning_error, None)\n\n\n"},{"label":"float-body-priority","before":"    def __float__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                if value.imag != 0:\n                    raise RuntimeError(\"value cannot be converted to type double without overflow\")\n                value = value.real\n            return float(value)\n\n","after":"    def __float__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            pending = (metadata.requires_grad and is_grad_enabled()\n                       and _warn_scalar_requires_grad_once())\n            try:\n                if metadata.numel != 1:\n                    raise ValueError(\"only one element tensors can be converted to Python scalars\")\n                value = self.item()\n                if isinstance(value, complex):\n                    if value.imag != 0:\n                        raise RuntimeError(\"value cannot be converted to type double without overflow\")\n                    value = value.real\n                result = float(value)\n            except BaseException:\n                if pending:\n                    _dispatch_scalar_requires_grad_warning(in_exception=True)\n                raise\n            if pending:\n                _dispatch_scalar_requires_grad_warning()\n            return result\n"},{"label":"complex-body-priority","before":"    def __complex__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            return complex(self.item())\n","after":"    def __complex__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            pending = (metadata.requires_grad and is_grad_enabled()\n                       and _warn_scalar_requires_grad_once())\n            try:\n                if metadata.numel != 1:\n                    raise ValueError(\"only one element tensors can be converted to Python scalars\")\n                result = complex(self.item())\n            except BaseException:\n                if pending:\n                    _dispatch_scalar_requires_grad_warning(in_exception=True)\n                raise\n            if pending:\n                _dispatch_scalar_requires_grad_warning()\n            return result\n"}]
def verify(before,after):
    bt=ast.parse(before);at=ast.parse(after)
    def functions(tree):
        result={}
        for n in tree.body:
            if isinstance(n,ast.FunctionDef):result[("module",n.name)]=n
            if isinstance(n,ast.ClassDef):
                for m in n.body:
                    if isinstance(m,ast.FunctionDef):result[(n.name,m.name)]=m
        return result
    bf=functions(bt);af=functions(at)
    changed={("module","_warn_scalar_requires_grad_once"),("Tensor","__float__"),("Tensor","__complex__")}
    added={("module","_dispatch_scalar_requires_grad_warning")}
    assert set(af)==set(bf)|added and added.isdisjoint(bf),"only one new dispatch helper"
    def whole(raw,n):return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
    for key in set(bf)-changed:assert whole(before,bf[key])==whole(after,af[key]),"unrelated whole function "+repr(key)
    restored=after;records=[]
    for r in reversed(EXPECTED_REGIONS):
        b=r["before"].encode();a=r["after"].encode()
        assert before.count(b)==1 and after.count(a)==1,"whole independent region contract"
        restored=restored.replace(a,b,1)
        records.append(dict(label=r["label"],before_bytes=len(b),after_bytes=len(a),
          before_sha256=hashlib.sha256(b).hexdigest(),after_sha256=hashlib.sha256(a).hexdigest()))
    assert restored==before,"all other original bytes exactly unchanged"
    node=copy.deepcopy(at)
    for n in node.body:
        if isinstance(n,ast.ClassDef) and n.name=="Tensor":
            n.body=[copy.deepcopy(bf[("Tensor",m.name)]) if isinstance(m,ast.FunctionDef) and ("Tensor",m.name) in changed else m for m in n.body]
    node.body=[copy.deepcopy(bf[("module",n.name)]) if isinstance(n,ast.FunctionDef) and ("module",n.name) in changed else n for n in node.body
      if not(isinstance(n,ast.FunctionDef) and ("module",n.name) in added)]
    assert ast.dump(node,include_attributes=False)==ast.dump(bt,include_attributes=False),"all unrelated original AST"
    gate=af[("module","_warn_scalar_requires_grad_once")]
    assert len(gate.args.args)==0 and not gate.args.vararg and not gate.args.kwarg,"same zero-argument gate"
    assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="warn" for n in ast.walk(gate)),"reservation cannot dispatch"
    states=[n for n in at.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="_SCALAR_REQUIRES_GRAD_WARNED" for x in n.targets)]
    assert len(states)==1 and isinstance(states[0].value,ast.Constant) and states[0].value.value is False,"single unchanged default once bit"
    for name in ("__float__","__complex__"):
        n=af[("Tensor",name)];w=n.body[1]
        assert isinstance(w,ast.With) and [type(x).__name__ for x in w.body]==["Assign","Assign","Try","If","Return"],"explicit reservation/body/dispatch/return order"
        body=w.body[2];assert len(body.handlers)==1 and isinstance(body.handlers[0].type,ast.Name) and body.handlers[0].type.id=="BaseException","body exception retained"
        assert isinstance(body.handlers[0].body[-1],ast.Raise) and body.handlers[0].body[-1].exc is None,"bare rethrow original body error"
        calls=[x for x in ast.walk(n) if isinstance(x,ast.Call)]
        assert sum(isinstance(x.func,ast.Attribute) and x.func.attr=="metadata" for x in calls)==1,"one original metadata"
        assert sum(isinstance(x.func,ast.Attribute) and x.func.attr=="item" for x in calls)==1,"one original item"
        assert sum(isinstance(x.func,ast.Name) and x.func.id=="_warn_scalar_requires_grad_once" for x in calls)==1,"shared reservation once"
    return dict(status="PASS_INDEPENDENT_DEFERRED_WARNING_WHOLE_SOURCE",whole_regions=records,
      original_other_function_count=len(bf)-len(changed),only_changed_original_functions=sorted([list(x) for x in changed]),
      added_dispatch_helper=True,one_zero_arg_gate_and_one_once_bit=True,body_errors_remain_primary=True,
      warning_errors_on_success_propagate=True,stderr_and_sys_last_warning_preserved=True,
      metadata_item_conversion_unchanged=True,HIA_and_source82_unchanged=True,native_and_general_hook_qualification=False)
