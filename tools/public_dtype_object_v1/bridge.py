#!/usr/bin/env python3
"""Explicit CPython object transport over real HIA dtype exports.

The original argument/override engine is retained whole except removal of its
unused Python name table. Actual HIA metadata initializes its canonical object
globals. CPython owns allocation, descriptors, references and mode mechanics;
this module does not qualify a complete all-HIA Python frontend.
"""
import ctypes
import _ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import traceback
from types import CodeType, FunctionType, BuiltinFunctionType, SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tools/public_dtype_bridge_v1/bridge.py"
ORIGINAL_PIN = dict(bytes=17120, sha256="03b60c8e2f6a9d63698b17dc36eef79b6c7f3a762fe57bfadfd9053117c5365b")
ENGINE_PIN = dict(bytes=15777, sha256="7bf7d1f39d38b5ac5b1a3dbbd5e4fed89da0d4a2c089e65908e2ea9cad93c6e4")
ENGINE_LEDGER_SHA = "6fb20dff294a07c28ea0790f70e221692df70e1f11e919a02cb2c17b38647783"
OBJECT_SYMBOLS = ("heptatorch_dtype_property", "heptatorch_dtype_object")
CODE_FIELDS = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount",
    "co_nlocals", "co_stacksize", "co_flags", "co_code", "co_consts", "co_names",
    "co_varnames", "co_filename", "co_name", "co_qualname", "co_firstlineno",
    "co_linetable", "co_lnotab", "co_exceptiontable", "co_freevars", "co_cellvars")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(path.is_file() and len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete ordinary source or library unchanged while read")
    need(expected is None or identity(raw) == expected, "complete expected input bytes")
    return raw


def write_new(path, value):
    raw = (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(Path(path).read_bytes() == raw, "complete lifetime receipt read back")


def code_identity(code):
    def value(item):
        if isinstance(item, CodeType):
            return tuple((field, value(getattr(item, field))) for field in CODE_FIELDS)
        if isinstance(item, tuple):
            return tuple(value(part) for part in item)
        if isinstance(item, frozenset):
            return frozenset(value(part) for part in item)
        return (type(item).__name__, item)
    return value(code)


def codes(code):
    result = {}
    def visit(item):
        if isinstance(item, CodeType):
            key = (item.co_qualname, item.co_firstlineno)
            need(key not in result, "one complete original code object per qualified source position")
            result[key] = item
            for child in item.co_consts:
                visit(child)
        elif isinstance(item, (tuple, frozenset)):
            for child in item:
                visit(child)
    visit(code)
    return result


def engine():
    original = whole(ORIGINAL, ORIGINAL_PIN)
    derived = whole(HERE / "argument_engine.py", ENGINE_PIN)
    raw_ledger = whole(HERE / "argument-engine-edits.json")
    need(identity(raw_ledger)["sha256"] == ENGINE_LEDGER_SHA, "whole argument engine inverse ledger")
    ledger = json.loads(raw_ledger)
    need(ledger["complete_original_text"].encode("ascii") == original
         and len(ledger["edits"]) == 1, "whole original bridge and one name-table edit")
    edit = ledger["edits"][0]
    before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
    need(edit["count"] == 1 and original.count(before) == derived.count(after) == 1
         and original.replace(before, after) == derived
         and derived.replace(after, before) == original
         and original.count(b"\n") == derived.count(b"\n"),
         "whole forward and global inverse preserve all original code positions")
    at = original.index(before)
    need(derived[at:at+len(after)] == after
         and derived[:at] + before + derived[at+len(after):] == original,
         "whole recorded-position original bridge inverse")
    expected_original = codes(compile(original, str(ORIGINAL), "exec", dont_inherit=True, optimize=0))
    compiled = compile(derived, str(ORIGINAL), "exec", dont_inherit=True, optimize=0)
    expected = codes(compiled)
    need(set(expected) == set(expected_original) and
         all(code_identity(code) == code_identity(expected_original[key])
             for key, code in expected.items() if key[0] != "<module>"),
         "all19 fields of every original function, method and nested code object are unchanged")
    specification = importlib.util.spec_from_file_location("public_dtype_transitional_bridge", ORIGINAL)
    module = importlib.util.module_from_spec(specification)
    exec(compiled, module.__dict__)
    checked = []
    owned_classes = {getattr(module, name) for name in
        ("_DTypeMeta", "dtype", "TorchFunctionMode", "DisableTorchFunction", "_Native")}
    def check_values(values):
        for value in values:
            if isinstance(value, (staticmethod, classmethod)):
                value = value.__func__
            if isinstance(value, FunctionType):
                key = (value.__code__.co_qualname, value.__code__.co_firstlineno)
                need(key in expected and code_identity(value.__code__) == code_identity(expected[key]),
                     "every live Python method/function has all19 expected CodeType fields")
                checked.append(key)
            elif isinstance(value, type) and value in owned_classes:
                check_values(tuple(vars(value).values()))
    check_values(tuple(vars(module).values()))
    need(module._ROWS == [] and module._VALUES == () and module._IDS == {}
         and whole(ORIGINAL, ORIGINAL_PIN) == original
         and whole(HERE / "argument_engine.py", ENGINE_PIN) == derived,
         "no Python dtype/name population survives the source-only receiving load")
    return module, dict(original=ORIGINAL_PIN, derived=ENGINE_PIN,
        source_ledger=identity(raw_ledger), whole_inverse=True,
        original_code_objects_unchanged=len(expected)-1,
        live_function_and_method_codes=len(checked), compared_CodeType_fields=list(CODE_FIELDS),
        all_original_argument_override_and_error_functions_unchanged=True)


def load_object_adapter(path, expected_sha256):
    path = Path(path).resolve(strict=True)
    raw = whole(path)
    need(identity(raw)["sha256"] == expected_sha256, "whole documented object adapter binary")
    specification = importlib.util.spec_from_file_location("_heptatorch_dtype_object_adapter", path)
    need(specification is not None and specification.loader is not None,
         "documented CPython extension loader")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(whole(path) == raw and module.API_VERSION == 1
         and module.CANONICAL_DTYPES == 47 and module.NAMESPACE_BINDINGS == 57
         and module.OBJECT_TRANSPORT == "PyType_FromModuleAndSpec/CPython-3.12-Limited-API",
         "complete stable object adapter identity and declared calling contract")
    return module, dict(path=str(path), **identity(raw),
        documented_CPython_Limited_API=True, host_assisted_C_API_object_transport=True,
        native_dtype_values_and_names_in_HIA=True, pure_HIA_CPython_frontend_qualified=False)


def backend_class(base):
    class Native(base._Native):
        """One real native handle with separate complete argument/object journals."""
        def __init__(self, library, digest, trace, object_trace, close_report):
            self._object_functions = []
            self._object_trace = None
            self._object_index = 0
            self._object_counts = [0, 0]
            self._close_report = Path(close_report).absolute()
            self._object_trace_path = str(Path(object_trace).absolute())
            need(self._close_report == self._close_report.resolve()
                 and not self._close_report.exists(), "fresh whole native lifetime receipt")
            super().__init__(library, digest, trace)
            try:
                for name in OBJECT_SYMBOLS:
                    function = getattr(self._library, name)
                    function.argtypes = [ctypes.c_uint64] * 3
                    function.restype = ctypes.c_uint64
                    self._object_functions.append(function)
                self._object_trace = open(self._object_trace_path, "xb")
            except BaseException:
                self._object_functions = []
                base._Native.close(self)
                raise

        def __call__(self, domain, operation, dtype, index):
            if (type(domain) is not int or domain not in (0, 1)
                    or any(type(value) is not int or not 0 <= value <= base._U64
                           for value in (operation, dtype, index))):
                raise RuntimeError("complete object transport scalar signature")
            with self._lock:
                if self._closed:
                    raise RuntimeError("closed HIA dtype library")
                result = self._object_functions[domain](operation, dtype, index)
                if type(result) is not int or not 0 <= result <= base._U64:
                    raise RuntimeError("complete native object result word")
                self._object_trace.write(struct.pack("<7Q", self._case, self._object_index,
                    domain, operation, dtype, index, result))
                self._object_counts[domain] += 1
                self._object_index += 1
                return result

        def text(self, field, dtype):
            need(type(field) is int and 0 <= field < 3 and type(dtype) is int and 0 <= dtype < 47,
                 "bounded actual native metadata request")
            length = self(1, field * 2, dtype, 0)
            need(length >> 32 == 0 and 0 <= length <= 16
                 and (length or field == 1), "complete actual HIA metadata length")
            data = []
            for index in range(length):
                value = self(1, field * 2 + 1, dtype, index)
                need(value >> 32 == 0 and 33 <= value <= 126, "complete actual HIA metadata byte")
                data.append(value)
            return bytes(data).decode("ascii")

        def close(self):
            with self._lock:
                if self._closed:
                    raise RuntimeError("HIA dtype library closed twice")
                for stream in (self._trace, self._object_trace):
                    if stream is not None:
                        stream.flush()
                        os.fsync(stream.fileno())
                        stream.close()
                handle = self._library._handle
                bound_object_symbols = len(self._object_functions)
                self._functions = []
                self._object_functions = []
                _ctypes.dlclose(handle)
                self._library._handle = 0
                self._closed = True
                report = dict(schema="heptatorch.public-dtype-object.native-lifetime.v1",
                    status="CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE",
                    actual_native_calls=self._index,
                    by_export=dict(zip(base._SYMBOLS, self._counts)),
                    actual_object_native_calls=self._object_index,
                    object_by_export=dict(zip(OBJECT_SYMBOLS, self._object_counts)),
                    library=self.path, library_sha256=self.sha256,
                    argument_trace=self._trace_path, object_trace=self._object_trace_path,
                    actual_dlopen_calls=1, actual_dlclose_calls=1,
                    actual_dlsym_export_calls=5+bound_object_symbols,
                    native_export_counter_scope="five original argument exports plus property and metadata",
                    CPython_adapter_loads_are_separate=True)
                write_new(self._close_report, report)
                return report

        def __del__(self):
            if getattr(self, "_closed", True):
                return
            try:
                self.close()
            except BaseException:
                path = getattr(self, "_close_report", None)
                if path is not None and not path.exists():
                    try:
                        write_new(path, dict(schema="heptatorch.public-dtype-object.native-lifetime.v1",
                            status="FAIL_NATIVE_LIFETIME_FINALIZATION",
                            traceback=traceback.format_exc()))
                    except BaseException:
                        pass
                # An observer requires the exact complete success receipt and
                # absent native mapping after GC; no unraisable error is PASS.
    return Native


def state(namespace):
    scope = namespace._argument_scope
    return dict(modes=list(scope._stack()), disabled=scope._TLS.disabled)


def load(library, *, call_adapter, call_adapter_sha256,
         object_adapter, object_adapter_sha256, sha256,
         trace, object_trace, close_report):
    """Return one explicit native-backed private namespace and its real objects.

    The namespace is not installed in sys.modules. Its object graph owns one
    native handle. Ordinary GC closes that handle only after all graph owners
    disappear; the private _native.close() hook is explicit test teardown.
    """
    base, engine_proof = engine()
    call_module, call_identity = base._load_call_adapter(call_adapter, call_adapter_sha256)
    object_module, object_identity = load_object_adapter(object_adapter, object_adapter_sha256)
    Native = backend_class(base)
    native = Native(library, sha256, trace, object_trace, close_report)
    try:
        namespace = object_module.create(native)
        values = object_module.values(namespace)
        need(type(values) is tuple and len(values) == 47
             and len({id(value) for value in values}) == 47
             and type(namespace.dtype) is type
             and all(type(value) is namespace.dtype for value in values),
             "47 real canonical extension objects of one ordinary CPython type")
        rows = [[number, native.text(0, number), native.text(1, number), native.text(2, number)]
                for number in range(47)]
        base.dtype = namespace.dtype
        base._VALUES = values
        base._IDS = {id(value): number for number, value in enumerate(values)}
        base._ROWS = rows
        for number, primary, alias, enum_name in rows:
            need(getattr(namespace, primary) is values[number]
                 and (not alias or getattr(namespace, alias) is values[number]),
                 "every native metadata name and alias owns the same canonical object")
        actual = {name: value for name, value in vars(namespace).items()
                  if type(value) is namespace.dtype}
        need(len(actual) == 57 and len({id(value) for value in actual.values()}) == 47,
             "entire57-name namespace from real HIA metadata")
        namespace._native = native
        namespace._argument_scope = base
        namespace._argument_engine_source = engine_proof
        namespace.overrides = SimpleNamespace(TorchFunctionMode=base.TorchFunctionMode)
        namespace._C = SimpleNamespace(DisableTorchFunction=base.DisableTorchFunction)
        namespace._call_adapter = call_module
        namespace._call_adapter_identity = call_identity
        namespace._object_adapter = object_module
        namespace._object_adapter_identity = object_identity
        context = call_module.bind(base._entry, native)
        namespace._call_context = context
        for name in ("can_cast", "promote_types"):
            function = getattr(context, name)
            need(type(function) is BuiltinFunctionType and function.__name__ == name
                 and function.__qualname__ == name and function.__module__ == "torch",
                 "the complete original builtin argument transport remains unchanged")
            setattr(namespace, name, function)
        return namespace
    except BaseException:
        if not native._closed:
            native.close()
        raise
