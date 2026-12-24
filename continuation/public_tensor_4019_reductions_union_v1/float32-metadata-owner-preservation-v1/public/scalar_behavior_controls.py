"""Actual CPython source behavior controls for the final public4019 scalar extension.

The original46 plus29 controlled protocol cases are retained. All selected
methods execute from the final candidate AST after whole parent/three-insertion
and loader-literal checks. The Handle/Recorder replies remain explicit source
fixtures, with no Runtime, HIA, native Tensor or Torch execution.
"""
import argparse
import ast
import copy
import hashlib
import json
import math
import os
import operator
import struct
from pathlib import Path
import stat
import sys
import traceback
from types import SimpleNamespace

ORIGINAL_CONTROLS = 46
EXPECTED_CONTROLS = 75


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def whole(path, expected):
    path = Path(path).absolute()
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical single-link complete input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
             for s in (opened, closed, after)) and len(raw) == before.st_size,
         "unchanged complete physical source")
    fact = identity(raw)
    need(fact == {key: expected[key] for key in fact}, "whole fixed identity: " + str(path))
    return raw


def method(tree, owner_name, method_name):
    owners = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == owner_name]
    need(len(owners) == 1, "unique source class " + owner_name)
    rows = [node for node in owners[0].body
            if isinstance(node, ast.FunctionDef) and node.name == method_name]
    need(len(rows) == 1 and not rows[0].decorator_list, "unique undecorated method " + method_name)
    return rows[0]


def execute_nodes(nodes, namespace):
    code = compile(ast.Module(body=copy.deepcopy(nodes), type_ignores=[]),
                   "<complete-fixed-source-nodes>", "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    return namespace


def entered(report, name, recorder=None):
    row = dict(name=name, status="ENTERED")
    if recorder is not None:
        row["complete_fixture"] = dict(source=recorder.before, result=recorder.result_fact,
            source_after=recorder.changed_source, explicit_nonnumeric_fixture=True)
        row["complete_calls"] = recorder.calls
    report["checks"].append(row)
    return row


def passed(row, **evidence):
    row.update(status="PASS", **evidence)


def expect(kind, function):
    try:
        function()
    except BaseException as error:
        need(isinstance(error, kind), "expected " + kind.__name__ + ", received " + repr(error))
        return error
    raise AssertionError("expected " + kind.__name__ + " refusal")


class TraceLock:
    def __init__(self, owner):
        self.owner = owner

    def __enter__(self):
        self.owner.calls.append(dict(operation="lock-enter"))
        return self

    def __exit__(self, kind, error, tb):
        self.owner.calls.append(dict(operation="lock-exit",
                                    exception=None if kind is None else kind.__name__))
        return False


class Handle:
    def __init__(self, owner, name, handle):
        self._runtime, self.name, self._handle = owner, name, handle
        self._closed = False
        self.close_count = 0

    def close(self):
        self.close_count += 1
        self._runtime.calls.append(dict(operation="close", target=self.name))
        if self._runtime.cleanup_error is not None:
            raise self._runtime.cleanup_error
        self._runtime._check_open()
        self._closed = True


class Recorder:
    """Protocol/lifecycle call recording only; no numerical tensor implementation."""
    _arg_reduce = None
    _postcondition = None
    _record_postcondition_failure = None
    _check_open = None

    def __init__(self, source_shape=(2, 3), output_shape=(), *, dtype=0,
                 output_strides=(), requires=False, source_strides=None, source_offset=0):
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        self.calls = []
        self._lock = TraceLock(self)
        self.closed = False
        self._closed = False
        self._broken = False
        self._pid = os.getpid()
        self._session = SimpleNamespace(frames=1)
        self._errors = []
        self.input = Handle(self, "source", 0x101000001)
        self.result = Handle(self, "result", 0x101000002)
        self.before = dict(dtype_code=dtype, dtype_width=widths[dtype],
            dtype_provenance="fixed original public96 metadata fixture",
            shape=tuple(source_shape), strides=tuple(source_strides or (1,) * len(source_shape)),
            numel=math.prod(source_shape), storage_offset=source_offset,
            storage_numel=64, storage=0x102000001, version_handle=0x103000001,
            version=7, requires_grad=int(requires), incarnation=9,
            is_leaf=True, native_query_opcode=13,
            native_query="unchanged full fixture source public13",
            native_dtype_query="unchanged full fixture source public96")
        self.result_fact = dict(dtype_code=2, dtype_width=8,
            dtype_provenance="fixed original public96 metadata fixture",
            shape=tuple(output_shape), strides=tuple(output_strides),
            numel=math.prod(output_shape), storage_offset=0,
            storage_numel=math.prod(output_shape), storage=0x102000002,
            version_handle=0x103000002, version=0, requires_grad=0,
            incarnation=10, is_leaf=True, native_query_opcode=13,
            native_query="fixed complete result public13", native_dtype_query="fixed complete result public96")
        self.changed_source = None
        self.native_error = self.query_error = self.cleanup_error = None
        self.source_reads = 0

    def _save_failure(self, status, primary):
        self.calls.append(dict(operation="fixture-save-failure", status=status,
            complete_original_runtime_errors=copy.deepcopy(self._errors),
            primary=dict(type=type(primary).__name__, message=str(primary))))

    def _drain_locked(self):
        self.calls.append(dict(operation="drain"))

    def _require_tensor(self, value):
        self.calls.append(dict(operation="require", target=value.name))
        need(value is self.input and not value._closed, "fixed original source handle")

    def _metadata_locked(self, value):
        self.calls.append(dict(operation="metadata", target=value.name))
        if value is self.input:
            self.source_reads += 1
            return copy.deepcopy(self.changed_source if self.source_reads > 1
                                 and self.changed_source is not None else self.before)
        need(value is self.result, "only the produced result can be observed")
        if self.query_error is not None:
            raise self.query_error
        return copy.deepcopy(self.result_fact)

    def _exchange_locked(self, commands):
        self.calls.append(dict(operation="exchange", complete_commands=copy.deepcopy(commands)))
        if self.native_error is not None:
            raise self.native_error
        return (dict(opcode=60017, value=self.result._handle, payload=b""),)

    def _adopt_locked(self, record):
        self.calls.append(dict(operation="adopt", opcode=record["opcode"],
                               value=record["value"], payload_hex=record["payload"].hex()))
        return self.result

def exchange_calls(recorder):
    return [row["complete_commands"] for row in recorder.calls if row["operation"] == "exchange"]


def adoption_count(recorder):
    return sum(row["operation"] == "adopt" for row in recorder.calls)



class ScalarRecorder(Recorder):
    """Fixed protocol replies for source controls; never a native Tensor implementation."""
    def __init__(self, *, scalar_dtype=2, scalar_shape=(), scalar_value=1,
                 scalar_offset=0, source_shape=(2, 3), output_shape=(2,),
                 output_strides=(1,)):
        super().__init__(source_shape, output_shape, output_strides=output_strides)
        self.axis = Handle(self, "dimension", 0x101000003)
        self._wire = SimpleNamespace(MIB=1 << 20)
        self.axis_reads = 0
        self.changed_axis = None
        self.logical_error = None
        self.payload_override = None
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        shape = tuple(scalar_shape)
        count = math.prod(shape)
        strides, step = [], 1
        for size in reversed(shape):
            strides.append(step)
            step *= max(size, 1)
        self.axis_fact = dict(self.before, dtype_code=scalar_dtype,
            dtype_width=widths[scalar_dtype], shape=shape, strides=tuple(reversed(strides)),
            numel=count, storage_offset=scalar_offset,
            storage_numel=max(1, count + scalar_offset), storage=0x102000003,
            version_handle=0x103000003, version=11, requires_grad=0,
            native_query="complete fixed argument public13 metadata",
            native_dtype_query="complete fixed argument public96 metadata")
        self.axis_payload = (struct.pack("<?", scalar_value) if scalar_dtype == 1 else
                             struct.pack("<q", scalar_value) if scalar_dtype == 2 else b"")

    def _require_tensor(self, value):
        if value is self.axis:
            self.calls.append(dict(operation="require", target=value.name))
            need(value._runtime is self and not value._closed,
                 "fixed scalar argument belongs to its original live Owner")
            return
        return super()._require_tensor(value)

    def _metadata_locked(self, value):
        if value is self.axis:
            self.calls.append(dict(operation="metadata", target=value.name))
            self.axis_reads += 1
            return copy.deepcopy(self.changed_axis if self.axis_reads > 1
                                 and self.changed_axis is not None else self.axis_fact)
        return super()._metadata_locked(value)

    def _exchange_locked(self, commands):
        if commands and commands[0][0] == 98:
            need(commands == [(98, self.axis._handle, 0, 1)],
                 "one complete scalar public98 command")
            self.calls.append(dict(operation="exchange", complete_commands=copy.deepcopy(commands)))
            if self.logical_error is not None:
                raise self.logical_error
            payload = self.axis_payload if self.payload_override is None else self.payload_override
            return (dict(opcode=98, value=1, payload=payload),)
        return super()._exchange_locked(commands)


class OrderedSourceLock(TraceLock):
    def __init__(self, owner, shared, label):
        super().__init__(owner)
        self.shared, self.label = shared, label

    def __enter__(self):
        self.shared.append((self.label, "enter"))
        return super().__enter__()

    def __exit__(self, kind, error, tb):
        self.shared.append((self.label, "exit"))
        return super().__exit__(kind, error, tb)


def run_scalar_index_controls(I, read, report, tree, parent_tree, namespace, component, candidate):
    row = entered(report, "complete-scalar-source-route-and-fixed-parser-sources")
    scalar = read(I["parents"]["scalar_index"]["runtime"])
    method_facts = []
    for owner, name in (("Tensor", "__index__"), ("Runtime", "_index"), ("Runtime", "_arg_reduce")):
        actual = complete_method_bytes(candidate, owner, name)
        original = complete_method_bytes(scalar, owner, name)
        need(actual == original, "complete authored scalar method retained in final one-profile candidate")
        method_facts.append(dict(owner=owner, name=name, **identity(actual)))
    source_bodies = {}
    for entry in component["fixed_upstream_sources"]:
        pin = entry["whole_copy"]
        source_bodies[entry["source_path"]] = read(pin)
        need(entry["frozen_source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
             and entry["fixed_wheel_source_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and entry["complete_sources_byte_identical"] is True, "both immutable source routes")
    cpp = source_bodies["torch/csrc/utils/python_arg_parser.cpp"]
    need(b"case ParameterType::INT64: {" in cpp
         and b"at::isIntegralType(var.scalar_type(), /*includeBool=*/false)" in cpp
         and b"!var.requires_grad() && var.dim() == 0" in cpp,
         "fixed scalar dimension Tensor matcher")
    need(b"PyLong_AsLongLongAndOverflow(obj, &overflow)" in source_bodies["torch/csrc/utils/python_numbers.h"],
         "fixed exact signed integer unpacker")
    need(b'isIntegralType(self_.scalar_type(), /*includeBool=*/true) && self_.sym_numel() == 1'
         in source_bodies["tools/autograd/templates/python_variable_methods.cpp"],
         "fixed generic Tensor index integer and numel predicate")
    need(len(source_bodies) == 4, "four complete fixed source files")
    passed(row, complete_scalar_source=I["parents"]["scalar_index"]["runtime"],
           complete_method_identities=method_facts,
           complete_upstream_sources=component["fixed_upstream_sources"],
           final_Runtime_source_used=True, actual_reference_execution_claimed=False)

    execute_nodes([method(tree, "Tensor", "__index__"), method(tree, "Runtime", "_index"),
                   method(parent_tree, "Runtime", "_read_values"),
                   method(parent_tree, "Runtime", "_logical_chunks_locked")], namespace)
    Handle._live = namespace["_live"]
    Handle.__index__ = namespace["__index__"]
    Recorder._index = namespace["_index"]
    Recorder._read_values = namespace["_read_values"]
    Recorder._logical_chunks_locked = namespace["_logical_chunks_locked"]

    positives = [
        ("index-i64-scalar-zero", 2, (), 0, 0),
        ("index-i64-vector-negative", 2, (1,), -1, 0),
        ("index-i64-rank4-minimum", 2, (1, 1, 1, 1), -(1 << 63), 0),
        ("index-i64-offset-maximum", 2, (), (1 << 63) - 1, 2),
        ("index-bool-scalar-false", 1, (), False, 0),
        ("index-bool-rank2-true", 1, (1, 1), True, 1),
    ]
    for name, dtype, shape, value, offset in positives:
        owner = ScalarRecorder(scalar_dtype=dtype, scalar_shape=shape,
                               scalar_value=value, scalar_offset=offset)
        row = entered(report, name, owner)
        before = copy.deepcopy(owner.axis_fact)
        actual = operator.index(owner.axis)
        need(type(actual) is int and actual == int(value), "exact Python integer from fixed native logical bytes")
        need(exchange_calls(owner) == [[(98, owner.axis._handle, 0, 1)]]
             and owner.axis_reads == 2 and owner.axis_fact == before
             and not owner._errors and not owner._broken and owner.axis.close_count == 0
             and adoption_count(owner) == 0, "read-only scalar conversion keeps the original handle and metadata")
        passed(row, original_axis_metadata=before, exact_integer=actual, actual_native=False)

    rejected = [
        ("index-f32-rejected", 0, ()),
        ("index-f64-rejected", 4, ()),
        ("index-f16-rejected", 5, ()),
        ("index-bf16-rejected", 6, ()),
        ("index-empty-i64-rejected", 2, (0,)),
        ("index-two-i64-elements-rejected", 2, (2,)),
        ("index-two-bool-elements-rejected", 1, (2,)),
    ]
    for name, dtype, shape in rejected:
        owner = ScalarRecorder(scalar_dtype=dtype, scalar_shape=shape)
        row = entered(report, name, owner)
        error = expect(TypeError, lambda: operator.index(owner.axis))
        need(exchange_calls(owner) == [] and owner.axis_reads == 1
             and adoption_count(owner) == 0 and owner.axis.close_count == 0
             and not owner._errors, "invalid integer protocol refuses before public98 or allocation")
        passed(row, original_axis_metadata=copy.deepcopy(owner.axis_fact),
               complete_exception=dict(type=type(error).__name__, message=str(error)))

    for same_owner in (True, False):
        for action in (1, 2):
            axis_owner = ScalarRecorder(scalar_value=-1)
            data_owner = axis_owner if same_owner else Recorder((2, 3), (2,), output_strides=(1,))
            shared = []
            axis_owner._lock = OrderedSourceLock(axis_owner, shared, "argument")
            if not same_owner:
                data_owner._lock = OrderedSourceLock(data_owner, shared, "data")
            row = entered(report, "scalar-dim-" + ("same" if same_owner else "separate") + "-owner-action-" + str(action), data_owner)
            before = copy.deepcopy(axis_owner.axis_fact)
            result = data_owner._arg_reduce(data_owner.input, action, axis_owner.axis, False)
            expected = [(60017, 1, action, data_owner.input._handle, 1, (1 << 64) - 1, 0, 0)]
            commands = exchange_calls(data_owner)
            need(result is data_owner.result and expected in commands
                 and sum(row[0][0] == 60017 for row in commands) == 1
                 and adoption_count(data_owner) == 1 and axis_owner.axis_fact == before
                 and axis_owner.axis_reads == 2 and axis_owner.axis.close_count == 0,
                 "native scalar argument reaches the original exact negative-axis command once")
            if not same_owner:
                need(exchange_calls(axis_owner) == [[(98, axis_owner.axis._handle, 0, 1)]],
                     "separate Owner supplies only its own scalar read")
                need(shared == [("argument", "enter"), ("argument", "enter"),
                                ("argument", "exit"), ("argument", "exit"),
                                ("data", "enter"), ("data", "exit")],
                     "no two different Owner locks are held together")
            passed(row, original_axis_metadata=before, complete_argument_calls=axis_owner.calls,
                   complete_lock_order=shared, expected_complete_reduction=expected)

    invalid_dimensions = [
        ("scalar-dim-bool-refused", 1, ()),
        ("scalar-dim-vector-i64-refused", 2, (1,)),
        ("scalar-dim-empty-i64-refused", 2, (0,)),
        ("scalar-dim-floating-refused", 0, ()),
    ]
    for name, dtype, shape in invalid_dimensions:
        axis_owner = ScalarRecorder(scalar_dtype=dtype, scalar_shape=shape)
        data_owner = Recorder()
        row = entered(report, name, data_owner)
        error = expect(TypeError, lambda: data_owner._arg_reduce(data_owner.input, 1, axis_owner.axis))
        need(data_owner.calls == [] and exchange_calls(axis_owner) == []
             and axis_owner.axis_reads == 1 and axis_owner.axis.close_count == 0,
             "invalid Tensor dimension cannot enter data Owner or public98")
        passed(row, complete_argument_calls=axis_owner.calls,
               original_axis_metadata=copy.deepcopy(axis_owner.axis_fact),
               complete_exception=dict(type=type(error).__name__, message=str(error)))

    for runtime_closed in (False, True):
        owner = ScalarRecorder()
        owner.axis._closed = not runtime_closed
        owner.closed = owner._closed = runtime_closed
        row = entered(report, "index-closed-" + ("Owner" if runtime_closed else "handle"), owner)
        expect(RuntimeError, lambda: operator.index(owner.axis))
        need(owner.calls == [], "original live guard rejects before any read")
        passed(row)

    for label, bad in (("short", b""), ("long", b"\0" * 16)):
        owner = ScalarRecorder()
        owner.payload_override = bad
        row = entered(report, "index-" + label + "-logical-reply-refused", owner)
        expect(RuntimeError, lambda: operator.index(owner.axis))
        need(owner._broken and len(owner._errors) == 1 and owner.axis.close_count == 0
             and adoption_count(owner) == 0, "original public98 postcondition rejects malformed full reply")
        passed(row, complete_original_runtime_errors=copy.deepcopy(owner._errors))

    owner = ScalarRecorder()
    owner.changed_axis = dict(owner.axis_fact, version=12)
    row = entered(report, "index-complete-metadata-change-refused", owner)
    expect(RuntimeError, lambda: operator.index(owner.axis))
    need(owner._broken and len(owner._errors) == 1
         and owner._errors[0]["stage"] == "integer-index-source"
         and owner._errors[0]["native_mutation_committed"] is False
         and owner.axis.close_count == 0 and adoption_count(owner) == 0,
         "read-only argument cannot silently change its original Version")
    passed(row, complete_original_runtime_errors=copy.deepcopy(owner._errors))

    owner = ScalarRecorder()
    owner.logical_error = namespace["NativeError"](17, [98])
    row = entered(report, "index-original-native-query-error-propagates", owner)
    error = expect(namespace["NativeError"], lambda: operator.index(owner.axis))
    need(error is owner.logical_error and error.status == 17 and error.opcodes == (98,)
         and owner.axis.close_count == 0 and adoption_count(owner) == 0,
         "the original native query exception remains the primary error")
    passed(row, complete_original_exception=dict(type=type(error).__name__,
           message=str(error), status=error.status, opcodes=error.opcodes))

    owner = ScalarRecorder(scalar_value=1)
    row = entered(report, "actual-python-sequence-index-protocol", owner)
    need(["left", "selected", "right"][owner.axis] == "selected",
         "actual CPython subscript calls the exact candidate Tensor.__index__ method")
    need(exchange_calls(owner) == [[(98, owner.axis._handle, 0, 1)]]
         and owner.axis.close_count == 0 and adoption_count(owner) == 0, "no Tensor allocation during Python argument conversion")
    passed(row, explicit_fixed_protocol_fixture=True, native_execution_claimed=False)

def complete_method_bytes(raw, owner, name):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    selected = method(tree, owner, name)
    klass = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == owner)
    index = klass.body.index(selected)
    stop = selected.end_lineno
    if index + 1 < len(klass.body):
        following = klass.body[index + 1]
        stop = min([following.lineno] + [item.lineno for item in getattr(following, "decorator_list", [])]) - 1
    return "".join(lines[selected.lineno - 1:stop]).encode("utf-8")


def run_controlled_methods(I, read, report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated unoptimized CPython3.12")
    base_pin = I["parents"]["reductions_union"]["runtime"]
    candidate_pin = I["programs"]["runtime_candidate"]
    intermediate_pin = I["intermediate_runtime"]
    component_pin = I["scalar_index_component"]
    base, candidate, intermediate = read(base_pin), read(candidate_pin), read(intermediate_pin)
    component = json.loads(read(component_pin))
    integer_parent_pin = I["parents"]["composition_v2"]["runtime"]
    integer_candidate_pin = I["parents"]["integer_axis"]["runtime"]
    integer_component_pin = I["integer_axis_component"]
    integer_parent = read(integer_parent_pin)
    integer_candidate = read(integer_candidate_pin)
    integer_proof = json.loads(read(integer_component_pin))
    for key, pin, body in (("before", integer_parent_pin, integer_parent),
                           ("after", integer_candidate_pin, integer_candidate)):
        need({name:integer_proof[key][name] for name in ("path","blob_sha","bytes","sha256")} == pin
             and integer_proof[key]["complete_source"].encode("utf-8") == body,
             "whole current integer parser source endpoint")
    old_mean = complete_method_bytes(integer_parent, "Runtime", "_mean_dimensions")
    new_mean = complete_method_bytes(integer_candidate, "Runtime", "_mean_dimensions")
    need(old_mean != new_mean and integer_parent.count(old_mean) == 1
         and integer_parent.replace(old_mean, new_mean, 1) == integer_candidate
         and complete_method_bytes(candidate, "Runtime", "_mean_dimensions") == new_mean
         and candidate.count(new_mean) == 1,
         "exact single authored whole parser method; no scalar or global-F64 behavior rewrite")
    save_old_literal = "            original_Owner_source_unchanged=True, old_image_qualification_transferred=False,".encode("utf-8")
    save_new_literal = "            original_Owner_source_unchanged=False, old_image_qualification_transferred=False,\n            owner_successor_profile=getattr(self, \"_spec\", {}).get(\"profile\"),\n            owner_successor_source={\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\n            owner_successor_component={\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\n            owner_successor_complete_units={\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},".encode("utf-8")
    original_save = complete_method_bytes(base, "Runtime", "_save")
    candidate_save = complete_method_bytes(candidate, "Runtime", "_save")
    need(original_save.count(save_old_literal) == candidate_save.count(save_new_literal) == 1
         and original_save.replace(save_old_literal, save_new_literal, 1) == candidate_save
         and candidate_save.replace(save_new_literal, save_old_literal, 1) == original_save
         and candidate.count(candidate_save) == 1,
         "one exact terminal-provenance receipt literal, with complete method forward and inverse")
    receipt_neutral_candidate = candidate.replace(candidate_save, original_save, 1)
    structural_candidate = receipt_neutral_candidate.replace(new_mean, old_mean, 1)
    report["terminal_provenance_whole_method_inverse"] = dict(
        complete_original_method=identity(original_save), complete_candidate_method=identity(candidate_save),
        exact_old_literal=save_old_literal.decode("utf-8"), exact_new_literal=save_new_literal.decode("utf-8"),
        complete_final_candidate=identity(candidate), receipt_inverse_source=identity(receipt_neutral_candidate),
        final_actual_AST_still_used_for_all75_behavior_controls=True,
        actual_Owner_or_native_execution=False)
    report["integer_axis_whole_method_inverse"] = dict(parent=integer_parent_pin,
        parser_candidate=integer_candidate_pin, component=integer_component_pin,
        complete_old_method=identity(old_mean), complete_new_method=identity(new_mean),
        final_candidate=identity(candidate), structural_source_after_exact_parser_and_terminal_inverses=identity(structural_candidate),
        final_actual_AST_still_used_for_all75_behavior_controls=True,
        numerical_qualification_transferred=False)
    row = entered(report, "complete-source-identities-and-compilation")
    for pin, body in ((base_pin, base), (candidate_pin, candidate), (intermediate_pin, intermediate)):
        compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
    report["CPython_source_compiled"] = True
    passed(row, inputs=[base_pin, candidate_pin, intermediate_pin, component_pin],
           final_Runtime_source_used=True)

    row = entered(report, "three-scalar-insertions-and-complete-one-profile-loader-route")
    need(component["schema"] == "heptatorch.public4019-reductions-union.scalar-index-three-insertions.v1"
         and component["before"] == base_pin and component["after"] == intermediate_pin
         and component["parent_fixture"] == I["parents"]["reductions_union"]["fixture"]
         and component["parent_component"] == I["parents"]["reductions_union"]["component"]
         and component["scalar_source_parent"]["runtime"] == I["parents"]["scalar_index"]["runtime"]
         and len(component["edits"]) == 3, "complete fixed scalar insertion component")
    current = base
    for edit in component["edits"]:
        at, anchor, added = edit["offset_in_current_before_bytes"], edit["anchor"].encode(), edit["after"].encode()
        need(edit["kind"] == "insert" and edit["before"] == ""
             and type(at) is int and current.count(anchor) == 1
             and current[at:at + len(anchor)] == anchor,
             "exact whole three-insertion boundary")
        current = current[:at] + added + current[at:]
    need(current == intermediate, "complete parent plus three scalar insertions")
    for edit in reversed(component["edits"]):
        at, added = edit["offset_in_current_before_bytes"], edit["after"].encode()
        need(current[at:at + len(added)] == added, "complete scalar insertion inverse")
        current = current[:at] + current[at + len(added):]
    need(current == base and identity(current) == component["whole_parent_restored"],
         "complete public4019 reductions parent restored")
    parent_loader = complete_method_bytes(base, "Runtime", "_load")
    need(complete_method_bytes(intermediate, "Runtime", "_load") == parent_loader,
         "pure scalar intermediate preserves the complete parent loader")
    final_loader = complete_method_bytes(candidate, "Runtime", "_load")
    need(I["source_control_contract"]["loader_parent"] == "reductions_union",
         "one fixed complete reductions-union loader parent")
    loader_edits = I["source_control_contract"]["loader_literal_edits"]
    need(type(loader_edits) is list and len(loader_edits) > 0, "explicit final loader identity edits")
    current_loader = parent_loader
    for edit in loader_edits:
        old, new = edit["old"].encode(), edit["new"].encode()
        need(set(edit) == {"old", "new"} and old and new and old != new
             and current_loader.count(old) == 1, "unique complete final loader literal")
        current_loader = current_loader.replace(old, new, 1)
    need(current_loader == final_loader, "whole final loader forward")
    for edit in reversed(loader_edits):
        old, new = edit["old"].encode(), edit["new"].encode()
        need(current_loader.count(new) == 1, "unique complete loader inverse")
        current_loader = current_loader.replace(new, old, 1)
    need(current_loader == parent_loader and intermediate.count(parent_loader) == 1
         and intermediate.replace(parent_loader, final_loader, 1) == structural_candidate,
         "all final source outside the exact loader, three insertions, explicit parser and terminal receipt is unchanged")
    passed(row, complete_parent=base_pin, complete_intermediate=intermediate_pin,
           complete_final=candidate_pin, complete_inverse=identity(current),
           complete_parent_loader=identity(parent_loader), complete_final_loader=identity(final_loader),
           explicit_loader_edits=loader_edits, old_profile_fallback_added=False)

    row = entered(report, "all-existing-AST-and-original-helper-code-preserved")
    parent_tree, tree = ast.parse(base), ast.parse(candidate)
    restored = structural_candidate.replace(final_loader, parent_loader, 1)
    for edit in reversed(component["edits"]):
        at, added = edit["offset_in_current_before_bytes"], edit["after"].encode()
        need(restored[at:at + len(added)] == added, "whole final AST source inverse boundary")
        restored = restored[:at] + restored[at + len(added):]
    need(restored == base
         and ast.dump(ast.parse(restored), include_attributes=False) == ast.dump(parent_tree, include_attributes=False),
         "all complete parent Python AST restored")
    for pin in component["preserved_complete_parent_methods"]:
        if pin["owner"] == "Runtime" and pin["name"] == "_load":
            continue
        original = complete_method_bytes(base, pin["owner"], pin["name"])
        actual = complete_method_bytes(receipt_neutral_candidate, pin["owner"], pin["name"])
        if pin["owner"] == "Runtime" and pin["name"] == "_mean_dimensions":
            need(original == old_mean and actual == new_mean
                 and identity(original) == {key:pin[key] for key in ("blob_sha","bytes","sha256")},
                 "only the exact separately authored whole parser method changes")
        else:
            need(original == actual and identity(actual) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
                 "every other protected complete original method remains unchanged")
    lock_marker = b"        with self._lock:\n"
    before_arg = complete_method_bytes(base, "Runtime", "_arg_reduce")
    after_arg = complete_method_bytes(candidate, "Runtime", "_arg_reduce")
    before_lock, after_lock = before_arg[before_arg.index(lock_marker):], after_arg[after_arg.index(lock_marker):]
    locked = component["preserved_complete_locked_reduction"]
    need(before_lock == after_lock
         and identity(after_lock) == {key: locked[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole original3071-byte locked60017 transaction remains unchanged")
    runtime_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Runtime")
    need([node.name for node in runtime_class.body if isinstance(node, ast.FunctionDef)
          and (node.name == "_load" or node.name.startswith("_load_"))] == ["_load"],
         "one complete Runtime loader without an alternate old-profile branch")
    namespace = dict(math=math, os=os, operator=operator, struct=struct, Tensor=Handle)
    top_need = [node for node in parent_tree.body if isinstance(node, ast.FunctionDef) and node.name == "_need"]
    errors = [node for node in parent_tree.body if isinstance(node, ast.ClassDef) and node.name == "NativeError"]
    need(len(top_need) == len(errors) == 1, "whole original need and NativeError")
    execute_nodes([*top_need, *errors, method(parent_tree, "Tensor", "_live"),
                   method(parent_tree, "Runtime", "_postcondition"),
                   method(parent_tree, "Runtime", "_record_postcondition_failure"),
                   method(parent_tree, "Runtime", "_check_open"),
                   method(tree, "Tensor", "argmin"), method(tree, "Tensor", "argmax"),
                   method(tree, "Runtime", "_arg_reduce")], namespace)
    Recorder._arg_reduce = namespace["_arg_reduce"]
    Recorder._postcondition = namespace["_postcondition"]
    Recorder._record_postcondition_failure = namespace["_record_postcondition_failure"]
    Recorder._check_open = namespace["_check_open"]
    passed(row, complete_locked_transaction=identity(after_lock),
           selected_actual_methods=["Tensor._live", "Tensor.argmin", "Tensor.argmax",
                                    "Runtime._postcondition", "Runtime._record_postcondition_failure",
                                    "Runtime._check_open", "Runtime._arg_reduce"],
           original_exception_class="NativeError", final_Runtime_source_used=True)

    row = entered(report, "public-delegation-and-original-closed-handle-guard")
    class PublicFixture:
        _live = namespace["_live"]
        argmin = namespace["argmin"]
        argmax = namespace["argmax"]
    target_calls = []
    marker = object()
    def delegated(value, action, dim, keepdim):
        target_calls.append((value, action, dim, keepdim))
        return marker
    obj = PublicFixture()
    obj._closed = False
    obj._runtime = SimpleNamespace(closed=False, _arg_reduce=delegated)
    need(obj.argmin() is marker and obj.argmax(-1, True) is marker
         and target_calls == [(obj, 1, None, False), (obj, 2, -1, True)],
         "the actual public methods delegate exact actions/options")
    for runtime_closed in (False, True):
        obj._closed = not runtime_closed
        obj._runtime.closed = runtime_closed
        for name in ("argmin", "argmax"):
            expect(RuntimeError, lambda name=name: getattr(obj, name)())
    need(len(target_calls) == 2, "original closed guards refuse before any native delegation")
    passed(row, exact_actions=[1, 2], original_closed_guard_rejections=4)

    class IntSubclass(int):
        def __int__(self):
            raise RuntimeError("Python override must not replace the PyLong value")
    accepted = [
        ("f32-global-scalar", (), (), (), 0, 1, None, False, False, None, 0, 0),
        ("scalar-axis-minus1-kept", (), (), (), 4, 2, -1, True, True, None, 0, (1 << 64) - 1),
        ("i64-global-kept", (2, 3), (1, 1), (1, 1), 2, 1, None, True, False, None, 0, 0),
        ("f64-rank4-axis2", (2, 1, 2, 3), (2, 1, 3), (3, 3, 1), 4, 2, 2, False, True, None, 0, 2),
        ("f16-axis0-kept", (2, 3), (1, 3), (3, 1), 5, 1, 0, True, False, None, 0, 0),
        ("bf16-negative-axis", (2, 3), (2,), (1,), 6, 2, -1, False, False, None, 0, (1 << 64) - 1),
        ("empty-nonreduced-output", (0, 3), (0,), (1,), 0, 1, 1, False, False, None, 0, 1),
        ("rank4-empty-kept-output", (2, 0, 3, 1), (2, 0, 1, 1), (1, 1, 1, 1), 4, 2, 2, True, False, None, 0, 2),
        ("noncontiguous-offset-input", (2, 3), (3,), (1,), 0, 1, 0, False, False, (1, 2), 1, 0),
        ("zero-stride-input", (2, 2), (2, 1), (1, 1), 4, 2, 1, True, True, (0, 1), 0, 1),
        ("tracked-nonleaf-input-no-output-AD", (2, 3), (2,), (1,), 0, 2, 1, False, True, None, 0, 1),
        ("Python-int-subclass-underlying-value", (2, 3), (2,), (1,), 4, 1, IntSubclass(-1), False, False, None, 0, (1 << 64) - 1),
    ]
    for name, shape, out, strides, dtype, action, dim, keep, grad, source_strides, offset, word in accepted:
        recorder = Recorder(shape, out, dtype=dtype, output_strides=strides,
                            requires=grad, source_strides=source_strides, source_offset=offset)
        if name == "tracked-nonleaf-input-no-output-AD":
            recorder.before["is_leaf"] = False
        row = entered(report, name, recorder)
        before = copy.deepcopy(recorder.before)
        result = recorder._arg_reduce(recorder.input, action, dim, keep)
        expected = [(60017, 1, action, recorder.input._handle,
                     0 if dim is None else 1, word, int(keep), 0)]
        need(result is recorder.result and exchange_calls(recorder) == [expected]
             and adoption_count(recorder) == 1 and recorder.result.close_count == 0
             and recorder.input.close_count == 0 and recorder.source_reads == 2
             and recorder.before == before, "exact complete command/result/source protocol")
        need(not recorder._errors and not recorder._broken,
             "actual original postconditions accepted without changing the Runtime failure state")
        passed(row, expected_complete_command=expected)

    for name, dim, status, action in (
        ("native-axis-refusal-propagated", -(1 << 63), 2, 1),
        ("native-format-refusal-propagated", (1 << 63) - 1, 7, 2),
    ):
        recorder = Recorder()
        recorder.native_error = namespace["NativeError"](status, [60017])
        row = entered(report, name, recorder)
        error = expect(namespace["NativeError"],
                       lambda: recorder._arg_reduce(recorder.input, action, dim))
        need(error is recorder.native_error and error.status == status
             and error.opcodes == (60017,) and adoption_count(recorder) == 0
             and recorder.result.close_count == recorder.input.close_count == 0,
             "original native exception is not translated and no result is published or closed")
        need(exchange_calls(recorder) == [[(60017, 1, action, recorder.input._handle,
                                          1, dim & ((1 << 64) - 1), 0, 0)]],
             "signed64 boundary request remains exact")
        passed(row, complete_original_exception=dict(type=type(error).__name__,
                                                    status=error.status, opcodes=error.opcodes,
                                                    message=str(error)))

    class IndexOnly:
        def __index__(self):
            return 0
    invalid_args = [
        ("dim-bool-true", True, False, TypeError),
        ("dim-bool-false", False, False, TypeError),
        ("dim-float", 1.0, False, TypeError),
        ("dim-string", "1", False, TypeError),
        ("dim-tuple", (0,), False, TypeError),
        ("dim-list", [0], False, TypeError),
        ("dim-index-only-object", IndexOnly(), False, TypeError),
        ("dim-positive-int64-overflow", 1 << 63, False, ValueError),
        ("dim-negative-int64-overflow", -(1 << 63) - 1, False, ValueError),
        ("keepdim-integer", None, 1, TypeError),
        ("keepdim-none", None, None, TypeError),
    ]
    for name, dim, keep, kind in invalid_args:
        recorder = Recorder()
        row = entered(report, name, recorder)
        error = expect(kind, lambda: recorder._arg_reduce(recorder.input, 1, dim, keep))
        need(recorder.calls == [] and adoption_count(recorder) == 0,
             "argument refusal occurs before lock, metadata or transport side effects")
        passed(row, complete_exception=dict(type=type(error).__name__, message=str(error)))

    recorder = Recorder(dtype=1)
    row = entered(report, "bool-input-refused-without-native-command", recorder)
    for action in (1, 2):
        expect(NotImplementedError, lambda: recorder._arg_reduce(recorder.input, action))
    need(exchange_calls(recorder) == [] and adoption_count(recorder) == 0
         and recorder.input.close_count == recorder.result.close_count == 0,
         "both bool reductions refuse without command or handle mutation")
    passed(row)

    corruptions = [
        ("dtype_code", 0), ("dtype_width", 4), ("shape", (1,)), ("strides", (1,)),
        ("numel", 2), ("requires_grad", 1), ("is_leaf", False), ("storage_offset", 1),
        ("storage_numel", 2), ("version", 1),
        ("storage", 0x102000001), ("version_handle", 0x103000001),
    ]
    for field, value in corruptions:
        recorder = Recorder()
        recorder.result_fact[field] = value
        row = entered(report, "malformed-result-" + field, recorder)
        error = expect(RuntimeError, lambda: recorder._arg_reduce(recorder.input, 2))
        failures = recorder._errors
        need(len(failures) == 1 and failures[0]["stage"] == "arg-reduce-commit-metadata"
             and failures[0]["native_mutation_committed"] is True
             and failures[0]["postcondition_failed"] is True and failures[0]["rollback_claimed"] is False
             and recorder._broken is True and recorder.result.close_count == 1
             and recorder.result._closed is False and recorder.input.close_count == 0
             and any("runtime is closed or transport failed" in note
                     for note in getattr(error, "__notes__", [])),
             "original failure marks Runtime broken; one cleanup attempt is refused and fully retained")
        passed(row, complete_original_runtime_errors=copy.deepcopy(failures),
               complete_primary_notes=list(error.__notes__), native_handle_release_claimed=False)

    recorder = Recorder()
    row = entered(report, "out-of-range-axis-forged-success-rejected", recorder)
    error = expect(RuntimeError, lambda: recorder._arg_reduce(recorder.input, 1, 2))
    need(recorder.result.close_count == 1 and not recorder.result._closed
         and recorder._broken and len(recorder._errors) == 1
         and recorder._errors[0]["stage"] == "arg-reduce-commit-axis"
         and recorder._errors[0]["native_mutation_committed"] is True,
         "forged native success triggers the original broken Runtime boundary and exact cleanup attempt")
    passed(row, complete_original_runtime_errors=copy.deepcopy(recorder._errors),
           complete_primary_notes=list(error.__notes__), native_handle_release_claimed=False)

    recorder = Recorder()
    recorder.changed_source = dict(recorder.before, native_query="changed original complete metadata")
    row = entered(report, "source-whole-metadata-change-rejected", recorder)
    error = expect(RuntimeError, lambda: recorder._arg_reduce(recorder.input, 1))
    need(recorder.result.close_count == 1 and recorder.input.close_count == 0
         and recorder._broken and not recorder.result._closed and len(recorder._errors) == 1
         and recorder._errors[0]["stage"] == "arg-reduce-commit-source",
         "full original source fields and actual broken Runtime effect are preserved")
    passed(row, complete_original_runtime_errors=copy.deepcopy(recorder._errors),
           complete_primary_notes=list(error.__notes__), native_handle_release_claimed=False)

    recorder = Recorder()
    recorder.query_error = RuntimeError("fixed original metadata read failure")
    row = entered(report, "metadata-exception-preserved-with-result-cleanup", recorder)
    error = expect(RuntimeError, lambda: recorder._arg_reduce(recorder.input, 2))
    need(error is recorder.query_error and recorder.result.close_count == 1
         and recorder.result._closed and not recorder._broken
         and recorder.input.close_count == 0, "uncommitted fixture query exception permits the original open guard and cleanup call")
    passed(row, original_error=str(error))

    recorder = Recorder()
    recorder.query_error = RuntimeError("fixed original query failure")
    recorder.cleanup_error = RuntimeError("fixed close failure")
    row = entered(report, "primary-query-survives-independent-cleanup-exception", recorder)
    error = expect(RuntimeError, lambda: recorder._arg_reduce(recorder.input, 1))
    need(error is recorder.query_error and error is not recorder.cleanup_error
         and recorder.result.close_count == 1 and not recorder.result._closed
         and any("fixed close failure" in note for note in getattr(error, "__notes__", [])),
         "original query error remains primary and independent cleanup failure is fully retained")
    passed(row, complete_primary=dict(type=type(error).__name__, message=str(error),
                                     notes=list(getattr(error, "__notes__", []))))

    need(len(report["checks"]) == len({r["name"] for r in report["checks"]}) == ORIGINAL_CONTROLS
         and all(r["status"] == "PASS" for r in report["checks"]), "all46 exact SOURCE controls")
    run_scalar_index_controls(I, read, report, tree, parent_tree, namespace, component, candidate)
    need(len(report["checks"]) == len({r["name"] for r in report["checks"]}) == EXPECTED_CONTROLS
         and all(r["status"] == "PASS" for r in report["checks"]), "all75 exact SOURCE controls")
    report["original_source_groups_retained"] = ORIGINAL_CONTROLS
    report["new_scalar_index_source_groups"] = EXPECTED_CONTROLS - ORIGINAL_CONTROLS
    report["actual_selected_source_methods_executed"] = True
    report["original_runtime_helpers_preserved_verbatim"] = True
    report["status"] = "PASS_SOURCE_CONTROLS"


def run(I, read, output):
    output = Path(output).absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink(), "fresh complete controlled-source output")
    output.mkdir(exist_ok=False)
    report = dict(schema="heptatorch.public4019-reductions-union.scalar-behavior-source-controls.v1",
        status="FAIL", checks=[], CPython_source_compiled=False,
        actual_selected_source_methods_executed=False,
        original_runtime_helpers_preserved_verbatim=False,
        call_recorder_is_explicit_fixture=True, numerical_tensor_math_performed=False,
        final_Runtime_source_used=True, Runtime_instantiated=False,
        native_executed=False, HIA_compiler_executed=False, Torch_executed=False)
    primary = None
    try:
        run_controlled_methods(I, read, report)
    except BaseException as error:
        primary = error
        for row in report["checks"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["failure"] = dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc())
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with (output / "source-report.json").open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete original controlled-source report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(output / "source-report.json", identity(raw)) == raw,
         "whole original controlled-source report readback")
    if primary is not None:
        primary.complete_source_report = report
        raise primary
    need(report["status"] == "PASS_SOURCE_CONTROLS", "all complete controlled-source cases passed")
    return report
