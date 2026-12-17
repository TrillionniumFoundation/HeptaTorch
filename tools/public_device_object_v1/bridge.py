#!/usr/bin/env python3
"""Explicit CPython device objects over the complete real sixteen-export HIA image.

This module loads and calls native code. It does not read reference observations,
HIA source, a device-name table, or a predicted descriptor. Object ownership and
the temporary Python module installation are host infrastructure. Accelerator
execution, private-backend renaming and tensor-factory context dispatch are not
provided by this value-only image and remain outside its qualification.
"""
import contextlib
import ctypes
import _ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import threading
import traceback

HERE = Path(__file__).resolve().parent
U64 = (1 << 64) - 1
SYMBOLS = ("heptatorch_can_cast", "heptatorch_promote_types",
    "heptatorch_dtype_bind", "heptatorch_dtype_keyword", "heptatorch_dtype_finish",
    "heptatorch_native_can_cast", "heptatorch_native_promote_types",
    "heptatorch_dtype_property", "heptatorch_device_parse_step",
    "heptatorch_device_parse_finish", "heptatorch_device_from_parts",
    "heptatorch_device_explicit_index", "heptatorch_device_property",
    "heptatorch_device_format_byte", "heptatorch_device_compare",
    "heptatorch_device_registration")
ARITIES = (2, 2, 7, 2, 3, 2, 2, 3, 2, 1, 3, 3, 2, 3, 3, 2)
_ADAPTERS = {}
_DISPATCH = None
_INSTALL_LOCK = threading.RLock()
_CONTEXT = threading.local()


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


def load_python(path, name, expected):
    raw = whole(path, expected)
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(whole(path, expected) == raw, "entire receiving Python transport unchanged during import")
    return module


def load_object_adapter(path, expected_sha256):
    path = Path(path).resolve(strict=True)
    raw = whole(path)
    need(identity(raw)["sha256"] == expected_sha256, "whole documented device object adapter binary")
    key = (str(path), expected_sha256)
    if key in _ADAPTERS:
        module = _ADAPTERS[key]
    else:
        need(not _ADAPTERS, "one actual static device adapter image per interpreter")
        specification = importlib.util.spec_from_file_location("_heptatorch_device_object_adapter", path)
        need(specification is not None and specification.loader is not None,
             "documented CPython extension loader")
        module = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(module)
        _ADAPTERS[key] = module
    need(whole(path) == raw and module.API_VERSION == 1 and module.MAIN_INTERPRETER_ONLY == 1
         and module.OBJECT_TRANSPORT == "CPython-3.12-public-full-C-API/static-device-type",
         "complete actual CPython3.12 static object transport contract")
    return module, dict(path=str(path), **identity(raw),
        documented_CPython_full_C_API=True, host_assisted_C_API_object_transport=True,
        static_type_holds_native_owner=False, each_instance_holds_exact_context=True,
        device_value_results_from_HIA=True, pure_HIA_CPython_frontend_qualified=False)


def _stack():
    if not hasattr(_CONTEXT, "stack"):
        _CONTEXT.stack = []
    return _CONTEXT.stack


def context_enter(context, value):
    """Retain the actual instance on this thread's explicit device-context stack."""
    need(context._object_adapter.owner(value) is context,
         "context entry retains the instance's actual owner")
    stack = _stack()
    stack.append((context, value))
    try:
        context._native.event("context-enter", depth=len(stack))
    except BaseException:
        stack.pop()
        raise
    return None


def context_exit(context, value, args):
    need(type(args) is tuple and context._object_adapter.owner(value) is context,
         "complete real device context exit arguments")
    stack = _stack()
    if not stack:
        raise RuntimeError("no active HIA device context frame")
    old_context, old_value = stack.pop()
    try:
        context._native.event("context-exit", depth=len(stack),
                              popped_owner_is_receiver=(old_context is context),
                              popped_instance_is_receiver=(old_value is value))
    except BaseException:
        stack.append((old_context, old_value))
        raise
    return None


def current_context_device():
    """Internal live-state inspection; no tensor factory is implemented here."""
    stack = _stack()
    return stack[-1][1] if stack else None


class Native:
    """One exact real image, sixteen dlsym results and every actual callback word."""
    def __init__(self, library, expected_sha256, directory, adapter):
        self._closed = True
        self._library = None
        self._functions = []
        self._trace = None
        self._events = None
        self._lock = threading.RLock()
        self._case, self._index, self._event_index = U64, 0, 0
        self._counts = [0] * len(SYMBOLS)
        self._accelerator_backends = {}
        self.adapter = adapter
        self.path = str(Path(library).resolve(strict=True))
        raw = whole(self.path)
        self.sha256, self.bytes = identity(raw)["sha256"], len(raw)
        need(self.sha256 == expected_sha256, "entire actual native sixteen-export image")
        self.directory = Path(directory).absolute()
        need(self.directory == self.directory.resolve() and not self.directory.exists(),
             "fresh complete device native lifetime directory")
        self.directory.mkdir(parents=True)
        self._trace_path = self.directory / "device-calls.raw"
        self._event_path = self.directory / "state-events.jsonl"
        self._close_path = self.directory / "native-close.json"
        self._snapshots = {}
        self._addresses = {}
        self._snapshot("before")
        need(not any(line.rstrip().endswith(" " + self.path)
                     for line in self._snapshots["before"].decode("utf-8").splitlines()),
             "this exact library is absent before its actual first dlopen")
        self._library = ctypes.CDLL(self.path, mode=os.RTLD_LOCAL | os.RTLD_NOW)
        self._closed = False
        try:
            for name, arity in zip(SYMBOLS, ARITIES):
                function = getattr(self._library, name)
                function.argtypes = [ctypes.c_uint64] * arity
                function.restype = ctypes.c_uint64
                self._functions.append(function)
                address = ctypes.cast(function, ctypes.c_void_p).value
                need(type(address) is int and address > 0, "actual resolved native function address")
                self._addresses[name] = address
            self._trace = self._trace_path.open("xb")
            self._events = self._event_path.open("xb")
            self._snapshot("loaded")
            need(whole(self.path) == raw, "whole native image unchanged during actual loading")
        except BaseException:
            self.close()
            raise

    def _snapshot(self, when):
        raw = Path("/proc/self/maps").read_bytes()
        path = self.directory / ("maps-" + when + ".txt")
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need(path.read_bytes() == raw, "entire actual process map snapshot retained")
        self._snapshots[when] = raw

    def case(self, index):
        need(type(index) is int and 0 <= index <= U64, "complete actual frontend request tag")
        with self._lock:
            need(not self._closed, "live native device request tag")
            self._case = index

    def event(self, kind, **fields):
        with self._lock:
            need(not self._closed and type(kind) is str and self._events is not None,
                 "live exact operational-state journal")
            row = dict(index=self._event_index, case=self._case, kind=kind, fields=fields)
            raw = (json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")
            self._events.write(raw)
            self._event_index += 1

    def default_accelerator(self):
        # The actual installed HIA image exposes scalar value operations only.
        # No accelerator backend is installed by this loader. This is recorded
        # operational state, not a claimed CUDA/other accelerator implementation.
        with self._lock:
            need(not self._closed and not self._accelerator_backends,
                 "this value-only image has no installed accelerator backend")
            self.event("default-accelerator-query", registered_backends=[], actual_result=None)
            return None

    def __call__(self, selector, a, b, c):
        need(type(selector) is int and 0 <= selector < 8
             and all(type(value) is int and 0 <= value <= U64 for value in (a, b, c)),
             "complete exact device callback uint64 signature")
        symbol, args = 8 + selector, (a, b, c)
        arity = ARITIES[symbol]
        need(all(value == 0 for value in args[arity:]),
             "unused callback arguments are explicit zero transport words")
        with self._lock:
            need(not self._closed, "live HIA device library")
            result = self._functions[symbol](*args[:arity])
            need(type(result) is int and 0 <= result <= U64,
                 "every real native result is an exact uint64")
            self._trace.write(struct.pack("<7Q", self._case, self._index,
                                          selector, a, b, c, result))
            self._counts[symbol] += 1
            self._index += 1
            return result

    def close(self):
        with self._lock:
            need(not self._closed, "one exact device native close")
            for stream in (self._trace, self._events):
                if stream is not None:
                    stream.flush()
                    os.fsync(stream.fileno())
                    stream.close()
            handle = self._library._handle
            bound = len(self._functions)
            self._functions = []
            _ctypes.dlclose(handle)
            self._library._handle = 0
            self._closed = True
            self._snapshot("after")
            unchanged = whole(self.path)
            need(identity(unchanged) == dict(bytes=self.bytes, sha256=self.sha256),
                 "entire native image unchanged through its real lifetime")
            report = dict(schema="heptatorch.public-device-object.native-lifetime.v1",
                status="CLOSED_COMPLETE_REAL_NATIVE_DEVICE_HANDLE",
                library=self.path, library_identity=dict(bytes=self.bytes, sha256=self.sha256),
                directory=str(self.directory), actual_native_calls=self._index,
                by_export=dict(zip(SYMBOLS, self._counts)),
                actual_state_events=self._event_index,
                trace=str(self._trace_path), state_events=str(self._event_path),
                loaded_symbol_addresses=self._addresses,
                actual_dlopen_calls=1, actual_dlclose_calls=1,
                actual_dlsym_export_calls=bound,
                complete_maps={name:identity(raw) for name,raw in self._snapshots.items()},
                actual_accelerator_backends_installed=0,
                tensor_factory_context_dispatch_qualified=False,
                private_backend_rename_qualified=False,
                adapter_shared_object_lifetime_is_separate=True)
            write_new(self._close_path, report)
            return report

    def __del__(self):
        if getattr(self, "_closed", True):
            return
        try:
            self.close()
        except BaseException:
            path = getattr(self, "_close_path", None)
            if path is not None and not path.exists():
                try:
                    write_new(path, dict(schema="heptatorch.public-device-object.native-lifetime.v1",
                        status="FAIL_NATIVE_DEVICE_LIFETIME_FINALIZATION",
                        traceback=traceback.format_exc()))
                except BaseException:
                    pass
            # A reader requires the full exact success receipt and the actual
            # unmapped image. An unraisable finalizer error is never a PASS.


@contextlib.contextmanager
def installed(namespace):
    need(threading.current_thread() is threading.main_thread(),
         "temporary torch-module installation is confined to the main thread")
    adapter = namespace._object_adapter
    with _INSTALL_LOCK:
        missing = object()
        previous_module = sys.modules.get("torch", missing)
        previous_context = adapter.activate(namespace)
        try:
            sys.modules["torch"] = namespace
            yield namespace
        finally:
            if previous_module is missing:
                sys.modules.pop("torch", None)
            else:
                sys.modules["torch"] = previous_module
            adapter.activate(previous_context)


def load(library, *, sha256, object_adapter, object_adapter_sha256,
         dispatch_pin, directory):
    """Return an inactive context that owns one actual native image.

    Values and bound methods keep their exact context alive. A bare static type
    or unbound descriptor does not own a backend. Explicit installation selects
    construction; retained old values continue to call their own original owner.
    """
    global _DISPATCH
    raw = whole(HERE / "dispatch.py", dispatch_pin)
    if _DISPATCH is None:
        _DISPATCH = load_python(HERE / "dispatch.py", "public_device_complete_argument_dispatch", dispatch_pin)
    need(whole(HERE / "dispatch.py", dispatch_pin) == raw,
         "one whole process-wide dispatcher and warning-once state")
    dispatch = _DISPATCH
    adapter, adapter_identity = load_object_adapter(object_adapter, object_adapter_sha256)
    native = Native(library, sha256, directory, adapter)
    try:
        previous_context = adapter.current()
        namespace = adapter.create(native, dispatch.construct, context_enter, context_exit)
        need(namespace.device is adapter.device and adapter.current() is previous_context,
             "new inactive static device context preserves the exact current owner")
        namespace._native = native
        namespace._object_adapter = adapter
        namespace._object_adapter_identity = adapter_identity
        namespace._dispatch_source = dispatch_pin
        namespace._value_scope = dict(all_values_from_actual_HIA_callbacks=True,
            host_assisted_CPython_object_transport=True,
            no_accelerator_backend_installed=True,
            tensor_factory_context_dispatch_qualified=False,
            private_backend_rename_qualified=False,
            full_torch_device_API_qualified=False)
        namespace.torch = namespace
        return namespace
    except BaseException:
        if not native._closed:
            native.close()
        raise
