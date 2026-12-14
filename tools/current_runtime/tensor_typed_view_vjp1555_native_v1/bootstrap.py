#!/usr/bin/env python3
"""Whole-package bootstrap with explicit import-state restoration."""
import contextlib
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path

def need(value, message):
    if not value:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, ("duplicate JSON key", key))
        result[key] = value
    return result

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def read(path, expected=None, maximum=16 << 20):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "one explicit canonical package input path")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(descriptor)
        signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                               s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum, "bounded ordinary single-link package input")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read(maximum+1)
        need(len(raw) == before.st_size <= maximum
             and signature(before) == signature(os.fstat(descriptor)) == signature(path.lstat()),
             "complete stable package read and EOF")
    finally:
        os.close(descriptor)
    actual = dict(identity(raw), mode=stat.S_IMODE(before.st_mode))
    if expected is not None:
        need(set(expected) == {"bytes", "sha256", "git_blob_sha1", "mode"}
             and actual == expected, ("complete fixed package identity", str(path)))
    return raw, actual

def load_module(name, path, raw):
    need(name not in sys.modules, ("no preloaded package module", name))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    module.__package__ = ""
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

@contextlib.contextmanager
def opened(root, expected_contract_sha256):
    previous_modules = dict(sys.modules)
    previous_path = list(sys.path)
    previous_bytecode = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        root = Path(root)
        contract_raw, contract_pin = read(root/"source-contract.json")
        need(contract_pin["mode"] == 0o600
             and contract_pin["sha256"] == expected_contract_sha256,
             "the complete externally fixed producer SOURCE contract")
        contract = json.loads(contract_raw, object_pairs_hook=unique)
        need(contract["schema"] == "heptatorch.typed-vjp1555.producer-source-contract.v1"
             and contract["paths"]["package"] == str(root)
             and contract["actual_reference"] is None and contract["actual_native"] is None,
             "this independent complete package and its unexecuted static slots")
        names = contract["import_names"]
        need(type(names) is list and len(names) == len(set(names))
             and all(type(name) is str and name.isidentifier() and name not in sys.modules for name in names)
             and "admission_io" in names, "one unshadowed declared package import namespace")
        raw, _ = read(root/"admission_io.py", contract["files"]["admission_io.py"])
        io = load_module("admission_io", root/"admission_io.py", raw)
        inputs = io.Inputs()
        inputs.add(dict(path=str(root/"source-contract.json"), **contract_pin))
        installed = dict(contract["files"], **{"source-contract.json": contract_pin})
        io.manifest(root, installed, inputs)
        inputs.add(contract["python"])
        sys.path.insert(0, str(root))
        yield dict(root=root, contract=contract, contract_raw=contract_raw,
            contract_pin=contract_pin, io=io, inputs=inputs, installed=installed)
    finally:
        sys.path[:] = previous_path
        sys.dont_write_bytecode = previous_bytecode
        sys.modules.clear()
        sys.modules.update(previous_modules)
