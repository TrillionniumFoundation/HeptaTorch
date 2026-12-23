#!/usr/bin/env python3
"""Execute the bool-position mean parser repair on explicit nonnumeric transport facts."""
import argparse
import ast
import copy
import gc
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import threading
import traceback
import types
import weakref

SCHEMA = "heptatorch.public.f32-multi-axis-mean-integer.source-controls.v1"
SUCCESS = "PASS_MULTI_AXIS_MEAN_INTEGER_SOURCE_CONTROLS"
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
SOURCE_HANDLE = (1 << 32) | (1 << 24) | 1
SUM_HANDLE = (1 << 32) | (1 << 24) | 2
DIVISOR_HANDLE = (1 << 32) | (1 << 24) | 3
RESULT_HANDLE = (1 << 32) | (1 << 24) | 4
VIEW_HANDLE = (1 << 32) | (1 << 24) | 5


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def whole(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "canonical regular complete source: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in PHYSICAL),
             "complete source open identity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in PHYSICAL), "complete source physical identity")
    fact = dict(path=str(path), identity=identity(raw),
                physical={key: getattr(final, key) for key in PHYSICAL})
    if expected is not None:
        need(fact["identity"] == {key: expected[key] for key in ("bytes", "sha256", "blob_sha")},
             "complete source three identities: " + str(path))
    return raw, fact


def save(path, raw):
    path = Path(path)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path, identity(raw))
    need(saved == raw, "whole saved byte equality")
    return fact


def load_pin(root, pin):
    rel = PurePosixPath(pin["path"])
    need(not rel.is_absolute() and ".." not in rel.parts and "." not in rel.parts,
         "fixed relative repository input")
    return whole(root / pin["path"], pin)


def apply_edits(before, edits):
    raw = before
    for row in edits:
        old, new = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        offset = row["offset_in_current_before_bytes"]
        need(type(offset) is int and 0 <= offset <= len(raw)
             and raw[offset:offset + len(old)] == old, "exact sequential edit bytes")
        if not old:
            anchor = row["anchor"].encode("utf-8")
            need(raw.count(anchor) == 1 and raw[offset:offset + len(anchor)] == anchor,
                 "unique exact insertion anchor")
        else:
            need(raw.count(old) == 1, "one whole replacement source")
        raw = raw[:offset] + new + raw[offset + len(old):]
    return raw


def undo_edits(after, edits):
    raw = after
    for row in reversed(edits):
        old, new = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        offset = row["offset_in_current_after_bytes"]
        need(raw[offset:offset + len(new)] == new, "exact complete reverse edit")
        raw = raw[:offset] + old + raw[offset + len(new):]
    return raw


def actual_runtime(raw):
    """Compile complete source and complete original classes without package import."""
    tree = ast.parse(raw.decode("utf-8"), filename="<fixed-whole-tensors>")
    compile(tree, "<fixed-whole-tensors>", "exec", dont_inherit=True, optimize=0)
    names = ("NativeError", "Tensor", "Runtime", "_need", "_identity", "_queue_release")
    chosen = [node for node in tree.body
              if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names]
    need(len(chosen) == len(names) and {node.name for node in chosen} == set(names),
         "six complete original top-level definitions")
    namespace = dict(os=os, sys=sys, struct=struct, math=math, weakref=weakref,
                     threading=threading, Path=Path, hashlib=hashlib, _KEY=object())
    unit = ast.Module(body=copy.deepcopy(chosen), type_ignores=[])
    exec(compile(ast.fix_missing_locations(unit), "<complete-original-classes>",
                 "exec", dont_inherit=True, optimize=0), namespace)
    return namespace, tree


def actual_wire(raw):
    tree = ast.parse(raw.decode("utf-8"), filename="<fixed-whole-wire>")
    compile(tree, "<fixed-whole-wire>", "exec", dont_inherit=True, optimize=0)
    names = ("Payload", "reference", "packet", "parse", "tensor")
    chosen = [node for node in tree.body
              if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names]
    need(len(chosen) == len(names), "five complete original wire definitions")
    namespace = dict(struct=struct, MIB=1 << 20)
    exec(compile(ast.fix_missing_locations(ast.Module(body=copy.deepcopy(chosen), type_ignores=[])),
                 "<complete-original-wire>", "exec", dont_inherit=True, optimize=0), namespace)
    return types.SimpleNamespace(**{name: namespace[name] for name in names})


def response(records=(), status=0):
    if status:
        return struct.pack("<8s3Q", b"HTORSP03", 3, 0, status)
    raw = struct.pack("<8s3Q", b"HTORSP03", 3, len(records), 0)
    for opcode, value, payload in records:
        raw += struct.pack("<4Q", opcode, 0, value, len(payload)) + payload
    return raw


def good_records():
    return [(115, SUM_HANDLE, b""), (1, DIVISOR_HANDLE, b""),
            (2, RESULT_HANDLE, b""), (41, 1, b""), (41, 1, b"")]


def metadata(shape, tracked=False, storage=11, version_handle=21, code=0):
    return dict(dtype_code=code, dtype_width=4 if code == 0 else 8,
                shape=tuple(shape), strides=tuple(1 for _ in shape),
                numel=math.prod(shape), requires_grad=int(tracked), is_leaf=not tracked,
                storage_offset=0, version=0, storage=storage, version_handle=version_handle,
                complete_fixture_marker="explicit metadata, no tensor values")


class ControlledEvents:
    def __init__(self, evidence):
        self.evidence, self.rows = evidence, []
    def start(self, opcodes):
        row = dict(opcodes=list(opcodes), status="ENTERED")
        self.rows.append(row)
        self.evidence["event_starts"].append(copy.deepcopy(row))
        return row
    def finish(self, row):
        self.evidence["event_terminals"].append(copy.deepcopy(row))


class ControlledSession:
    def __init__(self, evidence, output):
        self.evidence, self.output, self.responses, self.frames = evidence, output, [], 0
        self.requests = []
    def exchange(self, request):
        self.frames += 1
        self.requests.append(request)
        attempt = dict(frame=self.frames, request=save(
            self.output / ("request-%03d.bin" % self.frames), request), status="ENTERED")
        self.evidence["exchanges"].append(attempt)
        need(self.responses, "an explicit fixed response is required; no native simulation")
        result = self.responses.pop(0)
        if isinstance(result, BaseException):
            attempt.update(status="EXPLICIT_TRANSPORT_EXCEPTION", exception=error_fact(result))
            raise result
        attempt["response"] = save(self.output / ("response-%03d.bin" % self.frames), result)
        attempt["status"] = "RETURNED_CONTROLLED_BYTES"
        return result


def error_fact(error):
    return dict(type=type(error).__name__, message=str(error),
                notes=list(getattr(error, "__notes__", [])),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def harness(namespace, wire, directory, shape=(2, 3), output_shape=(), tracked=False, code=0):
    directory.mkdir(exist_ok=False)
    RealRuntime = namespace["Runtime"]
    class RecordedRuntime(RealRuntime):
        def __init__(self):
            self._lock = threading.RLock()
            self._pid, self._closed, self._broken = os.getpid(), False, False
            self._errors, self._handles, self._pending = [], {}, []
            self._wire, self._journal = wire, directory
            self.evidence = dict(exchanges=[], event_starts=[], event_terminals=[],
                                 metadata_reads=[], close_attempts=[], saves=[])
            self._session = ControlledSession(self.evidence, directory)
            self._eventlog = ControlledEvents(self.evidence)
            self._save_failure_injection = None
            self.metadata_exceptions = {}
            self.source_reads = 0
            self.changed_source = None
            self.facts = {
                SOURCE_HANDLE: metadata(shape, tracked, 11, 21, code),
                RESULT_HANDLE: metadata(output_shape, tracked, 12, 22),
                VIEW_HANDLE: metadata((1,) * len(shape), tracked, 12, 22)}
            self.source = self._adopt_locked(dict(value=SOURCE_HANDLE, payload=b""))
        def _metadata_locked(self, value):
            self._require_tensor(value)
            if value._handle in self.metadata_exceptions:
                raise self.metadata_exceptions[value._handle]
            fact = self.facts[value._handle]
            if value is self.source:
                self.source_reads += 1
                if self.source_reads > 1 and self.changed_source is not None:
                    fact = self.changed_source
            self.evidence["metadata_reads"].append(
                dict(handle=value._handle, complete_fact=copy.deepcopy(fact)))
            return copy.deepcopy(fact)
        def _save(self, status):
            state = dict(status=status, closed=self._closed, broken=self._broken,
                         errors=copy.deepcopy(self._errors), handles=sorted(self._handles),
                         frames=self._session.frames,
                         complete_events=copy.deepcopy(self._eventlog.rows))
            index = len(self.evidence["saves"])
            fact = save(directory / ("state-%03d.json" % index), encode(state))
            self.evidence["saves"].append(dict(status=status, fact=fact))
            if self._save_failure_injection is not None and status.startswith("FAIL"):
                raise self._save_failure_injection
        def _close_tensor(self, value):
            self.evidence["close_attempts"].append(value._handle)
            return super()._close_tensor(value)
    return RecordedRuntime()


def fixed_frame(runtime, dimensions, keepdim, expected_divisor):
    request = runtime._session.requests[0]
    magic, count, size, reserved = struct.unpack_from("<8s3Q", request)
    need((magic, count, size, reserved) == (b"HTORCH03", 5, len(request), 0),
         "one complete original five-record frame")
    rows = [struct.unpack_from("<8Q", request, 32 + 64 * i) for i in range(5)]
    need(rows[0][:3] == (115, SOURCE_HANDLE, len(dimensions))
         and rows[0][4:] == (int(keepdim), 0, 0, 0), "original sum115 fields")
    if dimensions:
        payload = struct.pack("<" + str(len(dimensions)) + "q", *dimensions)
        need(request[rows[0][3]:rows[0][3] + len(payload)] == payload,
             "complete original signed-axis payload")
    else:
        need(rows[0][3] == 0, "empty axes use original all-dimensions sentinel")
    need(rows[1][:7] == (1, 0, 0, 0, 0, 0, 0), "original noAD scalar tensor command")
    need(request[rows[1][7]:rows[1][7] + 4] == struct.pack("<f", expected_divisor),
         "actual four-byte scalar count payload, including zero")
    need(rows[2] == (2, 4, 0xFE000001, 0xFE000002, 0, 0, 0, 0),
         "original Div and prior-record references")
    need(rows[3] == (41, 0xFE000001, 0, 0, 0, 0, 0, 0)
         and rows[4] == (41, 0xFE000002, 0, 0, 0, 0, 0, 0),
         "both temporary public references released in the same frame")
    return dict(header=[count, size, reserved], command_words=[list(row) for row in rows],
                complete_request_hex=request.hex(), expected_divisor=expected_divisor)


def detach_controlled(runtime):
    """End a fixture without claiming native Owner cleanup."""
    handles = []
    for handle, reference in list(runtime._handles.items()):
        value = reference()
        if value is not None:
            value._finalizer.detach()
        handles.append(handle)
    runtime._closed = True
    return dict(controlled_fixture_detached=True, handles_not_claimed_natively_released=handles)


def expect_error(function, kind, row):
    try:
        function()
    except BaseException as error:
        row["exception"] = error_fact(error)
        need(isinstance(error, kind), "exact declared error family")
        return error
    raise AssertionError("the original frontend accepted the explicit rejection control")


def assert_broken_postcondition(runtime, error, stage, result_registered=True):
    need(runtime._broken and runtime._errors
         and runtime._errors[-1]["stage"] == stage
         and runtime._errors[-1]["native_mutation_committed"] is True
         and runtime._errors[-1]["rollback_claimed"] is False,
         "original committed-postcondition broken runtime record")
    if result_registered:
        need(RESULT_HANDLE in runtime._handles
             and runtime.evidence["close_attempts"][-1] == RESULT_HANDLE,
             "original Tensor close attempted after commit")
        need(any("cleanup also failed" in note for note in getattr(error, "__notes__", [])),
             "broken-state cleanup failure stays attached to primary")
    need(len(runtime._session.requests) == 1,
         "broken original runtime sends no fake cleanup request")


VALID_CASES = [
    ("tuple-positive", (2, 3, 4), (0, 2), False, (3,), 8, False),
    ("list-negative-keep", (2, 3, 4), [-3, -1], True, (1, 3, 1), 8, True),
    ("tuple-reversed", (2, 3, 4), (2, 0), False, (3,), 8, True),
    ("empty-tuple-all", (2, 3), (), False, (), 6, True),
    ("empty-list-all-keep", (2, 3), [], True, (1, 1), 6, False),
    ("scalar-empty", (), (), False, (), 1, True),
    ("scalar-zero-axis", (), [0], True, (), 1, False),
    ("scalar-minus-one-axis", (), (-1,), False, (), 1, True),
    ("zero-reduction-count", (2, 0, 3), (0, 1), False, (3,), 0, True),
    ("zero-unreduced-extent", (0, 2, 3), [1, 2], False, (0,), 6, True),
    ("zero-all-keep", (0, 2), (), True, (1, 1), 0, False),
    ("rank4-selected", (2, 1, 3, 4), (-4, 2), False, (1, 4), 6, True),
    ("rank4-all-reversed", (2, 1, 3, 4), [3, 2, 1, 0], True, (1, 1, 1, 1), 24, True),
    ("single-axis-tuple", (2, 3), (1,), False, (2,), 3, False),
    ("tuple-later-bool", (2, 3), (0, True), False, (), 6, False),
    ("list-later-false-keep", (2, 3), [1, False], True, (1, 1), 6, True),
    ("rank3-later-bool", (2, 3, 2), (0, True), False, (2,), 6, True),
    ("rank4-two-later-bools-keep", (2, 1, 2, 3), [2, False, True], True, (1, 1, 1, 3), 4, True),
]
GROUP_NAMES = [
    "whole-inputs-and-complete-eight-edit-inverse",
    "complete-original-classes-and-wire-compiled",
    "all-other-original-methods-preserved",
    "None-and-int-original-route-regression",
    "old-tuple-list-refusal-new-admission",
    "fixed-upstream-integer-parser-position-evidence",
    "old-later-bool-refusal-new-admission",
] + ["fixed-wire:" + row[0] for row in VALID_CASES] + [
    "exact-argument-domain-before-transport",
    "non-F32-dtype-refusal-before-transport",
    "original-native-refusal-status-and-open-runtime",
    "invalid-native-accepted-axes-break-runtime",
    "created-temporary-handle-postconditions",
    "committed-temporary-release-postconditions",
    "result-metadata-postconditions",
    "complete-input-metadata-immutability",
    "original-protocol-rejections",
    "original-transport-exception-retention",
    "metadata-exception-original-close-succeeds",
    "metadata-primary-and-cleanup-exceptions-retained",
    "postcondition-primary-journal-and-close-notes",
    "original-closed-foreign-fork-handle-guards",
    "original-finalizer-queues-then-explicit-drain",
]


def run(args, report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and not sys.flags.optimize, "actual unoptimized CPython 3.12")
    root = Path(args.repository).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical repository")
    input_raw, input_fact = whole(Path(args.input))
    plan = json.loads(input_raw)
    need(plan["schema"] == "heptatorch.public.f32-multi-axis-mean-integer.source-input.v1"
         and plan["expected_check_names"] == GROUP_NAMES, "exact fixed SOURCE controls")
    output = Path(args.output).absolute()
    need(output.resolve(strict=True) == output, "canonical fresh output")
    raw = {}
    report["complete_inputs"] = {"input": input_fact}
    for role, pin in plan["inputs"].items():
        raw[role], report["complete_inputs"][role] = load_pin(root, pin)
    own_raw, report["complete_inputs"]["program"] = load_pin(root, plan["program"])
    need(Path(__file__).resolve(strict=True) == root / plan["program"]["path"],
         "the actual complete fixed source control program")
    compile(own_raw, str(__file__), "exec", dont_inherit=True, optimize=0)
    component, delta = json.loads(raw["component"]), json.loads(raw["delta"])
    parent_component = json.loads(raw["parent_component"])
    candidate_ns, candidate_tree = actual_runtime(raw["candidate"])
    parent_ns, parent_tree = actual_runtime(raw["parent"])
    canonical_ns, canonical_tree = actual_runtime(raw["canonical"])
    integer_parent_ns, integer_parent_tree = actual_runtime(raw["integer_parent"])
    wire = actual_wire(raw["wire"])
    report["CPython_source_compiled"] = True
    case_index = 0

    def check(name, function):
        nonlocal case_index
        need(name == GROUP_NAMES[case_index], "fixed complete check ordering")
        case_index += 1
        row = dict(name=name, status="ENTERED", observations=[])
        report["checks"].append(row)
        directory = output / ("check-%02d" % case_index)
        directory.mkdir(exist_ok=False)
        try:
            function(row, directory)
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["error"] = error_fact(error)
        row["complete_record"] = save(directory / "complete-check.json", encode(row))

    class Recorded:
        def __init__(self, row, directory, name, namespace=candidate_ns, **kwargs):
            self.row, self.directory, self.name, self.namespace, self.kwargs = (
                row, directory, name, namespace, kwargs)
        def __enter__(self):
            self.runtime = harness(self.namespace, wire, self.directory / self.name, **self.kwargs)
            self.value = dict(name=self.name, evidence=self.runtime.evidence, status="ENTERED")
            self.row["observations"].append(self.value)
            return self.runtime, self.value
        def __exit__(self, kind, error, trace):
            self.value["status"] = "PASS" if error is None else "FAIL"
            if error is not None:
                self.value["error"] = error_fact(error)
            self.value["final_controlled_state"] = dict(
                broken=self.runtime._broken, closed=self.runtime._closed,
                errors=copy.deepcopy(self.runtime._errors), handles=sorted(self.runtime._handles),
                pending=list(self.runtime._pending), remaining_response_fixtures=len(self.runtime._session.responses))
            self.value["fixture_teardown"] = detach_controlled(self.runtime)
            return False

    def whole_proof(row, directory):
        integer_component = json.loads(raw["integer_parent_component"])
        integer_delta = json.loads(raw["integer_parent_delta"])
        need(component["canonical_before"] == plan["inputs"]["canonical"]
             and component["base_mean_candidate"] == plan["inputs"]["parent"]
             and component["candidate_after"] == plan["inputs"]["candidate"]
             and component["mean_component"] == plan["inputs"]["parent_component"]
             and component["multi_axis_delta"] == plan["inputs"]["delta"]
             and component["integer_parent"] == plan["inputs"]["integer_parent"]
             and component["integer_parent_component"] == plan["inputs"]["integer_parent_component"]
             and component["integer_parent_delta"] == plan["inputs"]["integer_parent_delta"],
             "all complete component inputs joined")
        need(len(component["edits"]) == 8 and len(delta["edits"]) == 4
             and component["edits"][:4] == parent_component["edits"]
             and component["edits"][:7] == integer_component["edits"]
             and component["edits"][4:] == delta["edits"]
             and delta["edits"][:3] == integer_delta["edits"],
             "old complete seven edits plus the single fixed parser replacement")
        need(apply_edits(raw["canonical"], component["edits"]) == raw["candidate"]
             and undo_edits(raw["candidate"], component["edits"]) == raw["canonical"],
             "complete canonical forward and inverse")
        need(apply_edits(raw["parent"], delta["edits"]) == raw["candidate"]
             and undo_edits(raw["candidate"], delta["edits"]) == raw["parent"]
             and delta["complete_before_utf8"].encode() == raw["parent"]
             and delta["complete_after_utf8"].encode() == raw["candidate"],
             "complete original mean parent forward and inverse")
        need(apply_edits(raw["canonical"], integer_component["edits"]) == raw["integer_parent"]
             and undo_edits(raw["integer_parent"], integer_component["edits"]) == raw["canonical"]
             and apply_edits(raw["integer_parent"], component["edits"][7:]) == raw["candidate"]
             and undo_edits(raw["candidate"], component["edits"][7:]) == raw["integer_parent"],
             "whole previous multi-axis candidate and single-edit inverse")
        need(component["scope"]["scalar_bool_rejection_preserved"] is True
             and component["scope"]["leading_bool_rejection_preserved"] is True
             and component["scope"]["integer_subclasses_and_custom_index_protocol_not_newly_admitted"] is True,
             "finite parser repair leaves broader protocol qualification separate")
        row["observations"].append(dict(canonical=identity(raw["canonical"]),
            parent=identity(raw["parent"]), integer_parent=identity(raw["integer_parent"]),
            candidate=identity(raw["candidate"]), cumulative_edits=8,
            new_edits_after_mean=4, new_edits_after_multi_axis=1))
    check("whole-inputs-and-complete-eight-edit-inverse", whole_proof)

    def complete_classes(row, directory):
        need(candidate_ns["Runtime"]._exchange_locked.__code__.co_name == "_exchange_locked"
             and candidate_ns["Tensor"].close.__code__.co_name == "close",
             "original complete methods are present")
        row["observations"].append(dict(
            runtime_class_entirely_compiled=True, tensor_class_entirely_compiled=True,
            replaced_runtime_seams=["__init__", "_metadata_locked", "_save", "_close_tensor"],
            close_wrapper_calls_original_super=True, original_exchange_and_release=True,
            complete_wire_functions=["Payload", "reference", "packet", "parse", "tensor"],
            original_Owner_instantiated=False))
    check("complete-original-classes-and-wire-compiled", complete_classes)

    def method_preservation(row, directory):
        def members(tree, name):
            cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == name)
            return {node.name: node for node in cls.body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        total = 0
        for name in ("Tensor", "Runtime"):
            before, after = members(parent_tree, name), members(candidate_tree, name)
            ignored = {"mean"} if name == "Tensor" else {"_mean", "_mean_dimensions"}
            need(set(after) - set(before) == ({"_mean_dimensions"} if name == "Runtime" else set()),
                 "one explicit new helper")
            for method, node in before.items():
                if method not in ignored:
                    need(ast.dump(node, include_attributes=False)
                         == ast.dump(after[method], include_attributes=False),
                         "complete unchanged original method " + name + "." + method)
                    total += 1
        row["observations"].append(dict(complete_unchanged_methods=total))
    check("all-other-original-methods-preserved", method_preservation)


    def old_routes(row, directory):
        entries = [
            ("None", (2, 3), None, False, (), [(4, RESULT_HANDLE, b"")]),
            ("None-keep", (2, 3), None, True, (), [(4, RESULT_HANDLE, b"")]),
            ("int", (2, 3), 1, False, (2,), [(20, RESULT_HANDLE, b"")]),
            ("negative-int-keep", (2, 3), -1, True, (2, 1), [(20, RESULT_HANDLE, b"")]),
            ("scalar-zero", (), 0, False, (), [(20, RESULT_HANDLE, b"")]),
            ("scalar-None", (), None, True, (), [(4, RESULT_HANDLE, b"")])]
        for name, shape, axis, keep, result_shape, records in entries:
            outcomes = []
            for version, namespace in (("parent", parent_ns), ("candidate", candidate_ns)):
                with Recorded(row, directory, name + "-" + version, namespace=namespace,
                              shape=shape, output_shape=result_shape, tracked=True) as (rt, item):
                    rt._session.responses = [response(records)]
                    if axis is None and keep and shape:
                        rt._session.responses.extend([response([(17, VIEW_HANDLE, b"")]),
                                                      response([(41, 1, b"")])])
                    result = rt.source.mean(axis, keepdim=keep)
                    outcomes.append(dict(requests=[value.hex() for value in rt._session.requests],
                        result=copy.deepcopy(rt.facts[result._handle]),
                        handles=sorted(rt._handles), broken=rt._broken))
                    item["observed"] = outcomes[-1]
                    need(not rt._session.responses, "all declared original route replies consumed")
            need(outcomes[0] == outcomes[1], "candidate executes complete old route identically")
    check("None-and-int-original-route-regression", old_routes)

    def migrated_domain(row, directory):
        for name, axes in (("tuple", (0, 1)), ("list", [0, 1])):
            with Recorded(row, directory, name + "-parent", namespace=parent_ns) as (rt, item):
                expect_error(lambda: rt.source.mean(axes), NotImplementedError, item)
                need(not rt._session.requests, "historical tuple/list refusal remains original")
            with Recorded(row, directory, name + "-candidate") as (rt, item):
                rt._session.responses = [response(good_records())]
                result = rt.source.mean(axes)
                item["wire"] = fixed_frame(rt, tuple(axes), False, 6)
                need(result._handle == RESULT_HANDLE and not rt._broken,
                     "new explicitly versioned admission")
        row["historical_verdicts_rewritten"] = False
    check("old-tuple-list-refusal-new-admission", migrated_domain)

    def upstream_position(row, directory):
        cpp = raw["upstream_python_arg_parser_cpp"].decode("utf-8")
        header = raw["upstream_python_arg_parser_h"].decode("utf-8")
        numbers = raw["upstream_python_numbers_h"].decode("utf-8")
        utils = raw["upstream_utils_cpp"].decode("utf-8")
        need("if (idx == 0) {" in cpp and "if (is_int_or_symint(item_ptr)) {" in cpp,
             "fixed parser checks the first tuple/list element")
        need("bool THPUtils_checkIndex(PyObject* obj) {\n  if (PyBool_Check(obj)) {\n    return false;" in utils,
             "fixed first-element integer check rejects bool")
        need("res[idx] = THPUtils_unpackIndex(obj);" in header
             and "PyNumber_Index(obj)" in numbers,
             "fixed conversion subsequently applies the integer-index protocol")
        for source in component["fixed_upstream_sources"]:
            pin = source["whole_copy"]
            need(source["commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                 and any(pin == value for value in plan["inputs"].values()),
                 "every whole fixed upstream source is bound")
        row["observations"].append(dict(
            fixed_source_commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
            first_bool_rejected=True, later_bool_converts_to_integer=True,
            cpp_source_executed=False, actual_Torch=False,
            broader_index_protocol_newly_admitted=False))
    check("fixed-upstream-integer-parser-position-evidence", upstream_position)

    def migrated_later_bool(row, directory):
        for name, axes, normalized in (("tuple", (0, True), (0, 1)),
                                        ("list", [1, False], (1, 0))):
            with Recorded(row, directory, name + "-parent",
                          namespace=integer_parent_ns) as (rt, item):
                expect_error(lambda: rt.source.mean(axes), TypeError, item)
                need(not rt._session.requests and not rt._broken,
                     "the complete old candidate retains its historical bool refusal")
            with Recorded(row, directory, name + "-candidate") as (rt, item):
                rt._session.responses = [response(good_records())]
                result = rt.source.mean(axes)
                item["wire"] = fixed_frame(rt, normalized, False, 6)
                need(result._handle == RESULT_HANDLE and not rt._broken,
                     "new later-bool admission uses the original native frame")
        row["historical_verdicts_rewritten"] = False
    check("old-later-bool-refusal-new-admission", migrated_later_bool)

    for name, shape, axes, keep, out_shape, divisor, tracked in VALID_CASES:
        def positive(row, directory, shape=shape, axes=axes, keep=keep,
                     out_shape=out_shape, divisor=divisor, tracked=tracked):
            with Recorded(row, directory, "fixed", shape=shape, output_shape=out_shape,
                          tracked=tracked) as (rt, item):
                rt._session.responses = [response(good_records())]
                result = rt.source.mean(axes, keepdim=keep)
                item["wire"] = fixed_frame(rt, tuple(axes), keep, divisor)
                need(result._handle == RESULT_HANDLE
                     and sorted(rt._handles) == [SOURCE_HANDLE, RESULT_HANDLE]
                     and not rt._broken and not rt._errors, "only final public result adopted")
                need(rt.facts[result._handle]["shape"] == out_shape, "manual geometry fixture")
                rt._session.responses.append(response([(41, 1, b"")]))
                result.close()
                need(result._closed and RESULT_HANDLE not in rt._handles,
                     "original Tensor close and release on controlled reply")
        check("fixed-wire:" + name, positive)

    def arguments(row, directory):
        class IntegerSubclass(int):
            pass
        cases = [
            ("keep-int", (0,), 1, TypeError),
            ("keep-none", (0,), None, TypeError),
            ("dimension-bool", True, False, TypeError),
            ("dimension-string", "0", False, TypeError),
            ("dimension-int-subclass", IntegerSubclass(0), False, TypeError),
            ("axis-bool", (True,), False, TypeError),
            ("first-bool", (True, 0), False, TypeError),
            ("first-false-list", [False, 1], False, TypeError),
            ("first-bool-duplicate", (True, 1), False, TypeError),
            ("axis-int-subclass", [IntegerSubclass(0)], False, TypeError),
            ("axis-float", [0.0], False, TypeError),
            ("too-many", (0, 1, 2, 3, 4), False, ValueError),
            ("high-int64", [1 << 63], False, ValueError),
            ("low-int64", [-(1 << 63) - 1], False, ValueError)]
        for name, axes, keep, expected in cases:
            with Recorded(row, directory, name) as (rt, item):
                expect_error(lambda: rt.source.mean(axes, keepdim=keep), expected, item)
                need(not rt._session.requests and not rt._broken and not rt._errors,
                     "argument rejection before original transport")
    check("exact-argument-domain-before-transport", arguments)

    def dtype_errors(row, directory):
        for code in (4, 5, 6):
            with Recorded(row, directory, "dtype-%d" % code, code=code) as (rt, item):
                expect_error(lambda: rt.source.mean((0, 1)), NotImplementedError, item)
                need(not rt._session.requests and not rt._broken, "declared F32-only domain")
    check("non-F32-dtype-refusal-before-transport", dtype_errors)

    refused = [("high-axis", (2, 3), (2,), 2),
               ("low-axis", (2, 3), (-3,), 2),
               ("duplicate", (2, 3), (0, 0), 7),
               ("scalar-duplicate", (), (0, -1), 7),
               ("later-bool-duplicate", (2, 3), (1, True), 7),
               ("later-false-duplicate", (2, 3), (0, False), 7)]
    def native_refusals(row, directory):
        for name, shape, axes, status in refused:
            with Recorded(row, directory, name, shape=shape) as (rt, item):
                rt._session.responses = [response(status=status)]
                error = expect_error(lambda: rt.source.mean(axes), candidate_ns["NativeError"], item)
                need(error.status == status and error.opcodes == (115, 1, 2, 41, 41)
                     and not rt._broken and not rt._errors
                     and sorted(rt._handles) == [SOURCE_HANDLE], "original native refusal behavior")
                item["wire"] = fixed_frame(rt, axes, False, 1)
                need(rt.evidence["event_terminals"][-1]["status"] == "NATIVE_REFUSAL",
                     "original complete refusal terminal")
    check("original-native-refusal-status-and-open-runtime", native_refusals)

    def invalid_accepted(row, directory):
        for name, shape, axes, status in refused:
            with Recorded(row, directory, name, shape=shape) as (rt, item):
                rt._session.responses = [response(good_records())]
                error = expect_error(lambda: rt.source.mean(axes), RuntimeError, item)
                assert_broken_postcondition(rt, error, "mean-dimensions-commit-axes")
    check("invalid-native-accepted-axes-break-runtime", invalid_accepted)

    def bad_handles(row, directory):
        modifications = [
            ("zero-sum", 0, 0, b""), ("bad-scalar-capability", 1, 3, b""),
            ("sum-payload", 0, SUM_HANDLE, b"x"),
            ("same-temporary", 1, SUM_HANDLE, b""),
            ("source-as-sum", 0, SOURCE_HANDLE, b""),
            ("scalar-payload", 1, DIVISOR_HANDLE, b"x")]
        for name, ordinal, handle, payload in modifications:
            with Recorded(row, directory, name) as (rt, item):
                records = good_records()
                records[ordinal] = (records[ordinal][0], handle, payload)
                rt._session.responses = [response(records)]
                error = expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
                assert_broken_postcondition(rt, error, "mean-dimensions-commit-handles")
    check("created-temporary-handle-postconditions", bad_handles)

    def bad_releases(row, directory):
        for name, ordinal, value, payload in [
                ("sum-count", 3, 0, b""), ("scalar-count", 4, 0, b""),
                ("sum-payload", 3, 1, b"x"), ("scalar-payload", 4, 1, b"x")]:
            with Recorded(row, directory, name) as (rt, item):
                records = good_records()
                records[ordinal] = (41, value, payload)
                rt._session.responses = [response(records)]
                error = expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
                assert_broken_postcondition(rt, error, "mean-dimensions-commit-temporaries")
    check("committed-temporary-release-postconditions", bad_releases)


    def bad_metadata(row, directory):
        patches = [("dtype_code", 4), ("dtype_width", 8), ("shape", (3,)),
                   ("numel", 7), ("requires_grad", 0), ("is_leaf", True),
                   ("storage_offset", 1), ("version", 1), ("storage", 11),
                   ("version_handle", 21)]
        for key, value in patches:
            with Recorded(row, directory, key, output_shape=(2,), tracked=True) as (rt, item):
                rt.facts[RESULT_HANDLE][key] = value
                rt._session.responses = [response(good_records())]
                error = expect_error(lambda: rt.source.mean((1,)), RuntimeError, item)
                assert_broken_postcondition(rt, error, "mean-dimensions-commit-metadata")
    check("result-metadata-postconditions", bad_metadata)

    def changed_source(row, directory):
        for name, key, value in [("version", "version", 1),
                                 ("extra-field", "complete_fixture_marker", "different")]:
            with Recorded(row, directory, name) as (rt, item):
                rt.changed_source = dict(rt.facts[SOURCE_HANDLE])
                rt.changed_source[key] = value
                rt._session.responses = [response(good_records())]
                error = expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
                assert_broken_postcondition(rt, error, "mean-dimensions-commit-source")
    check("complete-input-metadata-immutability", changed_source)

    def protocol_errors(row, directory):
        records = good_records()
        wrong_opcode = list(records)
        wrong_opcode[2] = (7, RESULT_HANDLE, b"")
        values = [("missing-record", response(records[:-1])),
                  ("wrong-opcode", response(wrong_opcode)),
                  ("trailing-byte", response(records) + b"x"),
                  ("bad-magic", b"X" + response(records)[1:])]
        for name, raw_response in values:
            with Recorded(row, directory, name) as (rt, item):
                rt._session.responses = [raw_response]
                expect_error(lambda: rt.source.mean((0, 1)), Exception, item)
                need(rt._broken and rt._errors[-1]["stage"] == "request"
                     and sorted(rt._handles) == [SOURCE_HANDLE]
                     and not rt.evidence["close_attempts"], "original transport refusal precedes adoption")
                need(rt.evidence["event_terminals"][-1]["status"] == "TRANSPORT_OR_PROTOCOL_FAILURE",
                     "complete original protocol-failure terminal")
    check("original-protocol-rejections", protocol_errors)

    def transport_error(row, directory):
        with Recorded(row, directory, "transport") as (rt, item):
            primary = OSError("explicit SOURCE transport boundary")
            rt._session.responses = [primary]
            error = expect_error(lambda: rt.source.mean((0, 1)), OSError, item)
            need(error is primary and rt._broken and rt._errors[-1]["stage"] == "request",
                 "original transport primary retained")
    check("original-transport-exception-retention", transport_error)

    def metadata_close(row, directory):
        with Recorded(row, directory, "metadata") as (rt, item):
            primary = RuntimeError("explicit metadata reader boundary")
            rt.metadata_exceptions[RESULT_HANDLE] = primary
            rt._session.responses = [response(good_records()), response([(41, 1, b"")])]
            error = expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
            need(error is primary and not rt._broken and not rt._errors
                 and RESULT_HANDLE not in rt._handles
                 and rt.evidence["close_attempts"] == [RESULT_HANDLE]
                 and len(rt._session.requests) == 2, "original cleanup succeeds only on successful release")
    check("metadata-exception-original-close-succeeds", metadata_close)

    def cleanup_failure(row, directory):
        with Recorded(row, directory, "cleanup") as (rt, item):
            primary = RuntimeError("explicit primary metadata exception")
            cleanup = OSError("explicit cleanup transport exception")
            rt.metadata_exceptions[RESULT_HANDLE] = primary
            rt._session.responses = [response(good_records()), cleanup]
            error = expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
            need(error is primary and rt._broken and RESULT_HANDLE in rt._handles
                 and any("explicit cleanup transport exception" in note
                         for note in getattr(error, "__notes__", [])),
                 "primary not replaced by actual original cleanup failure")
    check("metadata-primary-and-cleanup-exceptions-retained", cleanup_failure)

    def journal_and_close(row, directory):
        with Recorded(row, directory, "journal") as (rt, item):
            rt.facts[RESULT_HANDLE]["version"] = 1
            rt._save_failure_injection = OSError("explicit SOURCE journal sink")
            rt._session.responses = [response(good_records())]
            error = expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
            assert_broken_postcondition(rt, error, "mean-dimensions-commit-metadata")
            notes = getattr(error, "__notes__", [])
            need(any("request journal checkpoint also failed" in note for note in notes)
                 and any("mean result cleanup also failed" in note for note in notes),
                 "both original journal and close notes retained")
    check("postcondition-primary-journal-and-close-notes", journal_and_close)

    def guards(row, directory):
        for mode in ("closed", "foreign", "fork", "unregistered"):
            with Recorded(row, directory, mode) as (rt, item):
                if mode == "closed":
                    rt._session.responses = [response([(41, 1, b"")])]
                    rt.source.close()
                elif mode == "fork":
                    rt._pid = -1
                elif mode == "unregistered":
                    rt._handles.pop(SOURCE_HANDLE)
                before_frames = len(rt._session.requests)
                if mode == "foreign":
                    with Recorded(row, directory, "other-owner") as (other, other_item):
                        expect_error(lambda: rt._mean(other.source, dim=(0, 1)), ValueError, item)
                else:
                    expect_error(lambda: rt.source.mean((0, 1)), RuntimeError, item)
                need(len(rt._session.requests) == before_frames, "original lifetime guard before request")
    check("original-closed-foreign-fork-handle-guards", guards)

    def original_finalizer(row, directory):
        with Recorded(row, directory, "gc") as (rt, item):
            rt._session.responses = [response(good_records())]
            result = rt.source.mean((0, 1))
            weak = weakref.ref(result)
            del result
            gc.collect()
            need(weak() is None and rt._pending == [RESULT_HANDLE]
                 and len(rt._session.requests) == 1, "original GC queues without I/O")
            rt._session.responses = [response([(41, 1, b"")])]
            with rt._lock:
                rt._drain_locked()
            need(not rt._pending and RESULT_HANDLE not in rt._handles
                 and len(rt._session.requests) == 2, "original explicit drain performs release")
    check("original-finalizer-queues-then-explicit-drain", original_finalizer)

    need(case_index == len(GROUP_NAMES)
         and [row["name"] for row in report["checks"]] == GROUP_NAMES,
         "all fixed SOURCE controls attempted")
    report["complete_checks"] = len(report["checks"])
    report["passed_checks"] = sum(row["status"] == "PASS" for row in report["checks"])
    need(report["passed_checks"] == report["complete_checks"], "every fixed SOURCE group passes")
    for role, pin in plan["inputs"].items():
        again, fact = load_pin(root, pin)
        need(again == raw[role] and fact == report["complete_inputs"][role],
             "complete physical original source remains unchanged")
    report["status"] = SUCCESS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema=SCHEMA, status="FAIL", checks=[],
                  CPython_source_compiled=False, call_recorder_is_explicit_fixture=True,
                  original_Tensor_and_Runtime_methods_executed=False,
                  original_wire_packet_and_reply_parser_executed=False,
                  native_Owner_instantiated=False, actual_network=False,
                  numerical_tensor_math_performed=False, native_executed=False,
                  HIA_compiler_executed=False, Torch_executed=False,
                  cleanup_success_not_inferred_from_attempt=True)
    try:
        run(args, report)
    except BaseException as error:
        for row in report["checks"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["error"] = error_fact(error)
    report["complete_checks"] = len(report["checks"])
    report["passed_checks"] = sum(row["status"] == "PASS" for row in report["checks"])
    recorded = [item for row in report["checks"] for item in row.get("observations", [])
                if "evidence" in item]
    report["original_Tensor_and_Runtime_methods_executed"] = bool(recorded)
    report["original_wire_packet_and_reply_parser_executed"] = any(
        item["evidence"]["event_terminals"] for item in recorded)
    saved = save(output / "source-report.json", encode(report))
    print(json.dumps(dict(status=report["status"], complete_checks=report["complete_checks"],
                          passed_checks=report["passed_checks"], report=saved),
                     sort_keys=True), flush=True)
    return 0 if report["status"] == SUCCESS else 1


if __name__ == "__main__":
    raise SystemExit(main())
