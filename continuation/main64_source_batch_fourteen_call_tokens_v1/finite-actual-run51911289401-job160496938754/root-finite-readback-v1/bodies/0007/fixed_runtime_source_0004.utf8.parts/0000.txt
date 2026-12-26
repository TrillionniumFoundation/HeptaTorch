#!/usr/bin/env python3
"""Scoped, successful token reuse in the fixed fourteen SOURCE verifier.

No original file, reader, report or validation result is cached or replaced.
Only the derived verifier is executed, in the original module globals. The
complete before/after module sources are compiled but never exec'd here.
"""
import __future__
import builtins
import hashlib
import re
import sys
import types

BEFORE = {"blob_sha":"29bc75d0b02361b19c1da62e22ecd16caa1441f4","bytes":25726,"path":"continuation/main_f32_current86_fourteen_forward_v1/apply_source.py","sha256":"892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"}
AFTER = {"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/candidate/fourteen_forward_source.py","blob_sha":"0bcc8c36b0ef321cbd716d5fb3b1b6a80e029de9","bytes":26718,"sha256":"ac2374aa8c2daa1d88bebfc8c4a1a2412ca821f4c0b66bdb236f20e9552842e9"}
CALL_PATTERN = rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}'
CALL_FLAGS = 0
MAX_LOCAL_ENTRIES = 13163
MAX_LOCAL_CHARGED_BYTES = 33554432
_TYPE, _LEN, _GETATTR = type, len, getattr
_BYTES, _TUPLE, _DICT = bytes, tuple, dict
_ALL, _SUM, _SORTED, _ZIP = all, sum, sorted, zip
_MODULE, _FUNCTION, _CODE, _PATTERN = (
    types.ModuleType, types.FunctionType, types.CodeType, type(re.compile(b"")))
_BUILTINS = builtins.__dict__
_EXPECTED_BUILTINS = {n: _BUILTINS[n] for n in
                      ("type", "bytes", "tuple", "len", "sum", "sorted")}
_FUTURE_MASK = 0
for _feature in __future__.all_feature_names:
    _FUTURE_MASK |= _GETATTR(__future__, _feature).compiler_flag

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(_LEN(raw)).encode()
                                     + b"\0" + raw).hexdigest(),
            "bytes": _LEN(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def policy():
    return {"scope": "one fixed fourteen.verify_hia invocation",
            "before": BEFORE, "after": AFTER,
            "full_body_bytes_key": True, "successful_ordered_tokens_only": True,
            "maximum_entries": MAX_LOCAL_ENTRIES,
            "maximum_charged_body_and_token_bytes": MAX_LOCAL_CHARGED_BYTES,
            "bounds_are_not_a_total_heap_claim": True,
            "target_encode_and_first_access_order_preserved": True,
            "all14_sorted_three_domain_equalities_preserved": True,
            "cross_verify_cache": False, "exceptions_cached": False,
            "physical_reads_cached": False, "reports_cached": False,
            "validation_results_cached": False,
            "compiled_module_bodies_executed": False,
            "new_code_filename_is_candidate_source": True,
            "original_600_second_cap_unchanged": True,
            "performance_or_SOURCE_qualification": False}

def _same_constant(a, b):
    if _TYPE(a) is not _TYPE(b):
        return False
    if _TYPE(a) is _CODE:
        return same_code(a, b)
    if _TYPE(a) is _TUPLE:
        return _LEN(a) == _LEN(b) and _ALL(
            _same_constant(x, y) for x, y in _ZIP(a, b))
    return a == b

def same_code(a, b):
    if _TYPE(a) is not _CODE or _TYPE(b) is not _CODE:
        return False
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount",
              "co_nlocals", "co_stacksize", "co_flags", "co_code",
              "co_names", "co_varnames", "co_filename", "co_name",
              "co_qualname", "co_firstlineno", "co_linetable",
              "co_exceptiontable", "co_freevars", "co_cellvars")
    return (_ALL(_GETATTR(a, n) == _GETATTR(b, n) for n in fields)
            and _same_constant(a.co_consts, b.co_consts))

def _top_function(module_code, name):
    rows = [c for c in module_code.co_consts
            if _TYPE(c) is _CODE and c.co_name == name]
    need(_LEN(rows) == 1, "one complete top-level verifier code object")
    return rows[0]

def _plain_function(F, function):
    return (_TYPE(F) is _MODULE and _TYPE(function) is _FUNCTION
            and function.__globals__ is F.__dict__
            and function.__builtins__ is _BUILTINS
            and function.__name__ == function.__qualname__ == "verify_hia"
            and function.__defaults__ is None
            and function.__kwdefaults__ is None
            and function.__closure__ is None
            and function.__annotations__ == {}
            and function.__dict__ == {}
            and _GETATTR(function, "__type_params__", ()) == ())

def _builtins_unchanged(namespace):
    return (namespace.get("__builtins__") is _BUILTINS
            and _ALL(n not in namespace and _BUILTINS.get(n) is expected
                     for n, expected in _EXPECTED_BUILTINS.items()))

def _fixed_pattern(B):
    if _TYPE(B) is not _MODULE:
        return False
    pattern = B.__dict__.get("CALL")
    return (_TYPE(pattern) is _PATTERN
            and _TYPE(pattern.pattern) is _BYTES
            and pattern.pattern == CALL_PATTERN
            and pattern.flags == CALL_FLAGS
            and pattern.groups == 1 and pattern.groupindex == {})

class ScopedFourteenTokens:
    def __init__(self, before_raw, after_raw, before_filename, after_filename):
        need(_TYPE(before_raw) is _BYTES and _TYPE(after_raw) is _BYTES,
             "complete immutable before/after source bytes")
        need(identity(before_raw) == {k: BEFORE[k]
                                      for k in ("blob_sha", "bytes", "sha256")}
             and identity(after_raw) == {k: AFTER[k]
                                         for k in ("blob_sha", "bytes", "sha256")},
             "both complete pinned SOURCE identities")
        need(_TYPE(before_filename) is str and _TYPE(after_filename) is str
             and before_filename != after_filename,
             "distinct original and actual candidate code filenames")
        self.before_raw = before_raw
        self.after_raw = after_raw
        self.before_filename = before_filename
        self.after_filename = after_filename
        self.active = False
        self.closed = False
        self.module = self.original = self.installed = self.derived = None
        self.before_code = self.after_code = None
        self.future_flags = self.optimize = None

    def attach(self, F):
        need(not self.active and not self.closed and self.module is None,
             "single scoped attachment")
        if _TYPE(F) is not _MODULE:
            return False
        old = F.__dict__.get("verify_hia")
        if (not _plain_function(F, old)
                or F.__dict__.get("__file__") != self.before_filename
                or old.__code__.co_filename != self.before_filename
                or not _builtins_unchanged(F.__dict__)):
            return False
        flags = old.__code__.co_flags & _FUTURE_MASK
        optimize = sys.flags.optimize
        before_code = _top_function(compile(
            self.before_raw, self.before_filename, "exec",
            flags=flags, dont_inherit=True, optimize=optimize), "verify_hia")
        if not same_code(before_code, old.__code__):
            return False
        after_code = _top_function(compile(
            self.after_raw, self.after_filename, "exec",
            flags=flags, dont_inherit=True, optimize=optimize), "verify_hia")
        need(after_code.co_argcount == before_code.co_argcount == 13
             and after_code.co_posonlyargcount == before_code.co_posonlyargcount == 0
             and after_code.co_kwonlyargcount == before_code.co_kwonlyargcount == 0
             and after_code.co_freevars == before_code.co_freevars == ()
             and (after_code.co_flags & _FUTURE_MASK) == flags,
             "same original verifier signature and inherited future flags")
        derived = _FUNCTION(after_code, F.__dict__, old.__name__,
                            old.__defaults__, old.__closure__)
        derived.__kwdefaults__ = old.__kwdefaults__
        derived.__annotations__ = dict(old.__annotations__)
        derived.__module__ = old.__module__
        derived.__qualname__ = old.__qualname__
        original_code = old.__code__

        def installed(root, A, R, B, before, after, main, D, V, original,
                      historical_state, old_state, new_state):
            if (not self.active
                    or F.__dict__.get("verify_hia") is not installed
                    or old.__code__ is not original_code
                    or derived.__code__ is not after_code
                    or not _plain_function(F, old)
                    or not _builtins_unchanged(F.__dict__)
                    or not _fixed_pattern(B)):
                return old(root, A, R, B, before, after, main, D, V, original,
                           historical_state, old_state, new_state)
            return derived(root, A, R, B, before, after, main, D, V, original,
                           historical_state, old_state, new_state)

        installed.__name__ = old.__name__
        installed.__qualname__ = old.__qualname__
        installed.__module__ = old.__module__
        # Record the original before installation, then roll back any failure.
        self.module, self.original, self.installed = F, old, installed
        self.derived = derived
        self.before_code, self.after_code = before_code, after_code
        self.future_flags, self.optimize = flags, optimize
        self.active = True
        try:
            F.verify_hia = installed
        except BaseException:
            self.clear()
            raise
        return True

    def clear(self):
        self.active = False
        self.closed = True
        F, old, installed = self.module, self.original, self.installed
        try:
            if (F is not None and installed is not None
                    and F.__dict__.get("verify_hia") is installed):
                F.verify_hia = old
        finally:
            self.module = self.original = self.installed = self.derived = None
            self.before_code = self.after_code = None
            self.before_raw = self.after_raw = None
