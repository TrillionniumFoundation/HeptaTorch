"""Exercise real candidate methods with NON_NATIVE transport/metadata doubles."""
import argparse
import ast
import copy
import hashlib
import json
import threading
import traceback
import types
import weakref
from pathlib import Path


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def source(path):
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8")
    tree = ast.parse(text, filename=str(path))
    compile(tree, str(path), "exec", dont_inherit=True, optimize=0)
    return raw, text, tree


def named(nodes, kind, name):
    rows = [n for n in nodes if isinstance(n, kind) and n.name == name]
    need(len(rows) == 1, "one complete source definition: " + name)
    return rows[0]


def diagnostic(error):
    return dict(type=type(error).__name__, message=str(error),
                notes=list(getattr(error, "__notes__", [])),
                complete_traceback="".join(traceback.format_exception(error)))


class TensorDouble:
    def __init__(self, runtime, handle, key=None):
        self._runtime, self._handle, self._closed = runtime, handle, False
        self._training_f64_graph = False

    def _live(self):
        if self._closed:
            raise RuntimeError("synthetic closed Tensor")
        return self._runtime

    def close(self):
        self._runtime.close_attempts.append(self._handle)
        if self._runtime.close_failure is not None:
            raise self._runtime.close_failure
        self._closed = True
        self._runtime._handles.pop(self._handle, None)


class ModuleDouble:
    def __init__(self):
        pass


def handle(index):
    return (1 << 32) | (1 << 24) | index


def fact(shape, strides, count, tracked, storage, version):
    return dict(dtype_code=4, dtype_width=8, shape=tuple(shape), strides=tuple(strides),
                numel=count, requires_grad=int(tracked), is_leaf=not tracked,
                storage_offset=0, storage_numel=count, storage=storage,
                version_handle=version, version=0, incarnation=1,
                native_query="SYNTHETIC_METADATA_ONLY", native_dtype_query="SYNTHETIC_DTYPE_ONLY")


def controls(args, cases):
    runtime_raw, runtime_text, runtime_tree = source(args.runtime)
    nn_raw, unused, nn_tree = source(args.nn)
    base_raw, base_text, base_tree = source(args.base_runtime)
    runtime_cls = named(runtime_tree.body, ast.ClassDef, "Runtime")
    base_cls = named(base_tree.body, ast.ClassDef, "Runtime")
    old = ast.get_source_segment(base_text, named(base_cls.body, ast.FunctionDef, "mse_loss"))
    new = ast.get_source_segment(runtime_text, named(runtime_cls.body, ast.FunctionDef, "_mse_mean"))
    need(new == old.replace("def mse_loss(", "def _mse_mean(", 1),
         "whole original mean method preserved except its private name")
    assignments = [n for n in runtime_tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "_MSE_REDUCTIONS_COMPONENT"
                           for t in n.targets)]
    need(len(assignments) == 1, "one actual component binding")
    component = ast.literal_eval(assignments[0].value)
    namespace = dict(Tensor=TensorDouble, Module=ModuleDouble, weakref=weakref,
                     _KEY=object(), _MSE_REDUCTIONS_COMPONENT=component)
    names = ("mse_loss", "_mse_reduction", "_require_tensor", "_adopt_locked",
             "_postcondition", "_record_postcondition_failure")
    selected = [named(runtime_tree.body, ast.FunctionDef, "_need")]
    selected.extend(named(runtime_cls.body, ast.FunctionDef, name) for name in names)
    selected.append(named(nn_tree.body, ast.ClassDef, "MSELoss"))
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])),
                 args.runtime, "exec", dont_inherit=True, optimize=0), namespace)

    class OwnerDouble:
        def __init__(self, mode="none", shape=(2, 3), strides=(3, 1), count=6,
                     left_grad=True, right_grad=False, alias=False):
            self._lock = threading.RLock()
            self._proof = dict(source=dict(bytes=123, sha256="0" * 64))
            self._spec = dict(f64_mse_reductions=dict(
                schema="heptatorch.f64-mse.reductions-profile.v1",
                source=self._proof["source"], function_component=component,
                profile_id="x86-avx2-f64-mse-none-sum-ilp4-serial-v1",
                effective_sum_lanes=4, reference_threads=1,
                opcode=60121, wire_version=1, wire_format=1,
                reductions={"none": 0, "sum": 2}, node_kind=63292,
                node_modes={"mean": 0, "none": 1, "sum": 2}, public_wire_lane_argument=False))
            self.left = TensorDouble(self, handle(1))
            self.right = self.left if alias else TensorDouble(self, handle(2))
            self.result_handle = handle(3)
            self._handles = {self.left._handle: weakref.ref(self.left),
                             self.right._handle: weakref.ref(self.right)}
            left = fact(shape, strides, count, left_grad, 11, 21)
            right = copy.deepcopy(left) if alias else fact(shape, strides, count, right_grad, 12, 22)
            output = (fact(shape, strides, count, left_grad or right_grad, 13, 23)
                      if mode == "none" else fact((), (), 1, left_grad or right_grad, 13, 23))
            self.facts = {self.left._handle: left, self.right._handle: right, self.result_handle: output}
            self.calls, self.close_attempts, self.failures, self._errors = [], [], [], []
            self._broken, self.close_failure, self.source_change, self.reply_override = False, None, None, None
            self._session = types.SimpleNamespace(frames=0)
            self.mean_calls, self.mean_result = [], object()

        def _check_open(self):
            if self._broken:
                raise RuntimeError("synthetic Owner is broken")

        def _drain_locked(self):
            pass

        def _metadata_locked(self, value):
            self._require_tensor(value)
            return copy.deepcopy(self.facts[value._handle])

        def _exchange_locked(self, commands):
            self.calls.append(copy.deepcopy(commands))
            self._session.frames += 1
            if self.source_change:
                key, value = self.source_change
                self.facts[self.right._handle][key] = value
            return [self.reply_override if self.reply_override is not None
                    else dict(value=self.result_handle, payload=b"")]

        def _release_locked(self, native_handle):
            self._handles.pop(native_handle, None)

        def _save_failure(self, status, error):
            self.failures.append((status, error))

        def _mse_mean(self, left, right):
            self.mean_calls.append((left, right))
            return self.mean_result

    for name in names:
        setattr(OwnerDouble, name, namespace[name])

    def observe(label, action):
        try:
            detail = action()
        except BaseException as error:
            cases.append(dict(id=label, status="FAIL", error=diagnostic(error)))
            raise
        cases.append(dict(id=label, status="PASS", detail=detail))

    fixtures = (
        ("none-input-gradient", "none", (2, 3), (3, 1), 6, True, False, False),
        ("sum-both-gradients", "sum", (2, 3), (3, 1), 6, True, True, False),
        ("none-empty-target-gradient", "none", (2, 0, 3), (3, 3, 1), 0, False, True, False),
        ("sum-empty-target-gradient", "sum", (2, 0, 3), (3, 3, 1), 0, False, True, False),
        ("none-scalar-no-gradient", "none", (), (), 1, False, False, False),
        ("sum-scalar-no-gradient", "sum", (), (), 1, False, False, False),
        ("none-rank4", "none", (1, 1, 1, 1), (1, 1, 1, 1), 1, True, True, False),
        ("none-same-tensor", "none", (2, 3), (3, 1), 6, True, True, True),
        ("sum-same-tensor", "sum", (2, 3), (3, 1), 6, True, True, True))
    for label, mode, shape, strides, count, left_grad, right_grad, alias in fixtures:
        def action():
            r = OwnerDouble(mode, shape, strides, count, left_grad, right_grad, alias)
            result = r.mse_loss(r.left, r.right, reduction=mode)
            expected = [(60121, 1, 1, r.left._handle, r.right._handle,
                         0 if mode == "none" else 2, 0, 0)]
            need(r.calls == [expected], "one complete expected native command")
            need(result._handle == r.result_handle and not result._closed
                 and result._training_f64_graph is bool(left_grad or right_grad),
                 "adopted output and both-side gradient metadata")
            need(not r.failures and not r.close_attempts and not r._broken,
                 "successful output ownership retained")
            return dict(wire=r.calls, synthetic_only=True)
        observe(label, action)

    for explicit in (False, True):
        def action():
            r = OwnerDouble()
            out = (r.mse_loss(r.left, r.right, reduction="mean") if explicit
                   else r.mse_loss(r.left, r.right))
            need(out is r.mean_result and r.mean_calls == [(r.left, r.right)] and not r.calls,
                 "default/explicit mean dispatch to original method only")
            return dict(explicit=explicit)
        observe("original-mean-dispatch-" + str(explicit), action)

    refusals = (
        ("invalid-mode", lambda r: None, ValueError, "median"),
        ("non-string-mode", lambda r: None, TypeError, True),
        ("missing-profile", lambda r: r._spec.clear(), NotImplementedError, "none"),
        ("wrong-source", lambda r: r._spec["f64_mse_reductions"].update(
            source=dict(bytes=124, sha256="0" * 64)), NotImplementedError, "none"),
        ("wrong-component", lambda r: r._spec["f64_mse_reductions"].update(
            function_component=dict(bytes=1, sha256="1" * 64)), NotImplementedError, "none"),
        ("F32-input", lambda r: r.facts[r.left._handle].update(dtype_code=0, dtype_width=4),
         NotImplementedError, "none"),
        ("foreign-owner", lambda r: setattr(r.right, "_runtime", object()), ValueError, "none"),
        ("closed-target", lambda r: setattr(r.right, "_closed", True), RuntimeError, "none"))
    for label, configure, expected_type, mode in refusals:
        def action():
            r = OwnerDouble()
            configure(r)
            try:
                r.mse_loss(r.left, r.right, reduction=mode)
            except BaseException as error:
                need(type(error) is expected_type and not r.calls,
                     "exact public refusal before the operation command")
                return diagnostic(error)
            raise AssertionError("expected refusal accepted")
        observe(label, action)

    corruptions = (
        ("wrong-strides", lambda r: r.facts[r.result_handle].update(strides=(1, 2)), False, True),
        ("shared-Storage", lambda r: r.facts[r.result_handle].update(storage=11), False, True),
        ("shared-Version", lambda r: r.facts[r.result_handle].update(version_handle=22), False, True),
        ("nonzero-Version", lambda r: r.facts[r.result_handle].update(version=1), False, True),
        ("wrong-grad-flag", lambda r: r.facts[r.result_handle].update(requires_grad=0, is_leaf=True), False, True),
        ("changed-source", lambda r: setattr(r, "source_change", ("version", 1)), False, True),
        ("cleanup-secondary", lambda r: r.facts[r.result_handle].update(storage_offset=1), True, True),
        ("existing-input-handle", lambda r: setattr(r, "reply_override",
            dict(value=r.left._handle, payload=b"")), False, False),
        ("unexpected-payload", lambda r: setattr(r, "reply_override",
            dict(value=r.result_handle, payload=b"unexpected")), False, False))
    for label, configure, secondary, adopted in corruptions:
        def action():
            r = OwnerDouble()
            configure(r)
            if secondary:
                r.close_failure = OSError("synthetic secondary release failure")
            try:
                r.mse_loss(r.left, r.right, reduction="none")
            except BaseException as error:
                need(type(error) is RuntimeError and r._broken and len(r.calls) == 1,
                     "real postcondition fails closed after one synthetic frame")
                need(r.failures and r.failures[0][1] is error, "exact primary error retained")
                need(r.close_attempts == ([r.result_handle] if adopted else []),
                     "cleanup only for the adopted output")
                if secondary:
                    notes = getattr(error, "__notes__", [])
                    need(len(notes) == 1 and "synthetic secondary release failure" in notes[0],
                         "secondary cleanup does not replace primary failure")
                try:
                    r.mse_loss(r.left, r.right, reduction="sum")
                except RuntimeError:
                    pass
                else:
                    raise AssertionError("broken Owner accepted a later request")
                need(len(r.calls) == 1, "broken Owner sent no later operation")
                return diagnostic(error)
            raise AssertionError("corrupt synthetic reply accepted")
        observe(label, action)

    loss_type = namespace["MSELoss"]
    for mode in ("none", "mean", "sum"):
        def action():
            r = OwnerDouble(mode=mode)
            loss = loss_type(mode)
            out = loss.forward(r.left, r.right)
            need(loss.reduction == mode, "Module retains selected reduction")
            if mode == "mean":
                need(out is r.mean_result and not r.calls, "Module mean preserves original dispatch")
            else:
                need(r.calls[0][0][5] == (0 if mode == "none" else 2),
                     "Module forwards exact reduction")
            return dict(reduction=mode)
        observe("Module-" + mode, action)
    return dict(runtime=identity(runtime_raw), nn=identity(nn_raw),
                original_runtime=identity(base_raw), component=component,
                preserved_original_mean_method=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runtime", required=True)
    p.add_argument("--nn", required=True)
    p.add_argument("--base-runtime", required=True)
    p.add_argument("--report", required=True)
    args = p.parse_args()
    cases, primary = [], None
    report = dict(schema="heptatorch.f64-mse-reductions.public-adapter-controls.v1",
                  status="FAIL_ACTUAL_CPYTHON_NON_NATIVE_PUBLIC_ADAPTER_CONTROLS",
                  actual_CPython=True, actual_native=False, actual_Torch=False,
                  numerical_kernels_executed=False, qualification_granted=False)
    try:
        report.update(controls(args, cases))
        report["status"] = "PASS_ACTUAL_CPYTHON_NON_NATIVE_PUBLIC_ADAPTER_CONTROLS"
    except BaseException as error:
        primary = error
        report["error"] = diagnostic(error)
    report.update(case_count=len(cases), complete_cases=cases)
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    output = Path(args.report)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(raw)
        need(output.read_bytes() == raw, "complete report readback")
    except BaseException as persistence:
        if primary is not None:
            primary.add_note("control report persistence also failed: " + repr(persistence))
            raise primary
        raise
    print(json.dumps(dict(status=report["status"], cases=len(cases), report=identity(raw),
                          actual_native=False, actual_Torch=False, qualification_granted=False),
                     sort_keys=True))
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
