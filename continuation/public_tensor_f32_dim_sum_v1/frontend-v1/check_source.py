"""CPython SOURCE controls for a public F32 dimensioned-sum candidate.

The call recorder below is an explicit host fixture. It executes the actual
candidate methods and records protocol arguments; it performs no tensor
arithmetic, HIA execution, Torch execution, or native qualification.
"""
import argparse
import ast
from contextlib import nullcontext
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback
from types import SimpleNamespace

BASE = {"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"}
CANDIDATE = {"path":"continuation/public_tensor_f32_dim_sum_v1/frontend-v1/candidate-tensors.py","blob_sha":"6ecdb6ba9a4785e72a4281ae4d47c986d8ccd4ac","bytes":127806,"sha256":"8a8354e2c9b3f95398469451ffd13856ab66721bee91f6994ab8e837f69224ae"}
COMPONENT = {"path":"continuation/public_tensor_f32_dim_sum_v1/frontend-v1/complete-frontend-component.json","blob_sha":"8fd81ad00950f8cc66ed4b7e434037cc8e6a9472","bytes":11183,"sha256":"26f28bfd926d1c519e25e8ccc44ec9aadf39e3c26caa5ebdf78f4e26de4af572"}
MASK = (1 << 64) - 1


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def whole(path, expected):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file(), "canonical complete input")
    before = path.stat()
    with path.open("rb") as stream:
        raw = stream.read((1 << 20) + 1)
    after = path.stat()
    need(len(raw) <= 1 << 20 and len(raw) == before.st_size == after.st_size
         and (before.st_dev, before.st_ino, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_dev, after.st_ino, after.st_mtime_ns, after.st_ctime_ns),
         "bounded unchanged complete input")
    fact = identity(raw)
    need(fact == {key: expected[key] for key in fact}, "exact input: " + str(path))
    return raw


def method(tree, class_name, function_name):
    owner = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(owner) == 1, "one source class: " + class_name)
    found = [node for node in owner[0].body
             if isinstance(node, ast.FunctionDef) and node.name == function_name]
    need(len(found) == 1, "one source method: " + class_name + "." + function_name)
    return found[0]


def load_method(tree, class_name, function_name):
    node = method(tree, class_name, function_name)
    need(not node.decorator_list, "method is not replaced by decorators")
    namespace = dict(math=math, struct=struct, _need=need)
    code = compile(ast.Module(body=[node], type_ignores=[]), "<actual-candidate-method>",
                   "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    return namespace[function_name]


class FixtureNativeError(RuntimeError):
    def __init__(self, status):
        self.status = status
        super().__init__("controlled native refusal " + str(status))


class Payload:
    def __init__(self, raw):
        self.raw = raw


class Handle:
    def __init__(self, runtime, handle):
        self._runtime, self._handle = runtime, handle
        self._training_f64_graph = False
        self.closed = 0
        self.cleanup_error = None

    def _live(self):
        return self._runtime

    def close(self):
        self.closed += 1
        if self.cleanup_error is not None:
            raise self.cleanup_error


class CallRecorder:
    """No arithmetic or native process is implemented by this fixture."""
    def __init__(self, shape=(2, 3), output=(), *, dtype=0, requires=False):
        self._lock = nullcontext()
        self._wire = SimpleNamespace(Payload=Payload)
        self.before = dict(shape=tuple(shape), dtype_code=dtype,
            dtype_width=4 if dtype == 0 else 8, numel=math.prod(shape),
            requires_grad=int(requires), is_leaf=True, storage_offset=0,
            version=9, storage=101, version_handle=201)
        self.after = dict(shape=tuple(output), dtype_code=dtype,
            dtype_width=4 if dtype == 0 else 8, numel=math.prod(output),
            requires_grad=int(requires), is_leaf=not requires, storage_offset=0,
            version=0, storage=102, version_handle=202)
        self.value, self.result = Handle(self, 31), Handle(self, 47)
        self.commands, self.postconditions, self.failure_records = [], [], []
        self.native_error = None
        self.adoptions = 0
        self._broken = False

    def _check_open(self):
        need(not self._broken, "fixture is open")

    def _drain_locked(self):
        pass

    def _require_tensor(self, value):
        need(value is self.value and value._runtime is self, "owned fixture input")

    def _metadata_locked(self, value):
        if value is self.value:
            return dict(self.before)
        need(value is self.result, "known fixture output")
        return dict(self.after)

    def _exchange_locked(self, commands):
        self.commands.append(commands)
        if self.native_error is not None:
            raise self.native_error
        return (dict(value=self.result._handle, payload=b""),)

    def _adopt_locked(self, record):
        need(record == dict(value=self.result._handle, payload=b""), "fixture adoption")
        self.adoptions += 1
        return self.result

    def _record_postcondition_failure(self, error, *, stage, committed=None):
        self._broken = True
        self.failure_records.append(dict(stage=stage, committed=committed,
                                         type=type(error).__name__, message=str(error)))


def command_records(recorder):
    return [[[dict(payload_hex=value.raw.hex()) if isinstance(value, Payload) else value
              for value in command] for command in frame] for frame in recorder.commands]


def expect_error(kind, function, message):
    try:
        function()
    except kind as error:
        return error
    raise AssertionError(message)


def check(report, name, evidence):
    report["checks"].append(dict(name=name, status="PASS", evidence=evidence))

def run(args, report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and not sys.flags.optimize, "unoptimized CPython 3.12")
    before = whole(args.base, BASE)
    after = whole(args.candidate, CANDIDATE)
    component = json.loads(whole(args.component, COMPONENT))
    report["inputs"] = dict(base=identity(before), candidate=identity(after),
                            component={key: COMPONENT[key] for key in ("bytes", "sha256", "blob_sha")})
    need(component["canonical_before"] == BASE and component["candidate_after"] == CANDIDATE,
         "component fixes both actual whole modules")
    working = before
    for edit in component["edits"]:
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit["offset_in_current_before_bytes"]
        need(working.count(old) == 1 and working[offset:offset + len(old)] == old,
             "unique complete forward span")
        working = working[:offset] + new + working[offset + len(old):]
    need(working == after, "complete forward module")
    for edit in reversed(component["edits"]):
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit["offset_in_current_after_bytes"]
        need(working[offset:offset + len(new)] == new, "exact complete reverse span")
        working = working[:offset] + old + working[offset + len(new):]
    need(working == before, "complete inverse module")
    check(report, "whole-module-forward-and-inverse", dict(edits=2, restored=identity(working)))
    old_tree, new_tree = ast.parse(before), ast.parse(after)
    compile(before, str(args.base), "exec", dont_inherit=True, optimize=0)
    compile(after, str(args.candidate), "exec", dont_inherit=True, optimize=0)
    need(len(old_tree.body) == len(new_tree.body), "module population unchanged")
    differences = []
    for old, new in zip(old_tree.body, new_tree.body):
        if isinstance(old, ast.ClassDef) and old.name in ("Tensor", "Runtime"):
            need(isinstance(new, ast.ClassDef) and old.name == new.name
                 and len(old.body) == len(new.body), "class population unchanged")
            for left, right in zip(old.body, new.body):
                if ast.dump(left, include_attributes=False) != ast.dump(right, include_attributes=False):
                    need(isinstance(left, ast.FunctionDef) and isinstance(right, ast.FunctionDef)
                         and left.name == right.name, "only matching methods differ")
                    differences.append(old.name + "." + left.name)
        else:
            need(ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False),
                 "unrelated source object unchanged")
    need(differences == ["Tensor.sum", "Runtime._sum"], "exact two changed methods")
    old_sum = load_method(old_tree, "Runtime", "_sum")
    new_sum = load_method(new_tree, "Runtime", "_sum")
    public_sum = load_method(new_tree, "Tensor", "sum")
    CallRecorder._postcondition = load_method(new_tree, "Runtime", "_postcondition")
    CallRecorder._sum = new_sum
    check(report, "whole-Python-compilation-and-two-method-scope", differences)
    for dtype, requires in ((0, False), (0, True), (4, False), (4, True)):
        old, new = CallRecorder(dtype=dtype, requires=requires), CallRecorder(dtype=dtype, requires=requires)
        need(old_sum(old, old.value) is old.result and new_sum(new, new.value) is new.result,
             "legacy result wrapper")
        need(command_records(old) == command_records(new) == [[[4, 7, 31]]],
             "legacy native route unchanged")
        need(old.result._training_f64_graph == new.result._training_f64_graph
             == (dtype == 4 and requires), "legacy F64 path flag")
        check(report, "legacy-" + str(dtype) + "-" + str(int(requires)),
              dict(commands=command_records(new), f64_flag=new.result._training_f64_graph))
    fixtures = (
        ("none-keep", (2, 3), None, True, (1, 1), False),
        ("axis-inner", (2, 3), 1, False, (2,), True),
        ("negative-axis", (2, 3), -1, True, (2, 1), True),
        ("tuple-outer-inner", (2, 3, 4), (0, 2), False, (3,), False),
        ("unsorted-list", (2, 3, 4), [-1, 0], True, (1, 3, 1), True),
        ("empty-tuple-all", (2, 3), (), False, (), True),
        ("empty-list-all-keep", (2, 3), [], True, (1, 1), False),
        ("scalar-zero", (), 0, True, (), True),
        ("scalar-negative", (), -1, False, (), False),
        ("scalar-none-keep", (), None, True, (), True),
        ("empty-reduced-extent", (2, 0, 3), 1, True, (2, 1, 3), True),
        ("empty-output", (0, 3), 1, False, (0,), True),
    )
    for name, shape, dim, keepdim, output, requires in fixtures:
        recorder = CallRecorder(shape, output, requires=requires)
        result = public_sum(recorder.value, dim=dim, keepdim=keepdim)
        dims = None if dim is None else ((dim,) if type(dim) is int else tuple(dim))
        payload = b"" if not dims else struct.pack("<" + "q" * len(dims), *dims)
        expected = [[115, 31, MASK if dims is None else len(dims),
                     dict(payload_hex=payload.hex()) if dims else 0, int(keepdim), 0, 0, 0]]
        need(command_records(recorder) == [expected], "exact original115 payload: " + name)
        need(result is recorder.result and result.closed == 0 and not recorder._broken,
             "successful wrapper: " + name)
        need(not result._training_f64_graph, "no unrelated retained-admission flag")
        check(report, name, dict(commands=command_records(recorder), output=recorder.after))
    malformed = (
        ("bool-axis", True, False, TypeError),
        ("float-axis", 1.0, False, TypeError),
        ("string-axis", "1", False, TypeError),
        ("bool-in-list", [0, True], False, TypeError),
        ("too-many-axes", [0, 1, 2, 3, 4], False, ValueError),
        ("above-int64", 1 << 63, False, ValueError),
        ("below-int64", -(1 << 63) - 1, False, ValueError),
        ("non-bool-keepdim", None, 1, TypeError),
    )
    errors = []
    for name, dim, keepdim, kind in malformed:
        recorder = CallRecorder()
        error = expect_error(kind, lambda: new_sum(recorder, recorder.value, dim, keepdim),
                             "malformed argument must fail: " + name)
        need(not recorder.commands and recorder.adoptions == 0, "no reduction sent for malformed argument")
        errors.append(dict(name=name, type=type(error).__name__, message=str(error)))
    check(report, "argument-type-and-width-refusals", errors)
    refusals = []
    for dim, status in (((0, -2), 7), ((2,), 2), ((-3,), 2), ((1,), 3)):
        recorder = CallRecorder()
        recorder.native_error = FixtureNativeError(status)
        error = expect_error(FixtureNativeError, lambda: new_sum(recorder, recorder.value, dim),
                             "controlled native refusal must propagate")
        need(error is recorder.native_error and not recorder._broken and recorder.adoptions == 0,
             "original refusal object survives without a committed output")
        need(len(recorder.commands) == 1 and recorder.commands[0][0][2] == len(dim)
             and recorder.commands[0][0][3].raw == struct.pack("<" + "q" * len(dim), *dim),
             "do not normalize or remove original native axes")
        refusals.append(dict(status=error.status, commands=command_records(recorder)))
    check(report, "native-refusals-propagate-and-original-axis-payloads", refusals)
    recorder = CallRecorder(dtype=4)
    expect_error(NotImplementedError, lambda: new_sum(recorder, recorder.value, 0),
                 "new dimensioned F64 scope remains unadmitted")
    need(not recorder.commands, "unsupported dtype sends no115")
    check(report, "dimensioned-F64-remains-outside-new-scope", dict(commands=command_records(recorder)))
    failures = []
    for field, invalid in (("shape", (6,)), ("storage", 101), ("version", 1)):
        recorder = CallRecorder((2, 3), (2,), requires=True)
        recorder.after[field] = invalid
        error = expect_error(RuntimeError, lambda: new_sum(recorder, recorder.value, 1),
                             "forged success metadata must be refused")
        need(recorder._broken and recorder.result.closed == 1 and len(recorder.failure_records) == 1
             and recorder.failure_records[0]["committed"] is True,
             "committed mismatch is recorded and adopted result is cleaned")
        failures.append(dict(field=field, failure=recorder.failure_records, message=str(error)))
    check(report, "committed-metadata-mismatch-cleanup", failures)
    recorder = CallRecorder((2, 3), (2,), requires=True)
    recorder.after["shape"] = (6,)
    recorder.result.cleanup_error = ValueError("controlled cleanup failure")
    error = expect_error(RuntimeError, lambda: new_sum(recorder, recorder.value, 1),
                         "primary reply mismatch must survive cleanup failure")
    need(recorder.result.closed == 1 and len(error.__notes__) == 1
         and "controlled cleanup failure" in error.__notes__[0], "cleanup is attached to primary")
    check(report, "primary-error-retained-when-cleanup-also-fails", dict(notes=error.__notes__))
    need(len(report["checks"]) == 23, "complete fixed SOURCE-control population")
    report["status"] = "PASS_SOURCE_CONTROLS"
    report["CPython_source_compiled"] = True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--component", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.public.f32-dim-sum.source-controls.v1",
        status="FAIL", checks=[], CPython_source_compiled=False,
        call_recorder_is_explicit_fixture=True, numerical_tensor_math_performed=False,
        native_executed=False, HIA_compiler_executed=False, Torch_executed=False)
    try:
        run(args, report)
    except BaseException as error:
        report["failure"] = dict(type=type(error).__name__, message=str(error),
                                  traceback=traceback.format_exc())
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with (output / "source-report.json").open("xb") as stream:
        stream.write(raw)
        stream.flush()
    need((output / "source-report.json").read_bytes() == raw, "complete SOURCE report readback")
    print(json.dumps(dict(status=report["status"], checks=len(report["checks"]),
                          report=identity(raw)), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_SOURCE_CONTROLS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
