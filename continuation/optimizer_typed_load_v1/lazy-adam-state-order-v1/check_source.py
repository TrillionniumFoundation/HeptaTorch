#!/usr/bin/env python3
"""Closed CPython controls for native-backed Adam lazy-state ordering.

The fixtures execute complete owned/state/stateio/options/protocol class bodies.
Their Tensor allocation and optimizer-transport boundaries are explicit recording
seams. They do not start Runtime, HIA, Torch, or a native process and cannot grant
numerical qualification. Original raw failure cases are retained as evidence.
"""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import threading
import traceback
import types

PREFIX = "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1"
SCHEMA = "heptatorch.optimizer30.lazy-adam-state.source.v1"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def relative(root, name):
    p = PurePosixPath(name)
    need(type(name) is str and not p.is_absolute() and name == p.as_posix()
         and p.parts and all(part not in ("", ".", "..") for part in p.parts),
         "exact relative declared source path")
    path = root.joinpath(*p.parts)
    need(path.resolve(strict=True) == path and root in path.parents,
         "fixed source is physical inside the repository")
    return path

def whole(path, pin=None):
    before = path.stat(follow_symlinks=False)
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "single-link complete regular source file")
    with path.open("rb") as stream:
        raw = stream.read()
        need(stream.read(1) == b"", "complete original source EOF")
    after = path.stat(follow_symlinks=False)
    stable = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                        s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(stable(before) == stable(after) and len(raw) == after.st_size,
         "whole source remains stable while read")
    fact = dict(identity=identity(raw), size=after.st_size,
                device=after.st_dev, inode=after.st_ino,
                mode=after.st_mode, links=after.st_nlink,
                mtime_ns=after.st_mtime_ns, ctime_ns=after.st_ctime_ns)
    if pin is not None:
        need(identity(raw) == {k: pin[k] for k in ("blob_sha","bytes","sha256")},
             "exact complete fixed source identity")
    return raw, fact

def save(path, value):
    raw = encode(value)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path)
    need(saved == raw and encode(json.loads(saved)) == raw,
         "complete canonical SOURCE report physical round trip")
    return fact

def error_value(error):
    return dict(type=type(error).__name__, message=str(error), repr=repr(error),
                traceback="".join(traceback.format_exception(error)))

def function_regions(raw):
    tree = ast.parse(raw)
    lines = raw.splitlines(keepends=True)
    answer, counts = {}, {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = min([node.lineno] + [x.lineno for x in node.decorator_list])
            number = counts.get(node.name, 0)
            counts[node.name] = number + 1
            key = node.name + "#" + str(number)
            answer[key] = b"".join(lines[start-1:node.end_lineno])
    return answer

def apply_edits(raw, edits, inverse=False):
    for edit in reversed(edits) if inverse else edits:
        before = edit["after" if inverse else "before"].encode()
        after = edit["before" if inverse else "after"].encode()
        need(before and raw.count(before) == 1, "unique whole literal route")
        raw = raw.replace(before, after, 1)
    return raw

def load_context(args):
    root = Path(args.repository).resolve(strict=True)
    input_path = relative(root, PREFIX+"/source-input.json")
    need(Path(args.input).resolve(strict=True) == input_path, "one fixed SOURCE input")
    raw, input_fact = whole(input_path)
    I = json.loads(raw)
    need(I["schema"] == "heptatorch.optimizer30.lazy-adam-state.source-input.v1"
         and I["source_only"] is True and I["actual_native"] is False
         and I["actual_Torch"] is False, "closed SOURCE input boundary")
    registry = {}
    for pin in I["files"]:
        need(set(pin) == {"path","blob_sha","bytes","sha256"}
             and pin["path"] not in registry, "whole four-field source registry")
        registry[pin["path"]] = pin
    need(registry[I["program"]["path"]] == I["program"]
         and I["program"]["path"] == PREFIX+"/check_source.py"
         and Path(__file__).resolve(strict=True) == relative(root, I["program"]["path"])
         and args.self_sha256 == I["program"]["sha256"], "exact executing SOURCE program")
    rows, bodies = {}, {}
    for path, pin in registry.items():
        body, fact = whole(relative(root, path), pin)
        rows[path], bodies[path] = fact, body
    for pin in I["roles"].values():
        need(registry.get(pin["path"]) == pin, "all role pins remain exact registry entries")
    return dict(root=root, I=I, registry=registry, bodies=bodies, before=rows,
                input_fact=input_fact)

def body(context, role):
    return context["bodies"][context["I"]["roles"][role]["path"]]

def canonical_strides(shape):
    output, current = [], 1
    for size in reversed(shape):
        output.append(current)
        current *= max(size, 1)
    return tuple(reversed(output))

class SourceTensor:
    """Explicit recording-seam object, never an actual native Tensor."""
    def __init__(self, runtime, label, shape=(2,), code=0, strides=None,
                 *, grad=False, storage=None):
        runtime.serial += 1
        self._runtime, self._handle = runtime, runtime.serial
        self._closed, self.label, self.gradient = False, label, grad
        shape = tuple(shape)
        count = 1
        for size in shape:
            count *= size
        self.fact = dict(dtype_code=code, dtype_width={0:4,4:8}[code],
            shape=shape, strides=canonical_strides(shape) if strides is None else tuple(strides),
            numel=count, storage_offset=0, storage_numel=count,
            storage=self._handle if storage is None else storage,
            version_handle=self._handle, version=0,
            requires_grad=int(grad), incarnation=self._handle, is_leaf=True)
        runtime.created.append(self)
    def close(self):
        if self._closed:
            return
        self._runtime.events.append(dict(event="close", handle=self._handle, label=self.label))
        if self._runtime.fail_close_handle == self._handle:
            self._runtime.fail_close_handle = None
            raise (self._runtime.close_failure or self._runtime.failure)
        self._closed = True

class RecordingRuntime:
    def __init__(self, *, step_code=0):
        self._lock = threading.RLock()
        self._broken, self._closed = False, False
        self.serial, self.step_code = 100, step_code
        self.events, self.created, self._errors = [], [], []
        self.fail_allocation = self.fail_import = self.fail_view = None
        self.fail_close_handle = None
        self.close_failure = None
        self.allocations = self.imports = 0
        self.failure = RuntimeError("explicit controlled native-boundary refusal")
    def _require_tensor(self, value):
        need(isinstance(value, SourceTensor) and value._runtime is self
             and not value._closed, "controlled same-runtime Tensor marker")
    def _metadata_locked(self, value):
        self._require_tensor(value)
        return dict(value.fact)
    def _grad(self, parameter):
        self._require_tensor(parameter)
        self.events.append(dict(event="grad", parameter=parameter.label))
        return object() if parameter.gradient else None
    def _allocate_stage_locked(self, shape, code):
        self.allocations += 1
        self.events.append(dict(event="native-zero-allocation-seam",
            ordinal=self.allocations, shape=list(shape), dtype_code=code,
            original_opcodes=[38] if code == 0 else [38,60018,41]))
        if self.fail_allocation == self.allocations:
            raise self.failure
        return SourceTensor(self, "zero-"+str(self.allocations), shape, code)
    def _as_strided(self, value, shape, strides, storage_offset=None):
        self.events.append(dict(event="native111-view-seam", source=value._handle,
                                shape=list(shape), strides=list(strides), offset=storage_offset))
        if self.fail_view is True:
            raise self.failure
        out = SourceTensor(self, "view-"+str(value._handle), shape,
                           value.fact["dtype_code"], strides, storage=value.fact["storage"])
        out.fact["version_handle"] = value.fact["version_handle"]
        if self.fail_view == "close":
            self.fail_close_handle = value._handle
        return out
    def _postcondition(self, ok, message, **kwargs):
        need(ok, message)
    def _save_failure(self, stage, error):
        self.events.append(dict(event="original-failure-retention-seam", stage=stage,
                                error_type=type(error).__name__))

class RecordingBackend:
    def __init__(self, runtime, protocol):
        self.runtime, self.protocol = runtime, protocol
    def default_scalar_dtype_locked(self):
        self.runtime.events.append(dict(event="native60081-default-dtype-seam",
                                        result=self.runtime.step_code))
        return self.runtime.step_code
    def optimizer_locked(self, commands, *, versioned=False):
        raw = self.protocol.packet(commands, versioned=versioned)
        self.runtime.events.append(dict(event="original-optimizer-packet",
            commands=[list(command[:6]) for command in commands],
            identity=identity(raw), versioned=versioned))
        for command in commands:
            if command[0] == 60202:
                self.runtime.imports += 1
                if self.runtime.fail_import == self.runtime.imports:
                    raise self.runtime.failure
        return [dict(value=1, payload=b"") for unused in commands]
    def protocol_failure(self, message):
        raise ValueError(message)

@contextmanager
def original_modules(context, owned_role):
    prefix = "heptatorch"
    previous = {k:v for k,v in sys.modules.items()
                if k == prefix or k.startswith(prefix+".")}
    for name in list(previous):
        del sys.modules[name]
    try:
        package = types.ModuleType(prefix)
        package.__path__ = []
        sys.modules[prefix] = package
        tensors = types.ModuleType(prefix+".tensors")
        class UnconstructedRuntime:
            def __init__(self, *a, **k):
                raise AssertionError("SOURCE cannot construct an actual Runtime")
        tensors.Tensor = SourceTensor
        tensors.Runtime = UnconstructedRuntime
        tensors.NativeError = RuntimeError
        tensors._identity, tensors._need = identity, need
        tensors._decode = json.loads
        def never_read(*args, **kwargs):
            raise AssertionError("controlled module import cannot read a native package")
        tensors._read = never_read
        sys.modules[tensors.__name__] = tensors
        optimizer = types.ModuleType(prefix+"._optimizer")
        optimizer.__path__ = []
        sys.modules[optimizer.__name__] = optimizer
        modules = {}
        for name in ("protocol", "options", "state", "runtime", "stateio",
                     "loading", "owned", "adamw", "sgd"):
            role = owned_role if name == "owned" else name
            pin = context["I"]["roles"][role]
            module = types.ModuleType(prefix+"._optimizer."+name)
            module.__file__ = str(relative(context["root"], pin["path"]))
            module.__package__ = prefix+"._optimizer"
            sys.modules[module.__name__] = module
            exec(compile(body(context, role), module.__file__, "exec",
                         dont_inherit=True, optimize=0), module.__dict__)
            modules[name] = module
        yield modules
    finally:
        for name in list(sys.modules):
            if name == prefix or name.startswith(prefix+"."):
                del sys.modules[name]
        sys.modules.update(previous)

def optimizer_fixture(modules, *, code=4, second_code=0, step_code=0,
                      gradient=True, second_gradient=True, amsgrad=False,
                      algorithm=2, shape=(2,), strides=None):
    runtime = RecordingRuntime(step_code=step_code)
    p = SourceTensor(runtime, "p", shape, code, strides, grad=gradient)
    q = SourceTensor(runtime, "q", shape, second_code, strides, grad=second_gradient)
    base = modules["adamw"].AdamW if algorithm == 2 else modules["sgd"].SGD
    def membership(self):
        return self.param_groups
    def verify(self, index):
        self._runtime.events.append(dict(event="original-group-readback-seam", index=index))
    def refresh(self, index):
        self._runtime.events.append(dict(event="original-state-readback-seam", index=index))
    Controlled = type("ControlledOriginalOptimizer", (base,), dict(
        _membership_locked=membership, _verify_group_locked=verify,
        _refresh_group_locked=refresh))
    opt = Controlled.__new__(Controlled)
    if algorithm == 2:
        defaults = dict(lr=.125, betas=(.5,.25), eps=.25, weight_decay=.125,
            amsgrad=amsgrad, maximize=False, foreach=False, capturable=False,
            differentiable=False, fused=False, decoupled_weight_decay=True)
    else:
        defaults = dict(lr=.125, momentum=0., dampening=0., weight_decay=0.,
                        nesterov=False, maximize=False, foreach=False,
                        differentiable=False, fused=False)
    opt._runtime, opt._backend = runtime, RecordingBackend(runtime, modules["protocol"])
    opt._closed, opt._closing, opt._busy = False, False, False
    opt.defaults = dict(defaults)
    opt.param_groups = [dict(defaults, params=[p]), dict(defaults, params=[q])]
    opt._native_groups = [dict(defaults), dict(defaults)]
    opt._configs = [opt._config_words(defaults), opt._config_words(defaults)]
    opt._members = [tuple((v._handle, v.fact["incarnation"], v.fact["shape"],
                          v.fact["dtype_code"], v.fact["dtype_width"]) for v in [p]),
                    tuple((v._handle, v.fact["incarnation"], v.fact["shape"],
                          v.fact["dtype_code"], v.fact["dtype_width"]) for v in [q])]
    opt._unique_groups = [(p,), (q,)]
    opt._locations = {p:(0,0), q:(1,0)}
    opt._native_states = {p:(0,(0,0,0,0)), q:(0,(0,0,0,0))}
    opt._handles, opt._closed_groups = [801,802], [False,False]
    opt._state = modules["state"]._StateMap(opt)
    opt._last_step = None
    return opt, runtime, p, q

def expect_error(action, expected):
    try:
        action()
    except expected as error:
        return error
    raise ValueError("expected original exception was not raised")

def plain_events(runtime):
    result = []
    for row in runtime.events:
        copy = dict(row)
        if "commands" in copy:
            copy["commands"] = [[x.hex() if isinstance(x, bytes) else
                (dict(payload=x.data.hex()) if hasattr(x, "data") else x)
                for x in command] for command in copy["commands"]]
        result.append(copy)
    return result

def state_summary(modules, opt, parameter):
    value = opt._state.get(parameter)
    if value is None:
        return None
    raw = modules["state"].raw_state(value)
    return {key:dict(handle=item._handle, dtype_code=item.fact["dtype_code"],
                    shape=list(item.fact["shape"]), strides=list(item.fact["strides"]),
                    version=item.fact["version"], closed=item._closed)
            for key,item in raw.items()}


def run_controls(context, output):
    rows = []
    def check(name, action):
        row = dict(name=name, status="ENTERED")
        rows.append(row)
        try:
            row["complete_result"] = action()
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["complete_error"] = error_value(error)
            raise
    context["control_rows"] = rows
    proof = json.loads(body(context, "derivation"))
    original, candidate = body(context, "owned_before"), body(context, "owned_candidate")

    def route_control():
        need(identity(original) == proof["before_identity"]
             and identity(candidate) == proof["after_identity"],
             "whole candidate endpoints")
        need(len(proof["edits"]) == 3
             and apply_edits(original, proof["edits"]) == candidate
             and apply_edits(candidate, proof["edits"], inverse=True) == original,
             "complete three-literal forward and inverse")
        before, after = function_regions(original), function_regions(candidate)
        additions = set(after) - set(before)
        need(additions == {"_adam_state_strides#0", "_initialize_adam_state_locked#0",
                           "publish_zero#0"}, "exact two methods and one nested helper")
        preserved = {}
        for name, raw in before.items():
            if name != "step#0":
                need(after[name] == raw, "complete original function body "+name)
                preserved[name] = identity(raw)
        need(len(after) == len(before)+3, "exact whole function population")
        return dict(before=identity(original), after=identity(candidate),
                    complete_original_bodies=preserved,
                    original_step=identity(before["step#0"]),
                    candidate_step=identity(after["step#0"]), additions=sorted(additions))
    check("whole-three-edit-forward-inverse-and-original-methods", route_control)

    def evidence_control():
        raw = body(context, "original_cases")
        tree = ast.parse(raw)
        node, = [x for x in tree.body if isinstance(x, ast.FunctionDef)
                 and x.name == "comparison_view"]
        lines = raw.splitlines(keepends=True)
        function = b"".join(lines[node.lineno-1:node.end_lineno])
        namespace = {}
        exec(compile(function, "<complete-original-comparison-view>", "exec",
                     dont_inherit=True, optimize=0), namespace)
        actual, views = [], []
        for role, backend, keys in (
                ("case_native_a","native",[0]), ("case_native_b","native",[0]),
                ("case_reference","pinned-Torch",[0,1])):
            value = json.loads(body(context, role))
            need(value["id"] == "typed-mixed-ordered-failure"
                 and value["schema"] == "heptatorch.optimizer3924.typed-state.actual-shared-scenario.v1"
                 and value["status"] == "PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"
                 and value["backend"] == backend
                 and value["facts"]["optimizer_state"]["state_keys"] == keys
                 and value["facts"]["p_version_delta"] == 2
                 and value["facts"]["q_version_delta"] == 0
                 and len(value["errors"]) == 1
                 and value["errors"][0]["type"] == "KeyError"
                 and value["errors"][0]["label"] == "later typed group missing lr",
                 "exact complete original case27 evidence")
            actual.append(value)
            views.append(namespace["comparison_view"](value))
        need(encode(views[0]) == encode(views[1]) and encode(views[0]) != encode(views[2]),
             "original views retain actual native/reference state difference")
        entries = dict(actual[2]["facts"]["optimizer_state"]["state"]["ordered_mapping"])
        q = dict(entries[1]["ordered_mapping"])
        need(list(q) == ["step","exp_avg","exp_avg_sq"]
             and all(x["dtype"] == "float32" and x["version"] == 0
                     and set(bytes.fromhex(x["logical_hex"])) <= {0}
                     for x in q.values()),
             "complete reference later-group state is real zero F32 state at Version0")
        return dict(original_comparison_view=identity(function),
                    original_complete_views=views, strict_native_reference_equal=False,
                    old_failure_reclassified=False, numerical_qualification=False)
    check("actual-three-case27-failure-evidence-and-original-view", evidence_control)

    def upstream_control():
        raw = body(context, "torch_adam")
        tree = ast.parse(raw)
        cls, = [x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == "Adam"]
        step, = [x for x in cls.body if isinstance(x, ast.FunctionDef) and x.name == "step"]
        init, = [x for x in cls.body if isinstance(x, ast.FunctionDef) and x.name == "_init_group"]
        loops = [x for x in ast.walk(step) if isinstance(x, ast.For)
                 and isinstance(x.target, ast.Name) and x.target.id == "group"]
        loop, = loops
        statements = loop.body
        beta = [i for i,x in enumerate(statements) if isinstance(x, ast.Assign)
                and isinstance(x.value, ast.Subscript)
                and isinstance(x.value.value, ast.Name) and x.value.value.id == "group"
                and isinstance(x.value.slice, ast.Constant) and x.value.slice.value == "betas"]
        init_calls = [i for i,x in enumerate(statements) if any(
            isinstance(y, ast.Call) and isinstance(y.func, ast.Attribute)
            and y.func.attr == "_init_group" for y in ast.walk(x))]
        lr_calls = [i for i,x in enumerate(statements) if any(
            isinstance(y, ast.keyword) and y.arg == "lr"
            and isinstance(y.value, ast.Subscript)
            and isinstance(y.value.slice, ast.Constant) and y.value.slice.value == "lr"
            for y in ast.walk(x))]
        need(len(beta) == len(init_calls) == len(lr_calls) == 1
             and beta[0] < init_calls[0] < lr_calls[0],
             "fixed actual wheel Adam reads betas, initializes group, then reads lr")
        assignments = [x for x in ast.walk(init) if isinstance(x, ast.Assign)
                       and any(isinstance(t, ast.Subscript)
                           and isinstance(t.value, ast.Name) and t.value.id == "state"
                           for t in x.targets)]
        fields = [(x.lineno, t.slice.value) for x in assignments for t in x.targets
                  if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)
                  and t.value.id == "state" and isinstance(t.slice, ast.Constant)]
        need([name for unused,name in sorted(fields)] ==
             ["step","exp_avg","exp_avg_sq","max_exp_avg_sq"],
             "original lazy state field creation order")
        return dict(whole_Torch_source=identity(raw), beta_statement=beta[0],
                    initialization_statement=init_calls[0], lr_statement=lr_calls[0],
                    original_field_order=[name for unused,name in sorted(fields)],
                    actual_Torch_executed=False)
    check("fixed-Torch-beta-init-lr-order", upstream_control)

    with original_modules(context, "owned_before") as old_modules:
        def old_failure():
            opt, runtime, p, q = optimizer_fixture(old_modules)
            del opt.param_groups[1]["lr"]
            error = expect_error(opt.step, KeyError)
            need(error.args == ("lr",) and runtime.allocations == 0
                 and opt._state.get(q) is None
                 and opt._last_step["completed_groups"] == [0]
                 and opt._last_step["current_group"] == 1 and not opt._busy,
                 "actual old complete step reaches lr before any new initializer")
            return dict(error=dict(type=type(error).__name__, args=list(error.args)),
                        events=plain_events(runtime), completed_groups=[0],
                        q_state=None, native_operation_seams_only=True)
        check("original-owned-reproduces-missing-lr-before-initialization", old_failure)

    with original_modules(context, "owned_candidate") as modules:
        def later_failure():
            opt, runtime, p, q = optimizer_fixture(modules)
            before = dict(q.fact)
            del opt.param_groups[1]["lr"]
            error = expect_error(opt.step, KeyError)
            qp, pp = state_summary(modules,opt,q), state_summary(modules,opt,p)
            need(error.args == ("lr",) and list(qp) == list(pp) ==
                 ["step","exp_avg","exp_avg_sq"] and q.fact == before
                 and [x["dtype_code"] for x in qp.values()] == [0,0,0]
                 and all(x["version"] == 0 and not x["closed"] for x in qp.values())
                 and opt._native_states[q][0] == 14
                 and opt._last_step["completed_groups"] == [0]
                 and opt._last_step["current_group"] == 1 and not opt._busy,
                 "later state exists before lr without stepping later parameter")
            steps = [x for x in runtime.events if x["event"] == "original-optimizer-packet"
                     and x["commands"][0][0] == 72]
            need([x["commands"][0][1] for x in steps] == [801],
                 "only first group original native step was requested")
            return dict(error=dict(type=type(error).__name__, args=list(error.args)),
                        p_state=pp,q_state=qp,events=plain_events(runtime))
        check("candidate-later-missing-lr-keeps-native-backed-state", later_failure)

        def first_failure():
            opt, runtime, p, q = optimizer_fixture(modules)
            del opt.param_groups[0]["lr"]
            error = expect_error(opt.step, KeyError)
            need(error.args == ("lr",) and list(state_summary(modules,opt,p)) ==
                 ["step","exp_avg","exp_avg_sq"] and opt._state.get(q) is None
                 and opt._last_step["completed_groups"] == []
                 and not any(x["event"] == "original-optimizer-packet"
                             and x["commands"][0][0] == 72 for x in runtime.events),
                 "first missing lr retains initialized state without any step")
            return dict(state=state_summary(modules,opt,p),events=plain_events(runtime))
        check("missing-lr-first-group-keeps-state-without-step", first_failure)

        def absent_gradient():
            opt,runtime,p,q = optimizer_fixture(modules,gradient=False,second_gradient=False)
            del opt.param_groups[1]["lr"]
            error = expect_error(opt.step, KeyError)
            need(error.args == ("lr",) and runtime.allocations == 0
                 and len(opt._state) == 0 and opt._last_step["completed_groups"] == [0],
                 "empty participation does not create Adam state")
            return dict(events=plain_events(runtime),state_keys=[])
        check("no-gradient-missing-lr-creates-no-state", absent_gradient)

        def existing_state():
            opt,runtime,p,q = optimizer_fixture(modules,gradient=False)
            opt._initialize_adam_state_locked(opt.param_groups[1],[q])
            before, allocations, imports = state_summary(modules,opt,q),runtime.allocations,runtime.imports
            del opt.param_groups[1]["lr"]
            error = expect_error(opt.step, KeyError)
            need(error.args == ("lr",) and state_summary(modules,opt,q) == before
                 and runtime.allocations == allocations and runtime.imports == imports,
                 "existing complete state objects are preserved without replacement")
            return dict(state=before, allocations=allocations, events=plain_events(runtime))
        check("existing-state-is-never-reinitialized", existing_state)

        def independent_dtype():
            opt,runtime,p,q = optimizer_fixture(modules,code=0,step_code=4)
            del opt.param_groups[0]["lr"]
            expect_error(opt.step, KeyError)
            state = state_summary(modules,opt,p)
            need([x["dtype_code"] for x in state.values()] == [4,0,0]
                 and state["step"]["shape"] == []
                 and all(state[k]["shape"] == [2] for k in ("exp_avg","exp_avg_sq")),
                 "native default scalar dtype is independent of moment dtype")
            return dict(state=state,events=plain_events(runtime))
        check("independent-default-F64-step-and-F32-moments", independent_dtype)

        def amsgrad():
            opt,runtime,p,q = optimizer_fixture(modules,amsgrad=True)
            del opt.param_groups[0]["lr"]
            expect_error(opt.step, KeyError)
            state = state_summary(modules,opt,p)
            need(list(state) == ["step","exp_avg","exp_avg_sq","max_exp_avg_sq"]
                 and opt._native_states[p][0] == 30 and runtime.allocations == 4,
                 "original AMSGrad field mask30 is imported before lr")
            return dict(state=state,events=plain_events(runtime))
        check("amsgrad-first-use-four-fields", amsgrad)

        def duplicate():
            opt,runtime,p,q = optimizer_fixture(modules,second_gradient=False)
            opt.param_groups[0]["params"] = [p,p]
            opt._members[0] = opt._members[0] * 2
            del opt.param_groups[0]["lr"]
            expect_error(opt.step, KeyError)
            need(runtime.allocations == 3 and len(opt._state) == 1
                 and list(state_summary(modules,opt,p)) == ["step","exp_avg","exp_avg_sq"],
                 "duplicate occurrences share exactly one original state entry")
            return dict(state=state_summary(modules,opt,p),events=plain_events(runtime))
        check("same-group-duplicate-initializes-one-state", duplicate)

        def sgd():
            opt,runtime,p,q = optimizer_fixture(modules,code=0,algorithm=0)
            del opt.param_groups[1]["lr"]
            error = expect_error(opt.step, KeyError)
            need(error.args == ("lr",) and runtime.allocations == 0 and len(opt._state) == 0,
                 "SGD retains its original complete step route")
            return dict(events=plain_events(runtime),state_keys=[])
        check("SGD-complete-step-never-enters-Adam-helper", sgd)

        def unsupported():
            opt,runtime,p,q = optimizer_fixture(modules)
            opt.param_groups[0]["fused"] = True
            error = expect_error(opt.step, NotImplementedError)
            need(runtime.allocations == 0 and len(opt._state) == 0,
                 "unsupported profile remains on original validation route")
            return dict(error_type=type(error).__name__,events=plain_events(runtime))
        check("unsupported-original-profile-has-no-new-state", unsupported)

        def allocation_refusal():
            opt,runtime,p,q = optimizer_fixture(modules)
            runtime.fail_allocation = 3
            error = expect_error(opt.step, RuntimeError)
            state = state_summary(modules,opt,p)
            need(error is runtime.failure and list(state) == ["step","exp_avg"]
                 and all(not x["closed"] for x in state.values())
                 and opt._last_step["completed_groups"] == [] and not opt._busy,
                 "allocation failure preserves prior published fields and primary")
            return dict(state=state,events=plain_events(runtime),same_primary=True)
        check("native-allocation-refusal-keeps-published-prefix", allocation_refusal)

        def import_refusal():
            opt,runtime,p,q = optimizer_fixture(modules)
            runtime.fail_import = 1
            error = expect_error(opt.step, RuntimeError)
            state = state_summary(modules,opt,p)
            created = runtime.created[2:]
            need(error is runtime.failure and list(state) == ["step","exp_avg"]
                 and len(created) == 3
                 and [x._closed for x in created] == [False,False,True]
                 and opt._native_states[p] == (0,(0,0,0,0)) and not opt._busy,
                 "unacknowledged native import closes only the unpublished final tensor")
            before_publication = dict(state=state,events=plain_events(runtime),same_primary=True)
            kept, runtime2, p2, q2 = optimizer_fixture(modules)
            original_guard = kept._guard_committed_readback
            commits = [0]
            def after_commit(action, stage):
                value = original_guard(action, stage)
                if stage == "Python state dictionary commit":
                    commits[0] += 1
                    if commits[0] == 3:
                        raise runtime2.failure
                return value
            kept._guard_committed_readback = after_commit
            error2 = expect_error(kept.step, RuntimeError)
            retained = state_summary(modules,kept,p2)
            need(error2 is runtime2.failure and list(retained) ==
                 ["step","exp_avg","exp_avg_sq"]
                 and all(not x["closed"] for x in retained.values())
                 and kept._native_states[p2][0] == 14 and not kept._busy,
                 "an error after real Python retention never closes retained values")
            return dict(before_publication=before_publication,
                        after_python_retention=dict(state=retained,
                            events=plain_events(runtime2),same_primary=True))
        check("native-import-refusal-closes-only-unpublished-value", import_refusal)

        def view_refusal():
            opt,runtime,p,q = optimizer_fixture(modules,shape=(2,3),strides=(1,2))
            runtime.fail_view = True
            error = expect_error(opt.step, RuntimeError)
            created = runtime.created[2:]
            need(error is runtime.failure
                 and list(state_summary(modules,opt,p)) == ["step"]
                 and len(created) == 2
                 and [x._closed for x in created] == [False,True] and not opt._busy,
                 "view failure retains published scalar and closes unbound stage")
            clean = dict(state=state_summary(modules,opt,p),
                         events=plain_events(runtime),same_primary=True)
            other,runtime2,p2,q2 = optimizer_fixture(modules,shape=(2,3),strides=(1,2))
            runtime2.fail_view = True
            runtime2.fail_close_handle = runtime2.serial + 2
            runtime2.close_failure = OSError("controlled unpublished-stage close failure")
            error2 = expect_error(other.step, RuntimeError)
            need(error2 is runtime2.failure
                 and any("controlled unpublished-stage close failure" in x
                         for x in getattr(error2,"__notes__",[]))
                 and list(state_summary(modules,other,p2)) == ["step"]
                 and not other._busy, "cleanup error is a note on the original primary")
            return dict(clean_cleanup=clean,secondary_cleanup_failure=dict(
                state=state_summary(modules,other,p2),events=plain_events(runtime2),
                primary_is_original=True,notes=list(getattr(error2,"__notes__",[]))))
        check("native-view-refusal-keeps-step-and-closes-stage", view_refusal)

        def stage_close_refusal():
            opt,runtime,p,q = optimizer_fixture(modules,shape=(2,3),strides=(1,2))
            runtime.fail_view = "close"
            error = expect_error(opt.step, RuntimeError)
            created = runtime.created[2:]
            need(error is runtime.failure
                 and list(state_summary(modules,opt,p)) == ["step"]
                 and len(created) == 3
                 and [x._closed for x in created] == [False,True,True] and not opt._busy,
                 "failed temporary close retains primary and cleans both unbound tensors")
            return dict(state=state_summary(modules,opt,p),events=plain_events(runtime),
                        same_primary=True)
        check("temporary-stage-close-refusal-cleans-unpublished-capabilities", stage_close_refusal)

        def geometry():
            cases = [
                ((),(),()), ((2,),(1,),(1,)), ((1,),(99,),(99,)),
                ((0,3),(100,20),(100,20)), ((2,3),(1,2),(1,2)),
                ((2,3),(10,2),(3,1)), ((2,3),(0,1),(3,1)),
                ((2,3),(1,1),(1,2)), ((2,1,3),(3,100,1),(3,100,1)),
                ((2,3,4,5),(60,1,15,3),(60,1,15,3))]
            records = []
            for shape,strides,expected in cases:
                result = modules["owned"]._OwnedOptimizer._adam_state_strides(shape,strides)
                need(result == expected, "fixed preserve-format metadata case")
                records.append(dict(shape=list(shape),strides=list(strides),
                                    result=list(result),expected=list(expected)))
            return dict(complete_metadata_only_cases=records,actual_Tensor_values=False)
        check("fixed-preserve-format-layout-controls", geometry)

    def providers():
        expected = context["I"]["provider_regions"]
        output = []
        for row in expected:
            raw = body(context,row["role"])
            tree = ast.parse(raw)
            cls = next(x for x in tree.body if isinstance(x,ast.ClassDef)
                       and x.name == row["class"])
            node, = [x for x in cls.body if isinstance(x,ast.FunctionDef)
                     and x.name == row["function"]]
            lines = raw.splitlines(keepends=True)
            start = min([node.lineno]+[x.lineno for x in node.decorator_list])
            region = b"".join(lines[start-1:node.end_lineno])
            need(identity(region) == row["identity"], "complete unchanged native provider")
            output.append(dict(role=row["role"],class_name=row["class"],
                               function=row["function"],identity=identity(region)))
        need(len(output) == 6, "six original allocation/import/provider regions")
        return dict(complete_original_provider_bodies=output,
                    original_HIA_operators=[38,60018,41,111,60081,60202],
                    actual_native_execution=False)
    check("full-native-allocation-providers-and-transport-unchanged", providers)

    def physical_rejection():
        directory = output/"whole-source-file-control"
        directory.mkdir()
        good, wrong = directory/"candidate.py", directory/"changed.py"
        for path, raw in ((good,candidate),(wrong,b"#"+candidate[1:])):
            with path.open("xb") as stream:
                stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        pin = context["I"]["roles"]["owned_candidate"]
        raw, fact = whole(good,pin)
        need(raw == candidate, "real complete correct candidate source round trip")
        # Replace the first byte with a different ASCII byte of the same width.
        need(candidate[:1] != b"#", "fixed source mutation really changes the byte")
        error = expect_error(lambda: whole(wrong,pin), ValueError)
        return dict(correct=fact, changed=whole(wrong)[1],
                    rejected_type=type(error).__name__,same_size=True)
    check("actual-file-whole-identity-rejects-same-length-mutation", physical_rejection)
    need([x["name"] for x in rows] == context["I"]["expected_control_names"]
         and len(rows) == 20 and all(x["status"] == "PASS" for x in rows),
         "complete closed twenty SOURCE controls")
    return rows

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--self-sha256", required=True)
    args = parser.parse_args()
    output = Path(args.output)
    need(not output.exists(), "fresh independent SOURCE output directory")
    output.mkdir(parents=True)
    output = output.resolve(strict=True)
    root = Path(args.repository).resolve(strict=True)
    need(output != root and root not in output.parents,
         "SOURCE output remains outside the fixed repository")
    report = dict(schema=SCHEMA,status="ENTERED",source_only=True,
        actual_CPython=True,actual_native=False,actual_Torch=False,actual_HIA=False,
        actual_Runtime_constructed=False,actual_Tensor_operations=False,
        original_comparison_modified=False,original_cases_modified=False,
        original_numeric_qualification=False,old_failure_reclassified=False,
        recording_seams_only=True,compiled=[],checks=[],
        primary_present=False,complete_retention_errors=[])
    context, primary = None, None
    try:
        context = load_context(args)
        report["complete_input"] = context["input_fact"]
        report["complete_fixed_inputs_before"] = context["before"]
        for pin in context["I"]["files"]:
            if pin["path"].endswith(".py"):
                compile(context["bodies"][pin["path"]],pin["path"],"exec",
                        dont_inherit=True,optimize=0)
                report["compiled"].append(pin)
        need(len(report["compiled"]) == context["I"]["compiled_python_count"],
             "complete exact declared Python compile population")
        report["checks"] = run_controls(context,output)
        report.update(status="PASS_ACTUAL_ADAM_LAZY_STATE_ORDER_SOURCE_ONLY",
                      complete_control_count=20)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ADAM_LAZY_STATE_ORDER_SOURCE"
        if context is not None:
            report["checks"] = context.get("control_rows",[])
    finally:
        if context is not None:
            after = {}
            try:
                for path,pin in context["registry"].items():
                    raw,fact = whole(relative(root,path),pin)
                    need(raw == context["bodies"][path] and fact == context["before"][path],
                         "every complete fixed source input remains unchanged")
                    after[path] = fact
                report["complete_fixed_inputs_after"] = after
                report["all_complete_inputs_unchanged"] = True
            except BaseException as error:
                report["complete_retention_errors"].append(error_value(error))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("SOURCE complete input retention also failed: "+repr(error))
        if primary is not None:
            report["status"] = "FAIL_ADAM_LAZY_STATE_ORDER_SOURCE"
            report["primary_present"] = True
            report["complete_primary"] = error_value(primary)
        try:
            save(output/"source-report.json",report)
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete SOURCE report retention also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(report["status"],flush=True)

if __name__ == "__main__":
    main()
