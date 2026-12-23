#!/usr/bin/env python3
"""Whole-package and exact-method SOURCE controls for five existing native predicates.

Transport replies below are declared metadata fixtures. No Runtime constructor,
native dtype loader, Tensor constructor, HIA compiler or Torch operation is called.
"""
import argparse
import ast
import copy
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types
import weakref

SCHEMA = "heptatorch.public-predicate-extension.frontend-source-input.v1"
STATUS = "PASS_ACTUAL_CPYTHON_PREDICATE_EXTENSION_FRONTEND_SOURCE_ONLY"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
SOURCE_LIMIT = 1024 * 1024
PARENT_RUNTIME = json.loads(r'''{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/candidate-tensors.py","blob_sha":"e856718e08201fa21b4f38d182b401f40d4b76c3","bytes":154024,"sha256":"4eb36c032c226aa34cdbc8f8a3583c9994c37923c9a5ba80f352dcbb9fb46bcb"}''')
PARENT_INITIALIZER = json.loads(r'''{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-init.py","blob_sha":"c6fc1de405597c8c26a998140bff3b793cdef3d5","bytes":484,"sha256":"f010647554e768bd9d2347593b8ce831d4c5886688535ec0e0ba7b0678b01e2d"}''')
PARENT_CANONICAL = json.loads(r'''{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/fixture-input.json","blob_sha":"aa1a9b2ec4a0e65c380f3c24acbb07dcbf555e71","bytes":255512,"sha256":"6cb5d48004fb7546b08701eaf787536a1662a6fa74a9ba7e27a756fca795084b"}''')
COMPONENT = json.loads(r'''{"path":"continuation/predicate_public_extension_v1/frontend-source-v1/frontend-component.json","blob_sha":"31b19c7b1dcebe4d43efa8203081857f2f7a4c1c","bytes":452356,"sha256":"6a0464352f206c43c22bef4a993f6c8556d69f48de4e1900e249dd4f58198105"}''')
SELF_PATH = "continuation/predicate_public_extension_v1/frontend-source-v1/source_controls.py"
OPERATIONS = (("isnan", 120), ("isinf", 121), ("isposinf", 123), ("isneginf", 124), ("signbit", 126))


def need(value, message):
    if not value:
        raise ValueError("predicate extension SOURCE: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def whole(path, *, limit=SOURCE_LIMIT):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical complete file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "bounded ordinary complete file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "opened physical identity")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in FIELDS), "complete stable file read")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(final, key) for key in FIELDS})


def save(path, raw):
    path = Path(path)
    need(type(raw) is bytes and not path.exists() and not path.is_symlink(), "fresh complete output")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    actual, fact = whole(path)
    need(actual == raw, "whole output readback")
    return fact


def error_record(error):
    return dict(type_module=type(error).__module__, type=type(error).__name__,
                message=str(error), notes=list(getattr(error, "__notes__", [])),
                traceback="".join(traceback.format_exception(error)))


class Inputs:
    def __init__(self, root, pins):
        self.root, self.rows, self.facts, self.raw = root, {}, {}, {}
        for pin in pins:
            need(type(pin) is dict and set(pin) == PIN_FIELDS, "exact four-field physical pin")
            relative = PurePosixPath(pin["path"])
            need(not relative.is_absolute() and relative.as_posix() == pin["path"]
                 and ".." not in relative.parts and "." not in relative.parts,
                 "canonical repository-relative source path")
            need(pin["path"] not in self.rows, "unique complete input path")
            self.rows[pin["path"]] = pin
        for pin in pins:
            self.read(pin)

    def read(self, pin):
        need(self.rows.get(pin["path"]) == pin, "declared complete fixed input")
        raw, fact = whole(self.root / pin["path"])
        need(identity(raw) == wanted(pin), "whole fixed identity " + pin["path"])
        if pin["path"] in self.facts:
            need(fact == self.facts[pin["path"]] and raw == self.raw[pin["path"]],
                 "unchanged complete physical input")
        else:
            self.facts[pin["path"]], self.raw[pin["path"]] = fact, raw
        return raw

    def recheck(self):
        for pin in self.rows.values():
            self.read(pin)
        return copy.deepcopy(self.facts)


def replay(before, after, edits, count):
    need(type(edits) is list and len(edits) == count, "closed literal edit population")
    current = before
    for edit in edits:
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(type(at) is int and at >= 0 and old != new and current.count(old) == 1
             and current[at:at + len(old)] == old, "one complete forward literal")
        current = current[:at] + new + current[at + len(old):]
    need(current == after, "complete forward endpoint")
    for edit in reversed(edits):
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(current.count(new) == 1 and current[at:at + len(new)] == new, "one complete inverse literal")
        current = current[:at] + old + current[at + len(new):]
    need(current == before, "complete inverse restores every parent byte")


def definitions(raw):
    lines, result, current_class, counts = raw.decode("utf-8").split("\n"), [], None, {}
    for index, line in enumerate(lines):
        if re.match(r"^class ", line):
            current_class = re.match(r"^class (\w+)", line).group(1)
        elif re.match(r"^\S", line) and not line.startswith("@") and not line.startswith("class "):
            current_class = None
        top = re.match(r"^def (\w+)\(", line)
        method = re.match(r"^    def (\w+)\(", line) if current_class else None
        if not top and not method:
            continue
        indent = "    " if method else ""
        name = (current_class + "." if method else "") + (method or top).group(1)
        start = index
        while start > 0 and lines[start - 1].startswith(indent + "@"):
            start -= 1
        end = index + 1
        while end < len(lines) and not re.match("^" + indent + r"(?:def |class |@)", lines[end]):
            if indent and re.match(r"^[^\s#]", lines[end]) and lines[end].strip():
                break
            end += 1
        occurrence = counts.get(name, 0)
        counts[name] = occurrence + 1
        body = ("\n".join(lines[start:end]) + ("\n" if end < len(lines) else "")).encode("utf-8")
        result.append(dict(name=name, occurrence=occurrence, source=body))
    return result


def hia_body(raw, name):
    text = raw.decode("utf-8")
    match = re.search(r"^fn " + re.escape(name) + r"\([^\n]*entry\([^\n]*\)\n", text, re.M)
    need(match is not None, "complete declared HIA function")
    end = text.find("\nend\n", match.start())
    need(end >= 0, "complete HIA function terminator")
    return text[match.start():end + 5].encode("utf-8")


def verify_component(I, read):
    need(I["component"] == COMPONENT and I["parents"] == dict(
        runtime=PARENT_RUNTIME, initializer=PARENT_INITIALIZER, canonical_fixture=PARENT_CANONICAL),
        "exact current canonical frontend parents")
    C = decode(read(COMPONENT))
    need(C["schema"] == "heptatorch.public-predicate-extension.complete-frontend-source-component.v1"
         and C["status"] == "COMPLETE_SOURCE_CANDIDATE_PENDING_ACTUAL_SOURCE_AND_SEPARATE_NATIVE_ADMISSION",
         "explicit isolated frontend component")
    expected = dict(runtime=(PARENT_RUNTIME, I["programs"]["runtime_candidate"], 4),
                    initializer=(PARENT_INITIALIZER, I["programs"]["initializer"], 2))
    for role, (parent, candidate, count) in expected.items():
        route = C[role]
        before, after = read(parent), read(candidate)
        need(route["before"]["pin"] == parent and route["after"]["pin"] == candidate
             and before == route["before"]["source"].encode("utf-8")
             and after == route["after"]["source"].encode("utf-8"), "complete physical route endpoints")
        replay(before, after, route["edits"], count)
    before, after = read(PARENT_RUNTIME), read(I["programs"]["runtime_candidate"])
    old, new = definitions(before), definitions(after)
    need(len(old) == 202 and len(new) == 213, "complete original202 and new213 definitions")
    new_map = {(row["name"], row["occurrence"]): row["source"] for row in new}
    protected = []
    for row in old:
        key = (row["name"], row["occurrence"])
        need(new_map[key] == row["source"], "whole original definition " + row["name"])
        protected.append(dict(name=row["name"], occurrence=row["occurrence"], **identity(row["source"])))
    need(protected == C["complete_original_definition_regions"], "all202 complete source-region identities")
    old_keys = {(row["name"], row["occurrence"]) for row in old}
    additions = [row for row in new if (row["name"], row["occurrence"]) not in old_keys]
    need([row["name"] for row in additions] == ["Tensor.isnan","Tensor.isinf","Tensor.isposinf","Tensor.isneginf","Tensor.signbit","Runtime._numeric_predicate","isnan","isinf","isposinf","isneginf","signbit"],
         "only eleven closed public predicate definitions")
    for row, expected_row in zip(additions, C["complete_new_definition_regions"], strict=True):
        need(row["source"] == expected_row["source"].encode("utf-8")
             and identity(row["source"]) == wanted(expected_row), "whole exact new definition")
    S = decode(read(PARENT_CANONICAL))
    need(S["programs"]["runtime_candidate"] == PARENT_RUNTIME
         and S["programs"]["initializer"] == PARENT_INITIALIZER
         and S["owner_source"] == C["parents"]["current_Owner_source"]
         and S["owner_component"] == C["parents"]["current_Owner_component"]
         and S["complete_core_unit_inputs"] == C["parents"]["current_complete_unit_inputs"],
         "current canonical isfinite e856 and Owner c7 ancestry, not a new activation")
    package_contract = decode(read(C["parents"]["public_package_contract"]))
    old_package = {path: pin for path, pin in package_contract["installed_package"].items()
                   if path not in ("heptatorch/tensors.py", "heptatorch/__init__.py")}
    inherited_dtype_paths = ("heptatorch/values.py", "heptatorch/profiles/dtype-spec.json",
                            "heptatorch/profiles/public_dtype_object_v1.json")
    need(set(I["package_files"]) == set(old_package) | set(inherited_dtype_paths),
         "the complete original package inventory, without omitted nn/optim dependencies")
    for path, pin in old_package.items():
        need(I["package_files"][path] == pin, "whole unchanged original package source " + path)
    need(I["package_files"]["heptatorch/values.py"] == S["values_source"],
         "complete original dtype module source")
    for path in inherited_dtype_paths:
        pin = I["package_files"][path]
        need(pin["path"] == path and {key: pin[key] for key in ("bytes", "sha256")}
             == package_contract["complete_original_dtype_files"][path],
             "original complete pending dtype source " + path)
        read(pin)
    U = decode(read(C["parents"]["current_complete_unit_inputs"]))
    need(len(U["complete_units"]) == 64, "whole current64 unit manifest")
    for pin in C["unchanged_hia_provider_units"]:
        rows = [row for row in U["complete_units"] if row["candidate"]["path"] == pin["path"]]
        need(len(rows) == 1, "one exact existing provider")
        decorated = rows[0]["candidate"]
        need(set(decorated) in (PIN_FIELDS, PIN_FIELDS | {"name"})
             and {key: decorated[key] for key in PIN_FIELDS} == pin
             and ("name" not in decorated or decorated["name"] == rows[0]["name"]),
             "exact fixed provider metadata; no generic pin stripping")
        read(pin)
    for row in C["complete_fixed_hia_functions"]:
        body = hia_body(read(row["provider"]), row["name"])
        need(body == row["source"].encode("utf-8") and identity(body) == wanted(row),
             "complete original provider function " + row["name"])
    upstream = C["fixed_upstream"]
    need(upstream["repository"] == "pytorch/pytorch"
         and upstream["commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and len(upstream["whole_files"]) == 5 and len(upstream["complete_functions"]) == 12,
         "closed complete fixed Torch classification sources")
    fixed = {}
    for row in upstream["whole_files"]:
        pin = row["whole_copy"]
        need(pin["path"] not in fixed, "unique complete fixed upstream copy")
        fixed[pin["path"]] = read(pin)
    for row in upstream["complete_functions"]:
        raw = fixed[row["whole_file"]["path"]]
        body = row["source"].encode("utf-8")
        need(raw.count(body) == 1 and identity(body) == wanted(row),
             "complete original Torch function " + row["signature"])
    schemas = next(fixed[row["whole_copy"]["path"]] for row in upstream["whole_files"]
                   if row["original_path"] == "aten/src/ATen/native/native_functions.yaml")
    for name, opcode in OPERATIONS:
        need(schemas.count(("- func: " + name + "(Tensor self) -> Tensor\n").encode("ascii")) == 1,
             "fixed original allocating method/function schema " + name)
    need(C["public_contract"]["operations"] == [
        dict(name=name, opcode=opcode, entries=["Tensor." + name + "()", "heptatorch." + name + "(input)"])
        for name, opcode in OPERATIONS], "all five closed original native predicate routes")
    need(C["explicit_boundaries"]["canonical_current_profile_rebound"] is False
         and C["explicit_boundaries"]["self_seed_candidate_composed"] is False
         and C["explicit_boundaries"]["full_PyTorch_qualification"] is False,
         "no old-profile activation, self-seed composition or qualification transfer")
    source_derivation = decode(read(I["source_program_derivation"]))
    route = source_derivation["route"]
    parent_program = I["programs"]["original_isfinite_controls"]
    current_program = I["programs"]["source_controls"]
    need(route["before"]["pin"] == parent_program and route["after"]["pin"] == current_program
         and route["before"]["source"].encode("utf-8") == read(parent_program)
         and route["after"]["source"].encode("utf-8") == read(current_program),
         "complete actual SOURCE program derivation endpoints")
    replay(read(parent_program), read(current_program), route["edits"], 7)
    original_methods = definitions(read(parent_program))
    current_methods = {(row["name"], row["occurrence"]): row["source"]
                       for row in definitions(read(current_program))}
    unchanged = []
    for row in original_methods:
        key = (row["name"], row["occurrence"])
        if key in current_methods and current_methods[key] == row["source"]:
            unchanged.append(dict(name=row["name"], occurrence=row["occurrence"],
                                  identity=identity(row["source"])))
    need(unchanged == source_derivation["complete_unchanged_source_definitions"]
         and len(unchanged) == 16, "all sixteen original whole SOURCE utility bodies unchanged")
    preserved = I["preserved_original_isfinite"]
    finite_plan = decode(read(preserved["plan"]))
    need(finite_plan["operation"] == "isfinite" and finite_plan["opcode"] == 122
         and len(finite_plan["original_public_input_ordinals"]) == 79
         and finite_plan["paired_case_count"] == len(finite_plan["expected_case_names"]) == 158
         and finite_plan["child_timeout_seconds"] == 600
         and finite_plan["limits"]["max_numel"] == 262144
         and preserved["suite"]["path"].endswith("/actual_suite.py"),
         "complete unchanged original isfinite79 recipes and158 cases")
    read(preserved["suite"])
    read(preserved["SOURCE_READY"])
    return C, dict(complete_original_definition_count=202, complete_candidate_definition_count=213,
        exact_new_definitions=[row["name"] for row in additions], whole_literal_routes=[4, 2],
        complete_fixed_hia_function_count=len(C["complete_fixed_hia_functions"]),
        original_load_save_integer_axis_scalar_index_regions_unchanged=True,
        HIA_sources_changed=False, canonical_profile_rebound=False,
        original_parent_verifier_reexecuted=False, native_qualification_granted=False)


def source_module(read, pin, name):
    raw = read(pin)
    value = types.ModuleType(name)
    value.__file__ = pin["path"]
    exec(compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def expected_failure(action, kind, contains=None):
    try:
        action()
    except BaseException as error:
        need(isinstance(error, kind), "the original expected exception class")
        if contains is not None:
            need(contains in str(error), "the original expected exception boundary")
        return error
    raise ValueError("isfinite SOURCE: an invalid controlled call was accepted")


def run_method_controls(tensors, candidate_raw, record, operation, opcode):
    """Execute exact candidate methods against clearly labeled recording fixtures."""
    tree = ast.parse(candidate_raw, filename="complete-current-predicate-candidate.py")
    classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
    runtime_nodes = {node.name: node for node in classes["Runtime"].body if isinstance(node, ast.FunctionDef)}
    tensor_nodes = {node.name: node for node in classes["Tensor"].body if isinstance(node, ast.FunctionDef)}
    function_nodes = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    source_handle = (1 << 32) | (1 << 24) | 1
    result_handle = (1 << 32) | (1 << 24) | 2
    token = object()
    methods = {}

    class SourceValue:
        def __init__(self, runtime, handle, key=None):
            need(key is token, "explicit SOURCE wrapper fixture key")
            self._runtime, self._handle, self._closed, self.close_calls = runtime, handle, False, 0
            if handle != source_handle:
                runtime.created.append(self)
                runtime.events.append("adopt")
        def _live(self):
            return tensors.Tensor._live(self)
        def isnan(self):
            return methods["Tensor.isnan"](self)
        def isinf(self):
            return methods["Tensor.isinf"](self)
        def isposinf(self):
            return methods["Tensor.isposinf"](self)
        def isneginf(self):
            return methods["Tensor.isneginf"](self)
        def signbit(self):
            return methods["Tensor.signbit"](self)
        def close(self):
            self.close_calls += 1
            self._runtime.events.append("result-close")
            self._closed = True
            self._runtime._handles.pop(self._handle, None)
            if self._runtime.cleanup_error is not None:
                raise self._runtime.cleanup_error

    def extract(node):
        namespace = dict(Tensor=SourceValue, _KEY=token, weakref=weakref, _need=tensors._need)
        unit = ast.Module(body=[copy.deepcopy(node)], type_ignores=[])
        exec(compile(ast.fix_missing_locations(unit), "exact-candidate-method-SOURCE", "exec",
                     dont_inherit=True, optimize=0), namespace)
        return namespace[node.name]

    for name in ("_numeric_predicate", "_require_tensor", "_adopt_locked", "_postcondition"):
        methods["Runtime." + name] = extract(runtime_nodes[name])
    for entry, unused_opcode in OPERATIONS:
        methods["Tensor." + entry] = extract(tensor_nodes[entry])
        methods[entry] = extract(function_nodes[entry])

    class RecordingLock:
        def __init__(self, runtime):
            self.runtime, self.depth = runtime, 0
        def __enter__(self):
            self.depth += 1
            self.runtime.events.append("lock-enter")
        def __exit__(self, *unused):
            self.runtime.events.append("lock-exit")
            self.depth -= 1

    class RecordingRuntime:
        _numeric_predicate = methods["Runtime._numeric_predicate"]
        _require_tensor = methods["Runtime._require_tensor"]
        _adopt_locked = methods["Runtime._adopt_locked"]
        _postcondition = methods["Runtime._postcondition"]
        def __init__(self, before, after):
            self.closed, self.events, self.requests, self.created = False, [], [], []
            self._lock = RecordingLock(self)
            self.before, self.after, self.source_after = copy.deepcopy(before), copy.deepcopy(after), copy.deepcopy(before)
            self.input_metadata_reads = 0
            self.native_error = self.metadata_error = self.cleanup_error = None
            self.postcondition_failures = []
            self.response = [dict(value=result_handle, payload=b"")]
            self.source = SourceValue(self, source_handle, token)
            self._handles = {source_handle: lambda: self.source}
        def _check_open(self):
            self.events.append("check-open")
            if self.closed:
                raise RuntimeError("controlled Runtime is closed")
        def _drain_locked(self):
            self.events.append("drain")
        def _metadata_locked(self, value):
            need(self._lock.depth == 1, "metadata in the original locked transaction")
            if value is self.source:
                self.events.append("metadata:input")
                self.input_metadata_reads += 1
                return copy.deepcopy(self.before if self.input_metadata_reads == 1 else self.source_after)
            self.events.append("metadata:result")
            if self.metadata_error is not None:
                raise self.metadata_error
            return copy.deepcopy(self.after)
        def _exchange_locked(self, commands):
            need(self._lock.depth == 1, "operation inside the original locked transaction")
            self.events.append("exchange")
            self.requests.append(copy.deepcopy(commands))
            if self.native_error is not None:
                raise self.native_error
            return copy.deepcopy(self.response)
        def _record_postcondition_failure(self, error, **details):
            self.postcondition_failures.append(dict(type=type(error).__name__, message=str(error), details=details))
        def _release_locked(self, handle):
            self.events.append("adoption-release")
            self._handles.pop(handle, None)

    def metadata(code=0, shape=(2, 3), strides=(3, 1), count=6, requires=0):
        return dict(dtype_code=code, dtype_width={0:4, 1:1, 2:8, 4:8, 5:2, 6:2}[code],
            dtype_provenance="EXPLICIT_SOURCE_FIXTURE_NO_NATIVE_VALUE",
            shape=tuple(shape), strides=tuple(strides), numel=count, storage_offset=0,
            storage_numel=count, storage=101, version_handle=201, version=0, requires_grad=requires,
            incarnation=1, is_leaf=True, native_query_opcode=13,
            native_query="SOURCE_INPUT_METADATA_FIXTURE", native_dtype_query="SOURCE_DTYPE_FIXTURE")

    def fresh(code=0, shape=(2, 3), strides=(3, 1), result_strides=None, count=6, requires=0):
        before = metadata(code, shape, strides, count, requires)
        after = metadata(1, shape, strides if result_strides is None else result_strides, count, 0)
        after.update(storage=102, version_handle=202, incarnation=2,
                     native_query="SOURCE_RESULT_METADATA_FIXTURE")
        return RecordingRuntime(before, after)

    def call(runtime, form="tensor", value=None):
        value = runtime.source if value is None else value
        return (methods["Tensor." + operation](value) if form == "tensor"
                else methods[operation](value))

    def exact_request(runtime):
        need(runtime.requests == [[(opcode, source_handle, 0, 0, 0, 0, 0, 0)]],
             "exact native predicate request and six zero reserved words")
        need(runtime._lock.depth == 0 and runtime.events[-1] == "lock-exit", "locked source method exited")

    def positive(code, form, **geometry):
        runtime = fresh(code, **geometry)
        before = copy.deepcopy(runtime.before)
        result = call(runtime, form)
        exact_request(runtime)
        need(result is runtime.created[0] and result._runtime is runtime
             and result.close_calls == 0 and result._handle == result_handle
             and runtime.before == runtime.source_after == before
             and runtime.input_metadata_reads == 2 and not runtime.postcondition_failures,
             "actual method returns its adopted fixture after both complete metadata reads")
        need(runtime.events == ["lock-enter", "check-open", "drain", "metadata:input", "exchange",
                                "adopt", "metadata:result", "metadata:input", "lock-exit"],
             "exact original lock/admission/operation/readback ordering")
        return dict(form=form, input_dtype_code=code, explicit_input_metadata=before,
            explicit_result_metadata=runtime.after, complete_recorded_requests=runtime.requests,
            events=runtime.events, result_values_computed=False)

    for code in (0, 1, 2, 4, 5, 6):
        for form in ("tensor", "functional"):
            record("dtype-%d-%s" % (code, form), lambda code=code, form=form: positive(code, form))
    layouts = [
        ("rank-zero", dict(shape=(), strides=(), count=1)),
        ("empty-large-axis", dict(shape=(0, 512), strides=(512, 1), count=0)),
        ("transpose", dict(shape=(3, 2), strides=(1, 3), result_strides=(1, 3), count=6)),
        ("hole-output-layout-not-invented", dict(shape=(2, 3), strides=(7, 2), result_strides=(1, 2), count=6)),
        ("tracked-zero-stride", dict(shape=(2, 3), strides=(0, 1), result_strides=(3, 1), count=6, requires=1)),
    ]
    for name, geometry in layouts:
        record("geometry-" + name, lambda geometry=geometry: positive(0, "functional", **geometry))

    def gate(kind):
        runtime = fresh()
        value = runtime.source
        if kind == "closed-runtime":
            runtime.closed = True
        elif kind == "closed-value":
            value._closed = True
        elif kind == "different-runtime":
            value._runtime = fresh()
        elif kind == "unowned-handle":
            runtime._handles.clear()
        elif kind == "non-Tensor":
            value = object()
        else:
            raise ValueError("unknown controlled gate")
        expected = TypeError if kind == "non-Tensor" else ValueError if kind == "different-runtime" else RuntimeError
        error = expected_failure(lambda: runtime._numeric_predicate(value, opcode, operation), expected)
        need(not runtime.requests and not runtime.created and not runtime.postcondition_failures,
             "original source admission rejects before the numerical request")
        return dict(error=error_record(error), events=runtime.events, numerical_request_sent=False)
    for name in ("closed-runtime", "closed-value", "different-runtime", "unowned-handle", "non-Tensor"):
        record("original-gate-" + name, lambda name=name: gate(name))

    def signatures():
        runtime = fresh()
        rejected = []
        for label, action in (
            ("method-extra-argument", lambda: methods["Tensor." + operation](runtime.source, 1)),
            ("function-missing-input", lambda: methods[operation]()),
            ("function-out-keyword", lambda: methods[operation](runtime.source, out=runtime.source)),
            ("function-non-Tensor", lambda: methods[operation](1))):
            error = expected_failure(action, TypeError)
            rejected.append(dict(name=label, error_type=type(error).__name__))
        need(not runtime.requests, "signature/source type refusals send no numerical operation")
        return dict(rejections=rejected)
    record("exact-public-signatures", signatures)

    def native_error(status):
        runtime = (fresh(shape=(262145,), strides=(1,), count=262145)
                   if status == 3 else fresh())
        error = tensors.NativeError(status, [opcode])
        runtime.native_error = error
        caught = expected_failure(lambda: call(runtime), tensors.NativeError)
        exact_request(runtime)
        need(caught is error and not runtime.created and not runtime.postcondition_failures,
             "native semantic/allocation/stale refusal is preserved without fallback or adoption")
        return dict(status=status, original_error_identity_preserved=True, complete_recorded_requests=runtime.requests,
            explicit_input_numel=runtime.before["numel"], native_capacity_exceeded_fixture=(status == 3),
            actual_native_execution=False)
    for status in (1, 3, 7):
        record("native-refusal-" + str(status), lambda status=status: native_error(status))

    def bad_record(kind):
        runtime = fresh()
        if kind == "payload":
            runtime.response[0]["payload"] = b"x"
        elif kind == "owned-input-handle":
            runtime.response[0]["value"] = source_handle
        elif kind == "wrong-handle-kind":
            runtime.response[0]["value"] = (1 << 32) | (2 << 24) | 2
        elif kind == "two-response-records":
            runtime.response.append(copy.deepcopy(runtime.response[0]))
        error = expected_failure(lambda: call(runtime), ValueError if kind == "two-response-records" else RuntimeError)
        exact_request(runtime)
        need(not runtime.created, "malformed native reply is never adopted")
        return dict(error=error_record(error), created_wrappers=0, complete_recorded_requests=runtime.requests)
    for name in ("payload", "owned-input-handle", "wrong-handle-kind", "two-response-records"):
        record("malformed-reply-" + name, lambda name=name: bad_record(name))

    changes = [
        ("dtype-code", "dtype_code", 2), ("dtype-width", "dtype_width", 8),
        ("shape", "shape", (3, 2)), ("numel", "numel", 5),
        ("requires-grad", "requires_grad", 1), ("non-leaf", "is_leaf", False),
        ("shared-storage", "storage", 101), ("shared-version", "version_handle", 201),
        ("nonzero-version", "version", 1), ("nonzero-offset", "storage_offset", 1),
        ("wrong-storage-extent", "storage_numel", 7),
    ]
    def bad_metadata(key, value):
        runtime = fresh()
        runtime.after[key] = value
        error = expected_failure(lambda: call(runtime), RuntimeError)
        exact_request(runtime)
        need(len(runtime.created) == 1 and runtime.created[0].close_calls == 1
             and runtime.created[0]._closed and len(runtime.postcondition_failures) == 1,
             "postcondition failure closes only the newly adopted result")
        return dict(error=error_record(error), result_cleanup_calls=1, input_closed=runtime.source._closed)
    for name, key, value in changes:
        record("result-postcondition-" + name, lambda key=key, value=value: bad_metadata(key, value))

    def changed_source(key, value):
        runtime = fresh()
        runtime.source_after[key] = value
        error = expected_failure(lambda: call(runtime), RuntimeError, "complete source metadata unchanged")
        exact_request(runtime)
        need(runtime.created[0].close_calls == 1 and not runtime.source._closed,
             "full source receipt change is rejected while retaining source ownership")
        return dict(error=error_record(error), changed_field=key, result_cleanup_calls=1)
    record("source-Version-change", lambda: changed_source("version", 1))
    record("source-hidden-query-change", lambda: changed_source("native_query", "CHANGED_SOURCE_FIXTURE"))

    def cleanup(also_fails):
        runtime = fresh()
        primary = LookupError("controlled result metadata reader failure")
        runtime.metadata_error = primary
        secondary = OSError("controlled result cleanup failure") if also_fails else None
        runtime.cleanup_error = secondary
        caught = expected_failure(lambda: call(runtime), LookupError)
        exact_request(runtime)
        need(caught is primary and runtime.created[0].close_calls == 1 and not runtime.source._closed,
             "original primary exception and one result cleanup survive")
        notes = list(getattr(caught, "__notes__", []))
        need((notes == ["native " + operation + " wrapper cleanup also failed: " + repr(secondary)])
             if also_fails else not notes, "cleanup failure is secondary and preserved exactly as repr")
        return dict(primary_identity_preserved=True, notes=notes, result_cleanup_calls=1)
    record("metadata-error-cleans-result", lambda: cleanup(False))
    record("cleanup-error-retains-primary-and-note", lambda: cleanup(True))

    if operation == "isnan":
        invalid = (
            ("existing-isfinite-stays-separate", 122, "isfinite"),
            ("unsupported-opcode125", 125, "signbit"),
            ("wrong-operation-pair", 126, "isnan"),
            ("wrong-name-case", 120, "ISNAN"),
            ("floating-opcode", 120.0, "isnan"),
            ("boolean-opcode", True, "isnan"),
            ("non-string-name", 120, None),
            ("unsupported-opcode127", 127, "isnan"),
        )
        def closed_route(code, name):
            runtime = fresh()
            error = expected_failure(
                lambda: runtime._numeric_predicate(runtime.source, code, name), ValueError,
                "unsupported native predicate entry")
            need(not runtime.requests and not runtime.events and not runtime.created
                 and not runtime.source._closed, "closed route rejects before lock or native work")
            return dict(error=error_record(error), operation=repr((code, name)),
                        numerical_request_sent=False, source_preserved=True)
        for label, code, name in invalid:
            record("closed-dispatch-" + label,
                   lambda code=code, name=name: closed_route(code, name))


def package_namespace():
    return {name: value for name, value in tuple(sys.modules.items())
            if name in ("heptatorch", "heptatorch_optimizer") or name.startswith("heptatorch.")}


def run_package(root, I, read, output, *, candidate, record):
    label = "candidate" if candidate else "whole-current-parent"
    copied = output / ("SOURCE-only-package-" + label)
    copied.mkdir(exist_ok=False)
    destinations = dict(I["package_files"])
    destinations["heptatorch/tensors.py"] = I["programs"]["runtime_candidate"] if candidate else PARENT_RUNTIME
    destinations["heptatorch/__init__.py"] = I["programs"]["initializer"] if candidate else PARENT_INITIALIZER
    need(len(destinations) == 26, "all26 complete original package files with two explicit endpoints")
    before = {}
    for relative, pin in sorted(destinations.items()):
        name = PurePosixPath(relative)
        need(not name.is_absolute() and name.as_posix() == relative and ".." not in name.parts,
             "complete package-relative destination")
        before[relative] = save(copied / relative, read(pin))
    need(not package_namespace() and "torch" not in sys.modules, "fresh actual public package namespace")
    old_path, imported, primary, details = list(sys.path), {}, None, {}
    try:
        sys.path.insert(0, str(copied))
        package = importlib.import_module("heptatorch")
        tensors = sys.modules["heptatorch.tensors"]
        need(package.Runtime is tensors.Runtime and package.Tensor is tensors.Tensor
             and package.mean is tensors.mean and package.values is tensors._values,
             "real complete initializer exports the actual classes and retained mean")
        imported = package_namespace()
        for name, value in imported.items():
            path = Path(value.__file__).absolute()
            relative = path.relative_to(copied).as_posix()
            need(relative in destinations, "actual import belongs to the complete copied package")
            raw, fact = whole(path)
            need(identity(raw) == wanted(destinations[relative]), "whole actual imported module " + name)
            details[name] = dict(source=destinations[relative], file=fact)
        need("heptatorch_optimizer" in imported and "heptatorch._optimizer" in imported
             and package.optim.SGD is sys.modules["heptatorch_optimizer"].SGD
             and sys.modules["heptatorch._optimizer.owned"].Tensor is tensors.Tensor
             and sys.modules["heptatorch._optimizer.runtime"].Runtime is tensors.Runtime,
             "unchanged real absolute optimizer bridge imports")
        need(package.isfinite is tensors.isfinite and "isfinite" in package.__all__
             and "isfinite" in tensors.__all__ and callable(tensors.Tensor.isfinite),
             "existing public isfinite is retained in both complete packages")
        if candidate:
            need(list(inspect.signature(tensors.Runtime._numeric_predicate).parameters)
                 == ["self", "value", "opcode", "name"], "closed shared native transaction signature")
            for operation, opcode in OPERATIONS:
                need(getattr(package, operation) is getattr(tensors, operation)
                     and operation in package.__all__ and operation in tensors.__all__
                     and callable(getattr(tensors.Tensor, operation)),
                     "actual complete initializer export " + operation)
                need(list(inspect.signature(getattr(package, operation)).parameters) == ["input"]
                     and list(inspect.signature(getattr(tensors.Tensor, operation)).parameters) == ["self"],
                     "exact allocating public predicate signatures")
                for value in (None, 1, True, [1]):
                    expected_failure(lambda value=value, operation=operation:
                        getattr(package, operation)(value), TypeError,
                        operation + " input must be a native Tensor")
            parent_controls = source_module(read, I["programs"]["original_isfinite_controls"],
                                            "predicate_extension_original_isfinite_controls")
            parent_controls.run_method_controls(
                tensors, read(I["programs"]["runtime_candidate"]),
                lambda name, action: record("isfinite/" + name, action))
            for operation, opcode in OPERATIONS:
                def selected(name, action, operation=operation):
                    if operation == "isnan" or name.startswith("dtype-") or name == "exact-public-signatures":
                        record(operation + "/" + name, action)
                run_method_controls(tensors, read(I["programs"]["runtime_candidate"]),
                                    selected, operation, opcode)
        else:
            need(all(not hasattr(package, name) and not hasattr(tensors.Tensor, name)
                     and not hasattr(tensors, name) for name, unused_opcode in OPERATIONS)
                 and not hasattr(tensors.Runtime, "_numeric_predicate"),
                 "all five actual parent frontend gaps remain explicit")
        need("torch" not in sys.modules, "no Torch import")
    except BaseException as error:
        primary = error
        raise
    finally:
        current = package_namespace()
        mismatch = [name for name, value in imported.items() if current.get(name) is not value]
        removed = sorted(current, key=lambda name: (name.count("."), name), reverse=True)
        for name in removed:
            del sys.modules[name]
        sys.path[:] = old_path
        try:
            need(not package_namespace() and not mismatch and sys.path == old_path,
                 "complete real candidate namespace cleanup and sys.path restoration")
            for relative, fact in before.items():
                need(whole(copied / relative)[1] == fact, "all complete copied package files unchanged")
        except BaseException as cleanup:
            if primary is None:
                raise
            primary.add_note("whole package SOURCE cleanup also failed: " + repr(cleanup))
    return dict(kind=label, complete_imports=details, removed_names=removed,
                complete_copy_facts=before, complete_namespace_cleanup=True,
                sys_path_restored=True, manual_package_exports_assigned=False,
                original_Runtime_constructor_called=False, actual_Tensor_constructor_called=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.repository.absolute()
    output = args.output.absolute()
    need(root.resolve(strict=True) == root and Path.cwd().resolve() == root,
         "canonical repository and working directory")
    need(output.resolve() == output and not output.exists() and not output.is_symlink(),
         "fresh canonical output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.public-predicate-extension.frontend-source-report.v1", status="RUNNING",
        controls=[], packages=[], complete_compiled_inputs=[], complete_cleanup_errors=[],
        actual_CPython=True, actual_file_IO=True, exact_candidate_method_source_executed=False,
        source_transport_replies_are_explicit_fixtures=True, actual_Runtime_constructor_called=False,
        actual_Tensor_constructor_called=False, actual_Owner_constructed=False, actual_native=False,
        actual_HIA_compiler=False, actual_Torch=False, host_classification_values_computed=False,
        numerical_tensor_math_performed=False, numerical_qualification_claimed=False,
        full_PyTorch_qualification=False, manual_package_exports_assigned=False,
        canonical_profile_rebound=False, registry_or_VERIFIERS_modified=False, primary_present=False)
    primary = None
    inputs = None
    input_fact = None
    def record(name, action):
        need(not any(row["name"] == name for row in report["controls"]), "unique actual source control")
        row = dict(name=name, status="RUNNING")
        report["controls"].append(row)
        try:
            row["details"] = action()
            row["status"] = "PASS"
        except BaseException as error:
            row.update(status="FAIL", complete_error=error_record(error))
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.platform == "linux" and not sys.flags.optimize
             and sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode,
             "actual fixed isolated CPython3.12 without site/optimization/bytecode writes")
        input_raw, input_fact = whole(args.input)
        need(input_fact["identity"]["sha256"] == args.input_sha256, "caller-bound complete input")
        I = decode(input_raw)
        need(I["schema"] == SCHEMA and I["status"] == "PENDING_ACTUAL_CPYTHON_SOURCE_ONLY",
             "explicit predicate extension SOURCE-only input")
        inputs = Inputs(root, I["files"])
        self_path = Path(__file__).absolute()
        need(self_path == root / SELF_PATH and I["programs"]["source_controls"]["path"] == SELF_PATH
             and whole(self_path)[0] == inputs.read(I["programs"]["source_controls"]),
             "actual whole invoked checker source")
        report["complete_input_identity"] = input_fact["identity"]
        report["complete_fixed_inputs_before"] = copy.deepcopy(inputs.facts)
        for pin in I["files"]:
            if pin["path"].endswith(".py"):
                compile(inputs.read(pin), pin["path"], "exec", dont_inherit=True, optimize=0)
                report["complete_compiled_inputs"].append(pin)
        C, route = verify_component(I, inputs.read)
        report["complete_component_routes"] = route
        report["packages"].append(run_package(root, I, inputs.read, output, candidate=False, record=record))
        report["packages"].append(run_package(root, I, inputs.read, output, candidate=True, record=record))
        report["exact_candidate_method_source_executed"] = bool(report["controls"])
        need(len(report["controls"]) == I["method_source_control_count"] == 150
             and all(row["status"] == "PASS" for row in report["controls"]),
             "all150 closed exact-method original and extension SOURCE controls")
        need([row["name"] for row in report["controls"]] == I["method_source_control_names"],
             "complete fixed source control population and order")
        check_dir = output / "physical-source-controls"
        check_dir.mkdir()
        fixture = check_dir / "complete.txt"
        original = b"complete original SOURCE input\n"
        fact = save(fixture, original)
        need(whole(fixture)[1] == fact, "same-helper full real-file physical receipt")
        fixture.write_bytes(original + b"changed\n")
        need(whole(fixture)[1] != fact, "changed real source file is not the original receipt")
        link = check_dir / "source-symlink"
        link.symlink_to(fixture)
        expected_failure(lambda: whole(link), ValueError)
        report["real_file_controls"] = [
            dict(name="complete-physical-identity-detects-actual-file-change", status="PASS"),
            dict(name="actual-source-symlink-refused", status="PASS")]
        emitter = source_module(inputs.read, I["programs"]["emitter"], "predicate_extension_original_bounded_emitter")
        emitter.controls(output)
        emitter_raw, emitter_fact = whole(output / "emitter-source-controls/report.json")
        emitter_report = decode(emitter_raw)
        need(emitter_report["status"] == "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
             and emitter_report["passed_controls"] == 2
             and emitter_report["actual_native"] is False and emitter_report["actual_Torch"] is False,
             "two unchanged original real-file bounded emission controls")
        report["complete_emitter_control_report"] = dict(fact=emitter_fact, value=emitter_report)
        report["complete_fixed_inputs_after"] = inputs.recheck()
        need(report["complete_fixed_inputs_after"] == report["complete_fixed_inputs_before"]
             and whole(args.input)[1] == input_fact, "all complete fixed sources remain physically unchanged")
        need(not package_namespace() and "torch" not in sys.modules, "no remaining actual package namespace")
        report.update(status=STATUS, complete_method_source_controls=150, whole_package_import_controls=2,
            real_file_source_controls=2, original_bounded_emitter_controls=2,
            complete_unique_source_paths=len(I["files"]),
            complete_Python_source_count=len(report["complete_compiled_inputs"]),
            all_declared_Python_fully_compiled=True, all_original202_definition_regions_unchanged=True,
            current_load_save_integer_axis_scalar_index_unchanged=True,
            original_isfinite_method_controls=45, shared_new_transaction_controls=45,
            other_entry_dtype_and_signature_controls=52, closed_dispatch_rejections=8,
            complete_source_namespace_cleanup=True)
    except BaseException as error:
        primary = error
        report.update(status="FAIL_PREDICATE_EXTENSION_FRONTEND_SOURCE", primary_present=True,
                      complete_primary=error_record(error))
        if inputs is not None:
            try:
                report["complete_fixed_inputs_after"] = inputs.recheck()
            except BaseException as cleanup:
                report["complete_cleanup_errors"].append(error_record(cleanup))
        if input_fact is not None:
            try:
                need(whole(args.input)[1] == input_fact, "complete input unchanged on failure")
            except BaseException as cleanup:
                report["complete_cleanup_errors"].append(error_record(cleanup))
    save(output / "source-report.json", encode(report))
    print(json.dumps(dict(schema=report["schema"], status=report["status"],
        primary_present=report["primary_present"], source_only=True, actual_native=False,
        actual_Torch=False), sort_keys=True), flush=True)
    return 0 if primary is None and report["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
