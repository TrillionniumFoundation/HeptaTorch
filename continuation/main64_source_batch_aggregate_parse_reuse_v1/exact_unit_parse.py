#!/usr/bin/env python3
"""Reuse exact successful unit and aggregate parses in separate bounded pools.

Every physical reader and original check_sources still executes. No parent
readback, report, construct, calculate, file fact or semantic check is cached.
Raw-key bounds do not bound parsed values, fresh returns or total Python heap.
"""
from __future__ import annotations
import collections
import contextlib
import hashlib
import re
import types

BUILDER = {"path": "continuation/main_f32_current86_source_union_v1/after/tools/current_runtime/build.py",
           "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a", "bytes": 18797,
           "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"}
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608,
          "stack_reserve_bytes": 4096}
# Transient Python cache admission bounds, not toolchain acceptance limits.
MAX_RAW_BYTES = 32 << 20
MAX_ENTRIES = 128
MAX_AGGREGATE_RAW_BYTES = 256 << 20
MAX_AGGREGATE_ENTRIES = 16
PARSE_KEYS = {"definitions", "imports", "signatures", "exports", "calls",
              "functions", "blocks", "instructions"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def fixed_limits(value):
    return (type(value) is dict and value.keys() == LIMITS.keys()
            and all(type(value[key]) is int and value[key] == LIMITS[key]
                    for key in LIMITS))

def freeze(parsed, CALL):
    """Keep independent containers and the original call insertion sequence."""
    require(type(parsed) is dict and parsed.keys() == PARSE_KEYS,
            "complete original pure-parser return fields")
    call_rows = []
    for name, body in parsed["definitions"].items():
        sequence = tuple(target.decode("ascii") for target in CALL.findall(body))
        require({target for target in sequence} == parsed["calls"][name],
                "complete ordered call tokens and original callee set")
        call_rows.append((name, sequence))
    require([name for name, _ in call_rows] == list(parsed["calls"]),
            "all original function call rows in definition order")
    return (tuple(parsed["definitions"].items()), tuple(parsed["imports"].items()),
            tuple(parsed["signatures"].items()), tuple(parsed["exports"]),
            tuple(call_rows), parsed["functions"], parsed["blocks"],
            parsed["instructions"])

def thaw(saved):
    """No returned mutable container aliases another return or the cache."""
    definitions, imports, signatures, exports, calls, functions, blocks, instructions = saved
    return {"definitions": dict(definitions), "imports": dict(imports),
            "signatures": dict(signatures), "exports": list(exports),
            "calls": {name: {target for target in sequence} for name, sequence in calls},
            "functions": functions, "blocks": blocks, "instructions": instructions}

class ExactUnitParses:
    def __init__(self):
        self.entries = collections.OrderedDict()
        self.raw_bytes = 0
        self.aggregate_entries = collections.OrderedDict()
        self.aggregate_raw_bytes = 0
        self.active = True
        self.regex_dependencies = (re, re.compile, re.match, re.findall,
                                   re.fullmatch, re.M)

    def clear(self):
        self.active = False
        self.entries.clear()
        self.raw_bytes = 0
        self.aggregate_entries.clear()
        self.aggregate_raw_bytes = 0

    def wrap(self, B):
        original = B.parse_source
        require(type(original) is types.FunctionType
                and original.__globals__ is B.__dict__
                and type(B.signature) is types.FunctionType
                and B.signature.__globals__ is B.__dict__
                and type(B.require) is types.FunctionType
                and B.require.__globals__ is B.__dict__
                and fixed_limits(B.LIMITS),
                "fresh complete fixed-builder parser and original limits")
        code, signature, signature_code = original.__code__, B.signature, B.signature.__code__
        required, required_code = B.require, B.require.__code__
        header, call, name, regex = B.HEADER, B.CALL, B.NAME, B.re
        match, findall, fullmatch = regex.match, regex.findall, regex.fullmatch

        def unchanged():
            return (original.__code__ is code
                    and B.signature is signature and signature.__code__ is signature_code
                    and B.require is required and required.__code__ is required_code
                    and B.HEADER is header and B.CALL is call and B.NAME == name
                    and B.re is regex and regex.match is match
                    and regex.findall is findall and regex.fullmatch is fullmatch
                    and all(actual is expected for actual, expected in zip(
                        (regex, regex.compile, regex.match, regex.findall,
                         regex.fullmatch, regex.M), self.regex_dependencies))
                    and fixed_limits(B.LIMITS))

        def parse_source(raw, unit=False):
            if (not self.active or type(raw) is not bytes
                    or type(unit) is not bool or not unchanged()):
                return original(raw, unit=unit)
            if unit:
                entries = self.entries
                raw_bytes = self.raw_bytes
                max_raw_bytes, max_entries = MAX_RAW_BYTES, MAX_ENTRIES
                if len(raw) > LIMITS["source_bytes"]:
                    return original(raw, unit=unit)
            else:
                entries = self.aggregate_entries
                raw_bytes = self.aggregate_raw_bytes
                max_raw_bytes = MAX_AGGREGATE_RAW_BYTES
                max_entries = MAX_AGGREGATE_ENTRIES
            if len(raw) > max_raw_bytes:
                return original(raw, unit=unit)
            key = (unit, raw)
            saved = entries.get(key)
            if saved is not None:
                entries.move_to_end(key)
                return thaw(saved)
            parsed = original(raw, unit=unit)
            saved = freeze(parsed, call)
            while (entries and
                   (len(entries) >= max_entries
                    or raw_bytes + len(raw) > max_raw_bytes)):
                discarded, _ = entries.popitem(last=False)
                raw_bytes -= len(discarded[1])
            entries[key] = saved
            raw_bytes += len(raw)
            if unit:
                self.raw_bytes = raw_bytes
            else:
                self.aggregate_raw_bytes = raw_bytes
            return parsed

        return parse_source

@contextlib.contextmanager
def reuse_unit_parses(A, builder_raw):
    require(type(builder_raw) is bytes
            and identity(builder_raw) == {key: BUILDER[key]
                                          for key in ("blob_sha", "bytes", "sha256")},
            "whole immutable builder bytes before parser reuse")
    original_module = A.module
    require(type(original_module) is types.FunctionType,
            "the existing physical SOURCE module loader")
    cache = ExactUnitParses()

    def module(raw, path, name):
        B = original_module(raw, path, name)
        if type(raw) is bytes and raw == builder_raw:
            B.parse_source = cache.wrap(B)
        return B

    try:
        A.module = module
        yield
    finally:
        try:
            A.module = original_module
        finally:
            cache.clear()
