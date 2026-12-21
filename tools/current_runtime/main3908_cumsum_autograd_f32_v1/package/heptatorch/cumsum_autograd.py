"""Separate public F32 rank0..4 cumsum autograd candidate.

All numerical work and gradient accumulation execute in the independently
compiled HIA candidate. Importing starts no native process. The original
heptatorch.tensors module and forward-only224 profile remain unchanged.
"""
from contextvars import ContextVar
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import struct
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import weakref
from . import values as _values

_HERE = Path(__file__).resolve().parent
_SPEC = {"bytes":4332,"sha256":"5282397ec6891046cac1c00d8a71fa070d792993ddb42942da8403647d2bb13e"}
_ACTIVE = ContextVar("heptatorch_cumsum_ad_f32_runtime", default=None)
_KEY = object()
_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
__all__ = ("Runtime", "Tensor", "NativeError", "tensor")


class NativeError(RuntimeError):
    """A real HTORSP03 refusal, retaining the original HIA status."""
    def __init__(self, status, opcodes):
        self.status, self.opcodes = int(status), tuple(opcodes)
        super().__init__("HIA tensor request refused with status " + str(self.status)
                         + " for opcodes " + repr(self.opcodes))


def _need(ok, message):
    if not ok:
        raise RuntimeError("HeptaTorch Tensor: " + message)


def _identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def _read(path, expected=None):
    import stat
    path = Path(path).absolute()
    before = path.lstat()
    _need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
          "canonical regular input required: " + str(path))
    with path.open("rb") as stream:
        _need(all(getattr(os.fstat(stream.fileno()), key) == getattr(before, key)
                  for key in _FIELDS), "opened file identity changed")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    _need(len(raw) == before.st_size and
          all(getattr(before, key) == getattr(after, key) == getattr(final, key)
              for key in _FIELDS), "complete input changed while being read")
    result = _identity(raw)
    _need(expected is None or result == expected, "source-owned identity differs: " + str(path))
    return raw, dict(path=str(path), identity=result,
                     physical={key: getattr(final, key) for key in _FIELDS})


def _decode(raw):
    def pairs(items):
        result = {}
        for name, value in items:
            _need(name not in result, "duplicate JSON key")
            result[name] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON " + value)))


def _module(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    _need(name not in sys.modules, "isolated source-module name")
    sys.modules[name] = result
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    finally:
        del sys.modules[name]
    _need(Path(path).read_bytes() == raw, "helper source changed during import")
    return result


def _dump(path, value):
    path = Path(path)
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    temporary = path.with_name(path.name + ".new")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)
    _need(path.read_bytes() == raw, "complete public journal readback")
    return _identity(raw)


def _flat(data):
    if type(data) in (float, int):
        return (), [data]
    if type(data) not in (list, tuple):
        raise TypeError("tensor data must contain Python numbers, lists or tuples")
    if not data:
        return (0,), []
    first_shape, first_values = _flat(data[0])
    shape, result = (len(data),) + first_shape, list(first_values)
    if len(shape) > 4:
        raise ValueError("this F32 entry accepts at most four dimensions")
    for child in data[1:]:
        child_shape, child_values = _flat(child)
        if child_shape != first_shape:
            raise ValueError("tensor data must be rectangular")
        result.extend(child_values)
    return shape, result


def _queue_release(reference, handle):
    # GC never performs I/O or reenters an unfinished native frame.
    runtime = reference()
    if runtime is not None and not runtime._closed:
        runtime._pending.append(handle)


class Tensor:
    """One public native handle strongly retaining its Runtime."""
    __slots__ = ("_runtime", "_handle", "_closed", "_finalizer",
                 "_matmul_operand", "_grad_acquires", "_cumsum_grad", "__weakref__")

    def __init__(self, runtime, handle, key=None):
        _need(key is _KEY, "Tensor handles come only from the native runtime")
        self._runtime, self._handle, self._closed = runtime, handle, False
        # These flags follow admitted creation paths, never a caller-provided
        # dtype/kind claim. Public13 has neither a dtype nor an operation kind.
        self._matmul_operand, self._grad_acquires, self._cumsum_grad = False, False, False
        self._finalizer = weakref.finalize(self, _queue_release, weakref.ref(runtime), handle)

    def _live(self):
        if self._closed or self._runtime.closed:
            raise RuntimeError("this Tensor's native public handle has been closed")
        return self._runtime

    @property
    def shape(self):
        return self._live()._metadata(self)["shape"]

    @property
    def dtype(self):
        runtime = self._live()
        _need(runtime._metadata(self)["dtype_code"] == 0, "the source-owned creation/add/sum/gradient domain must remain F32")
        return runtime._dtypes.float32

    @property
    def requires_grad(self):
        return bool(self._live()._metadata(self)["requires_grad"])

    def numel(self):
        return self._live()._metadata(self)["numel"]

    def stride(self):
        return self._live()._metadata(self)["strides"]

    def tolist(self):
        return self._live()._tolist(self)

    def item(self):
        runtime = self._live()
        fact = runtime._metadata(self)
        if fact["numel"] != 1:
            raise ValueError("item() requires exactly one native element")
        return runtime._read_values(self, fact)[0]

    def add(self, other):
        return self._live()._add(self, other)

    def sub(self, other):
        """Subtract Tensor operands through the native F32 broadcast operation."""
        return self._live()._sub(self, other)

    def div(self, other):
        """Divide Tensor operands through the native F32 broadcast operation."""
        return self._live()._div(self, other)

    def mul(self, other):
        """Multiply Tensor operands through the native F32 broadcast operation."""
        return self._live()._mul(self, other)

    def relu(self):
        """Apply native F32 ReLU, preserving the input shape."""
        return self._live()._relu(self)

    def neg(self):
        """Negate through native F32 operation6, preserving shape and zero signs."""
        return self._live()._neg(self)

    def exp(self):
        """Compute the exponential through the native F32 unary operation."""
        return self._live()._exp(self)

    def sqrt(self):
        """Compute the square root through the native F32 unary operation."""
        return self._live()._sqrt(self)

    def square(self):
        """Square each value through the native F32 unary operation."""
        return self._live()._square(self)

    def abs(self):
        """Apply native F32 absolute value to a contiguous, zero-offset Tensor."""
        return self._live()._abs(self)

    def cumsum(self, dim):
        """Run native opcode193; floating tracked inputs use the F32 first-order route."""
        return self._live()._cumsum(self, dim)

    def matmul(self, other):
        """Native matmul for leaves and prior tracked matmul results."""
        return self._live()._matmul(self, other)

    def retain_grad(self):
        """Enable the original HIA hook for an admitted leaf, matmul or cumsum node."""
        return self._live()._retain_grad(self)

    def sum(self):
        """Reduce all elements through the original native sum operation."""
        return self._live()._sum(self)

    def backward(self, gradient=None, *, retain_graph=False):
        """Run the native first-order backward graph with an optional Tensor seed."""
        return self._live()._backward(self, gradient, retain_graph)

    @property
    def grad(self):
        """The live native gradient wrapper, with its native reference balanced."""
        return self._live()._grad(self)

    @grad.setter
    def grad(self, value):
        if value is not None:
            raise TypeError("this finite entry accepts only None when assigning grad")
        self._live()._clear_grad(self)

    def zero_grad(self, *, set_to_none=True):
        """Clear the native binding without releasing an independently held grad."""
        if set_to_none is not True:
            raise NotImplementedError("this entry exposes native gradient clearing only")
        self._live()._clear_grad(self)

    def __add__(self, other):
        if not isinstance(other, Tensor):
            return NotImplemented
        return self.add(other)

    def __sub__(self, other):
        if not isinstance(other, Tensor):
            return NotImplemented
        return self.sub(other)

    def __truediv__(self, other):
        if not isinstance(other, Tensor):
            return NotImplemented
        return self.div(other)

    def __mul__(self, other):
        if not isinstance(other, Tensor):
            return NotImplemented
        return self.mul(other)

    def __neg__(self):
        return self.neg()

    def __abs__(self):
        return self.abs()

    def __matmul__(self, other):
        if not isinstance(other, Tensor):
            return NotImplemented
        return self.matmul(other)

    def close(self):
        if self._closed:
            return
        if self._runtime.closed:
            self._closed = True
            self._finalizer.detach()
            return
        self._runtime._close_tensor(self)

    def __enter__(self):
        self._live()
        return self

    def __exit__(self, kind, error, traceback):
        self.close()
        return False

    def __repr__(self):
        if self._closed or self._runtime.closed:
            return "heptatorch.Tensor(closed)"
        return "heptatorch.Tensor(shape=" + repr(self.shape) + ", dtype=" + repr(self.dtype) + ")"


class Runtime:
    """One source-owned cumsum candidate process and Owner.

    build is this candidate's complete double-cold output. repository is the
    fixed source checkout admitted by that build. dtype_runtime retains the
    original independently qualified dtype namespace. No image hash is accepted.
    """
    def __init__(self, build, *, repository, dtype_runtime, side="a", journal=None):
        _need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
              and sys.platform == "linux" and os.uname().machine == "x86_64"
              and __debug__ and not sys.flags.optimize,
              "unoptimized CPython 3.12 Linux x86_64 is required")
        _need(threading.current_thread() is threading.main_thread(),
              "construct the owned-session runtime on the main thread")
        _need(side in ("a", "b"), "select one of the two cold images")
        self._closed, self._broken = True, False
        self._session, self._dtypes = None, None
        self._handles, self._pending = {}, []
        self._eventlog, self._eventlog_reader, self._admission_identity = None, None, None
        self._lock, self._context_token = threading.RLock(), None
        self._pid, self._observed, self._proof = os.getpid(), [], None
        self._side, self._errors = side, []
        self._repository = Path(repository).absolute()
        self._candidate_native = None
        if journal is None:
            self._journal = Path(tempfile.mkdtemp(prefix="heptatorch-tensor-")).resolve()
        else:
            self._journal = Path(journal).absolute()
            _need(self._journal == self._journal.resolve() and not self._journal.exists(),
                  "a new canonical journal directory is required")
            self._journal.mkdir(parents=True)
        try:
            self._load(build, dtype_runtime)
            self._closed = False
            self._exchange_locked([])
            self._save("OPEN")
        except BaseException as error:
            self._errors.append(dict(stage="initialization", type=type(error).__name__, message=str(error)))
            if self._session is not None:
                try:
                    self._terminate_after_failure()
                except BaseException as cleanup_error:
                    error.add_note("native Runtime initialization cleanup also failed: "
                                   + repr(cleanup_error))
            if self._dtypes is not None and not self._dtypes._native._closed:
                try:
                    self._dtypes._native.close()
                except BaseException as cleanup_error:
                    error.add_note("native dtype initialization cleanup also failed: "
                                   + repr(cleanup_error))
            self._closed = True
            self._save_failure("FAIL_INITIALIZATION", error)
            self._close_eventlog_after_failure(error)
            raise

    def _load(self, build, dtype_runtime):
        raw, fact = _read(_HERE / "profiles/cumsum_autograd_f32_v1.json", _SPEC)
        self._observed.append(fact)
        self._spec = spec = _decode(raw)
        _need(spec["schema"] == "heptatorch.public.cumsum-autograd-f32.spec.v1"
              and spec["profile"] == "main3908-cumsum-autograd-f32-v1"
              and spec["native_variant"] == "main3908-cumsum-autograd-f32-v1"
              and spec["native_execution_enabled"] is True and spec["native"] is None
              and spec["source"] == {"bytes":12854953,"sha256":"27a929976c4eebd2a1d07f437c145411bd76b477b642164515b6039fe9640791"}
              and spec["candidate_kind"] == 63290 and spec["candidate_opcode"] == 193
              and spec["domain"]["dtype_code"] == 0 and spec["domain"]["ranks"] == [0, 1, 2, 3, 4]
              and spec["domain"]["first_order_only"] is True,
              "exact separate source-owned candidate profile; no anticipated image identity")
        _need(self._repository.resolve(strict=True) == self._repository,
              "canonical explicit candidate source repository")
        modules = {}
        for name, item in spec["helper_sources"].items():
            path = _HERE / item["path"]
            source, current = _read(path, item["identity"])
            self._observed.append(current)
            modules[name] = (path, source)
        _need(set(modules) == {"client", "protocol", "journal"}, "unchanged original public transport helpers")
        _, dtype_fact = _read(_HERE / "values.py", spec["dtype_values"])
        self._observed.append(dtype_fact)
        reader_path = self._repository / spec["native_reader"]["path"]
        reader_raw, reader_fact = _read(reader_path, spec["native_reader"]["identity"])
        self._observed.append(reader_fact)
        reader = _module(reader_path, reader_raw, "heptatorch_cumsum_candidate_complete_reader")
        build = Path(build).resolve(strict=True)
        _need(build.is_dir(), "complete actual candidate double-cold directory")
        self._proof = reader.verify_completed(self._repository, build, spec["native_contract"])
        _need(self._proof["status"] == "PASS_COMPLETE_CANDIDATE_SOURCE_TOOL_ELF_STACK_DOUBLE_COLD_ONLY"
              and self._proof["source"] == spec["source"]
              and self._proof["whole_cold_products_compared"] == 132
              and self._proof["fresh_runtime_children"] == 130
              and self._proof["parent_fresh_linker_children"] == 8
              and self._proof["actual_ELF_relocation_rows_per_cold"] == 32760
              and self._proof["original_strict_global_relocation_limit"] == 32768
              and self._proof["all_source_call_sites"] == 43627
              and self._proof["additional_probe_compiler_children"] == 2
              and self._proof["actual_probe_ELF_rows_per_side"] == 32767
              and self._proof["probe_application_executed"] is False
              and self._proof["Generator131_qualified"] is False
              and self._proof["numeric_qualified"] is False,
              "complete fresh candidate build; original compiler, ELF and machine-stack limits")
        for key in ("complete_readback_custody", "complete_reader_inputs"):
            for path, item in self._proof[key].items():
                expected = {name:item[name] for name in ("bytes", "sha256")}
                _, current = _read(path, expected)
                _need(current["physical"] == item["stat"], "complete candidate reader input custody")
                self._observed.append(current)
        self._candidate_native = self._proof["native"]
        self._build = build
        self._executable = build / "cold" / self._side / "native/heptatorch"
        _, executable = _read(self._executable, self._candidate_native)
        self._observed.append(executable)
        _need(os.access(self._executable, os.X_OK), "admitted candidate image is executable")
        wire_path, wire_raw = modules["protocol"]
        self._wire = _module(wire_path, wire_raw, "heptatorch_original_f32_wire")
        _need(self._wire.MIB == 1 << 20
              and self._wire.transport.REQUEST_MAGIC == b"HTOWNR01"
              and self._wire.transport.RESPONSE_MAGIC == b"HTOWNS01",
              "unchanged persistent Owner transport")
        journal_path, journal_raw = modules["journal"]
        journal_module = _module(journal_path, journal_raw, "heptatorch_append_request_journal")
        self._eventlog_reader = journal_module.read_event_log
        self._eventlog = journal_module.EventJournal(self._journal / "request-events.jsonl")
        self._dtypes = _values.load_dtype(dtype_runtime, receipts=self._journal / "dtype")
        _need(self._dtypes._heptatorch_profile_token is _values._TOKEN
              and not self._dtypes._native._closed, "the original live native dtype namespace")
        self._session = self._wire.Session(self._executable, directory=self._journal / "session")
        self._recheck()

    @property
    def journal(self):
        return self._journal

    @property
    def closed(self):
        return self._closed

    @property
    def dtypes(self):
        self._check_open()
        return self._dtypes

    def _check_open(self):
        _need(os.getpid() == self._pid, "an Owner session cannot be used across fork")
        _need(not self._closed and not self._broken, "the runtime is closed or transport failed")

    def _recheck(self):
        for old in self._observed:
            _, new = _read(old["path"], old["identity"])
            _need(new == old, "source or image custody changed during runtime use")

    def _event_history(self, *, require_terminal):
        if self._eventlog is None:
            return [], None
        state = self._eventlog.snapshot()
        _need(not state["failed"], "request journal has an uncommitted failed write")
        if state["closed"]:
            proof = self._eventlog_reader(self._eventlog.path, state["identity"],
                                         require_terminal=require_terminal)
            _need(all(proof[key] == state[key]
                      for key in ("records", "started", "finished", "open_ordinal")),
                  "closed complete journal agrees with its committed counters")
        else:
            proof = self._eventlog.read_complete(require_terminal=require_terminal)
        events = proof.pop("complete_request_events")
        return events, proof

    def _save_failure(self, status, original_error):
        try:
            self._save(status)
        except BaseException as journal_error:
            original_error.add_note("request journal checkpoint also failed: "
                + repr(journal_error) + "; retained files: " + str(self._journal))

    def _close_eventlog_after_failure(self, original_error):
        if self._eventlog is not None:
            try:
                self._eventlog.close()
            except BaseException as journal_error:
                original_error.add_note("request journal close also failed: " + repr(journal_error))

    def _save(self, status):
        if self._admission_identity is None:
            self._admission_identity = _dump(self._journal / "admission.json", dict(
                schema="heptatorch.public.tensor-runtime-admission.v1",
                complete_original_build_readback=self._proof,
                complete_source_and_image_inputs=self._observed))
        final = self._closed or self._broken
        events = None
        if final:
            try:
                events, proof = self._event_history(
                    require_terminal=status == "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO")
            except BaseException as journal_error:
                if status == "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO":
                    raise
                self._broken = True
                proof = dict(status="INCOMPLETE_OR_FAILED_REQUEST_JOURNAL",
                    complete_request_history_received=False,
                    error=dict(type=type(journal_error).__name__, message=str(journal_error)),
                    committed_writer_state=None if self._eventlog is None else self._eventlog.snapshot())
                if not any(item.get("stage") == "request-journal-readback" for item in self._errors):
                    self._errors.append(dict(stage="request-journal-readback",
                        type=type(journal_error).__name__, message=str(journal_error)))
            if proof is not None:
                _dump(self._journal / "request-events-readback.json", proof)
            if self._closed and self._eventlog is not None:
                self._eventlog.close()
        _dump(self._journal / "runtime-state.json", dict(
            schema="heptatorch.public.tensor-runtime-live-state.v1", status=status,
            immutable_admission=self._admission_identity,
            journal=None if self._eventlog is None else self._eventlog.snapshot(),
            child_pid=getattr(self._session, "pid", None),
            native_frames=getattr(self._session, "frames", 0),
            native_exit_code=getattr(self._session, "exit_code", None),
            pending_release_count=len(self._pending), tracked_public_handle_count=len(self._handles),
            closed=self._closed, broken_transport=self._broken, errors=self._errors,
            terminal_checkpoint_requested=final))
        if not final:
            return
        _dump(self._journal / "runtime.json", dict(
            schema="heptatorch.public.tensor-autograd-runtime.v1", status=status,
            profile="main3908-cumsum-autograd-f32-v1", source=getattr(self, "_spec", {}).get("source"),
            native=self._candidate_native, side=self._side,
            public_process=os.getpid(), child_pid=getattr(self._session, "pid", None),
            native_frames=getattr(self._session, "frames", 0),
            native_exit_code=getattr(self._session, "exit_code", None),
            complete_original_build_readback=self._proof, complete_source_and_image_inputs=self._observed,
            complete_request_events=events, pending_release_count=len(self._pending),
            tracked_public_handles=sorted(self._handles), closed=self._closed,
            broken_transport=self._broken, errors=self._errors,
            numerical_kernels_in_HIA=True, Python_numerical_kernels=False,
            public_dtype_table_added=False, original_session_source_unchanged=True,
            original_HIA_source_unchanged=False, native_variant="main3908-cumsum-autograd-f32-v1",
            original_Owner_source_unchanged=True, old_image_qualification_transferred=False,
            native_source_or_image_hashes_from_caller=False,
            original_input_and_response_body_bytes=1 << 20,
            original_read_deadline_seconds=120, original_close_deadline_seconds=5,
            explicit_Owner_close_probe_executed=False, full_frontend_qualified=False,
            canonical_default_changed=False, global_coverage_counts_changed=False))

    def _exchange_locked(self, commands):
        self._check_open()
        opcodes = [command[0] for command in commands]
        row, terminal_written = None, False
        try:
            row = self._eventlog.start(opcodes)
            self._save("OPEN_REQUEST_IN_PROGRESS")
            raw = self._session.exchange(self._wire.packet(commands))
            status, records = self._wire.parse(raw)
            row.update(native_frame=self._session.frames, response=_identity(raw),
                       native_status=status, response_records=len(records))
            if status:
                _need(not records, "refused frames publish no trial result")
                row["status"] = "NATIVE_REFUSAL"
                self._eventlog.finish(row)
                terminal_written = True
                self._save("OPEN")
                raise NativeError(status, opcodes)
            _need(len(records) == len(commands)
                  and [record["opcode"] for record in records] == opcodes,
                  "complete original response sequence")
            row["status"] = "SUCCESS"
            self._eventlog.finish(row)
            terminal_written = True
            self._save("OPEN")
            return records
        except NativeError:
            raise
        except BaseException as error:
            self._broken = True
            if row is not None and not terminal_written:
                row.update(status="TRANSPORT_OR_PROTOCOL_FAILURE",
                           error=dict(type=type(error).__name__, message=str(error)))
                try:
                    self._eventlog.finish(row)
                except BaseException as journal_error:
                    self._errors.append(dict(stage="request-journal-write",
                        type=type(journal_error).__name__, message=str(journal_error)))
                    error.add_note("terminal request journal also failed: " + repr(journal_error))
            self._errors.append(dict(stage="request", type=type(error).__name__, message=str(error)))
            self._save_failure("FAILED_TRANSPORT", error)
            raise

    def _release_locked(self, handle):
        if handle not in self._handles:
            return
        record, = self._exchange_locked([(41, handle)])
        _need(record["value"] == 1 and not record["payload"], "actual native public release")
        reference = self._handles.pop(handle)
        value = reference()
        if value is not None:
            value._closed = True
            value._finalizer.detach()

    def _drain_locked(self):
        pending, self._pending = self._pending, []
        for handle in pending:
            self._release_locked(handle)

    def _require_tensor(self, value):
        if not isinstance(value, Tensor):
            raise TypeError("this operation requires a Tensor")
        if value._runtime is not self:
            raise ValueError("operands belong to different native Owner sessions")
        value._live()
        _need(value._handle in self._handles, "a currently owned public handle is required")

    def _adopt_locked(self, record):
        handle = record["value"]
        _need(not record["payload"] and type(handle) is int
              and 0 < handle < 1 << 64 and handle >> 32
              and (handle >> 24) & 255 == 1 and handle & 0xffffff,
              "the actual created public Tensor handle")
        _need(handle not in self._handles, "native result has its own public handle owner")
        self._handles[handle] = lambda: None
        try:
            value = Tensor(self, handle, _KEY)
            self._handles[handle] = weakref.ref(value)
            return value
        except BaseException:
            self._release_locked(handle)
            raise

    def tensor(self, data, *, dtype=None, requires_grad=False, shape=None):
        self._check_open()
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        if dtype is not None and dtype is not self._dtypes.float32:
            raise TypeError("this entry accepts the original native float32 dtype object")
        inferred, flat = _flat(data)
        if shape is None:
            shape = inferred
        else:
            if type(shape) not in (tuple, list) or len(shape) > 4 or any(type(n) is not int or n < 0 for n in shape):
                raise ValueError("shape contains zero through four nonnegative dimensions")
            shape = tuple(shape)
            count = 1
            for size in shape:
                count *= size
            if count != len(flat):
                raise ValueError("the shape must describe every input element")
        if any(size > 262144 for size in shape):
            raise ValueError("the current F32 wire dimension bound is 262144")
        if len(flat) > ((1 << 20) - 96) // 4:
            raise ValueError("the entire creation payload must fit the original one MiB request")
        with self._lock:
            self._check_open()
            self._drain_locked()
            record, = self._exchange_locked([self._wire.tensor(shape, flat, int(requires_grad))])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                _need(fact["shape"] == tuple(shape) and fact["numel"] == len(flat)
                      and fact["requires_grad"] == int(requires_grad),
                      "native creation returned its exact shape, count and requires-grad flag")
                result._matmul_operand = True
                return result
            except BaseException:
                result.close()
                raise

    def _metadata_locked(self, value):
        self._require_tensor(value)
        record, = self._exchange_locked([(13, value._handle, 0)])
        payload = record["payload"]
        _need(record["value"] == value._handle and len(payload) == 128,
              "complete native public13 low-rank metadata")
        words = struct.unpack("<16Q", payload)
        rank = words[0]
        _need(rank <= 4 and words[2] in (0, 1) and words[14] % 4 == 0
              and words[15] % 4 == 0 and words[11] >> 32 and words[12] >> 32
              and (words[11] >> 24) & 255 == 2 and (words[12] >> 24) & 255 == 3,
              "native rank, boolean flag, F32 byte units and typed Storage/Version")
        shape, strides = tuple(words[3:3 + rank]), tuple(words[7:7 + rank])
        count = 1
        for size in shape:
            count *= size
        _need(count == words[1], "native shape and element count agree")
        # public13 has no dtype field. Every admitted constructor/operator in
        # this finite source-owned profile is closed over native F32 tensors.
        return dict(dtype_code=0, dtype_provenance="source-owned F32 operation domain",
                    shape=shape, strides=strides, numel=words[1],
                    storage_offset=words[14] // 4, storage_numel=words[15] // 4,
                    storage=words[11], version_handle=words[12], version=words[13],
                    requires_grad=words[2], native_query_opcode=13,
                    native_query=payload.hex())

    def _metadata(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            return self._metadata_locked(value)

    def _read_values(self, value, fact=None):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            fact = self._metadata_locked(value) if fact is None else fact
            values = []
            count = fact["numel"]
            starts = range(0, count, 131072) if count else (0,)
            for start in starts:
                amount = min(131072, count - start)
                record, = self._exchange_locked([(39, value._handle, start, amount)])
                _need(record["value"] == amount and len(record["payload"]) == 4 * amount,
                      "complete native logical F32 read")
                values.extend(struct.unpack("<" + "f" * amount, record["payload"]))
            return values

    def _tolist(self, value):
        with self._lock:
            fact = self._metadata(value)
            flat = self._read_values(value, fact)
            iterator = iter(flat)
            def rebuild(axis):
                if axis == len(fact["shape"]):
                    return next(iterator)
                return [rebuild(axis + 1) for unused in range(fact["shape"][axis])]
            result = rebuild(0)
            _need(next(iterator, _KEY) is _KEY, "every native element was consumed")
            return result

    def _add(self, left, right):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(left)
            self._require_tensor(right)
            record, = self._exchange_locked([(2, 1, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException:
                result.close()
                raise

    def _sub(self, left, right):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(left)
            self._require_tensor(right)
            record, = self._exchange_locked([(2, 2, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("sub metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _div(self, left, right):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(left)
            self._require_tensor(right)
            record, = self._exchange_locked([(2, 4, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("div metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _mul(self, left, right):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(left)
            self._require_tensor(right)
            record, = self._exchange_locked([(2, 3, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException:
                result.close()
                raise

    def _relu(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 5, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException:
                result.close()
                raise

    def _neg(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 6, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("neg metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _exp(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 12, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("exp metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _sqrt(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 11, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("sqrt metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _square(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 16, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("square metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _cumsum(self, value, dim):
        if type(dim) is not int:
            raise TypeError("cumsum dim must be a Python int, not bool")
        if not -(1 << 63) <= dim < (1 << 63):
            raise OverflowError("cumsum dim must fit the original signed64 wire field")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            original = self._metadata_locked(value)
            record, = self._exchange_locked([(193, 1, 1, value._handle, dim, 0, 0, 0)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                _need(fact["shape"] == original["shape"] and fact["numel"] == original["numel"]
                      and fact["requires_grad"] == original["requires_grad"]
                      and fact["storage_offset"] == 0 and fact["storage_numel"] == fact["numel"]
                      and fact["storage"] != original["storage"]
                      and fact["version_handle"] != original["version_handle"],
                      "complete native cumsum geometry, gradient flag and independent Storage/Version")
                result._cumsum_grad = bool(fact["requires_grad"])
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("cumsum metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _abs(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 26, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("abs metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _matmul(self, left, right):
        with self._lock:
            self._check_open()
            self._require_tensor(left)
            self._require_tensor(right)
            if not left._matmul_operand or not right._matmul_operand:
                raise NotImplementedError("matmul currently accepts created leaves and tracked matmul results")
            self._drain_locked()
            record, = self._exchange_locked([(32, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                # Successful F32 rank0..4 descriptors keep their original
                # inline workspace and hold, including empty tensors. This
                # closed provenance therefore uses the canonical legacy91
                # publication; it does not acquire an extra public reference.
                # Tracked results remain eligible for another native32.
                result._grad_acquires = False
                result._matmul_operand = fact["requires_grad"] == 1
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("matmul metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise

    def _retain_grad(self, value):
        with self._lock:
            self._check_open()
            self._require_tensor(value)
            if not (value._matmul_operand or value._cumsum_grad):
                raise NotImplementedError("retain_grad accepts created leaves, tracked matmul or tracked cumsum results")
            self._drain_locked()
            record, = self._exchange_locked([(93, value._handle)])
            _need(record["value"] == 1 and not record["payload"],
                  "complete original public93 retain-grad result")
            return None

    def _balance_grad_acquire_locked(self, handle):
        # This release balances only the reference just returned by selected
        # native91. It must neither unregister nor close the existing wrapper.
        try:
            record, = self._exchange_locked([(41, handle)])
            _need(record["value"] == 1 and not record["payload"],
                  "one complete native release of the extra gradient acquisition")
        except BaseException as error:
            # Whether a failed transport committed the release is unknown.
            # Do not retry it or return a seemingly valid wrapper.
            self._broken = True
            self._errors.append(dict(stage="gradient_acquire_balance",
                type=type(error).__name__, message=str(error), handle=handle))
            raise

    def _sum(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(4, 7, value._handle)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                _need(fact["shape"] == () and fact["numel"] == 1,
                      "the native all-element sum returns a scalar")
                return result
            except BaseException:
                result.close()
                raise

    def _backward(self, value, gradient, retain_graph):
        if type(retain_graph) is not bool:
            raise TypeError("retain_graph must be a bool")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if gradient is not None:
                self._require_tensor(gradient)
            seed = 0 if gradient is None else gradient._handle
            record, = self._exchange_locked([(57, value._handle, seed, int(retain_graph))])
            _need(record["value"] == 1 and not record["payload"],
                  "complete original public57 backward result")
            return None

    def _grad(self, value):
        with self._lock:
            self._check_open()
            # Release dead wrappers before publication: native91 may then
            # return a fresh generation for a still-live private binding.
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(91, value._handle)])
            _need(not record["payload"], "original public91 has no payload")
            handle = record["value"]
            if handle == 0:
                return None
            reference = self._handles.get(handle)
            if reference is not None:
                try:
                    existing = reference()
                    _need(existing is not None and not existing._closed,
                          "canonical native91 publication has one live wrapper")
                    self._require_tensor(existing)
                except BaseException as error:
                    # The cached weakref may expire while native91 is in flight.
                    # Only the selected getter acquired a new native reference.
                    if value._grad_acquires:
                        try:
                            self._balance_grad_acquire_locked(handle)
                        except BaseException as cleanup_error:
                            error.add_note("cached native91 wrapper validation cleanup also failed: "
                                           + repr(cleanup_error))
                    raise
                if value._grad_acquires:
                    self._balance_grad_acquire_locked(handle)
                return existing
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                _need(fact["requires_grad"] == 0,
                      "native first-order gradient is not a higher-order graph")
                return result
            except BaseException:
                result.close()
                raise

    def _clear_grad(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(92, value._handle, 0)])
            _need(record["value"] == 1 and not record["payload"],
                  "complete original public92 binding clear")
            return None

    def _close_tensor(self, value):
        with self._lock:
            self._check_open()
            self._require_tensor(value)
            self._drain_locked()
            self._release_locked(value._handle)
            self._save("OPEN")

    def collect(self):
        """Apply pending public releases at a safe frame boundary."""
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._save("OPEN")

    def _terminate_after_failure(self):
        session = self._session
        try:
            session.close_input()
            deadline = time.monotonic() + 5
            while session.poll() is None and time.monotonic() < deadline:
                time.sleep(.001)
            if session.poll() is None:
                os.kill(session.pid, signal.SIGKILL)
                pid, status = os.waitpid(session.pid, 0)
                session.exit_code = os.waitstatus_to_exitcode(status)
                self._errors.append(dict(stage="cleanup",
                    reason="native close deadline expired; process killed",
                    explicit_Owner_close_observed=False))
            for field in ("output", "stderr"):
                fd = getattr(session, field, None)
                if fd is not None:
                    # Preserve bounded remaining bytes on a failed channel.
                    raw = bytearray()
                    while len(raw) <= 65536:
                        part = os.read(fd, 65537 - len(raw))
                        if not part:
                            break
                        raw.extend(part)
                    target = self._journal / ("failure-" + field + ".raw")
                    if not target.exists():
                        with target.open("xb") as stream:
                            stream.write(raw)
                    self._errors.append(dict(stage="remaining-" + field,
                        captured=_identity(bytes(raw)), complete_EOF=len(raw) <= 65536))
        finally:
            for name in ("input", "output", "stderr", "marker", "ack", "read_control"):
                fd = getattr(session, name, None)
                if fd is not None:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
                    setattr(session, name, None)
            for name in ("requests", "responses"):
                stream = getattr(session, name, None)
                if stream is not None and not stream.closed:
                    stream.close()

    def close(self):
        with self._lock:
            if self._closed:
                return
            _need(os.getpid() == self._pid, "an Owner cannot be closed from a forked process")
            try:
                self._check_open()
                self._drain_locked()
                for handle in reversed(tuple(self._handles)):
                    self._release_locked(handle)
                self._session.finish()
                self._recheck()
                self._closed = True
                self._save("CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO")
            except BaseException as error:
                self._errors.append(dict(stage="close", type=type(error).__name__, message=str(error)))
                try:
                    self._terminate_after_failure()
                except BaseException as cleanup_error:
                    error.add_note("native Runtime failure cleanup also failed: "
                                   + repr(cleanup_error))
                self._closed = True
                self._save_failure("FAIL_NATIVE_CLOSURE", error)
                self._close_eventlog_after_failure(error)
                raise
            finally:
                if self._closed:
                    for reference in self._handles.values():
                        value = reference()
                        if value is not None:
                            value._closed = True
                            value._finalizer.detach()
                    self._handles.clear()
                    self._pending.clear()
                    if self._eventlog is not None:
                        self._eventlog.close()

    def __enter__(self):
        self._check_open()
        _need(self._context_token is None, "one explicit Runtime scope at a time")
        self._context_token = _ACTIVE.set(self)
        return self

    def __exit__(self, kind, error, traceback):
        _need(self._context_token is not None, "a matching Runtime scope is required")
        _ACTIVE.reset(self._context_token)
        self._context_token = None
        try:
            self.close()
        except BaseException as close_error:
            if error is None:
                raise
            error.add_note("native Runtime cleanup also failed: " + repr(close_error)
                           + "; full journal: " + str(self.journal))
        return False

    def __del__(self):
        if hasattr(self, "_closed") and not self._closed and os.getpid() == self._pid:
            try:
                self.close()
            except BaseException:
                pass


def tensor(data, *, dtype=None, requires_grad=False, shape=None):
    """Create through an explicit Runtime scope, without a process-global Owner."""
    runtime = _ACTIVE.get()
    if runtime is None:
        raise RuntimeError("tensor() requires an active heptatorch.cumsum_autograd.Runtime scope")
    return runtime.tensor(data, dtype=dtype, requires_grad=requires_grad, shape=shape)
