#!/usr/bin/env python3
"""Scoped local computation reuse for the fixed complete SOURCE Batch.

This helper never reads a file, runs a SOURCE stage, or caches a report,
physical fact, module, globals dictionary, or validation result. The Batch
supplies the three already fully read original builder/CFG byte strings.
Only successful compile code objects are retained; A.module itself still
creates and executes a fresh module on every call. All original physical
reads and checks remain in their original callers.
"""
import __future__
import builtins
from collections import OrderedDict
import sys
import types

MAX_KEY_BYTES = 1048576
MAX_ENTRIES = 32
MAX_SOURCE_BYTES = 65536
SCHEMA = "heptatorch.fixed-source-local-computation-reuse.v1"

# Internal guards never invoke the builtin that they are checking by name.
_TYPE = type
_LEN = len
_STR = str
_TUPLE = tuple
_BYTES = bytes
_DICT = dict
_COMPILE = compile
_EXEC = exec
_MODULE_TYPE = types.ModuleType
_FUNCTION_TYPE = types.FunctionType
_CODE_TYPE = types.CodeType
_BUILTINS = builtins.__dict__
_FLAGS = sys.flags
_IMPLEMENTATION = sys.implementation
_VERSION = sys.version_info
_FUTURE_MASK = 0
for _feature_name in __future__.all_feature_names:
    _FUTURE_MASK |= getattr(__future__, _feature_name).compiler_flag
_MISSING = object()


def _function_state(value):
    if _TYPE(value) is not _FUNCTION_TYPE:
        return None
    return (value, value.__code__, value.__defaults__, value.__kwdefaults__,
            value.__closure__, value.__globals__, value.__builtins__)


def _same_function(state):
    if state is None:
        return False
    value, code, defaults, kwdefaults, closure, namespace, intrinsic = state
    return (value.__code__ is code and value.__defaults__ is defaults
            and value.__kwdefaults__ is kwdefaults
            and value.__closure__ is closure and value.__globals__ is namespace
            and value.__builtins__ is intrinsic)


class FixedLocalComputations:
    """One single-threaded public Batch run/read scope; no global loader."""

    def __init__(self, A, R, admitted_raws, *,
                 max_key_bytes=MAX_KEY_BYTES, max_entries=MAX_ENTRIES):
        if (_TYPE(A) is not _MODULE_TYPE or _TYPE(R) is not _MODULE_TYPE
                or _TYPE(admitted_raws) is not _TUPLE
                or _LEN(admitted_raws) != 3
                or _TYPE(max_key_bytes) is not int
                or not 0 < max_key_bytes <= MAX_KEY_BYTES
                or _TYPE(max_entries) is not int
                or not 0 < max_entries <= MAX_ENTRIES):
            raise ValueError("fixed local computation scope arguments")
        for raw in admitted_raws:
            if _TYPE(raw) is not _BYTES or not 0 < _LEN(raw) <= MAX_SOURCE_BYTES:
                raise ValueError("three complete bounded immutable source bodies")
        self._A = A
        self._R = R
        self._raws = admitted_raws
        self._module = A.module
        self._whole = A.whole_tree
        self._module_state = _function_state(self._module)
        self._whole_state = _function_state(self._whole)
        self._A_identity = _function_state(A.identity)
        self._R_complete = _function_state(R.complete)
        self._R_identity = _function_state(R.identity)
        self._hashlib = A.identity.__globals__.get("hashlib")
        self._sha1 = getattr(self._hashlib, "sha1", None)
        self._sha256 = getattr(self._hashlib, "sha256", None)
        self._future_flags = self._module.__code__.co_flags & _FUTURE_MASK
        self._optimize = _FLAGS.optimize
        self._max_key_bytes = max_key_bytes
        self._max_entries = max_entries
        self._cache = OrderedDict()
        self._charged = 0
        self._active = True
        self._busy = False

    def _base_context(self):
        if (not self._active
                or sys.implementation is not _IMPLEMENTATION
                or _IMPLEMENTATION.name != "cpython"
                or sys.version_info is not _VERSION or _VERSION[:2] != (3, 12)
                or sys.flags is not _FLAGS or _FLAGS.optimize != self._optimize
                or self._optimize not in (0, 1, 2)
                or types.ModuleType is not _MODULE_TYPE):
            return False
        for name, original in (("type", _TYPE), ("len", _LEN), ("str", _STR),
                               ("tuple", _TUPLE), ("bytes", _BYTES), ("dict", _DICT),
                               ("compile", _COMPILE), ("exec", _EXEC)):
            if _BUILTINS.get(name, _MISSING) is not original:
                return False
        return True

    def _module_context(self):
        A = self._A
        if not self._base_context() or not _same_function(self._module_state):
            return False
        if (self._module.__globals__ is not A.__dict__
                or self._module.__builtins__ is not _BUILTINS
                or A.__dict__.get("types") is not types
                or self._module.__code__.co_name != "module"
                or self._module.__code__.co_argcount != 3
                or self._module.__defaults__ is not None
                or self._module.__kwdefaults__ is not None):
            return False
        for name in ("compile", "exec", "str"):
            if name in A.__dict__:
                return False
        return True

    def module(self, raw, path, name):
        """Execute the original loader; only its compile expression is reused."""
        if (not self._module_context() or self._busy
                or _TYPE(raw) is not _BYTES or raw not in self._raws):
            return self._module(raw, path, name)
        namespace = self._A.__dict__
        previous_compile = namespace.get("compile", _MISSING)
        if previous_compile is not _MISSING:
            return self._module(raw, path, name)

        def compile_once(source, filename, mode):
            # The only caller is the original, fixed three-argument expression
            # compile(raw, str(path), "exec") inside A.module.
            live_compile = _BUILTINS.get("compile", _MISSING)
            if live_compile is not _COMPILE:
                return live_compile(source, filename, mode)
            eligible = (_TYPE(source) is _BYTES and source in self._raws
                        and _TYPE(filename) is _STR and mode == "exec"
                        and _TYPE(mode) is _STR)
            key = (source, filename, mode, self._future_flags, self._optimize)
            charge = (_LEN(source) + _LEN(filename.encode("utf-8", "surrogatepass"))
                      if eligible else 0)
            cacheable = eligible and charge <= self._max_key_bytes
            if cacheable and key in self._cache:
                code = self._cache.pop(key)
                self._cache[key] = code
                return code
            # dont_inherit=True prevents this helper's frame from changing
            # flags. The original A.module frame's future bits are explicit.
            # optimize=-1 preserves this interpreter's original optimization.
            code = _COMPILE(source, filename, mode, flags=self._future_flags,
                            dont_inherit=True, optimize=-1)
            if cacheable and _TYPE(code) is _CODE_TYPE:
                while self._cache and (
                        _LEN(self._cache) >= self._max_entries
                        or self._charged + charge > self._max_key_bytes):
                    old_key, _ = self._cache.popitem(last=False)
                    self._charged -= (_LEN(old_key[0])
                                      + _LEN(old_key[1].encode("utf-8", "surrogatepass")))
                self._cache[key] = code
                self._charged += charge
            return code

        # Assignment is inside the same finally region as original execution.
        # Never overwrite an unrelated later replacement during restoration.
        self._busy = True
        try:
            namespace["compile"] = compile_once
            return self._module(raw, path, name)
        finally:
            try:
                if namespace.get("compile", _MISSING) is compile_once:
                    if previous_compile is _MISSING:
                        del namespace["compile"]
                    else:
                        namespace["compile"] = previous_compile
            finally:
                self._busy = False

    def _whole_context(self, R):
        A = self._A
        if (R is not self._R or not self._base_context()
                or not _same_function(self._whole_state)
                or not _same_function(self._A_identity)
                or not _same_function(self._R_complete)
                or not _same_function(self._R_identity)):
            return False
        if (A.identity is not self._A_identity[0]
                or R.complete is not self._R_complete[0]
                or R.identity is not self._R_identity[0]
                or self._whole.__globals__ is not A.__dict__
                or R.complete.__globals__ is not R.__dict__
                or R.identity.__globals__ is not R.__dict__):
            return False
        if (A.identity.__globals__.get("hashlib") is not self._hashlib
                or R.identity.__globals__.get("hashlib") is not self._hashlib
                or getattr(self._hashlib, "sha1", None) is not self._sha1
                or getattr(self._hashlib, "sha256", None) is not self._sha256):
            return False
        for namespace in (A.__dict__, R.__dict__):
            for name in ("len", "str"):
                if name in namespace:
                    return False
        return True

    def whole_tree(self, R, base, expected):
        if not self._whole_context(R):
            return self._whole(R, base, expected)
        result = {}
        for name, pin in expected.items():
            raw, fact = R.complete(R.relative(base, name))
            # This is the identity from this very R.complete call, never a
            # saved fact or a prior call. That call still reads all bytes,
            # hashes them and checks all before/after physical attributes.
            got = {key: fact[key] for key in ("blob_sha", "bytes", "sha256")}
            self._A.require(R.same(got, pin), "complete fixed logical file: " + name)
            result[name] = raw
        return result

    def clear(self):
        self._active = False
        self._cache.clear()
        self._charged = 0


def policy():
    return {
        "schema": SCHEMA,
        "three_fixed_complete_source_bodies_only": True,
        "compile_key": ["complete_bytes", "filename", "mode",
                        "original_loader_future_flags", "interpreter_optimize"],
        "successful_code_objects_only": True,
        "fresh_original_module_and_globals_every_call": True,
        "no_executed_module_or_globals_cache": True,
        "maximum_key_bytes": MAX_KEY_BYTES,
        "maximum_entries": MAX_ENTRIES,
        "maximum_source_bytes": MAX_SOURCE_BYTES,
        "key_bound_is_total_heap_bound": False,
        "CPython_version": "3.12",
        "unsupported_context_calls_original": True,
        "same_call_complete_identity_reused": True,
        "physical_reads_or_physical_facts_cached": False,
        "reports_or_validation_results_cached": False,
        "all_original_stage_run_read_and_checks_preserved": True,
        "all_original_toolchain_limits_preserved": True,
        "measured_600_second_fit": False,
        "compile_audit_event_count_is_not_preserved": True,
    }
