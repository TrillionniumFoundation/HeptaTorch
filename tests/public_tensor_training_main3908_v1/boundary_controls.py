"""Bounded SOURCE-only controls for clone postconditions and per-case scalar defaults.
The real Runtime methods are AST-extracted. Every Owner and native call below is fake.
"""
import ast
import copy
import traceback


def check(runtime_source, case_source):
    results = []
    def need(ok, label):
        if not ok:
            raise ValueError("training boundary SOURCE control: " + label)
    tree = ast.parse(runtime_source)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Runtime"]
    need(len(classes) == 1, "one complete Runtime class")
    methods = [node for node in classes[0].body if isinstance(node, ast.FunctionDef) and node.name == "_clone"]
    need(len(methods) == 1, "one complete clone method")
    scope = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=methods, type_ignores=[])),
                 "<actual-training-clone-source>", "exec"), scope, scope)
    clone = scope["_clone"]
    class Lock:
        def __enter__(self):
            return self
        def __exit__(self, *unused):
            return False
    class Value:
        def __init__(self, handle, cleanup=False):
            self._handle, self.cleanup, self.closed = handle, cleanup, False
            self._training_f64_graph = False
        def close(self):
            self.closed = True
            if self.cleanup:
                raise LookupError("explicit fake cleanup failure")
    class Runtime:
        def __init__(self, before, after, source_after=None, cleanup=False):
            self._lock = Lock()
            self.input, self.output = Value(11), Value(12, cleanup)
            self.before, self.after = before, after
            self.source_after = before if source_after is None else source_after
            self.input_queries, self.exchanges, self.failures = 0, [], []
        def _check_open(self):
            pass
        def _drain_locked(self):
            pass
        def _require_tensor(self, value):
            need(value is self.input, "same fake Owner input")
        def _metadata_locked(self, value):
            if value is self.input:
                self.input_queries += 1
                return copy.deepcopy(self.before if self.input_queries == 1 else self.source_after)
            need(value is self.output, "same fake Owner output")
            return copy.deepcopy(self.after)
        def _exchange_locked(self, records):
            self.exchanges.append(records)
            return [dict(value=12, payload=b"")]
        def _adopt_locked(self, record):
            need(record == dict(value=12, payload=b""), "exact fake clone reply")
            return self.output
        def _postcondition(self, passed, message):
            if not passed:
                error = RuntimeError(message)
                self.failures.append(error)
                raise error
    def fact(dtype=4, shape=(2,2), strides=(2,1), numel=4):
        return dict(dtype_code=dtype, dtype_width=8 if dtype == 4 else 4,
                    shape=shape, strides=strides, numel=numel, requires_grad=1,
                    storage=201, version_handle=301, version=3,
                    storage_offset=0, storage_numel=numel, incarnation=7,
                    complete_source_query="source-metadata")
    variants = [("F32", dict(dtype=0), None), ("F64", {}, None),
                ("empty", dict(shape=(2,0,3), strides=(3,3,1), numel=0), None),
                ("noncontiguous", dict(strides=(1,2)), "before"),
                ("unsupported-dtype", dict(dtype=2), "before"),
                ("source-Version-changed", {}, "source"),
                ("Storage-alias", {}, "storage"),
                ("Version-alias", {}, "version_handle"),
                ("fresh-Version-nonzero", {}, "version"),
                ("nonzero-output-offset", {}, "storage_offset"),
                ("incomplete-output-storage", {}, "storage_numel"),
                ("primary-and-cleanup-failure", {}, "cleanup")]
    for label, options, refusal in variants:
        before = fact(**options)
        after = dict(before, storage=202, version_handle=302, version=0,
                     storage_offset=0, storage_numel=before["numel"], incarnation=8)
        changed = None
        if refusal == "source":
            changed = dict(before, version=4)
        elif refusal in ("storage", "version_handle"):
            after[refusal] = before[refusal]
        elif refusal in ("version", "storage_offset"):
            after[refusal] = 1
        elif refusal == "storage_numel":
            after[refusal] += 1
        elif refusal == "cleanup":
            after["storage"] = before["storage"]
        runtime = Runtime(before, after, changed, refusal == "cleanup")
        error = None
        try:
            result = clone(runtime, runtime.input)
        except BaseException as caught:
            error = caught
        if refusal is None:
            need(error is None and result is runtime.output and not result.closed,
                 label + " valid clone returns")
            need(result._training_f64_graph is (before["dtype_code"] == 4),
                 label + " exact typed provenance")
        elif refusal == "before":
            need(isinstance(error, NotImplementedError) and not runtime.exchanges
                 and not runtime.output.closed, label + " refuses before native18")
        else:
            need(type(error) is RuntimeError and runtime.failures == [error]
                 and runtime.output.closed, label + " retains the first invariant failure")
            if refusal == "cleanup":
                need(len(error.__notes__) == 1 and "fake cleanup failure" in error.__notes__[0],
                     label + " preserves the separate cleanup failure")
        if refusal != "before":
            need(runtime.exchanges == [[(18,11)]], label + " one native18 call")
        results.append(dict(label=label, status="PASS_EXPLICIT_NON_NATIVE_MODEL",
            complete_before=before, complete_reply=after, complete_source_after=changed,
            exchanges=runtime.exchanges, input_queries=runtime.input_queries,
            output_closed=runtime.output.closed,
            error=None if error is None else dict(type=type(error).__name__, message=str(error),
                notes=list(getattr(error,"__notes__",())))))
    parsed = ast.parse(case_source)
    wrappers = [node for node in parsed.body if isinstance(node,ast.FunctionDef) and node.name == "scenario"]
    need(len(wrappers) == 1, "one exact per-case default wrapper")
    class Backend:
        kind = "native"
        def __init__(self, prior, mode):
            self.current, self.mode, self.frames, self.sets = prior, mode, 0, 0
            self.runtimes, self.calls = [(self,"fake-owner")], []
            self.primary = ValueError("explicit original case failure")
        def frame_position(self):
            return self.frames
        def scalar_default(self, dtype=None):
            if dtype is not None:
                self.sets += 1
                self.frames += 1
                self.calls.append((60080, dtype))
                self.current = dtype
                if self.mode == "configure-fails" and self.sets == 1:
                    raise self.primary
                if self.mode in ("restore-fails", "both-fail") and self.sets == 2:
                    raise LookupError("explicit default restoration failure")
            self.frames += 1
            self.calls.append((60081, self.current))
            if self.mode == "observe-fails" and dtype is None:
                raise self.primary
            return self.current
    def body(B, name):
        need(B.current == "float32", "the original case starts with exact F32 default")
        result = dict(id=name, facts={}, assertions=[], errors=[], native_only={})
        B.training_partial = result
        if B.mode in ("case-fails", "both-fail"):
            raise B.primary
        if B.mode == "body-changes-default":
            B.current = "float64"
        return result
    namespace = dict(CASE_NAMES=("fixture",), _scenario=body, traceback=traceback)
    exec(compile(ast.fix_missing_locations(ast.Module(body=wrappers, type_ignores=[])),
                 "<actual-per-case-default-source>", "exec"), namespace, namespace)
    wrapper = namespace["scenario"]
    for prior,mode in (("float32","success"),("float64","success"),
                       ("float32","body-changes-default"),("float64","case-fails"),
                       ("float64","configure-fails"),("float64","restore-fails"),
                       ("float64","both-fail"),("float64","observe-fails")):
        B, error, result = Backend(prior,mode), None, None
        try:
            result = wrapper(B,"fixture")
        except BaseException as caught:
            error = caught
        policy = B.training_partial["default_dtype_policy"]
        if mode in ("case-fails","configure-fails","both-fail","observe-fails"):
            need(error is B.primary, mode + " retains exact original exception object")
        elif mode == "restore-fails":
            need(type(error) is LookupError, mode + " fails the otherwise successful case")
        else:
            need(error is None and result is B.training_partial
                 and result["facts"]["scalar_default_policy"] ==
                     dict(required="float32", configured="float32", restored_to_before=True),
                 mode + " configured and restored source result")
        if mode != "observe-fails":
            need(B.current == prior and B.sets == 2, mode + " attempts exact prior restoration")
        else:
            need(B.sets == 0, mode + " failed initial query does not invent a setter")
        if mode == "both-fail":
            need(len(error.__notes__) == 1 and policy["restoration_failure"]["type"] == "LookupError",
                 "secondary restoration failure is preserved without masking the primary")
        results.append(dict(label=prior+"-"+mode,status="PASS_EXPLICIT_NON_NATIVE_MODEL",
            complete_calls=B.calls, complete_policy=policy, current=B.current,
            error=None if error is None else dict(type=type(error).__name__,message=str(error),
                notes=list(getattr(error,"__notes__",())))))
    return dict(schema="heptatorch.training-boundaries.source-controls.v1",
        status="PASS_COMPLETE_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS",
        complete_cases=results, cases=len(results), actual_native=False,
        actual_Torch=False, no_actual_Owner_or_tensor=True)
