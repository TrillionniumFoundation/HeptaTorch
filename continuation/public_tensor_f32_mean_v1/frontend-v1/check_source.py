#!/usr/bin/env python3
"""Exact-source controls with an explicit nonnumeric call recorder; no native numerical simulation."""
import argparse
import ast
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys
import traceback
PINS = json.loads(r'''{"canonical":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"sum_candidate":{"path":"continuation/public_tensor_f32_dim_sum_v1/frontend-v1/candidate-tensors.py","blob_sha":"6ecdb6ba9a4785e72a4281ae4d47c986d8ccd4ac","bytes":127806,"sha256":"8a8354e2c9b3f95398469451ffd13856ab66721bee91f6994ab8e837f69224ae"},"sum_component":{"path":"continuation/public_tensor_f32_dim_sum_v1/frontend-v1/complete-frontend-component.json","blob_sha":"8fd81ad00950f8cc66ed4b7e434037cc8e6a9472","bytes":11183,"sha256":"26f28bfd926d1c519e25e8ccc44ec9aadf39e3c26caa5ebdf78f4e26de4af572"},"candidate":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/candidate-tensors.py","blob_sha":"c54ca54abb6382fee1e0acb8fb797aee1e06e515","bytes":132346,"sha256":"ada2cecb7c6c31f1bae74e5a257c1b1a89fcf6ebc00af0e893f4f16227e8d95f"},"component":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/complete-frontend-component.json","blob_sha":"9865730715a7361da21e0bd4eeb4e806621617ba","bytes":16116,"sha256":"bb3d97236a903087940d87e100331b0475767758d5141811bd0676fe4b443150"},"delta":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/complete-sum-to-mean-delta.json","blob_sha":"d3613e3a668614ba8a85c399a0cd4ea644af4ac8","bytes":6535,"sha256":"ca900af83f4cde5d8a5bd3dafe94f4300b3b86f798670ec35f812663d3ca45fd"}}''')


def need(ok, message):
    if not ok:
        raise AssertionError("F32 mean SOURCE controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def whole(path, pin):
    path = Path(path)
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_size == pin["bytes"], "bounded whole input")
    raw = path.read_bytes()
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
         "all three actual input identities")
    return raw


def apply_edits(before, rows):
    current = before
    for row in rows:
        at = row["offset_in_current_before_bytes"]
        old, new = row["before"].encode(), row["after"].encode()
        need(type(at) is int and at >= 0 and new, "effective fixed source edit")
        need(current[at:at + len(old)] == old, "actual whole before span")
        if old:
            need(current.count(old) == 1, "unique whole replaced method")
        else:
            anchor = row["anchor"].encode()
            need(current.count(anchor) == 1 and current[at:at + len(anchor)] == anchor,
                 "unique whole insertion anchor")
        current = current[:at] + new + current[at + len(old):]
    return current


def undo_edits(after, rows):
    current = after
    for row in reversed(rows):
        at = row["offset_in_current_after_bytes"]
        old, new = row["before"].encode(), row["after"].encode()
        need(current.count(new) == 1 and current[at:at + len(new)] == new, "unique whole inverse span")
        current = current[:at] + old + current[at + len(new):]
    return current


def check(report, name, evidence):
    report["checks"].append(dict(name=name, status="PASS", evidence=evidence))


def expect_error(kind, function):
    try:
        function()
    except kind as error:
        return error
    raise AssertionError("the exact injected SOURCE branch did not refuse")


def extracted(tree, class_name, method_name, namespace):
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(classes) == 1, "one actual source class")
    methods = [node for node in classes[0].body
               if isinstance(node, ast.FunctionDef) and node.name == method_name]
    need(len(methods) == 1, "one actual source method")
    unit = ast.Module(body=[copy.deepcopy(methods[0])], type_ignores=[])
    exec(compile(ast.fix_missing_locations(unit), "<fixed-mean-method>", "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace[method_name]


class InjectedNativeFailure(RuntimeError):
    def __init__(self, status):
        super().__init__("explicit injected refusal " + str(status))
        self.status = status


class InjectedCleanupFailure(RuntimeError):
    pass


class Lock:
    def __enter__(self):
        return self
    def __exit__(self, kind, value, trace):
        return False


class Handle:
    def __init__(self, owner, handle, role):
        self.owner, self._handle, self.role = owner, handle, role
        self.closed = False
    def close(self):
        self.owner.calls["close"].append(self.role)
        if self.role in self.owner.close_fail:
            raise InjectedCleanupFailure("explicit cleanup failure " + self.role)
        self.closed = True


def metadata(shape, tracked, storage, version_handle, code=0):
    return dict(dtype_code=code, dtype_width=4 if code == 0 else 8,
                shape=tuple(shape), numel=math.prod(shape), requires_grad=int(tracked),
                is_leaf=not tracked, storage_offset=0, version=0,
                storage=storage, version_handle=version_handle)


class Recorder:
    """Records actual extracted method calls. It contains no tensor values or arithmetic."""
    def __init__(self, shape, tracked, output_shape, code=0):
        self._lock = Lock()
        self.calls = dict(commands=[], view=[], close=[], metadata=[], postconditions=[])
        self.source = Handle(self, 101, "source")
        self.result = Handle(self, 202, "result")
        self.shaped = Handle(self, 303, "shaped")
        self.source_fact = metadata(shape, tracked, 11, 21, code)
        self.result_fact = metadata(output_shape, tracked, 12, 22)
        self.shaped_fact = None
        self.source_reads = 0
        self.changed_source = None
        self.native_error = None
        self.view_error = None
        self.view_patch = {}
        self.close_fail = set()
    def _check_open(self):
        pass
    def _drain_locked(self):
        pass
    def _require_tensor(self, value):
        need(value is self.source and not value.closed, "the declared recorder source handle")
    def _metadata_locked(self, value):
        if value is self.source:
            self.source_reads += 1
            fact = self.changed_source if self.source_reads > 1 and self.changed_source is not None else self.source_fact
        elif value is self.result:
            fact = self.result_fact
        else:
            need(value is self.shaped and self.shaped_fact is not None, "declared view metadata role")
            fact = self.shaped_fact
        self.calls["metadata"].append(dict(role=value.role, fact=copy.deepcopy(fact)))
        return copy.deepcopy(fact)
    def _exchange_locked(self, commands):
        self.calls["commands"].extend(copy.deepcopy(commands))
        if self.native_error is not None:
            raise self.native_error
        return ("fixed-result-record",)
    def _adopt_locked(self, record):
        need(record == "fixed-result-record", "the explicit recorder record")
        return self.result
    def _postcondition(self, ok, message, **details):
        self.calls["postconditions"].append(dict(message=message, ok=bool(ok), **details))
        need(ok, message)
    def _view(self, value, shape):
        need(value is self.result and not value.closed, "view receives the live mean result")
        self.calls["view"].append(dict(handle=value._handle, shape=list(shape)))
        if self.view_error is not None:
            raise self.view_error
        self.shaped_fact = dict(self.result_fact, shape=tuple(shape), numel=math.prod(shape))
        self.shaped_fact.update(self.view_patch)
        return self.shaped


def begin_record(report, name, recorder):
    row = dict(name=name, status="ENTERED", evidence=recorder.calls)
    report["checks"].append(row)
    return row


def run(args, report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and not sys.flags.optimize, "unoptimized CPython3.12")
    inputs = {role: whole(getattr(args, role), pin) for role, pin in PINS.items()}
    report["inputs"] = {role: identity(raw) for role, raw in inputs.items()}
    canonical, parent, candidate = inputs["canonical"], inputs["sum_candidate"], inputs["candidate"]
    old = json.loads(inputs["sum_component"])
    component, delta = json.loads(inputs["component"]), json.loads(inputs["delta"])
    need(old["canonical_before"] == PINS["canonical"]
         and old["candidate_after"] == PINS["sum_candidate"], "fixed original sum layer")
    need(component["schema"] == "heptatorch.public.f32-mean.frontend-component.v1"
         and component["canonical_before"] == PINS["canonical"]
         and component["base_sum_candidate"] == PINS["sum_candidate"]
         and component["sum_component"] == PINS["sum_component"]
         and component["candidate_after"] == PINS["candidate"]
         and component["mean_delta"] == PINS["delta"], "actual cumulative source joins")
    rows = component["edits"]
    need([row["role"] for row in rows] ==
         ["Tensor.sum", "Runtime._sum", "Tensor.mean", "Runtime._mean"], "four exact method edits")
    need(rows[:2] == [dict(row, kind="replace") for row in old["edits"]],
         "entire original sum layer preserved")
    need(apply_edits(canonical, old["edits"]) == parent
         and apply_edits(canonical, rows) == candidate
         and undo_edits(candidate, rows) == canonical, "whole cumulative source forward and inverse")
    check(report, "whole-cumulative-four-edits-and-canonical-inverse",
          dict(before=identity(canonical), after=identity(candidate)))
    need(delta["schema"] == "heptatorch.public.f32-mean.frontend-delta.v1"
         and delta["before"] == PINS["sum_candidate"] and delta["after"] == PINS["candidate"]
         and delta["edits"] == rows[2:] and all(row["before"] == "" for row in delta["edits"]),
         "two exact mean insertions on the fixed sum candidate")
    need(apply_edits(parent, delta["edits"]) == candidate
         and undo_edits(candidate, delta["edits"]) == parent, "whole delta forward and inverse")
    check(report, "whole-two-mean-insertions-and-sum-parent-inverse", identity(parent))
    for role in ("canonical", "sum_candidate", "candidate"):
        compile(inputs[role], PINS[role]["path"], "exec", dont_inherit=True, optimize=0)
    parent_tree, tree = ast.parse(parent), ast.parse(candidate)
    restored = copy.deepcopy(tree)
    removed = []
    for node in restored.body:
        if isinstance(node, ast.ClassDef) and node.name in ("Tensor", "Runtime"):
            name = "mean" if node.name == "Tensor" else "_mean"
            removed.extend(node.name + "." + item.name for item in node.body
                           if isinstance(item, ast.FunctionDef) and item.name == name)
            node.body = [item for item in node.body
                         if not (isinstance(item, ast.FunctionDef) and item.name == name)]
    need(removed == ["Tensor.mean", "Runtime._mean"]
         and ast.dump(restored, include_attributes=False) == ast.dump(parent_tree, include_attributes=False),
         "all parent AST and existing sum methods remain unchanged")
    report["CPython_source_compiled"] = True
    check(report, "compile-complete-modules-and-exact-parent-AST", dict(added=removed))
    namespace = {"math": math}
    runtime_mean = extracted(tree, "Runtime", "_mean", namespace)
    public_mean = extracted(tree, "Tensor", "mean", namespace)
    Recorder._mean = runtime_mean
    class Front:
        def _live(self):
            return self
        def _mean(self, value, dim=None, keepdim=False):
            need(value is self, "exact Tensor forwarding receiver")
            self.arguments = [dim, keepdim]
            return "source-only-sentinel"
    front = Front()
    need(public_mean(front) == "source-only-sentinel" and front.arguments == [None, False],
         "default public mean delegation")
    need(public_mean(front, -1, True) == "source-only-sentinel" and front.arguments == [-1, True],
         "explicit public mean delegation")
    check(report, "actual-public-mean-delegates-default-and-axis", dict(default=[None, False], explicit=[-1, True]))

    accepted = [
        ("global-scalar", [], False, None, False, [], (4, 8, 101), None),
        ("global-vector", [5], True, None, False, [], (4, 8, 101), None),
        ("global-empty", [2, 0, 3], True, None, False, [], (4, 8, 101), None),
        ("global-keep-matrix", [2, 3], True, None, True, [], (4, 8, 101), [1, 1]),
        ("global-keep-empty", [0, 3], False, None, True, [], (4, 8, 101), [1, 1]),
        ("global-keep-scalar", [], True, None, True, [], (4, 8, 101), None),
        ("matrix-axis0", [2, 3], False, 0, False, [3], (20, 19, 101, 0, 0), None),
        ("matrix-negative-keep", [2, 3], True, -1, True, [2, 1], (20, 19, 101, 18446744073709551615, 1), None),
        ("scalar-axis0", [], False, 0, False, [], (20, 19, 101, 0, 0), None),
        ("scalar-negative-keep", [], True, -1, True, [], (20, 19, 101, 18446744073709551615, 1), None),
        ("empty-reduced-axis", [0, 3], True, 0, False, [3], (20, 19, 101, 0, 0), None),
        ("empty-internal-axis", [2, 0, 3], True, 1, False, [2, 3], (20, 19, 101, 1, 0), None),
        ("empty-unreduced-axis", [2, 0, 3], True, 2, False, [2, 0], (20, 19, 101, 2, 0), None),
        ("global-strided-metadata", [2, 3], False, None, False, [], (4, 8, 101), None),
    ]
    for name, shape, tracked, dim, keep, output_shape, wanted_command, wanted_view in accepted:
        recorder = Recorder(shape, tracked, output_shape)
        if name == "global-strided-metadata":
            recorder.source_fact.update(storage_offset=2, strides=(0, 1))
        row = begin_record(report, name, recorder)
        returned = recorder._mean(recorder.source, dim=dim, keepdim=keep)
        need(recorder.calls["commands"] == [wanted_command], "exact original native command words")
        if wanted_view is None:
            need(returned is recorder.result and recorder.calls["view"] == []
                 and recorder.calls["close"] == [], "direct result with no unrelated operations")
        else:
            need(returned is recorder.shaped
                 and recorder.calls["view"] == [dict(handle=202, shape=wanted_view)]
                 and recorder.calls["close"] == ["result"] and recorder.result.closed,
                 "explicit original view callback and temporary scalar cleanup")
        need(not returned.closed and not recorder.source.closed, "only the temporary scalar is closed")
        row["status"] = "PASS"

    invalid = [
        ("bool-axis", True, False, TypeError),
        ("float-axis", 0.5, False, TypeError),
        ("tuple-axis-explicitly-unsupported", (0,), False, NotImplementedError),
        ("list-axis-explicitly-unsupported", [0], False, NotImplementedError),
        ("string-axis", "0", False, TypeError),
        ("integer-keepdim-one", 0, 1, TypeError),
        ("integer-keepdim-zero", 0, 0, TypeError),
        ("none-keepdim", 0, None, TypeError),
        ("axis-above-signed64", 1 << 63, False, ValueError),
        ("axis-below-signed64", -(1 << 63) - 1, False, ValueError),
    ]
    for name, dim, keep, error_type in invalid:
        recorder = Recorder([2, 3], False, [3])
        row = begin_record(report, name, recorder)
        error = expect_error(error_type, lambda: recorder._mean(recorder.source, dim, keep))
        need(not recorder.calls["commands"] and not recorder.calls["close"],
             "public type/domain rejection precedes native result adoption")
        row.update(status="PASS", exception_type=type(error).__name__)
    for code in (4, 2, 5):
        recorder = Recorder([2, 3], False, [], code=code)
        row = begin_record(report, "non-F32-dtype-" + str(code), recorder)
        expect_error(NotImplementedError, lambda: recorder._mean(recorder.source))
        need(not recorder.calls["commands"] and not recorder.calls["close"], "explicit current F32-only domain")
        row["status"] = "PASS"
    for name, dim, word in (("native-positive-axis-refusal", 2, 2),
                            ("native-negative-axis-refusal", -3, 18446744073709551613)):
        recorder = Recorder([2, 3], False, [3])
        injected = InjectedNativeFailure(2)
        recorder.native_error = injected
        row = begin_record(report, name, recorder)
        error = expect_error(InjectedNativeFailure, lambda: recorder._mean(recorder.source, dim))
        need(error is injected and recorder.calls["commands"] == [(20, 19, 101, word, 0)]
             and recorder.calls["close"] == [], "original native refusal object preserved without invented result")
        row["status"] = "PASS"

    corrupted = [
        ("dtype", "dtype_code", 4), ("width", "dtype_width", 8),
        ("shape", "shape", (1,)), ("numel", "numel", 2),
        ("requires-grad", "requires_grad", 0), ("leaf", "is_leaf", True),
        ("offset", "storage_offset", 1), ("version", "version", 1),
        ("storage-alias", "storage", 11), ("version-alias", "version_handle", 21),
    ]
    for name, key, bad_value in corrupted:
        recorder = Recorder([2, 3], True, [])
        recorder.result_fact[key] = bad_value
        row = begin_record(report, "committed-result-" + name, recorder)
        expect_error(AssertionError, lambda: recorder._mean(recorder.source))
        need(recorder.result.closed and recorder.calls["close"] == ["result"]
             and not recorder.source.closed, "bad committed result closed without input cleanup")
        row["status"] = "PASS"

    recorder = Recorder([2, 3], True, [])
    recorder.changed_source = dict(recorder.source_fact, version=1)
    row = begin_record(report, "committed-source-metadata-change", recorder)
    expect_error(AssertionError, lambda: recorder._mean(recorder.source))
    need(recorder.result.closed and recorder.calls["close"] == ["result"],
         "source metadata postcondition failure retains result cleanup")
    row["status"] = "PASS"

    recorder = Recorder([2, 3], False, [])
    row = begin_record(report, "invalid-axis-forged-success", recorder)
    expect_error(AssertionError, lambda: recorder._mean(recorder.source, 2))
    need(recorder.result.closed and recorder.calls["close"] == ["result"],
         "successful reply cannot bypass original axis admission")
    row["status"] = "PASS"

    recorder = Recorder([2, 3], True, [])
    injected = InjectedNativeFailure(2)
    recorder.view_error = injected
    row = begin_record(report, "view-failure-closes-temporary-scalar", recorder)
    error = expect_error(InjectedNativeFailure, lambda: recorder._mean(recorder.source, None, True))
    need(error is injected and recorder.result.closed and recorder.calls["close"] == ["result"]
         and not recorder.source.closed, "original view failure preserved with exact cleanup")
    row["status"] = "PASS"

    recorder = Recorder([2, 3], True, [])
    recorder.view_patch = {"version_handle": 999}
    row = begin_record(report, "view-metadata-failure-closes-both", recorder)
    expect_error(AssertionError, lambda: recorder._mean(recorder.source, None, True))
    need(recorder.shaped.closed and recorder.result.closed
         and recorder.calls["close"] == ["shaped", "result"] and not recorder.source.closed,
         "view metadata failure cleans both unpublished wrapper results")
    row["status"] = "PASS"

    recorder = Recorder([2, 3], True, [])
    recorder.close_fail = {"result"}
    row = begin_record(report, "temporary-close-failure-retains-primary-and-closes-view", recorder)
    error = expect_error(InjectedCleanupFailure, lambda: recorder._mean(recorder.source, None, True))
    need(recorder.shaped.closed and recorder.calls["close"] == ["result", "shaped", "result"]
         and any("cleanup" in note for note in getattr(error, "__notes__", [])),
         "temporary close failure remains primary and view is cleaned")
    row.update(status="PASS", complete_primary_notes=list(error.__notes__))

    recorder = Recorder([2, 3], True, [])
    recorder.result_fact["shape"] = (1,)
    recorder.close_fail = {"result"}
    row = begin_record(report, "metadata-primary-survives-cleanup-failure", recorder)
    error = expect_error(AssertionError, lambda: recorder._mean(recorder.source))
    need("independent F32 result" in str(error) and recorder.calls["close"] == ["result"]
         and any("cleanup" in note for note in getattr(error, "__notes__", [])),
         "metadata error remains primary when closing also fails")
    row.update(status="PASS", complete_primary_notes=list(error.__notes__))
    need(len(report["checks"]) == len({row["name"] for row in report["checks"]}) == 49
         and all(row["status"] == "PASS" for row in report["checks"]),
         "complete49 explicit SOURCE controls")
    report["sum_parent_methods_preserved_verbatim"] = True
    report["status"] = "PASS_SOURCE_CONTROLS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("canonical", "sum-candidate", "sum-component", "candidate", "component", "delta", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    output = Path(args.output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.public.f32-mean.source-controls.v1",
                  status="FAIL", checks=[], CPython_source_compiled=False,
                  call_recorder_is_explicit_fixture=True, numerical_tensor_math_performed=False,
                  native_executed=False,
                  HIA_compiler_executed=False, Torch_executed=False)
    try:
        run(args, report)
    except BaseException as error:
        for row in report["checks"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["failure"] = dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc())
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with (output / "source-report.json").open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need((output / "source-report.json").read_bytes() == raw, "complete physical SOURCE report readback")
    print(json.dumps(dict(status=report["status"], checks=len(report["checks"]),
                          report=identity(raw)), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_SOURCE_CONTROLS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
