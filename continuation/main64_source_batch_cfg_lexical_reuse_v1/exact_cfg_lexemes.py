#!/usr/bin/env python3
"""Bounded reuse of four lexical functions from two complete fixed CFG modules.

No physical read, typed/effect/caller check, transform, report or parent read is
cached. Every mutable return is fresh. Bounds charge complete input and frozen
value UTF8 bytes plus entry counts; they are not a measured Python heap bound.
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

CONTEXT_SCHEMA = "heptatorch.exact-cfg-lexical-context.v1"
SOURCES = (
    {"path": "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/TRANSFORM.py",
     "blob_sha": "2802d523d91ae57dfeaa637c07b039027600ae82", "bytes": 13804,
     "sha256": "96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"},
    {"path": "tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TRANSFORM.py",
     "blob_sha": "30846975eb01ba0dd7051258082949f851bf0ecd", "bytes": 16843,
     "sha256": "09fb56ee9c57bc4804f5be453b7d00dfe47758e80e43499e471ea78231d23c53"},
)
FUNCTIONS = ("parse", "operation", "term", "edge")
# Private optimization admission bounds; never source/toolchain acceptance gates.
BODY_CHARGED_BYTES = 8 << 20
BODY_ENTRIES = 256
TOKEN_CHARGED_BYTES = 8 << 20
TOKEN_ENTRIES = 32768
MAX_BODY_INPUT_BYTES = 1 << 20
MAX_TOKEN_INPUT_BYTES = 1 << 16
MAX_LIVE_MODULES = 128

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def edge_freeze(value):
    if (type(value) is not dict or list(value) != ["edge", "args"]
            or type(value["edge"]) is not str or type(value["args"]) is not list
            or not _GUARD_ALL(type(x) is str for x in value["args"])):
        return None
    return value["edge"], tuple(value["args"])

def freeze(kind, value):
    if kind == "parse":
        if (type(value) is not tuple or len(value) != 3
                or type(value[0]) is not str or type(value[1]) is not str
                or type(value[2]) is not collections.OrderedDict):
            return None
        rows = []
        for name, block in value[2].items():
            if (type(name) is not str or type(block) is not dict
                    or list(block) != ["header", "params", "lines"]
                    or type(block["header"]) is not str
                    or type(block["params"]) is not list
                    or type(block["lines"]) is not list
                    or not _GUARD_ALL(type(p) is tuple and len(p) == 2
                               and _GUARD_ALL(type(x) is str for x in p)
                               for p in block["params"])
                    or not _GUARD_ALL(type(x) is str for x in block["lines"])):
                return None
            rows.append((name, block["header"], tuple(block["params"]),
                         tuple(block["lines"])))
        return value[0], value[1], tuple(rows)
    if kind == "operation":
        if (type(value) is not tuple or len(value) != 5
                or not _GUARD_ALL(type(x) is str for x in value[:3])
                or type(value[3]) is not list
                or not _GUARD_ALL(type(x) is str for x in value[3])
                or value[4] is not None and type(value[4]) is not str):
            return None
        return value[0], value[1], value[2], tuple(value[3]), value[4]
    if kind == "edge":
        return edge_freeze(value)
    if kind == "term":
        if type(value) is not dict:
            return None
        if list(value) == ["return"] and type(value["return"]) is str:
            return "return", value["return"]
        if list(value) == ["edge", "args"]:
            edge = edge_freeze(value)
            return None if edge is None else ("edge", edge)
        if (list(value) == ["condition", "true", "false"]
                and type(value["condition"]) is str):
            left, right = edge_freeze(value["true"]), edge_freeze(value["false"])
            if left is not None and right is not None:
                return "branch", value["condition"], left, right
    return None

def edge_thaw(saved):
    return {"edge": saved[0], "args": list(saved[1])}

def thaw(kind, saved):
    if kind == "parse":
        head, entry, rows = saved
        return head, entry, collections.OrderedDict(
            (name, {"header": header, "params": list(params), "lines": list(lines)})
            for name, header, params, lines in rows)
    if kind == "operation":
        return saved[0], saved[1], saved[2], list(saved[3]), saved[4]
    if kind == "edge":
        return edge_thaw(saved)
    if saved[0] == "return":
        return {"return": saved[1]}
    if saved[0] == "edge":
        return edge_thaw(saved[1])
    return {"condition": saved[1], "true": edge_thaw(saved[2]),
            "false": edge_thaw(saved[3])}

def value_bytes(saved):
    if saved is None:
        return 0
    if type(saved) is str:
        return len(saved.encode("utf-8"))
    require(type(saved) is tuple, "frozen lexical values contain only tuples/str/None")
    return sum(value_bytes(x) for x in saved)

class ExactCFGLexemes:
    def __init__(self, complete_sources):
        require(type(complete_sources) is tuple and len(complete_sources) == 2,
                "both complete pinned CFG module bodies")
        for raw, pin in _GUARD_ZIP(complete_sources, SOURCES):
            require(type(raw) is bytes
                    and identity(raw) == {key: pin[key]
                                         for key in ("blob_sha", "bytes", "sha256")},
                    "complete immutable CFG module identity")
        self.sources = complete_sources
        self.body_entries = collections.OrderedDict()
        self.token_entries = collections.OrderedDict()
        self.body_bytes = 0
        self.token_bytes = 0
        self.handles = []
        self.active = True
        self.regex_dependencies = (
            re, re.search, re.fullmatch, re.compile, re._compile,
            re.search.__code__, re.search.__defaults__, re.search.__kwdefaults__,
            re.fullmatch.__code__, re.fullmatch.__defaults__, re.fullmatch.__kwdefaults__,
            re.compile.__code__, re.compile.__defaults__, re.compile.__kwdefaults__,
            re._compile.__code__, re._compile.__defaults__, re._compile.__kwdefaults__)
        self.ordered_dict = collections.OrderedDict
        self.builtin_dependencies = tuple(
            (name, getattr(builtins, name)) for name in ("all", "tuple", "len"))
        self.builtins_dict = builtins.__dict__

    def regex_unchanged(self, G):
        # Do not call the possibly changed all/tuple/len while checking them.
        if G.__dict__.get("__builtins__") is not self.builtins_dict:
            return False
        for name, value in self.builtin_dependencies:
            if name in G.__dict__ or self.builtins_dict.get(name) is not value:
                return False
        regex = G.__dict__.get("re")
        if regex is not re:
            return False
        search = getattr(regex, "search", None)
        fullmatch = getattr(regex, "fullmatch", None)
        compile_pattern = getattr(regex, "compile", None)
        internal_compile = getattr(regex, "_compile", None)
        for function in (search, fullmatch, compile_pattern, internal_compile):
            if type(function) is not types.FunctionType:
                return False
        values = (regex, search, fullmatch, compile_pattern, internal_compile,
                  search.__code__, search.__defaults__, search.__kwdefaults__,
                  fullmatch.__code__, fullmatch.__defaults__, fullmatch.__kwdefaults__,
                  compile_pattern.__code__, compile_pattern.__defaults__, compile_pattern.__kwdefaults__,
                  internal_compile.__code__, internal_compile.__defaults__, internal_compile.__kwdefaults__)
        return (_GUARD_ALL(actual is expected for actual, expected in _GUARD_ZIP(values, self.regex_dependencies))
                and G.__dict__.get("OrderedDict") is self.ordered_dict
                and getattr(collections, "OrderedDict", None) is self.ordered_dict)

    def lookup(self, module_tag, kind, original, unchanged, args):
        if not self.active or not unchanged():
            return original(*args)
        if kind == "parse":
            if (len(args) != 2 or type(args[0]) is not bytes
                    or type(args[1]) is not str
                    or len(args[0]) > MAX_BODY_INPUT_BYTES
                    or len(args[1]) > MAX_BODY_INPUT_BYTES):
                return original(*args)
            try:
                input_bytes = len(args[0]) + len(args[1].encode("utf-8"))
            except UnicodeError:
                return original(*args)
            if input_bytes > MAX_BODY_INPUT_BYTES:
                return original(*args)
            entries = self.body_entries
            limit, entry_limit, charged = BODY_CHARGED_BYTES, BODY_ENTRIES, self.body_bytes
        else:
            if (len(args) != 1 or type(args[0]) is not str
                    or len(args[0]) > MAX_TOKEN_INPUT_BYTES):
                return original(*args)
            try:
                input_bytes = len(args[0].encode("utf-8"))
            except UnicodeError:
                return original(*args)
            if input_bytes > MAX_TOKEN_INPUT_BYTES:
                return original(*args)
            entries = self.token_entries
            limit, entry_limit, charged = TOKEN_CHARGED_BYTES, TOKEN_ENTRIES, self.token_bytes
        key = (module_tag, kind, *args)
        input_bytes += len(module_tag) + len(kind)
        if input_bytes > limit:
            return original(*args)
        record = entries.get(key)
        if record is not None:
            entries.move_to_end(key)
            return thaw(kind, record[0])
        parsed = original(*args)
        saved = freeze(kind, parsed)
        if saved is None:
            return parsed
        try:
            size = input_bytes + value_bytes(saved)
        except UnicodeError:
            return parsed
        if size > limit or not self.active or not unchanged():
            return parsed
        # term() may have populated edge() entries in this same token pool.
        charged = self.body_bytes if kind == "parse" else self.token_bytes
        while entries and (len(entries) >= entry_limit or charged + size > limit):
            _, previous = entries.popitem(last=False)
            charged -= previous[1]
        entries[key] = (saved, size)
        charged += size
        if kind == "parse":
            self.body_bytes = charged
        else:
            self.token_bytes = charged
        return parsed

    def attach(self, G, complete_raw):
        """Attach only immediately after the caller's fixed fresh A.module load.

        Complete source identity is not authentication of an arbitrary prebuilt
        or already mutated module. The sole caller proves the fresh loader;
        these guards preserve its original function/context values thereafter.
        A live module already attached by this instance is left unchanged.
        """
        if not self.active or type(G) is not types.ModuleType or type(complete_raw) is not bytes:
            return None
        selected = None
        for raw, pin in _GUARD_ZIP(self.sources, SOURCES):
            if complete_raw == raw:
                selected = pin["sha256"]
                break
        if selected is None or not self.regex_unchanged(G):
            return None
        self.handles = [handle for handle in self.handles if handle[0]() is not None]
        if len(self.handles) >= MAX_LIVE_MODULES or any(handle[0]() is G for handle in self.handles):
            return None
        originals = tuple((name, G.__dict__.get(name)) for name in FUNCTIONS)
        if not _GUARD_ALL(type(fn) is types.FunctionType and fn.__globals__ is G.__dict__
                   and fn.__defaults__ is None and fn.__kwdefaults__ is None
                   and fn.__closure__ is None for _, fn in originals):
            return None
        original_codes = tuple(fn.__code__ for _, fn in originals)
        installed = {}
        installed_codes = {}

        def unchanged():
            return (self.active and self.regex_unchanged(G)
                    and _GUARD_ALL(fn.__code__ is code and fn.__globals__ is G.__dict__
                            and fn.__defaults__ is None and fn.__kwdefaults__ is None
                            and fn.__closure__ is None
                            for (_, fn), code in _GUARD_ZIP(originals, original_codes))
                    and _GUARD_ALL(G.__dict__.get(name) is installed[name]
                            and installed[name].__code__ is installed_codes[name]
                            for name in FUNCTIONS))

        def make(kind, original):
            def call(*args, **kwargs):
                if kwargs:
                    return original(*args, **kwargs)
                return self.lookup(selected, kind, original, unchanged, args)
            return call

        for name, original in originals:
            installed[name] = make(name, original)
            installed_codes[name] = installed[name].__code__
        handle = (weakref.ref(G), tuple(
            (name, weakref.ref(original), weakref.ref(installed[name]))
            for name, original in originals))
        self.handles.append(handle)
        try:
            for name in FUNCTIONS:
                setattr(G, name, installed[name])
        except BaseException:
            for name, original in originals:
                if G.__dict__.get(name) is installed[name]:
                    setattr(G, name, original)
            self.handles.remove(handle)
            raise
        return {"schema": CONTEXT_SCHEMA, "module": G,
                "original_functions": dict(originals),
                "installed_functions": dict(installed), "unchanged": unchanged}

    def clear(self):
        self.active = False
        try:
            for module_ref, rows in reversed(self.handles):
                G = module_ref()
                if G is None:
                    continue
                for name, original_ref, installed_ref in rows:
                    original, installed = original_ref(), installed_ref()
                    if original is not None and installed is not None and G.__dict__.get(name) is installed:
                        setattr(G, name, original)
        finally:
            self.handles.clear()
            self.body_entries.clear()
            self.token_entries.clear()
            self.body_bytes = 0
            self.token_bytes = 0
            self.sources = ()
