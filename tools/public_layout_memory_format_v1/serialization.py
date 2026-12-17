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


_GLOBAL_SOURCE_PINS = {
  "__init__.py": {
    "bytes": 133486,
    "sha256": "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"
  },
  "_utils.py": {
    "bytes": 55667,
    "sha256": "8a4260434d72035c4e8e2c7295f035842e7d82a1a8faca1bfa813470ae776c4f"
  }
}
_MODULE_SCOPE_ORDER = ("torch._utils", "torch.serialization", "torch")


def global_source_records(upstream_source, read=None):
    """Read full official module sources without importing their implementation."""
    parent = Path(upstream_source).resolve(strict=True).parent
    need(parent.name == "torch", "the admitted upstream serialization package")
    reader = (lambda path: path.read_bytes()) if read is None else read
    sources = {}
    for name, expected in _GLOBAL_SOURCE_PINS.items():
        path = (parent / name).resolve(strict=True)
        need(path.parent == parent, "each complete module source belongs to the same private Torch package")
        raw = reader(path)
        need(type(raw) is bytes and identity(raw) == expected,
             "whole actual official initializer and first-imported global-resolution module")
        sources["torch/"+name] = dict(path=str(path), **identity(raw))
    return dict(schema="heptatorch.public-layout-memory-format.global-lookup-source.v1",
        repository="pytorch/pytorch", commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        complete_actual_private_sources=sources,
        bounded_import_completion_order=list(_MODULE_SCOPE_ORDER),
        torch_self_binding_preserved=True, utils_torch_global_is_exact_context=True,
        unrelated_upstream_module_code_executed=False,
        pickle_implementation_replaced=False, pickle_outputs_or_exceptions_constructed=False)


def module_census(items):
    rows = []
    for name, value in items:
        need(type(name) is str, "ordinary complete sys.modules string keys")
        kind = type(value)
        rows.append(dict(name=name, object_identity=id(value),
                         python_type=dict(module=kind.__module__, name=kind.__name__)))
    need(len({row["name"] for row in rows}) == len(rows), "one retained identity per module key")
    return rows


def attach(namespace, *, upstream_source, upstream_identity):
    """Install the original getter body with this exact context as its torch global."""
    adapter = namespace._value_adapter
    groups = adapter.values(namespace)
    need(type(groups) is tuple and len(groups) == 2
         and all(adapter.owner(value) is namespace for group in groups for value in group),
         "the admitted native-backed context owns all of its values")
    need(not hasattr(namespace, "serialization") and not hasattr(namespace, "_layout_reduce")
         and not hasattr(namespace, "_utils"), "fresh per-context serialization helpers")
    path = Path(upstream_source).resolve(strict=True)
    raw = path.read_bytes()
    need(identity(raw) == upstream_identity and raw.count(_UPSTREAM_GETTER.encode("utf-8")) == 1,
         "whole fixed upstream file and the entire exact original getter")
    global_sources = global_source_records(path)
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
    # The complete official _utils module imports this same torch context and
    # completes before the root module. Ordinary pickle searches those real
    # module globals in insertion order; it remains solely responsible for all
    # protocol behavior, bytes, exceptions and unpickling.
    utils = types.ModuleType("torch._utils")
    utils.__file__ = global_sources["complete_actual_private_sources"]["torch/_utils.py"]["path"]
    utils.__package__ = "torch"
    utils.__dict__.update(torch=namespace, __builtins__=__builtins__)
    namespace._utils = utils
    namespace.serialization = module
    namespace._layout_reduce = reduce_layout
    namespace._serialization_scope_custody = []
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
        complete_global_lookup_source=global_sources,
        actual_global_registration_performed_here=False)
    return namespace._serialization_source_proof


@contextlib.contextmanager
def installed(namespace):
    """Use ordinary copy/pickle within one explicit private main-thread scope."""
    need(threading.current_thread() is threading.main_thread(),
         "private torch/copyreg registration occurs only in the main thread")
    namespace._value_adapter.values(namespace)
    need(namespace.serialization._get_layout.__globals__["torch"] is namespace
         and namespace.serialization._get_layout.__module__ == "torch.serialization"
         and namespace._utils.__name__ == "torch._utils"
         and namespace._utils.torch is namespace and namespace.torch is namespace,
         "one complete context-specific original cache and upstream global-resolution graph")
    with _SCOPE_LOCK:
        before_items = tuple(sys.modules.items())
        before_modules = dict(before_items)
        custody = dict(schema="heptatorch.public-layout-memory-format.module-scope.v1",
            complete_before=module_census(before_items),
            scope_module_order=list(_MODULE_SCOPE_ORDER),
            scope_module_identities={"torch._utils": id(namespace._utils),
                "torch.serialization": id(namespace.serialization), "torch": id(namespace)},
            completed=False)
        before_torch = sys.modules.get("torch", _MISSING)
        before_serialization = sys.modules.get("torch.serialization", _MISSING)
        before_utils = sys.modules.get("torch._utils", _MISSING)
        before_reduce = copyreg.dispatch_table.get(namespace.layout, _MISSING)
        custody["prior_reducer_identity"] = None if before_reduce is _MISSING else id(before_reduce)
        custody["scope_reducer_identity"] = id(namespace._layout_reduce)
        try:
            sys.modules["torch._utils"] = namespace._utils
            sys.modules["torch.serialization"] = namespace.serialization
            sys.modules["torch"] = namespace
            order = tuple(name for name in sys.modules if name in _MODULE_SCOPE_ORDER)
            need(order == _MODULE_SCOPE_ORDER,
                 "the bounded private module scope preserves actual upstream import completion order")
            copyreg.pickle(namespace.layout, namespace._layout_reduce)
            custody["complete_installed"] = module_census(tuple(sys.modules.items()))
            yield namespace
        finally:
            custody["exceptional_exit"] = sys.exc_info()[0] is not None
            if before_reduce is _MISSING:
                copyreg.dispatch_table.pop(namespace.layout, None)
            else:
                copyreg.dispatch_table[namespace.layout] = before_reduce
            for key, previous in (("torch", before_torch),
                                  ("torch.serialization", before_serialization),
                                  ("torch._utils", before_utils)):
                if previous is _MISSING:
                    sys.modules.pop(key, None)
                else:
                    sys.modules[key] = previous
            need(sys.modules.get("torch", _MISSING) is before_torch
                 and sys.modules.get("torch.serialization", _MISSING) is before_serialization
                 and sys.modules.get("torch._utils", _MISSING) is before_utils
                 and copyreg.dispatch_table.get(namespace.layout, _MISSING) is before_reduce,
                 "every original module and reducer entry is restored, including after exceptions")
            after_items = tuple(sys.modules.items())
            after_modules = dict(after_items)
            need(all(name in after_modules and after_modules[name] is value
                     for name, value in before_items)
                 and [name for name, _ in after_items if name in before_modules] ==
                     [name for name, _ in before_items],
                 "all original sys.modules values and their complete order remain unchanged")
            custody["complete_after"] = module_census(after_items)
            custody["ordinary_modules_added_during_body"] = [name for name, _ in after_items
                if name not in before_modules]
            custody["restored_reducer_identity"] = (None if before_reduce is _MISSING
                                                    else id(copyreg.dispatch_table[namespace.layout]))
            custody["all_original_modules_restored"] = True
            custody["completed"] = True
            namespace._serialization_scope_custody.append(custody)
