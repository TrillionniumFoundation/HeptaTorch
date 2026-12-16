#!/usr/bin/env python3
"""Real HIA callbacks for private layout/memory-format CPython value objects.

This transport does not import Torch or load a reference outcome. The complete
old dtype bridge and its controls remain separate and unchanged. The host
allocates Python objects; the two fixed native exports supply their metadata.
"""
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
ROOT = HERE.parents[1]
VALUE_SYMBOLS = ("heptatorch_layout_value", "heptatorch_memory_format_value")
U64 = (1 << 64) - 1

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


def load_adapter(path, expected_sha256):
    path = Path(path).resolve(strict=True)
    raw = whole(path)
    need(identity(raw)["sha256"] == expected_sha256, "whole CPython value transport binary")
    spec = importlib.util.spec_from_file_location("_heptatorch_layout_memory_format_adapter", path)
    need(spec is not None and spec.loader is not None, "ordinary extension-module loader")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(whole(path) == raw and type(module.API_VERSION) is int and module.API_VERSION == 1
         and module.SHARED_STATIC_TYPES == module.MAIN_INTERPRETER_ONLY == 1
         and module.OBJECT_TRANSPORT == "CPython-3.12-public-full-C-API/static-types",
         "complete fixed full-C-API calling contract")
    return module, dict(path=str(path), **identity(raw),
        documented_public_CPython_Full_API="3.12", Limited_or_Stable_ABI_claimed=False,
        static_types_shared_without_backend_state=True,
        every_instance_owns_its_exact_private_context=True,
        main_interpreter_only=True, host_assisted_C_API_infrastructure=True)


class Native:
    """One real HIA handle; exact <7Q> request/result journal for the two exports."""
    def __init__(self, library, expected_sha256, trace, close_report):
        self._closed = True
        self._library = None
        self._functions = []
        self._trace = None
        self._index = 0
        self._counts = [0, 0]
        self._case = U64
        self._lock = threading.RLock()
        self._close_report = Path(close_report).absolute()
        self._trace_path = Path(trace).absolute()
        self.path = str(Path(library).resolve(strict=True))
        library_raw = whole(self.path)
        self.library_identity = identity(library_raw)
        need(self.library_identity["sha256"] == expected_sha256
             and library_raw.startswith(b"\x7fELF"),
             "complete admitted actual HIA shared image")
        need(self._close_report == self._close_report.resolve()
             and self._trace_path == self._trace_path.resolve()
             and not self._close_report.exists() and not self._trace_path.exists(),
             "fresh independent complete callback journal and close receipt")
        self._library = ctypes.CDLL(self.path, mode=os.RTLD_NOW | os.RTLD_LOCAL)
        self._closed = False
        try:
            for name in VALUE_SYMBOLS:
                function = getattr(self._library, name)
                function.argtypes = [ctypes.c_uint64] * 3
                function.restype = ctypes.c_uint64
                self._functions.append(function)
            self._trace = self._trace_path.open("xb")
            need(whole(self.path) == library_raw, "whole native image unchanged during loading")
        except BaseException:
            self._functions = []
            handle = self._library._handle
            _ctypes.dlclose(handle)
            self._library._handle = 0
            self._closed = True
            if self._trace is not None:
                self._trace.close()
            raise

    def case(self, number):
        need(type(number) is int and 0 <= number <= U64, "exact recorded callback case label")
        with self._lock:
            need(not self._closed, "the actual HIA handle is live when selecting a case")
            self._case = number

    def __call__(self, family, operation, value, index):
        need(type(family) is int and family in (0, 1)
             and all(type(word) is int and 0 <= word <= U64
                     for word in (operation, value, index)),
             "exact transport family and three unsigned64 native arguments")
        with self._lock:
            if self._closed:
                raise RuntimeError("closed HIA layout/memory-format library")
            word = self._functions[family](operation, value, index)
            need(type(word) is int and 0 <= word <= U64, "complete actual unsigned64 HIA result")
            raw = struct.pack("<7Q", self._case, self._index, family, operation, value, index, word)
            need(self._trace.write(raw) == len(raw), "one complete actual native request/result record")
            self._index += 1
            self._counts[family] += 1
            return word

    def close(self):
        with self._lock:
            if self._closed:
                raise RuntimeError("HIA layout/memory-format library closed twice")
            self._trace.flush()
            os.fsync(self._trace.fileno())
            self._trace.close()
            self._functions = []
            handle = self._library._handle
            _ctypes.dlclose(handle)
            self._library._handle = 0
            self._closed = True
            raw = whole(self._trace_path)
            need(len(raw) == self._index * struct.calcsize("<7Q"),
                 "complete raw native callback journal through final EOF")
            result = dict(schema="heptatorch.public-layout-memory-format.native-lifetime.v1",
                status="CLOSED_COMPLETE_REAL_NATIVE_VALUE_HANDLE",
                library=dict(path=self.path, **self.library_identity),
                trace=dict(path=str(self._trace_path), **identity(raw)),
                actual_native_calls=self._index, by_export=dict(zip(VALUE_SYMBOLS, self._counts)),
                actual_dlopen_calls=1, actual_dlclose_calls=1, actual_dlsym_export_calls=2,
                raw_record_format="<7Q", raw_values_modified=False,
                all_value_metadata_obtained_from_actual_HIA=True,
                CPython_adapter_loading_is_separate=True)
            write_new(self._close_report, result)
            return result

    def __del__(self):
        if getattr(self, "_closed", True):
            return
        try:
            self.close()
        except BaseException:
            path = getattr(self, "_close_report", None)
            if path is not None and not path.exists():
                try:
                    write_new(path, dict(
                        schema="heptatorch.public-layout-memory-format.native-lifetime.v1",
                        status="FAIL_NATIVE_VALUE_LIFETIME_FINALIZATION",
                        traceback=traceback.format_exc()))
                except BaseException:
                    pass
            # No finalization error is accepted as a complete close receipt.


def load(library, *, adapter, adapter_sha256, sha256, trace, close_report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "the explicit fixed CPython3.12 full-C-API object transport")
    module, admission = load_adapter(adapter, adapter_sha256)
    native = Native(library, sha256, trace, close_report)
    try:
        namespace = module.create(native)
        values = module.values(namespace)
        need(type(values) is tuple and len(values) == 2
             and all(type(group) is tuple and group for group in values),
             "the two complete canonical tuples are supplied by the native-backed context")
        classes = (namespace.layout, namespace.memory_format)
        need(all(type(selected) is type for selected in classes)
             and classes[0] is not classes[1]
             and all(type(value) is classes[family]
                     for family, group in enumerate(values) for value in group),
             "each actual value belongs to its exact documented public type")
        need(len({id(value) for group in values for value in group}) == sum(map(len, values)),
             "one actual canonical object for each native value, without duplicates")
        need(all(module.owner(value) is namespace for group in values for value in group),
             "each public singleton retains precisely its own private context")
        namespace._native = native
        namespace._value_adapter = module
        namespace._value_adapter_identity = admission
        namespace._canonical_values = values
        namespace._complete_original_dtype_route_unchanged = True
        return namespace
    except BaseException:
        if not native._closed:
            native.close()
        raise
