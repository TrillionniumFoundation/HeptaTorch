#!/usr/bin/env python3
"""Whole-file custody and the unchanged original process-supervisor interface."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
CODE_FIELDS = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
               "co_stacksize", "co_flags", "co_code", "co_consts", "co_names", "co_varnames",
               "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_lnotab",
               "co_linetable", "co_exceptiontable", "co_freevars", "co_cellvars")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary whole single-link file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    physical = {key: getattr(before, key) for key in PHYSICAL_FIELDS}
    need(len(raw) == before.st_size and physical == {key: getattr(after, key) for key in PHYSICAL_FIELDS},
         "stable complete file: " + str(path))
    return raw, physical


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def parse(raw):
    def nonfinite(value):
        raise ValueError("nonfinite JSON " + value)
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=nonfinite)


def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    with Path(path).open("xb") as stream:
        stream.write(raw)
    need(read(path)[0] == raw, "whole written JSON readback")
    return identity(raw)


def code_value(value):
    if isinstance(value, types.CodeType):
        return {"code": {key: code_value(getattr(value, key)) for key in CODE_FIELDS}}
    if type(value) is bytes:
        return {"bytes": value.hex()}
    if type(value) is tuple:
        return {"tuple": [code_value(item) for item in value]}
    if type(value) in (str, int, bool) or value is None:
        return {"type": type(value).__name__, "value": value}
    if type(value) is float:
        return {"float_hex": value.hex()}
    if type(value) is complex:
        return {"complex_hex": [value.real.hex(), value.imag.hex()]}
    if type(value) is frozenset:
        rows = [code_value(item) for item in value]
        return {"frozenset": sorted(rows, key=lambda item: json.dumps(item, sort_keys=True))}
    if value is Ellipsis:
        return {"ellipsis": True}
    raise ValueError("unsupported original code constant: " + type(value).__name__)


def load_actual(path, name, expected_identity):
    path = Path(path)
    raw, physical = read(path)
    need(identity(raw) == expected_identity, "whole actual module source")
    tree = ast.parse(raw, filename=str(path))
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    top = {node.name: node for node in tree.body if isinstance(node, kinds)}
    classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
    need(len(top) + len(classes) == sum(isinstance(node, kinds + (ast.ClassDef,)) for node in tree.body),
         "unique complete top-level definitions")
    for node in list(top.values()) + list(classes.values()):
        need(not node.decorator_list, "unchanged original undecorated definitions")
    for node in classes.values():
        need(not node.bases and not node.keywords, "unchanged original plain class")
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    codes = {item.co_name: item for item in compiled.co_consts
             if isinstance(item, types.CodeType) and item.co_name in set(top) | set(classes)}
    need(set(codes) == set(top) | set(classes), "complete original module code inventory")
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    sys.modules[name] = module
    specification.loader.exec_module(module)
    actual_functions = {key: value for key, value in vars(module).items()
                        if isinstance(value, types.FunctionType) and value.__module__ == name}
    actual_classes = {key: value for key, value in vars(module).items()
                      if isinstance(value, type) and value.__module__ == name}
    need(set(actual_functions) == set(top) and set(actual_classes) == set(classes),
         "complete actual original function and class inventory")
    proof = {}
    for key, function in actual_functions.items():
        expected, actual = code_value(codes[key]), code_value(function.__code__)
        need(expected == actual, "complete actual 19-field code " + key)
        proof[key] = expected
    for class_name, node in classes.items():
        method_nodes = {part.name: part for part in node.body if isinstance(part, kinds)}
        need(len(method_nodes) == sum(isinstance(part, kinds) for part in node.body)
             and all(not part.decorator_list for part in method_nodes.values()),
             "complete undecorated original methods")
        method_codes = {part.co_name: part for part in codes[class_name].co_consts
                        if isinstance(part, types.CodeType) and part.co_name in method_nodes}
        methods = {key: value for key, value in vars(actual_classes[class_name]).items()
                   if isinstance(value, types.FunctionType)}
        need(set(method_codes) == set(method_nodes) == set(methods), "complete actual original method inventory")
        for key, function in methods.items():
            expected, actual = code_value(method_codes[key]), code_value(function.__code__)
            qualified = class_name + "." + key
            need(expected == actual, "complete actual 19-field method code " + qualified)
            proof[qualified] = expected
    need(read(path) == (raw, physical), "entire imported source and physical record unchanged")
    return module, proof


class Custody:
    """Keep original files and complete read-only byte copies in one fresh evidence root."""
    def __init__(self, root):
        self.root = Path(root)
        self.snapshots = self.root / "input-snapshots"
        self.snapshots.mkdir(exist_ok=False)
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path == path.resolve(strict=True), "canonical actual input without symlink aliases")
        raw, physical = read(path)
        fact = identity(raw)
        if expected is not None:
            need(fact == expected, "complete fixed input " + str(path))
        snapshot = self.snapshots / (fact["sha256"] + ".bin")
        if not snapshot.exists():
            with snapshot.open("xb") as stream:
                stream.write(raw)
            snapshot.chmod(0o400)
        copied, copied_physical = read(snapshot)
        need(copied == raw and stat.S_IMODE(copied_physical["st_mode"]) == 0o400,
             "entire immutable input snapshot")
        row = dict(identity=fact, physical=physical, snapshot=str(snapshot.relative_to(self.root)))
        need(self.rows.setdefault(str(path), row) == row, "exact repeated input custody")
        return raw

    def unchanged(self):
        for path, row in self.rows.items():
            raw, physical = read(path)
            need(identity(raw) == row["identity"] and physical == row["physical"],
                 "complete original input unchanged")
            copied, copied_physical = read(self.root / row["snapshot"])
            need(copied == raw and stat.S_IMODE(copied_physical["st_mode"]) == 0o400,
                 "complete read-only snapshot unchanged")
        return dict(sorted(self.rows.items()))


def stage(supervisor, cwd, output, name, argv, seconds):
    directory = Path(output) / "processes" / name
    directory.mkdir(parents=True, exist_ok=False)
    dump(directory / "request.json", dict(argv=list(map(str, argv)), cwd=str(cwd), timeout_seconds=seconds))
    receipt = supervisor.execute(list(map(str, argv)), directory, seconds, cwd=cwd, mirror_stderr=True)
    dump(directory / "terminal.json", receipt)
    for channel in ("stdout", "stderr"):
        raw, _ = read(directory / ("runner." + channel))
        need(identity(raw) == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
             "whole original process output " + channel)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
         and not any(receipt.get(key) for key in
                     ("timed_out", "execution_error", "cleanup_errors",
                      "running_descendants_after_cleanup", "terminated_process_groups")),
         "complete successful original supervised process " + name)
    return receipt
