#!/usr/bin/env python3
"""Run fixed upstream source capture with bounded, recorded HTTP retries."""
import argparse
import base64
import email.utils
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import sys
import time
import traceback
import urllib.error
import urllib.request

INPUT_PATH = "continuation/upstream_source_transport_v1/transport-v1/transport-inputs.json"
POLICY = dict(max_attempts=5, opening_deadline_seconds=180,
              capture_deadline_seconds=900, original_request_timeout_seconds=60,
              backoff_seconds=[1, 2, 4, 8],
              retry_http_statuses=[429] + list(range(500, 600)))
ENTRY_ORDER = dict(reference=("reference",), properties=("reference", "properties"),
                   object=("reference", "properties", "object"))
COUNTS = dict(reference=15, properties=23, object=6)
USER_AGENTS = dict(reference="HeptaTorch-fixed-dtype-source-custody/1",
                   properties="HeptaTorch-fixed-dtype-property-sources/1",
                   object="HeptaTorch-fixed-dtype-object-sources/1")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def error_value(error):
    return dict(module=type(error).__module__, type=type(error).__name__,
                message=str(error), repr=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def whole(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical original regular file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single ordinary original file")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
             for s in (opened, closed, after)) and len(raw) == before.st_size,
         "whole file and physical identity unchanged")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={k: getattr(before, k) for k in fields})


def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    after, fact = whole(path)
    need(after == raw, "entire fresh record read back")
    return fact


def emit_complete(role, raw):
    fact = identity(raw)
    count = (len(raw) + 12287) // 12288
    print(json.dumps(dict(schema="heptatorch.fixed-upstream.complete-record.begin.v1",
                         role=role, complete_identity=fact, part_count=count), sort_keys=True), flush=True)
    for ordinal, offset in enumerate(range(0, len(raw), 12288)):
        part = raw[offset:offset + 12288]
        print(json.dumps(dict(schema="heptatorch.fixed-upstream.complete-record.part.v1",
                             role=role, ordinal=ordinal, offset_bytes=offset,
                             complete_base64=base64.b64encode(part).decode("ascii"),
                             **identity(part)), sort_keys=True), flush=True)
    print(json.dumps(dict(schema="heptatorch.fixed-upstream.complete-record.end.v1",
                         role=role, complete_identity=fact, part_count=count), sort_keys=True), flush=True)


def read_pin(root, pin):
    relative = PurePosixPath(pin["path"])
    need(not relative.is_absolute() and str(relative) == pin["path"]
         and all(p not in ("", ".", "..") for p in relative.parts), "fixed relative input")
    raw, fact = whole(root / relative)
    need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256", "blob_sha")}, "whole fixed input")
    return raw, fact

