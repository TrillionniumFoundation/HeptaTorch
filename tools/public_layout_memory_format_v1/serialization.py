"""Private, scoped layout serialization using the entire actual upstream getter.

This module changes neither the frozen reference nor the old dtype bridge.
Its global module registrations exist only inside installed(); every previous
module and copyreg entry is restored on success or exception. No Tensor or
factory implementation is introduced.
"""
import contextlib
import copyreg
import hashlib
import json
from pathlib import Path
import struct
import sys
import threading
import types

_UPSTREAM_GETTER = "def _get_layout(name):\n    \"\"\"Get layout extension object from its string representation.\"\"\"\n    cache = _get_layout.cache  # type: ignore[attr-defined]\n    if not cache:\n        for v in torch.__dict__.values():\n            if isinstance(v, torch.layout):\n                cache[str(v)] = v\n    return cache[name]\n\n"
_MISSING = object()
_SCOPE_LOCK = threading.RLock()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(type="code", value=code_record(value))
        if value is None:
            return dict(type="None")
        if value is Ellipsis:
            return dict(type="Ellipsis")
        if type(value) is bool:
            return dict(type="bool", value=value)
        if type(value) is int:
            return dict(type="int", decimal=str(value))
        if type(value) is float:
            return dict(type="float", bits=struct.pack(">d", value).hex())
        if type(value) is complex:
            return dict(type="complex", real=struct.pack(">d", value.real).hex(),
                        imaginary=struct.pack(">d", value.imag).hex())
        if type(value) is str:
            return dict(type="str", value=value)
        if type(value) is bytes:
            return dict(type="bytes", value=value.hex())
        if type(value) is tuple:
            return dict(type="tuple", values=[constant(item) for item in value])
        if type(value) is frozenset:
            values = [constant(item) for item in value]
            return dict(type="frozenset", values=sorted(values, key=lambda item:
                json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        raise ValueError(("unknown immutable code constant", type(value).__name__))
    keys = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
            "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
            "co_names", "co_varnames", "co_freevars", "co_cellvars")
    result = {key: getattr(code, key) for key in keys}
    for key in ("co_code", "co_lnotab", "co_linetable", "co_exceptiontable"):
        result[key] = getattr(code, key).hex()
    result["co_consts"] = [constant(value) for value in code.co_consts]
    need(len(result) == 19, "every immutable Python code field")
    return result


def attach(namespace, *, upstream_source, upstream_identity):
    """Install the original getter body with this exact context as its torch global."""
    adapter = namespace._value_adapter
    groups = adapter.values(namespace)
    need(type(groups) is tuple and len(groups) == 2
         and all(adapter.owner(value) is namespace for group in groups for value in group),
         "the admitted native-backed context owns all of its values")
    need(not hasattr(namespace, "serialization") and not hasattr(namespace, "_layout_reduce"),
         "fresh per-context serialization helpers")
    path = Path(upstream_source).resolve(strict=True)
    raw = path.read_bytes()
    need(identity(raw) == upstream_identity and raw.count(_UPSTREAM_GETTER.encode("utf-8")) == 1,
         "whole fixed upstream file and the entire exact original getter")
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    candidates = [value for value in compiled.co_consts
                  if isinstance(value, types.CodeType) and value.co_name == "_get_layout"
                  and value.co_qualname == "_get_layout"]
    need(len(candidates) == 1, "one actual full upstream getter code object")
    module = types.ModuleType("torch.serialization")
    module.__file__ = str(path)
    # Compiling the whole admitted official source retains the original future
    # flags, source line, filename and every nested code/constant field. Only
    # this one complete getter is instantiated; no Torch module is executed.
    module.__dict__.update(torch=namespace, __builtins__=__builtins__)
    getter = types.FunctionType(candidates[0], module.__dict__, "_get_layout")
    module._get_layout = getter
    getter.cache = {}
    need(code_record(getter.__code__) == code_record(candidates[0])
         and getter.__module__ == "torch.serialization"
         and path.read_bytes() == raw,
         "the complete original callable has the exact actual source identity")

    def reduce_layout(value):
        # The adapter's exact owner relation prevents one context's registration
        # from selecting another context's canonical values.
        owner = adapter.owner(value)
        need(type(value) is owner.layout, "the ordinary layout copyreg slot receives a layout")
        return owner.serialization._get_layout, (str(value),)

    # The complete upstream torch/__init__.py performs top-level import torch.
    # Preserve that real public self binding; ordinary pickle resolves dotted
    # memory-format reduction names through its actual module dictionary.
    need(not hasattr(namespace, "torch"), "fresh explicit public module self binding")
    namespace.torch = namespace
    namespace.serialization = module
    namespace._layout_reduce = reduce_layout
    namespace._serialization_source_proof = dict(
        schema="heptatorch.public-layout-memory-format.serialization-source.v1",
        original_source=dict(path=str(path), **identity(raw)),
        original_complete_getter=identity(_UPSTREAM_GETTER.encode("utf-8")),
        complete_original_callable=code_record(getter.__code__),
        whole_original_getter_code_unchanged=True,
        actual_Torch_module_executed=False,
        per_context_cache=True, public_torch_self_binding_preserved=True,
        upstream_self_binding_source=dict(repository="pytorch/pytorch",
            commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
            path="torch/__init__.py", bytes=133486,
            sha256="7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
        actual_global_registration_performed_here=False)
    return namespace._serialization_source_proof


@contextlib.contextmanager
def installed(namespace):
    """Use ordinary copy/pickle within one explicit private main-thread scope."""
    need(threading.current_thread() is threading.main_thread(),
         "private torch/copyreg registration occurs only in the main thread")
    namespace._value_adapter.values(namespace)
    need(namespace.serialization._get_layout.__globals__["torch"] is namespace
         and namespace.serialization._get_layout.__module__ == "torch.serialization",
         "one complete context-specific original layout cache")
    with _SCOPE_LOCK:
        before_torch = sys.modules.get("torch", _MISSING)
        before_serialization = sys.modules.get("torch.serialization", _MISSING)
        before_reduce = copyreg.dispatch_table.get(namespace.layout, _MISSING)
        sys.modules["torch"] = namespace
        sys.modules["torch.serialization"] = namespace.serialization
        copyreg.pickle(namespace.layout, namespace._layout_reduce)
        try:
            yield namespace
        finally:
            if before_reduce is _MISSING:
                copyreg.dispatch_table.pop(namespace.layout, None)
            else:
                copyreg.dispatch_table[namespace.layout] = before_reduce
            for key, previous in (("torch.serialization", before_serialization),
                                  ("torch", before_torch)):
                if previous is _MISSING:
                    sys.modules.pop(key, None)
                else:
                    sys.modules[key] = previous
            need(sys.modules.get("torch", _MISSING) is before_torch
                 and sys.modules.get("torch.serialization", _MISSING) is before_serialization
                 and copyreg.dispatch_table.get(namespace.layout, _MISSING) is before_reduce,
                 "every original module and reducer entry is restored, including after exceptions")
