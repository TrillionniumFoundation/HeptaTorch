#!/usr/bin/env python3
"""Scoped exact-argument reuse for the fixed Pool pure dominators mapping.

The sole caller-owned module loader supplies a fresh module from the complete
fixed original transform bytes. This module never wraps A.module or reads
SOURCE/reports. The caller must invoke clear() in finally. Original caller,
typed, effect, whole-SOURCE, and independent readback gates remain outside it.
"""
from __future__ import annotations
import builtins
import collections
import hashlib
import re
import types
import weakref

_GUARD_ALL = all
_GUARD_ZIP = zip

POOL_TRANSFORM = {
    "path": "tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TRANSFORM.py",
    "blob_sha": "30846975eb01ba0dd7051258082949f851bf0ecd", "bytes": 16843,
    "sha256": "09fb56ee9c57bc4804f5be453b7d00dfe47758e80e43499e471ea78231d23c53"}
LEXICAL_CONTEXT_SCHEMA = "heptatorch.exact-cfg-lexical-context.v1"
LEXICAL_NAMES = frozenset(("parse", "operation", "term", "edge"))
ORDERED_DICT = collections.OrderedDict
BUILTINS_MAP = builtins.__dict__
BUILTIN_FUNCTIONS = tuple((name, getattr(builtins, name)) for name in ("set", "sorted"))
REGEX_DEPENDENCIES = (
    re.fullmatch, re._compile,
    re.fullmatch.__code__, re.fullmatch.__defaults__, re.fullmatch.__kwdefaults__,
    re._compile.__code__, re._compile.__defaults__, re._compile.__kwdefaults__)
# Admission bounds only. Every bypass still calls the unchanged original.
MAX_BLOCKS = 256
MAX_PARAMETERS_PER_BLOCK = 16
MAX_LINE_AND_PARAMETER_ITEMS = 8192 + 256 + 16 * 256
MAX_ARGUMENT_CHARACTERS = 1 << 20
MAX_VALUE_CHARACTERS = 1 << 20
MAX_MODULE_HANDLES = 128
POLICY = {
    "schema": "heptatorch.fixed-pool-pure-dominators-reuse.v1",
    "fixed_transform": dict(POOL_TRANSFORM),
    "complete_ordered_blocks_all_fields_and_entry_key": True,
    "function_and_dependency_identity_guard": True,
    "object_id_only_key": False,
    "last_successful_value_entries": 1,
    "mutable_return_containers_fresh": True,
    "exception_cached": False,
    "unsupported_context_calls_original": True,
    "reports_parent_readbacks_and_physical_facts_cached": False,
    "typed_effect_or_complete_scope_results_cached": False,
    "A_module_wrapper_installed_here": False,
    "weak_module_restoration_handles": MAX_MODULE_HANDLES,
    "argument_character_admission": MAX_ARGUMENT_CHARACTERS,
    "value_character_admission": MAX_VALUE_CHARACTERS,
    "character_bounds_are_not_total_heap_bounds": True,
    "all_original_source_and_toolchain_limits_unchanged": True,
    "actual_performance_qualification": False}

def policy():
    return dict(POLICY, fixed_transform=dict(POOL_TRANSFORM))

def identity(raw):
    digest = hashlib.sha1()
    digest.update(b"blob " + str(len(raw)).encode("ascii") + b"\0")
    digest.update(raw)
    return {"blob_sha": digest.hexdigest(), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}

def complete_graph_key(blocks, entry):
    """Immutable full value snapshot, including mapping/field/sequence order."""
    if (type(blocks) not in (dict, ORDERED_DICT) or type(entry) is not str
            or not entry.isascii() or len(blocks) > MAX_BLOCKS):
        return None
    if type(blocks) is ORDERED_DICT and getattr(blocks, "__dict__", {}):
        return None
    size, item_count, rows = len(entry), 0, []
    for name, block in blocks.items():
        if (type(name) is not str or not name.isascii()
                or type(block) is not dict
                or any(type(key) is not str for key in block)
                or set(block) != {"header", "params", "lines"}):
            return None
        header, params, lines = block["header"], block["params"], block["lines"]
        if (type(header) is not str or not header.isascii()
                or type(params) is not list or type(lines) is not list
                or len(params) > MAX_PARAMETERS_PER_BLOCK):
            return None
        item_count += len(params) + len(lines)
        if item_count > MAX_LINE_AND_PARAMETER_ITEMS:
            return None
        size += len(name) + len(header)
        if size > MAX_ARGUMENT_CHARACTERS:
            return None
        pairs = []
        for pair in params:
            if (type(pair) is not tuple or len(pair) != 2
                    or any(type(value) is not str or not value.isascii()
                           for value in pair)):
                return None
            size += len(pair[0]) + len(pair[1])
            if size > MAX_ARGUMENT_CHARACTERS:
                return None
            pairs.append(pair)
        for line in lines:
            if type(line) is not str or not line.isascii():
                return None
            size += len(line)
            if size > MAX_ARGUMENT_CHARACTERS:
                return None
        values = {"header": header, "params": tuple(pairs), "lines": tuple(lines)}
        rows.append((name, tuple((key, values[key]) for key in block)))
    if size > MAX_ARGUMENT_CHARACTERS:
        return None
    return (type(blocks) is ORDERED_DICT, entry, tuple(rows))

def freeze_result(value, blocks):
    """The fixed original returns dict[str, list[str]], not sets."""
    if type(value) is not dict or tuple(value) != tuple(blocks):
        return None
    size, rows = 0, []
    for name, values in value.items():
        if (type(name) is not str or not name.isascii()
                or type(values) is not list or len(values) > len(blocks)
                or any(type(item) is not str or not item.isascii()
                       for item in values)):
            return None
        size += len(name) + sum(len(item) for item in values)
        if size > MAX_VALUE_CHARACTERS:
            return None
        rows.append((name, tuple(values)))
    return tuple(rows)

def thaw_result(saved):
    return {name: list(values) for name, values in saved}

class PoolDominators:
    def __init__(self):
        self.active = True
        self.function = None
        self.key = None
        self.value = None
        self.modules = []

    def clear(self):
        """Deactivate, attempt all live restorations, and always discard values."""
        self.active = False
        first_error = None
        try:
            for module_ref, function_ref, installed_ref in self.modules:
                try:
                    module, original, installed = module_ref(), function_ref(), installed_ref()
                    if (module is not None and original is not None and installed is not None
                            and module.__dict__.get("dominators") is installed):
                        module.dominators = original
                except BaseException as error:
                    if first_error is None:
                        first_error = error
        finally:
            self.function = None
            self.key = None
            self.value = None
            self.modules.clear()
        if first_error is not None:
            raise first_error

    def attach(self, G, complete_raw, *, lexical_context=None):
        """Return False without modifying an unrecognized module/context."""
        if (not self.active or type(G) is not types.ModuleType
                or type(complete_raw) is not bytes
                or identity(complete_raw) != {
                    key: POOL_TRANSFORM[key] for key in ("blob_sha", "bytes", "sha256")}):
            return False
        namespace = G.__dict__
        filename = namespace.get("__file__")
        if (type(filename) is not str
                or not filename.endswith("/" + POOL_TRANSFORM["path"])):
            return False
        original, children = namespace.get("dominators"), namespace.get("children")
        if (type(original) is not types.FunctionType
                or type(children) is not types.FunctionType
                or original.__globals__ is not namespace
                or children.__globals__ is not namespace):
            return False
        installed = {name: namespace.get(name) for name in ("term", "edge")}
        originals = dict(installed)
        guard = None
        if lexical_context is not None:
            if (type(lexical_context) is not dict
                    or any(type(key) is not str for key in lexical_context)
                    or set(lexical_context) != {
                        "schema", "module", "original_functions",
                        "installed_functions", "unchanged"}
                    or lexical_context["schema"] != LEXICAL_CONTEXT_SCHEMA
                    or lexical_context["module"] is not G
                    or type(lexical_context["original_functions"]) is not dict
                    or type(lexical_context["installed_functions"]) is not dict
                    or type(lexical_context["unchanged"]) is not types.FunctionType):
                return False
            originals = dict(lexical_context["original_functions"])
            proposed = dict(lexical_context["installed_functions"])
            if (any(type(name) is not str for name in originals)
                    or any(type(name) is not str for name in proposed)
                    or set(originals) != LEXICAL_NAMES or set(proposed) != LEXICAL_NAMES
                    or any(proposed[name] is not namespace.get(name) for name in proposed)):
                return False
            installed = proposed
            guard = lexical_context["unchanged"]
        if (any(type(function) is not types.FunctionType
                or function.__globals__ is not namespace
                for function in originals.values())
                or any(type(function) is not types.FunctionType
                       for function in installed.values())):
            return False
        regex = namespace.get("re")
        if (regex is not re
                or namespace.get("__builtins__") is not BUILTINS_MAP):
            return False
        fullmatch = getattr(regex, "fullmatch", None)
        regex_compile = getattr(regex, "_compile", None)
        if (type(fullmatch) is not types.FunctionType
                or type(regex_compile) is not types.FunctionType):
            return False
        regex_state = (fullmatch, regex_compile,
                       fullmatch.__code__, fullmatch.__defaults__, fullmatch.__kwdefaults__,
                       regex_compile.__code__, regex_compile.__defaults__, regex_compile.__kwdefaults__)
        if not _GUARD_ALL(actual is expected for actual, expected in _GUARD_ZIP(regex_state, REGEX_DEPENDENCIES)):
            return False
        builtins_map = BUILTINS_MAP
        builtins_state = BUILTIN_FUNCTIONS
        if any(name in namespace or builtins_map.get(name) is not value
               for name, value in builtins_state):
            return False
        functions = (original, children, *originals.values(), *installed.values())
        codes = tuple(function.__code__ for function in functions)
        guard_code = None if guard is None else guard.__code__
        if guard is not None and guard() is not True:
            return False
        self.modules = [row for row in self.modules if row[0]() is not None]
        if len(self.modules) >= MAX_MODULE_HANDLES:
            return False

        def unchanged():
            return (namespace.get("dominators") is dominators
                    and namespace.get("children") is children
                    and _GUARD_ALL(namespace.get(name) is function
                            for name, function in installed.items())
                    and _GUARD_ALL(function.__code__ is code
                            for function, code in _GUARD_ZIP(functions, codes))
                    and namespace.get("re") is regex
                    and regex.fullmatch is fullmatch and regex._compile is regex_compile
                    and _GUARD_ALL(actual is expected for actual, expected in _GUARD_ZIP(
                        (fullmatch, regex_compile,
                         fullmatch.__code__, fullmatch.__defaults__, fullmatch.__kwdefaults__,
                         regex_compile.__code__, regex_compile.__defaults__, regex_compile.__kwdefaults__),
                        REGEX_DEPENDENCIES))
                    and namespace.get("__builtins__") is builtins_map
                    and _GUARD_ALL(name not in namespace and builtins_map.get(name) is value
                            for name, value in builtins_state)
                    and (guard is None or
                         (guard.__code__ is guard_code and guard() is True)))

        def dominators(blocks, entry):
            if not self.active or not unchanged():
                return original(blocks, entry)
            key = complete_graph_key(blocks, entry)
            if key is None:
                return original(blocks, entry)
            if original is self.function and key == self.key:
                return thaw_result(self.value)
            # Original errors and deadline signals propagate; none is cached.
            value = original(blocks, entry)
            if self.active and unchanged() and complete_graph_key(blocks, entry) == key:
                saved = freeze_result(value, blocks)
                if saved is not None:
                    self.function, self.key, self.value = original, key, saved
            return value

        handle = (weakref.ref(G), weakref.ref(original), weakref.ref(dominators))
        self.modules.append(handle)
        try:
            G.dominators = dominators
        except BaseException:
            if namespace.get("dominators") is dominators:
                G.dominators = original
            self.modules.remove(handle)
            raise
        return True
