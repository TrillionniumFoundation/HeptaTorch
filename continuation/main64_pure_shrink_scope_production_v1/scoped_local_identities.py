#!/usr/bin/env python3
"""Scope fixed SOURCE identity computations to their original modules.

BatchNorm installs all_unit_callers. PureShrink also installs verify_hia.
No physical read, parse, validation, report, or successful result is cached.
The caller whole-reads the fixed before/after SOURCE for each public scope.
Returned function dictionaries remain fresh per row. This scope does not
intercept later module copies and starts after the initial Batch bind.
"""
import __future__
import hashlib
import sys
import types

SOURCES = (
    {
        "label": "batchnorm",
        "before": {
            "path": "continuation/main_f32_current86_batchnorm_cfg_v1/apply_source.py",
            "blob_sha": "378cd90d4cf8f9bbd9423550ad1a5bdd5b426206",
            "bytes": 38530,
            "sha256": "a25b6df9dc79d02af89f97153e0cf8e1e118f5f6c8a87f928ec3fc59ac9b612b"
        },
        "after": {
            "path": "continuation/main64_source_same_read_identity_cse_v1/candidate/batchnorm_apply_source.py",
            "blob_sha": "804a067f2ed52be812b64330a383b1f2f1b51e06",
            "bytes": 38584,
            "sha256": "b709c6aa86860946247feb731fb918355d6a709d0bd90855ee303e478cd2e362"
        }
    },
    {
        "label": "pure-shrink",
        "before": {
            "path": "continuation/main_f32_current86_pure_shrink_v1/apply_source.py",
            "blob_sha": "1110a4c6e16eab3b5c9a04fd8f0321432ae4273e",
            "bytes": 42033,
            "sha256": "62c7aede5e7df4124ca2c1796fb46e81a744719f357ce3af5cf596e1d5013a59"
        },
        "after": {
            "path": "continuation/main64_pure_shrink_scope_production_v1/candidate/pure-shrink_apply_source.py",
            "blob_sha": "b2eeccc67b0e70d6ddc0096db89fae5d30cc2d37",
            "bytes": 42149,
            "sha256": "0e296da98c5c33409bd777c66298d266f504576aca9d1b8877a5511b8e6aeb54"
        }
    },
)

NAME = "all_unit_callers"
MAX_MODULES = 2
MAX_SOURCE_BYTES = 65536
FUTURE_FLAGS = 0
for _feature_name in __future__.all_feature_names:
    FUTURE_FLAGS |= getattr(__future__, _feature_name).compiler_flag
del _feature_name
_CODE_FIELDS = (
    "co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
    "co_stacksize", "co_flags", "co_code", "co_names", "co_varnames",
    "co_filename", "co_name", "co_qualname", "co_firstlineno",
    "co_linetable", "co_exceptiontable", "co_freevars", "co_cellvars",
)


def require(ok, message):
    if not ok:
        raise ValueError("scoped-local-identities: " + message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def same_code(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is types.CodeType:
        return (all(getattr(left, key) == getattr(right, key) for key in _CODE_FIELDS)
                and same_code(left.co_consts, right.co_consts))
    if type(left) is tuple:
        return len(left) == len(right) and all(
            same_code(a, b) for a, b in zip(left, right))
    return left == right


def definitions(raw, filename, flags):
    compiled = compile(raw, filename, "exec", flags=flags,
                       dont_inherit=True, optimize=0)
    result = {}
    for item in compiled.co_consts:
        if type(item) is types.CodeType:
            require(item.co_name not in result, "unique top-level code name")
            result[item.co_name] = item
    return result


class ScopedLocalIdentities:
    def __init__(self):
        require(sys.implementation.name == "cpython"
                and sys.version_info[:2] == (3, 12)
                and sys.flags.optimize == 0,
                "fixed CPython3.12 optimize-zero SOURCE domain")
        self._handles = []
        self._labels = set()
        self._closed = False

    def attach(self, label, target, before_raw, after_raw,
               original_path, candidate_path):
        require(not self._closed and label not in self._labels
                and len(self._handles) < MAX_MODULES,
                "one attachment per fixed target in this scope")
        choices = [row for row in SOURCES if row["label"] == label]
        require(len(choices) == 1, "declared fixed SOURCE target")
        spec = choices[0]
        for raw, pin in ((before_raw, spec["before"]), (after_raw, spec["after"])):
            require(type(raw) is bytes and len(raw) <= MAX_SOURCE_BYTES
                    and identity(raw) == {key: pin[key]
                                         for key in ("blob_sha", "bytes", "sha256")},
                    "complete unchanged before and candidate SOURCE identities")
        require(type(original_path) is str and type(candidate_path) is str
                and original_path.endswith("/" + spec["before"]["path"])
                and candidate_path.endswith("/" + spec["after"]["path"])
                and original_path[:-len(spec["before"]["path"])]
                    == candidate_path[:-len(spec["after"]["path"])],
                "both fixed sources belong to the same absolute repository")
        require(original_path.startswith("/") and candidate_path.startswith("/")
                and type(target) is types.ModuleType
                and target.__dict__.get("__file__") == original_path,
                "actual already-bound original module")
        namespace = target.__dict__
        names = (NAME, "verify_hia") if label == "pure-shrink" else (NAME,)
        originals = {}
        for name in names:
            original = namespace.get(name)
            require(type(original) is types.FunctionType
                    and original.__globals__ is namespace
                    and original.__name__ == original.__qualname__ == name
                    and original.__module__ == target.__name__
                    and original.__defaults__ is None
                    and original.__kwdefaults__ is None
                    and original.__closure__ is None
                    and original.__annotations__ == {}
                    and original.__dict__ == {},
                    "exact unwrapped original function context")
            originals[name] = original
        flags = originals[NAME].__code__.co_flags & FUTURE_FLAGS
        before_codes = definitions(before_raw, original_path, flags)
        after_codes = definitions(after_raw, candidate_path, flags)
        require(all(name in before_codes and name in after_codes
                    and same_code(originals[name].__code__, before_codes[name])
                    for name in names),
                "complete original function code including filename and lines")
        pure = namespace.get("identity")
        require(type(pure) is types.FunctionType
                and pure.__globals__ is namespace
                and pure.__defaults__ is None
                and pure.__kwdefaults__ is None
                and pure.__closure__ is None
                and pure.__annotations__ == {}
                and pure.__dict__ == {}
                and namespace.get("hashlib") is hashlib
                and "identity" in before_codes
                and same_code(pure.__code__, before_codes["identity"]),
                "fixed pure bytes identity and original globals")
        entries = []
        for name in names:
            original = originals[name]
            after_code = after_codes[name]
            require(after_code.co_freevars == ()
                    and (after_code.co_flags & FUTURE_FLAGS) == flags
                    and after_code.co_argcount == original.__code__.co_argcount
                    and after_code.co_posonlyargcount == original.__code__.co_posonlyargcount
                    and after_code.co_kwonlyargcount == original.__code__.co_kwonlyargcount,
                    "candidate retains original interface and future flags")
            installed = types.FunctionType(after_code, namespace, original.__name__)
            installed.__qualname__ = original.__qualname__
            installed.__module__ = original.__module__
            installed.__annotations__ = dict(original.__annotations__)
            entries.append((name, original, installed))
        self._handles.append((target, tuple(entries)))
        try:
            for name, original, installed in entries:
                namespace[name] = installed
            self._labels.add(label)
        except BaseException:
            for name, original, installed in reversed(entries):
                if namespace.get(name) is installed:
                    namespace[name] = original
            self._handles.pop()
            raise
        return True

    def clear(self):
        first_error = None
        try:
            for target, entries in reversed(self._handles):
                for name, original, installed in reversed(entries):
                    try:
                        if target.__dict__.get(name) is installed:
                            target.__dict__[name] = original
                    except BaseException as error:
                        if first_error is None:
                            first_error = error
        finally:
            self._handles.clear()
            self._labels.clear()
            self._closed = True
        if first_error is not None:
            raise first_error
