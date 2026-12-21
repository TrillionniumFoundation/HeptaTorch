"""Execute exact cumsum wrapper postconditions against explicit NON_NATIVE objects.
No compiler, native process, Owner allocation, Tensor math, or Torch call is used.
"""
import ast
import copy
import types


def check(runtime_source):
    rows = []
    def need(ok, label):
        if not ok:
            raise ValueError("cumsum Runtime SOURCE control: " + label)
    tree = ast.parse(runtime_source)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)
               and node.name == "Runtime"]
    need(len(classes) == 1, "one exact Runtime class")
    names = ("_cumsum", "_record_postcondition_failure", "_postcondition")
    bodies = [node for node in classes[0].body
              if isinstance(node, ast.FunctionDef) and node.name in names]
    need(len(bodies) == len(names) and {node.name for node in bodies} == set(names),
         "three exact complete production methods")
    scope = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=bodies, type_ignores=[])),
                 "<actual-cumsum-runtime-source>", "exec"), scope, scope)

    class Lock:
        def __enter__(self):
            return self
        def __exit__(self, *unused):
            return False

    class Value:
        def __init__(self, handle, cleanup_error=None):
            self._handle, self.cleanup_error = handle, cleanup_error
            self.closed, self._cumsum_grad = False, False
        def close(self):
            self.closed = True
            if self.cleanup_error is not None:
                raise self.cleanup_error

    class Runtime:
        _cumsum = scope["_cumsum"]
        _record_postcondition_failure = scope["_record_postcondition_failure"]
        _postcondition = scope["_postcondition"]
        def __init__(self, before, reply, source_after=None,
                     native_error=None, cleanup_error=None):
            self._lock, self._session = Lock(), types.SimpleNamespace(frames=0)
            self._broken, self._errors = False, []
            self.input, self.output = Value(11), Value(12, cleanup_error)
            self.before, self.reply = before, reply
            self.source_after = before if source_after is None else source_after
            self.native_error = native_error
            self.calls, self.saved, self.queries = [], [], []
            self.input_queries, self.adoptions, self.checks = 0, 0, 0
        def _check_open(self):
            self.checks += 1
            need(not self._broken, "fake Owner starts usable")
        def _drain_locked(self):
            pass
        def _require_tensor(self, value):
            need(value is self.input, "exact source belongs to the same fake Owner")
        def _metadata_locked(self, value):
            self.queries.append(value._handle)
            if value is self.input:
                self.input_queries += 1
                return copy.deepcopy(self.before if self.input_queries == 1 else self.source_after)
            need(value is self.output, "only the fake adopted result is queried")
            return copy.deepcopy(self.reply)
        def _exchange_locked(self, commands):
            self.calls.append(commands)
            self._session.frames += 1
            if self.native_error is not None:
                raise self.native_error
            return [dict(value=12, payload=b"")]
        def _adopt_locked(self, record):
            need(record == dict(value=12, payload=b""), "exact fake result record")
            self.adoptions += 1
            return self.output
        def _save_failure(self, status, error):
            self.saved.append((status, error))

    def fact(code=4, shape=(2,), strides=(1,), numel=2, tracked=1):
        return dict(dtype_code=code, dtype_width={0:4, 2:8, 4:8}[code],
            shape=shape, strides=strides, numel=numel, requires_grad=tracked,
            storage=101, version_handle=201, version=3, storage_offset=0,
            storage_numel=numel, incarnation=7, is_leaf=True,
            native_query="complete-source-query", native_dtype_query="complete-source-dtype")

    def model(name, *, before=None, change=None, source_change=None,
              dim=0, host_type=None, native_error=None, cleanup_error=None):
        before = fact() if before is None else before
        reply = dict(before, storage=102, version_handle=202, version=0,
                     incarnation=8, is_leaf=not bool(before["requires_grad"]))
        if change:
            reply.update(change)
        source_after = None if source_change is None else dict(before, **source_change)
        runtime = Runtime(before, reply, source_after, native_error, cleanup_error)
        result, caught = None, None
        try:
            result = runtime._cumsum(runtime.input, dim)
        except BaseException as error:
            caught = error
        if host_type is not None:
            need(type(caught) is host_type and runtime.calls == [] and runtime.queries == []
                 and runtime.checks == 0 and runtime.adoptions == 0,
                 name + ": original host refusal precedes all fake Owner work")
        elif native_error is not None:
            need(caught is native_error and runtime.adoptions == 0
                 and not runtime.output.closed and runtime.saved == [],
                 name + ": exact original native exception is propagated")
        elif change is not None or source_change is not None:
            need(type(caught) is RuntimeError and runtime._broken
                 and len(runtime._errors) == 1
                 and runtime._errors[0]["postcondition_failed"] is True
                 and runtime._errors[0]["rollback_claimed"] is False
                 and runtime._errors[0]["native_frame"] == 1
                 and runtime.saved == [("FAIL_NATIVE_REPLY_OR_COMMIT_POSTCONDITION", caught)]
                 and runtime.output.closed,
                 name + ": exact production poison/retention and result cleanup")
            if cleanup_error is not None:
                need(len(caught.__notes__) == 1
                     and str(cleanup_error) in caught.__notes__[0],
                     name + ": cleanup failure is separate from original postcondition error")
        else:
            need(caught is None and result is runtime.output
                 and result._cumsum_grad is bool(before["requires_grad"])
                 and not runtime._broken and not runtime.output.closed
                 and runtime._errors == [] and runtime.saved == [],
                 name + ": exact successful wrapper with tracked provenance")
        if host_type is None:
            need(runtime.calls == [[(193, 1, 1, 11, dim, 0, 0, 0)]],
                 name + ": complete original opcode193 command is unchanged")
            if native_error is None:
                need(runtime.queries == [11, 12, 11],
                     name + ": full source before, full result, full source after")
        rows.append(dict(name=name, status="PASS_EXPLICIT_NON_NATIVE_MODEL",
            before=before, reply=reply, source_after=source_after, dim=dim,
            complete_fake_commands=runtime.calls, complete_fake_queries=runtime.queries,
            broken=runtime._broken, output_closed=runtime.output.closed,
            complete_postcondition_records=runtime._errors,
            error=None if caught is None else dict(type=type(caught).__name__,
                message=str(caught), notes=list(getattr(caught, "__notes__", ())))))
    model("F32-tracked", before=fact(code=0))
    model("F64-tracked")
    model("F64-untracked", before=fact(tracked=0), dim=-1)
    model("F64-scalar", before=fact(shape=(), strides=(), numel=1))
    model("F64-empty", before=fact(shape=(2,0), strides=(1,1), numel=0), dim=-1)
    model("F64-singleton-axis", before=fact(shape=(2,1), strides=(1,1)), dim=1)
    for name, change in (
        ("wrong-floating-dtype", {"dtype_code":0, "dtype_width":4}),
        ("wrong-floating-width", {"dtype_width":4}),
        ("nonzero-new-Version", {"version":1}),
        ("changed-shape", {"shape":(1,2)}),
        ("changed-count", {"numel":1}),
        ("changed-gradient-flag", {"requires_grad":0}),
        ("Storage-alias", {"storage":101}),
        ("Version-alias", {"version_handle":201}),
        ("nonzero-output-offset", {"storage_offset":1}),
        ("incomplete-output-storage", {"storage_numel":1})):
        model(name, change=change)
    model("source-Version-changed", source_change={"version":4})
    model("source-incarnation-changed", source_change={"incarnation":8})
    model("primary-and-cleanup-failure", change={"dtype_width":4},
          cleanup_error=LookupError("explicit fake cleanup failure"))
    model("native-original-refusal", native_error=RuntimeError("explicit native refusal double"))
    for name, dim, kind in (("bool-axis", True, TypeError),
                            ("string-axis", "0", TypeError),
                            ("positive-axis-overflow", 1 << 63, OverflowError),
                            ("negative-axis-overflow", -(1 << 63)-1, OverflowError)):
        model(name, dim=dim, host_type=kind)
    return dict(schema="heptatorch.training-f64-cumsum.runtime-source-controls.v1",
        status="PASS_COMPLETE_EXPLICIT_NON_NATIVE_RUNTIME_CONTROLS",
        complete_cases=rows, cases=len(rows), complete_methods=list(names),
        actual_CPython_SOURCE=True, actual_native=False, actual_Torch=False,
        actual_process_started=False, actual_tensor_math=False, qualification_granted=False)
