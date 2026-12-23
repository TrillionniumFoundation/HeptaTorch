#!/usr/bin/env python3
"""Verify the held current Runtime method merge using explicit nonnumeric transport facts."""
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

SCHEMA = "heptatorch.public4019.integer-axis-semantic-merge.source-controls.v1"
SUCCESS = "PASS_CURRENT_INTEGER_AXIS_MERGE_SOURCE_CONTROLS_ONLY"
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


ORIGINAL_GROUP_NAMES = tuple(GROUP_NAMES)
MERGE_GROUPS = ["current-one-method-merge-identity-and-complete-classes","current-F64-global-Tensor-and-functional-route","current-F64-parser-and-dtype-boundaries","old-F64-later-bool-refusal-current-parser-only-change","current-source-admission-rejects-mutated-parents-and-candidate"]
GROUP_NAMES = GROUP_NAMES[:3] + MERGE_GROUPS[:1] + GROUP_NAMES[3:] + MERGE_GROUPS[1:]
MERGE_FIXED = json.loads(r'''{"current_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/candidate-tensors.py","blob_sha":"72069fe4a6b1f9e4e392382ee1c0d84294d3811c","bytes":148723,"sha256":"e2e227c36618a34e4f7d1ceac8d9544b3cba3337b21afcae51c2a3ef471d08d5"},"current_candidate":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-semantic-merge-v1/candidate-tensors.held.py","blob_sha":"01fac3fbfe7b377d728d27d834c80759faa73e5d","bytes":148889,"sha256":"25aa0d897cc0c3005f1ca1fff613d7f02bb13015c1262143a5765a19207ab441"},"current_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-semantic-merge-v1/complete-single-method-derivation.json","blob_sha":"46d2b9b34ccf8c4d08ffc04498a672913a0b49f8","bytes":327021,"sha256":"7714837d0b427bc46b29c81c935a3ef02544585afbee2ef1f6ce499c62766bc8"},"original_source_checker":{"path":"continuation/public_tensor_f32_multi_axis_mean_integer_v1/frontend-v1/check_source.py","blob_sha":"cd68da34c651f76454046f1e293f867387e32187","bytes":46912,"sha256":"c48ca23b1fc77bef38dc68ea242fcd5a447b98da145ffd39bf285b2e24a40800"},"original_source_input":{"path":"continuation/public_tensor_f32_multi_axis_mean_integer_v1/frontend-v1/source-input.json","blob_sha":"ecc4ba08eccae710c78d20024a0005958560c4cc","bytes":7138,"sha256":"7e56a66f52beef9aa1cfda6650c70b19529bc5d077d621a3b48cdcc5e0f522e4"}}''')


def pin_identity(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def definition_source(raw, node):
    lines = raw.decode("utf-8").splitlines(keepends=True)
    return "".join(lines[node.lineno - 1:node.end_lineno]).encode("utf-8")


def whole_method(raw, class_name, method_name):
    tree = ast.parse(raw.decode("utf-8"))
    classes = [node for node in tree.body
               if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(classes) == 1, "one exact complete class " + class_name)
    owner = classes[0]
    matches = [node for node in owner.body
               if isinstance(node, ast.FunctionDef) and node.name == method_name]
    need(len(matches) == 1, "one complete method " + class_name + "." + method_name)
    node = matches[0]
    lines = raw.decode("utf-8").splitlines(keepends=True)
    start = node.lineno - 1
    return "".join(lines[start:node.end_lineno]).encode("utf-8"), len("".join(lines[:start]).encode("utf-8"))


def verify_original_source_derivation(plan, raw, own_raw):
    historical = json.loads(raw["original_source_input"])
    need(historical["program"] == MERGE_FIXED["original_source_checker"]
         and historical["schema"] == "heptatorch.public.f32-multi-axis-mean-integer.source-input.v1"
         and historical["expected_check_names"] == list(ORIGINAL_GROUP_NAMES),
         "the complete original40 integer-axis SOURCE plan remains distinct")
    expected_roles = set(historical["inputs"]) | set(MERGE_FIXED) | {"program_derivation"}
    need(set(plan["inputs"]) == expected_roles, "closed original and successor physical roles")
    for role, pin in historical["inputs"].items():
        need(plan["inputs"][role] == pin and identity(raw[role]) == pin_identity(pin),
             "whole historical SOURCE role unchanged: " + role)
    for role, pin in MERGE_FIXED.items():
        need(plan["inputs"][role] == pin and identity(raw[role]) == pin_identity(pin),
             "exact immutable successor SOURCE role: " + role)
    need(historical["inputs"]["candidate"]["blob_sha"] == "6f141daa1b309b3939400caf3ed457f0440c4fc9"
         and MERGE_FIXED["current_candidate"]["blob_sha"] == "01fac3fbfe7b377d728d27d834c80759faa73e5d",
         "the historical eight-edit candidate is never relabelled as the current Runtime")
    proof = json.loads(raw["program_derivation"])
    need(proof["parent"] == MERGE_FIXED["original_source_checker"]
         and proof["output"] == plan["program"]
         and proof["whole_forward_equal"] is True and proof["whole_inverse_equal"] is True,
         "the separate complete derived checker route")
    need(apply_edits(raw["original_source_checker"], proof["ordered_literal_edits"]) == own_raw
         and undo_edits(own_raw, proof["ordered_literal_edits"]) == raw["original_source_checker"],
         "entire original checker forward and inverse")
    before_tree = ast.parse(raw["original_source_checker"].decode("utf-8"))
    after_tree = ast.parse(own_raw.decode("utf-8"))
    old_top = {node.name: node for node in before_tree.body
               if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    new_top = {node.name: node for node in after_tree.body
               if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    retained = []
    for name, node in old_top.items():
        if name in ("run", "main"):
            continue
        need(name in new_top
             and definition_source(raw["original_source_checker"], node)
                 == definition_source(own_raw, new_top[name]),
             "whole original transport / teardown / wire helper retained: " + name)
        retained.append(dict(name=name, **identity(definition_source(own_raw, new_top[name]))))
    before_run, after_run = old_top["run"], new_top["run"]
    def nested(tree):
        rows = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node is not tree and node.name != "__init__":
                need(node.name not in rows, "unique nested original SOURCE function")
                rows[node.name] = node
        return rows
    old_nested, new_nested = nested(before_run), nested(after_run)
    tests = []
    for name, node in old_nested.items():
        need(name in new_nested
             and definition_source(raw["original_source_checker"], node)
                 == definition_source(own_raw, new_nested[name]),
             "whole original nested SOURCE proof or behavior retained: " + name)
        tests.append(dict(name=name, **identity(definition_source(own_raw, new_nested[name]))))
    for name in ("VALID_CASES", "GROUP_NAMES"):
        def assignment(tree):
            return next(node for node in tree.body if isinstance(node, ast.Assign)
                        and any(isinstance(target, ast.Name) and target.id == name
                                for target in node.targets))
        need(definition_source(raw["original_source_checker"], assignment(before_tree))
             == definition_source(own_raw, assignment(after_tree)),
             "whole original finite SOURCE case and group initializers unchanged")
    return dict(complete_checker_forward_inverse=True, original_check_groups=40,
                complete_original_helpers=retained,
                complete_original_nested_proofs_and_behaviors=tests,
                original_case_and_group_initializers_unchanged=True,
                historical_candidate=historical["inputs"]["candidate"],
                current_candidate=MERGE_FIXED["current_candidate"],
                historical_numerical_evidence_transferred=False)


def verify_current_merge(plan, raw):
    for role, pin in MERGE_FIXED.items():
        need(plan["inputs"][role] == pin and identity(raw[role]) == pin_identity(pin),
             "fixed whole SOURCE admission role: " + role)
    proof = json.loads(raw["current_derivation"])
    before, after = raw["current_parent"], raw["current_candidate"]
    for field, role in (("before", "current_parent"), ("after", "current_candidate")):
        need({key: proof[field][key] for key in ("path", "blob_sha", "bytes", "sha256")}
             == MERGE_FIXED[role]
             and proof[field]["complete_source"].encode("utf-8") == raw[role],
             "complete frozen current merge endpoint")
    edits = proof["ordered_literal_edits"]
    need(len(edits) == 1 and proof["whole_forward_inverse"] is True
         and proof["all_other_bytes_unchanged"] is True
         and proof["runtime_profile_loader_unchanged_from_current_v2"] is True
         and proof["existing_v2_SOURCE_and_numeric_input_files_modified"] is False
         and proof["registered_or_installed"] is False
         and proof["numerical_qualification_granted"] is False,
         "one held source-only merge and no profile activation")
    edit = edits[0]
    offset = edit["offset_bytes"]
    old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
    need(type(offset) is int and offset >= 0 and before.count(old) == 1
         and before[offset:offset+len(old)] == old
         and before[:offset] + new + before[offset+len(old):] == after
         and after[offset:offset+len(new)] == new
         and after[:offset] + old + after[offset+len(new):] == before,
         "complete exact root parser-literal forward and inverse")
    old_method, old_offset = whole_method(before, "Runtime", "_mean_dimensions")
    new_method, new_offset = whole_method(after, "Runtime", "_mean_dimensions")
    historical_method, unused = whole_method(raw["candidate"], "Runtime", "_mean_dimensions")
    need(old_offset == new_offset and old_method != new_method
         and after == before[:old_offset] + new_method + before[old_offset+len(old_method):]
         and before == after[:new_offset] + old_method + after[new_offset+len(new_method):]
         and new_method == historical_method,
         "one whole current method replaced by the complete existing integer-axis method")
    declared = proof["whole_method_equal_to_existing_integer_axis_candidate"]
    need(declared["source_candidate"] == plan["inputs"]["candidate"]
         and identity(new_method) == declared["identity"]
         and declared["complete_body"].encode("utf-8") == new_method,
         "whole-method identity joins the original6f141 SOURCE input")
    preserved = []
    for name in ("_mean", "_mean_f64_global_locked", "_load"):
        left, unused = whole_method(before, "Runtime", name)
        right, unused = whole_method(after, "Runtime", name)
        need(left == right, "complete current F64 / loader method preserved: " + name)
        preserved.append(dict(name="Runtime." + name, **identity(right)))
    need(proof["whole_current_F64_mean_dispatch_preserved"]["identity"]
         == {key: preserved[0][key] for key in ("blob_sha", "bytes", "sha256")},
         "fixed complete current F64 dispatch identity")
    namespace, tree = actual_runtime(after)
    parent_namespace, parent_tree = actual_runtime(before)
    functional = [node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "mean"]
    parent_functional = [node for node in parent_tree.body
                         if isinstance(node, ast.FunctionDef) and node.name == "mean"]
    need(len(functional) == len(parent_functional) == 1
         and definition_source(after, functional[0]) == definition_source(before, parent_functional[0]),
         "complete actual public functional mean definition remains unchanged")
    for ns, node in ((namespace, functional[0]), (parent_namespace, parent_functional[0])):
        unit = ast.Module(body=[copy.deepcopy(node)], type_ignores=[])
        exec(compile(ast.fix_missing_locations(unit), "<actual-complete-functional-mean>",
                     "exec", dont_inherit=True, optimize=0), ns)
    return namespace, tree, parent_namespace, dict(
        complete_parent=MERGE_FIXED["current_parent"],
        complete_candidate=MERGE_FIXED["current_candidate"],
        original_whole_method_source=plan["inputs"]["candidate"],
        before_method=identity(old_method), after_method=identity(new_method),
        root_literal_forward_inverse=True, complete_method_forward_inverse=True,
        every_other_source_byte_unchanged=True,
        complete_current_methods_preserved=preserved,
        whole_candidate_source_compiled=True, complete_actual_classes_executed=True,
        actual_functional_definition_executed=True,
        installed_package_import_claimed=False, current_profile_activated=False,
        native_Owner_instantiated=False, numerical_tensor_math_performed=False)


def run(args, report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and not sys.flags.optimize, "actual unoptimized CPython 3.12")
    root = Path(args.repository).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical repository")
    input_raw, input_fact = whole(Path(args.input))
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete SOURCE execution")
    need(identity(input_raw)["sha256"] == args.input_sha256,
         "complete caller-bound successor input")
    plan = json.loads(input_raw)
    need(plan["schema"] == "heptatorch.public4019.integer-axis-semantic-merge.source-input.v1"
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
    need(identity(own_raw)["sha256"] == args.self_sha256,
         "complete caller-bound executing successor checker")
    compile(own_raw, str(__file__), "exec", dont_inherit=True, optimize=0)
    report["complete_checker_derivation"] = verify_original_source_derivation(plan, raw, own_raw)
    compiled_inputs = [plan["program"]]
    for role, pin in plan["inputs"].items():
        if pin["path"].endswith(".py"):
            compile(raw[role], str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled_inputs.append(pin)
    need(len(compiled_inputs) == len({pin["path"] for pin in compiled_inputs}) == 9,
         "all nine complete declared Python source programs compiled")
    report["complete_compiled_source_files"] = compiled_inputs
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
        def __init__(self, row, directory, name, namespace=None, **kwargs):
            self.row, self.directory, self.name, self.namespace, self.kwargs = (
                row, directory, name, candidate_ns if namespace is None else namespace, kwargs)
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


    need(all(row["status"] == "PASS" for row in report["checks"]),
         "all three original historical source proofs before current behavior")
    current_parent_ns = None
    current_ready = False

    def current_merge(row, directory):
        nonlocal candidate_ns, candidate_tree, current_parent_ns, current_ready
        candidate_ns, candidate_tree, current_parent_ns, fact = verify_current_merge(plan, raw)
        row["observations"].append(fact)
        report["complete_current_merge"] = fact
        report["active_behavior_candidate"] = MERGE_FIXED["current_candidate"]
        current_ready = True
    check(MERGE_GROUPS[0], current_merge)
    need(current_ready, "only the exact current candidate may run the retained behavior groups")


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


    def f64_global(row, directory):
        for form in ("tensor", "functional"):
            for tracked in (False, True):
                for shape in ((), (2, 3), (0, 512)):
                    observed = []
                    label = form + "-" + str(int(tracked)) + "-" + ("x".join(map(str, shape)) or "scalar")
                    for version, namespace in (("current-parent", current_parent_ns),
                                                ("current-candidate", candidate_ns)):
                        with Recorded(row, directory, label + "-" + version, namespace=namespace,
                                      shape=shape, output_shape=(), tracked=tracked, code=4) as (rt, item):
                            rt.facts[RESULT_HANDLE] = metadata((), tracked, 12, 22, 4)
                            rt._session.responses = [response([(4, RESULT_HANDLE, b"")])]
                            result = (rt.source.mean() if form == "tensor"
                                      else namespace["mean"](rt.source))
                            request = rt._session.requests[0]
                            need(struct.unpack_from("<8s3Q", request) == (b"HTORCH03", 1, 96, 0)
                                 and struct.unpack_from("<8Q", request, 32)
                                     == (4, 8, SOURCE_HANDLE, 0, 0, 0, 0, 0)
                                 and len(request) == 96
                                 and result._handle == RESULT_HANDLE
                                 and result._training_f64_graph == tracked
                                 and not rt._broken and not rt._errors,
                                 "the actual unchanged global F64 frontend emits its exact original single command")
                            item["controlled_wire"] = dict(complete_request_hex=request.hex(),
                                explicit_reply_fixture=True, native_execution=False,
                                scalar_value_observed=False, gradient_computed=False)
                            observed.append(dict(request=request.hex(),
                                metadata=copy.deepcopy(rt.facts[RESULT_HANDLE]),
                                original_graph_flag=result._training_f64_graph))
                            rt._session.responses.append(response([(41, 1, b"")]))
                            result.close()
                            need(result._closed and RESULT_HANDLE not in rt._handles,
                                 "the original close method consumes the explicit controlled release reply")
                    need(observed[0] == observed[1],
                         "unchanged parent and successor global F64 source observations")
    check(MERGE_GROUPS[1], f64_global)

    def f64_boundaries(row, directory):
        cases = [
            ("scalar-true", True, False, TypeError),
            ("scalar-false", False, False, TypeError),
            ("first-bool-tuple", (True, 0), False, TypeError),
            ("first-bool-list", [False, 1], False, TypeError),
            ("first-bool-duplicate", (True, 1), False, TypeError),
            ("keep-int", None, 1, TypeError),
            ("global-keep", None, True, NotImplementedError),
            ("integer-axis", 0, False, NotImplementedError),
            ("tuple-axis", (0, 1), False, NotImplementedError),
            ("empty-tuple", (), False, NotImplementedError),
            ("high-int64", (1 << 63,), False, ValueError),
        ]
        for name, axes, keep, kind in cases:
            for form in ("tensor", "functional"):
                for version, namespace in (("parent", current_parent_ns), ("candidate", candidate_ns)):
                    with Recorded(row, directory, name + "-" + form + "-" + version,
                                  namespace=namespace, code=4) as (rt, item):
                        call = (lambda: rt.source.mean(axes, keepdim=keep)) if form == "tensor" else (
                            lambda: namespace["mean"](rt.source, dim=axes, keepdim=keep))
                        error = expect_error(call, kind, item)
                        need(not rt._session.requests and not rt._broken and not rt._errors,
                             "unchanged scalar / first-bool / F64 dtype rejection before transport")
                        item["observed_error_type"] = type(error).__name__
                        item["native_execution"] = False
    check(MERGE_GROUPS[2], f64_boundaries)

    def f64_later_bool(row, directory):
        for name, axes in (("tuple", (0, True)), ("list", [1, False]),
                           ("later-duplicate", (1, True)), ("later-false-duplicate", (0, False))):
            for form in ("tensor", "functional"):
                for version, namespace, kind in (("parent", current_parent_ns, TypeError),
                                                  ("candidate", candidate_ns, NotImplementedError)):
                    with Recorded(row, directory, name + "-" + form + "-" + version,
                                  namespace=namespace, code=4) as (rt, item):
                        call = (lambda: rt.source.mean(axes)) if form == "tensor" else (
                            lambda: namespace["mean"](rt.source, dim=axes))
                        error = expect_error(call, kind, item)
                        need(not rt._session.requests and not rt._broken and not rt._errors,
                             "later bool reaches only the existing F64 dtype refusal, never a reduction")
                        if version == "candidate":
                            need(str(error) == "dimensioned native mean currently supports float32",
                                 "new iterable parsing does not admit dimensioned F64 mean")
                        item["expected_parser_boundary"] = version
                        item["dimensioned_F64_admitted"] = False
                        item["native_duplicate_axis_status_claimed"] = False
        row["historical_verdicts_rewritten"] = False
    check(MERGE_GROUPS[3], f64_later_bool)

    def changed_inputs(row, directory):
        for role in ("current_parent", "current_candidate", "current_derivation", "original_source_checker"):
            altered = dict(raw)
            altered[role] = altered[role] + b"\n"
            try:
                verify_current_merge(plan, altered)
            except AssertionError as error:
                row["observations"].append(dict(role=role, status="REJECTED",
                    error=error_fact(error), complete_changed_identity=identity(altered[role]),
                    native_execution=False))
            else:
                raise AssertionError("changed complete fixed SOURCE role accepted: " + role)
        other = copy.deepcopy(plan)
        other["inputs"]["current_candidate"] = copy.deepcopy(MERGE_FIXED["current_parent"])
        try:
            verify_current_merge(other, raw)
        except AssertionError as error:
            row["observations"].append(dict(role="rebound-candidate-to-parent", status="REJECTED",
                                            error=error_fact(error), native_execution=False))
        else:
            raise AssertionError("different current candidate pin accepted")
    check(MERGE_GROUPS[4], changed_inputs)
    report["retained_original_check_groups"] = len(ORIGINAL_GROUP_NAMES)
    report["new_successor_check_groups"] = len(MERGE_GROUPS)
    report["retained_behavior_candidate_arms_use_current_candidate"] = True
    report["global_F64_parser_source_scope_only"] = True
    report["dimensioned_F64_qualification_added"] = False
    report["historical_322_comparisons_transferred"] = False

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
    final_input, final_input_fact = whole(Path(args.input))
    final_own, final_own_fact = load_pin(root, plan["program"])
    need(final_input == input_raw and final_input_fact == input_fact
         and final_own == own_raw and final_own_fact == report["complete_inputs"]["program"],
         "whole current source program and complete caller input unchanged after all controls")
    need(len(report["complete_inputs"]) == 22, "all22 physical source inputs retained")
    report["all_complete_inputs_unchanged"] = True
    report["status"] = SUCCESS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--self-sha256", required=True)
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
                  cleanup_success_not_inferred_from_attempt=True,
                  historical_322_comparisons_transferred=False,
                  numerical_qualification_claimed=False, full_PyTorch_qualification=False,
                  current_profile_activated=False, existing_v2_files_modified=False,
                  actual_CPython=(sys.implementation.name == "cpython"), source_only=True,
                  actual_native=False, actual_Torch=False, actual_HIA_compiler=False)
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
