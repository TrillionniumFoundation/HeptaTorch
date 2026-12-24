"""Public Module state on the existing continuation Runtime and original Owner.

The independently admitted3997 image binds typed optimizers, binary64 affine, view/clone and cumsum to
repaired Exp, explicit no-grad
state-copy60200, native optimizer configuration60201 and state import60202.
Registration stays in Python; every Tensor operation and state write executes
in the same HIA image and original Owner.
The finite CPU rank0..4 scope and every unqualified boundary remain explicit.
"""
from contextvars import ContextVar
from contextlib import ExitStack
import hashlib
import importlib.util
import json
import math
import operator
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
_SPEC = {"bytes":28872,"sha256":"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe"}
_ACTIVE = ContextVar("heptatorch_f32_runtime", default=None)
_KEY = object()
_MSE_FUNCTION_COMPONENT = {"bytes":190322,"sha256":"16e36a344b04e536e30e1634767669c7a55e803863446177b72cff875613b039"}
_MSE_REDUCTIONS_COMPONENT = {"bytes":190322,"sha256":"16e36a344b04e536e30e1634767669c7a55e803863446177b72cff875613b039"}
_MSE_SCALAR_BROADCAST_COMPONENT = {"bytes":175658,"sha256":"eecace3242c6bd6151c5665fc2ee543ed3193d5317cefa90c1d66810382f498b"}
_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
__all__ = ("Runtime", "Tensor", "Generator", "NativeError", "tensor", "empty", "mean", "isfinite", "isnan", "isinf", "isposinf", "isneginf", "signbit",
           "manual_seed", "initial_seed", "get_rng_state_bytes", "set_rng_state_bytes")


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
                 "_matmul_operand", "_grad_acquires", "_linear_f64",
                 "_cumsum_grad", "_training_f64_graph", "_permute_grad", "__weakref__")

    def __init__(self, runtime, handle, key=None):
        _need(key is _KEY, "Tensor handles come only from the native runtime")
        self._runtime, self._handle, self._closed = runtime, handle, False
        # These flags follow admitted creation paths, never a caller-provided
        # dtype/kind claim. Public13 has neither a dtype nor an operation kind.
        self._matmul_operand, self._grad_acquires, self._linear_f64 = False, False, False
        self._cumsum_grad, self._training_f64_graph, self._permute_grad = False, False, False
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
        return runtime._dtype_object(runtime._metadata(self)["dtype_code"])

    @property
    def requires_grad(self):
        return bool(self._live()._metadata(self)["requires_grad"])

    def dim(self):
        """Return the rank from the live native metadata."""
        return len(self._live()._metadata(self)["shape"])

    def ndimension(self):
        """Return the rank from the live native metadata."""
        return len(self._live()._metadata(self)["shape"])

    @property
    def ndim(self):
        return len(self._live()._metadata(self)["shape"])

    def element_size(self):
        """Return the native dtype width in bytes."""
        return self._live()._metadata(self)["dtype_width"]

    @property
    def itemsize(self):
        return self._live()._metadata(self)["dtype_width"]

    @property
    def nbytes(self):
        """Return the logical element count times the native dtype width."""
        fact = self._live()._metadata(self)
        return fact["numel"] * fact["dtype_width"]

    def storage_offset(self):
        """Return the offset in elements from the native storage start."""
        return self._live()._metadata(self)["storage_offset"]

    def numel(self):
        return self._live()._metadata(self)["numel"]

    def stride(self):
        return self._live()._metadata(self)["strides"]

    def __index__(self):
        """Read one native Bool or int64 element for Python's integer protocol."""
        return self._live()._index(self)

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

    def matmul(self, other):
        """Native matmul for leaves and prior tracked matmul results."""
        return self._live()._matmul(self, other)

    def retain_grad(self):
        """Enable native93 for an admitted leaf or a source-bound result path."""
        return self._live()._retain_grad(self)

    def argmin(self, dim=None, keepdim=False):
        """Return native int64 minimum indices over all elements or one axis."""
        return self._live()._arg_reduce(self, 1, dim, keepdim)

    def argmax(self, dim=None, keepdim=False):
        """Return native int64 maximum indices over all elements or one axis."""
        return self._live()._arg_reduce(self, 2, dim, keepdim)

    def cumsum(self, dim):
        """Run native opcode193; admitted F32/F64 graphs use the same Owner."""
        return self._live()._cumsum(self, dim)

    def any(self, dim=None, keepdim=False):
        return self._live()._logical_reduce(self, 118, "any", dim, keepdim)

    def all(self, dim=None, keepdim=False):
        return self._live()._logical_reduce(self, 119, "all", dim, keepdim)

    def sum(self, dim=None, keepdim=False):
        """Sum all elements, or reduce selected F32 dimensions through native115.

        The no-argument route retains its existing dtype support. Dimensioned
        reduction accepts None, an integer, or a list/tuple of signed axes.
        """
        return self._live()._sum(self, dim=dim, keepdim=keepdim)

    def mean(self, dim=None, keepdim=False):
        """Return dimensioned F32 mean or the admitted global F64 mean."""
        return self._live()._mean(self, dim=dim, keepdim=keepdim)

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
        """Clear the binding or zero its original native Storage in place."""
        if type(set_to_none) is not bool:
            raise TypeError("set_to_none must be a bool")
        runtime = self._live()
        return runtime._clear_grad(self) if set_to_none else runtime._zero_grad_values(self)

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

    @property
    def device(self):
        self._live()
        return "cpu"

    @property
    def is_leaf(self):
        return self._live()._metadata(self)["is_leaf"]

    @property
    def _version(self):
        return self._live()._metadata(self)["version"]

    def requires_grad_(self, requires_grad=True):
        return self._live()._requires_grad(self, requires_grad)

    def isfinite(self):
        """Classify values through native122 and return a fresh no-grad Bool Tensor."""
        return self._live()._isfinite(self)

    def isnan(self):
        """Classify values through native120 into a fresh no-grad Bool Tensor."""
        return self._live()._numeric_predicate(self, 120, "isnan")

    def isinf(self):
        """Classify values through native121 into a fresh no-grad Bool Tensor."""
        return self._live()._numeric_predicate(self, 121, "isinf")

    def isposinf(self):
        """Classify values through native123 into a fresh no-grad Bool Tensor."""
        return self._live()._numeric_predicate(self, 123, "isposinf")

    def isneginf(self):
        """Classify values through native124 into a fresh no-grad Bool Tensor."""
        return self._live()._numeric_predicate(self, 124, "isneginf")

    def signbit(self):
        """Classify values through native126 into a fresh no-grad Bool Tensor."""
        return self._live()._numeric_predicate(self, 126, "signbit")

    def clone(self):
        """Clone a canonical contiguous F32/F64 tensor through native18."""
        return self._live()._clone(self)

    def detach(self):
        return self._live()._detach(self)

    def uniform_(self, from_=0.0, to=1.0, *, generator=None, no_grad=False):
        """Fill via original native68; explicit no_grad permits leaf initialization."""
        return self._live()._uniform(self, from_, to, generator=generator, no_grad=no_grad)

    def copy_(self, source, *, no_grad=False):
        """Copy equal-shaped CPU state with explicit no-grad intent.

        Native60018 performs dtype conversion when necessary;60200 mutates the
        existing destination Storage and shared Version. This entry does not
        advertise general broadcasting or differentiable copy semantics.
        """
        return self._live()._copy_state(self, source, no_grad=no_grad)

    def to_bytes(self):
        return self._live()._to_bytes(self)

    def as_strided(self, shape, strides, storage_offset=None):
        return self._live()._as_strided(self, shape, strides, storage_offset)

    def permute(self, *dims):
        if len(dims) == 1 and type(dims[0]) in (list, tuple):
            dims = dims[0]
        return self._live()._permute(self, dims)

    def transpose(self, dim0, dim1):
        """Swap two dense CPU axes through the existing native permute path."""
        for name, dim in (("dim0", dim0), ("dim1", dim1)):
            if isinstance(dim, bool) or not isinstance(dim, int):
                raise TypeError("transpose(): argument '" + name + "' must be int")
        dim0, dim1 = operator.index(dim0), operator.index(dim1)
        if any(dim < -(1 << 63) or dim >= (1 << 63) for dim in (dim0, dim1)):
            raise ValueError("Overflow when unpacking long long")
        runtime = self._live()
        rank = len(runtime._metadata(self)["shape"])
        width = max(rank, 1)
        normalized = []
        for dim in (dim0, dim1):
            if dim < -width or dim >= width:
                raise IndexError(
                    "Dimension out of range (expected to be in range of ["
                    + str(-width) + ", " + str(width - 1) + "], but got "
                    + str(dim) + ")")
            normalized.append(dim + width if dim < 0 else dim)
        axes = list(range(rank))
        if rank:
            axes[normalized[0]], axes[normalized[1]] = axes[normalized[1]], axes[normalized[0]]
        return runtime._permute(self, tuple(axes))

    def swapaxes(self, axis0, axis1):
        return self.transpose(axis0, axis1)

    def swapdims(self, dim0, dim1):
        return self.transpose(dim0, dim1)

    def t(self):
        rank = len(self._live()._metadata(self)["shape"])
        if rank > 2:
            raise RuntimeError(
                "t() expects a tensor with <= 2 dimensions, but self is " + str(rank) + "D")
        return self.transpose(0, 0 if rank < 2 else 1)

    def view(self, *shape):
        if len(shape) == 1 and type(shape[0]) in (list, tuple):
            shape = shape[0]
        return self._live()._view(self, shape)

    def sigmoid(self):
        return self._live()._module_unary(self, 14)

    def tanh(self):
        return self._live()._module_unary(self, 15)

    def metadata(self):
        runtime = self._live()
        fact = runtime._metadata(self)
        return SimpleNamespace(shape=fact["shape"], strides=fact["strides"],
            numel=fact["numel"], dtype=runtime._dtype_object(fact["dtype_code"]),
            requires_grad=bool(fact["requires_grad"]), is_leaf=fact["is_leaf"],
            incarnation=fact["incarnation"], storage_id=fact["storage"],
            version_id=fact["version_handle"], version=fact["version"],
            storage_offset_bytes=fact["storage_offset"] * fact["dtype_width"],
            storage_bytes=fact["storage_numel"] * fact["dtype_width"])

    def release(self):
        return self.close()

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


class Generator:
    """One native CPU Generator capability in an existing Runtime/Owner.

    Draws, seeding, cloning and state validation use original public60..68.
    Byte-state methods are explicit serialized-state APIs; they do not pretend
    that this finite frontend already has PyTorch's CPU ByteTensor surface.
    """
    __slots__ = ("_runtime", "_handle", "_closed", "_finalizer", "__weakref__")

    def __init__(self, device="cpu", *, runtime=None):
        if hasattr(self, "_runtime"):
            raise RuntimeError("a Generator cannot be initialized twice")
        if device is not None and device != "cpu":
            raise NotImplementedError("this Generator uses the existing CPU Owner")
        owner = _ACTIVE.get() if runtime is None else runtime
        if not isinstance(owner, Runtime):
            raise RuntimeError("Generator requires an explicit or active Runtime")
        owner._generator_into(self, 67280421310721)

    @property
    def device(self):
        return "cpu"

    def _live(self):
        if self._closed:
            raise RuntimeError("native Generator has been closed")
        self._runtime._check_open()
        return self._runtime

    def manual_seed(self, seed):
        self._live()._seed_generator(self, seed)
        return self

    def initial_seed(self):
        return self._live()._generator_initial_seed(self)

    def get_state_bytes(self):
        """Return the complete original5056-byte CPU state, without decoding it."""
        return self._live()._generator_get_state_bytes(self)

    def set_state_bytes(self, state):
        """Let original native64 validate and replace the complete CPU state."""
        self._live()._generator_set_state_bytes(self, state)
        return self

    def clone_state(self):
        return self._live()._clone_generator(self)

    def close(self):
        if self._closed:
            return
        if self._runtime.closed:
            self._closed = True
            self._finalizer.detach()
            return
        self._runtime._close_generator(self)

    def __enter__(self):
        self._live()
        return self

    def __exit__(self, kind, error, traceback):
        try:
            self.close()
        except BaseException as cleanup:
            if error is None:
                raise
            error.add_note("native Generator cleanup also failed: " + repr(cleanup))
        return False

    def __repr__(self):
        state = "closed" if self._closed or self._runtime.closed else "live"
        return f"heptatorch.Generator(handle={self._handle}, device=cpu, {state})"


class Runtime:
    """One newly qualified composed3919 process and original Owner.

    build is this image's complete low-level gate; repository is its exact source
    tree. dtype_runtime is still the independently qualified original dtype
    cold directory. All binary identities come from source-owned admissions.
    """
    def __init__(self, build, *, dtype_runtime, repository, side="a", journal=None, canonical_source_context=None):
        if canonical_source_context is None:
            raise RuntimeError("HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required")
        self._canonical_source_context = canonical_source_context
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
        self._default_generator = None
        self._eventlog, self._eventlog_reader, self._admission_identity = None, None, None
        self._lock, self._context_token = threading.RLock(), None
        self._pid, self._observed, self._proof = os.getpid(), [], None
        self._side, self._errors = side, []
        if journal is None:
            self._journal = Path(tempfile.mkdtemp(prefix="heptatorch-tensor-")).resolve()
        else:
            self._journal = Path(journal).absolute()
            _need(self._journal == self._journal.resolve() and not self._journal.exists(),
                  "a new canonical journal directory is required")
            self._journal.mkdir(parents=True)
        try:
            self._load(build, dtype_runtime, repository)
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

    def _load(self, build, dtype_runtime, repository):
        raw, fact = _read(_HERE / "profiles/training-source-spec.json", _SPEC)
        self._observed.append(fact)
        spec = _decode(raw)
        _need(spec["schema"] == "heptatorch.public.training3997.source-spec.v1"
              and spec["profile"] == "main3908-unified-f64-mse-scalar-view44-native-v1"
              and spec["native_variant"] == "main3908-unified3997-mse-reductions-training"
              and spec["source"] == {"bytes":13330061,"sha256":"d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1"}
              and spec["native_image"] is None and spec["old_image_qualification_transferred"] is False,
              "the exact unified3997 source profile; no inherited native image")
        modules = {}
        for name, item in spec["helper_sources"].items():
            path = _HERE / item["path"]
            source, current = _read(path, item["identity"])
            self._observed.append(current)
            modules[name] = (path, source)
        for name, pin in (("values.py", spec["dtype_values"]), ("nn.py", spec["module_source"])):
            unused, current = _read(_HERE / name, pin)
            self._observed.append(current)
        required_optimizer = {"optim.py", "_optimizer/__init__.py", *(
            "_optimizer/" + name + ".py" for name in
            ("options", "protocol", "state", "stateio", "loading", "owned", "sgd", "adamw", "runtime")
        )}
        _need(spec["optimizer_public_profile"] == "public-tensor-training-f64-mse-reductions-v1"
              and set(spec["optimizer_sources"]) == required_optimizer,
              "all eleven whole source-owned optimizer modules")
        for name, wanted in spec["optimizer_sources"].items():
            unused, current = _read(_HERE / name, wanted)
            self._observed.append(current)
        alias = spec["optimizer_alias"]
        _need(alias["path"] == "heptatorch_optimizer.py", "explicit public optimizer import bridge")
        unused, current = _read(_HERE.parent / alias["path"], alias["identity"])
        self._observed.append(current)
        template = spec["native_contract_template"]
        template_raw, template_fact = _read(_HERE / template["path"], template["identity"])
        self._observed.append(template_fact)
        build = Path(build).resolve(strict=True)
        repository = Path(repository).resolve(strict=True)
        _need(build.is_dir() and repository.is_dir(), "candidate build and fixed active source repository")
        qualifier_path = _HERE / "_public4019_logical_complete_owner_qualifier.py"
        qualifier_raw, qualifier_fact = _read(qualifier_path, {"bytes":72085,"sha256":"f9bc5786a3076c5217a12e20d193264e1e211ff268f64d4d0cbcb296fc181137"})
        self._observed.append(qualifier_fact)
        qualifier = _module(qualifier_path, qualifier_raw, "heptatorch_public4019_logical_complete_owner_admission")
        candidate = qualifier.admit(build, repository, self._side, _HERE, dtype_runtime,
            canonical_source_context=self._canonical_source_context)
        self._proof = candidate["proof"]
        _need(self._proof["schema"] == "heptatorch.public-logical.complete-public-native-admission.v1"
              and self._proof["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
              and self._proof["source"] == candidate["source"]
              == {"bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"}
              and self._proof["native"] == candidate["native"]
              and self._proof["cold_side"] == self._side
              and self._proof["actual_ELF_relocation_rows_per_cold"] == 31889
              and self._proof["all_source_call_sites"] == 45478
              and self._proof["original_strict_global_relocation_limit"] == 32768
              and self._proof["Runtime_loading_layer_derived"] is True
              and self._proof["Tensor_operations_unchanged"] is False
              and self._proof["public_surface_exactly_composed"] is True
              and self._proof["public_parent_routes_replayed"] == ["public11", "public_mean", "native_union", "public4019", "f32_mean100", "arg164", "reductions_union", "scalar_index", "export_closed_native_union", "composition_v2", "integer_axis", "integer_canonical", "isfinite", "predicate_extension", "logical_reductions", "tracked_metadata_owner"]
              and self._proof["predicate_frontend_component"] == {"path":"continuation/predicate_public_extension_v1/frontend-source-v1/frontend-component.json","blob_sha":"31b19c7b1dcebe4d43efa8203081857f2f7a4c1c","bytes":452356,"sha256":"6a0464352f206c43c22bef4a993f6c8556d69f48de4e1900e249dd4f58198105"}
              and self._proof["predicate_parent_fixture"] == {"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/fixture-input.json","blob_sha":"aa1a9b2ec4a0e65c380f3c24acbb07dcbf555e71","bytes":255512,"sha256":"6cb5d48004fb7546b08701eaf787536a1662a6fa74a9ba7e27a756fca795084b"}
              and self._proof["predicate_extension_application_qualified"] is False
              and self._proof["logical_frontend_component"] == {"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"}
              and self._proof["logical_parent_fixture"] == {"path":"continuation/predicate_public_extension_v1/public-admission-v1/fixture-input.json","blob_sha":"aff599cbb03e787980d870c2bec458e2a0e3d2e6","bytes":272602,"sha256":"36ac9e8aad6eb491eeadc0b5dd486a322ffe3b26eef8cd56532b1bd0f17698f4"}
              and self._proof["logical_frontend_source_relation_verified"] is True
              and self._proof["tracked_owner_source_relation_verified"] is True
              and self._proof["logical_application_qualified"] is False
              and self._proof["isfinite_frontend_component"] == {"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/frontend-component.json","blob_sha":"a6f73146105d5a8a4472114e87d39d1c30f5d35d","bytes":418325,"sha256":"73e1b7f03faf835b2ba74b8f4e6a1f37daf7b4952c0032ccd6c6a00e9a5a7063"}
              and self._proof["current_parent_fixture"] == {"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"}
              and self._proof["current_HIA_units_changed"] is True
              and self._proof["isfinite_application_qualified"] is False
              and self._proof["original_Owner_source_unchanged"] is False
              and self._proof["exact_owner_successor_verified"] is True
              and self._proof["owner_component"] == {"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"}
              and self._proof["owner_source"] == {"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8c60cbb880203af9ba579b31567e7e11d6b6cf5c","bytes":50575,"sha256":"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7"}
              and self._proof["complete_unit_inputs"] == {"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"}
              and self._proof["all63_predecessor_non_owner_units_unchanged"] is True
              and self._proof["original_Session_source_unchanged"] is True
              and self._proof["original_EventJournal_source_unchanged"] is True
              and self._proof["mean_application_qualified"] is False
              and self._proof["actual_Torch"] is False
              and self._proof["actual_native_application"] is False
              and self._proof["old_image_qualification_transferred"] is False,
              "complete independently re-read candidate source/object/ELF/stack; public execution remains pending")
        active = dict(native=candidate["native"])
        custody_names = dict(device="st_dev", inode="st_ino", mode="st_mode",
                             size="st_size", mtime_ns="st_mtime_ns",
                             ctime_ns="st_ctime_ns", links="st_nlink")
        for path, original in self._proof["complete_inputs_after"].items():
            unused, current = _read(path, original["identity"])
            _need({name: current["physical"][key] for name, key in custody_names.items()}
                  == original["physical"], "both complete custody field conventions agree exactly")
            self._observed.append(current)
        original_scalar_profile = spec["f64_mse_scalar_broadcast"]
        _need(original_scalar_profile["source"] == spec["source"],
              "the entire old scalar profile is bound to its exact original source")
        candidate_scalar_profile = dict(original_scalar_profile, source=candidate["source"])
        self._spec = dict(spec, source=candidate["source"], profile="public4019-logical-reductions-complete-owner-v1",
                          f64_mse_scalar_broadcast=candidate_scalar_profile,
                          native=active["native"], native_execution_enabled=True)
        self._build, self._repository = build, repository
        self._executable = build / "build" / "cold" / self._side / "heptatorch"
        unused, executable = _read(self._executable, active["native"])
        self._observed.append(executable)
        _need(os.access(self._executable, os.X_OK), "admitted composed image is executable")
        wire_path, wire_raw = modules["protocol"]
        self._wire = _module(wire_path, wire_raw, "heptatorch_original_module_state_wire")
        _need(self._wire.MIB == 1 << 20
              and self._wire.transport.REQUEST_MAGIC == b"HTOWNR01"
              and self._wire.transport.RESPONSE_MAGIC == b"HTOWNS01",
              "unchanged persistent original Owner transport")
        journal_path, journal_raw = modules["journal"]
        journal_module = _module(journal_path, journal_raw, "heptatorch_module_state_request_journal")
        self._eventlog_reader = journal_module.read_event_log
        self._eventlog = journal_module.EventJournal(self._journal / "request-events.jsonl")
        self._dtypes = _values.load_dtype(dtype_runtime, receipts=self._journal / "dtype")
        _need(self._dtypes._heptatorch_profile_token is _values._TOKEN
              and not self._dtypes._native._closed, "the original live qualified native dtype namespace")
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
        events = proof["complete_request_events"]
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
            schema="heptatorch.public.module-state-runtime.v1", status=status,
            profile="main3908-module-state-v1", source=getattr(self, "_spec", {}).get("source"),
            native=getattr(self, "_spec", {}).get("native"), side=self._side,
            public_process=os.getpid(), child_pid=getattr(self._session, "pid", None),
            native_frames=getattr(self._session, "frames", 0),
            native_exit_code=getattr(self._session, "exit_code", None),
            complete_original_build_readback=self._proof, complete_source_and_image_inputs=self._observed,
            complete_request_events=events, pending_release_count=len(self._pending),
            tracked_public_handles=sorted(self._handles), closed=self._closed,
            broken_transport=self._broken, errors=self._errors,
            numerical_kernels_in_HIA=True, Python_numerical_kernels=False,
            public_dtype_table_added=False, original_session_source_unchanged=True,
            original_HIA_source_unchanged=False, native_variant="main3908-exp-state60200-localforwarders",
            original_Owner_source_unchanged=False, old_image_qualification_transferred=False,
            owner_successor_profile=getattr(self, "_spec", {}).get("profile"),
            owner_successor_source={"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8c60cbb880203af9ba579b31567e7e11d6b6cf5c","bytes":50575,"sha256":"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7"},
            owner_successor_component={"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},
            owner_successor_complete_units={"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"},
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
        if (handle >> 24) & 255 == 7:
            self._release_generator_locked(handle)
            return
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

    def _adopt_locked(self, record, *, instance=None):
        handle = record["value"]
        self._postcondition(not record["payload"] and type(handle) is int
              and 0 < handle < 1 << 64 and handle >> 32
              and (handle >> 24) & 255 == 1 and handle & 0xffffff,
              "the actual created public Tensor handle")
        self._postcondition(handle not in self._handles, "native result has its own public handle owner")
        self._handles[handle] = lambda: None
        try:
            value = Tensor(self, handle, _KEY) if instance is None else instance
            if instance is not None:
                Tensor.__init__(instance, self, handle, _KEY)
            self._handles[handle] = weakref.ref(value)
            return value
        except BaseException:
            self._release_locked(handle)
            raise

    def _tensor_f32(self, data, *, dtype=None, requires_grad=False, shape=None):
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
        record, typed = self._exchange_locked([(13, value._handle, 0), (96, value._handle, 0)])
        payload = record["payload"]
        self._postcondition(record["value"] == value._handle and len(payload) == 128
              and len(typed["payload"]) == 32, "complete original public13/public96 metadata")
        words = struct.unpack("<16Q", payload)
        code, width, incarnation, leaf = struct.unpack("<4Q", typed["payload"])
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        rank = words[0]
        self._postcondition(code in widths and width == widths[code] and typed["value"] == code
              and incarnation > 0 and leaf in (0, 1) and rank <= 4
              and words[2] in (0, 1) and words[14] % width == words[15] % width == 0
              and words[11] >> 32 and words[12] >> 32
              and (words[11] >> 24) & 255 == 2 and (words[12] >> 24) & 255 == 3,
              "native dtype, leaf, byte width and typed Storage/Version capabilities")
        shape, strides = tuple(words[3:3 + rank]), tuple(words[7:7 + rank])
        count = 1
        for size in shape:
            count *= size
        self._postcondition(count == words[1], "native shape and complete logical count agree")
        return dict(dtype_code=code, dtype_width=width,
                    dtype_provenance="original native public96 dtype and incarnation",
                    shape=shape, strides=strides, numel=words[1],
                    storage_offset=words[14] // width, storage_numel=words[15] // width,
                    storage=words[11], version_handle=words[12], version=words[13],
                    requires_grad=words[2], incarnation=incarnation, is_leaf=bool(leaf),
                    native_query_opcode=13, native_query=payload.hex(),
                    native_dtype_query=typed["payload"].hex())

    def _metadata(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            return self._metadata_locked(value)

    def _read_values(self, value, fact=None):
        # Convert native logical bytes for presentation only. Numerical kernels,
        # rounding, casting, updates and gradients remain in HIA.
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            fact = self._metadata_locked(value) if fact is None else fact
            values = []
            formats = {0: "f", 1: "?", 2: "q", 4: "d", 5: "e"}
            for unused, amount, raw in self._logical_chunks_locked(value, fact):
                if fact["dtype_code"] == 6:
                    values.extend(struct.unpack("<f", b"\x00\x00" + raw[i:i + 2])[0]
                                  for i in range(0, len(raw), 2))
                else:
                    values.extend(struct.unpack("<" + formats[fact["dtype_code"]] * amount, raw))
            self._postcondition(len(values) == fact["numel"], "all native typed logical elements presented")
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
                left_fact = self._metadata_locked(left)
                right_fact = self._metadata_locked(right)
                if left_fact["dtype_code"] != 4 or right_fact["dtype_code"] != 4:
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
            if (not value._matmul_operand and not value._linear_f64
                    and not value._cumsum_grad and not value._training_f64_graph
                    and not value._permute_grad):
                fact = self._metadata_locked(value)
                if fact["dtype_code"] != 4 or not fact["is_leaf"]:
                    raise NotImplementedError("retain_grad accepts admitted leaves, matmul, and the own-image F64 Linear result")
            self._drain_locked()
            record, = self._exchange_locked([(93, value._handle)])
            self._postcondition(record["value"] == 1 and not record["payload"],
                  "complete original public93 retain-grad result",
                  stage="retain-grad-commit-ack", committed=True)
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

    def _index(self, value, *, dimension=False):
        if type(dimension) is not bool:
            raise TypeError("the native integer-dimension selector must be bool")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            if dimension:
                if (before["dtype_code"] != 2 or before["shape"] != ()
                        or before["requires_grad"] != 0):
                    raise TypeError(
                        "index reduction dim Tensor must be zero-dimensional int64 without gradients")
            elif before["dtype_code"] not in (1, 2) or before["numel"] != 1:
                raise TypeError("only integer tensors of a single element can be converted to an index")
            self._postcondition(
                before["requires_grad"] == 0,
                "native integer scalar has no gradient state",
                stage="integer-index-metadata", committed=False)
            values = self._read_values(value, before)
            self._postcondition(
                len(values) == 1
                and type(values[0]) is (bool if before["dtype_code"] == 1 else int),
                "one complete native Bool or int64 logical value",
                stage="integer-index-logical-value", committed=False)
            result = operator.index(values[0])
            self._postcondition(
                self._metadata_locked(value) == before,
                "native integer conversion preserves complete metadata and Version",
                stage="integer-index-source", committed=False)
            return result

    def _arg_reduce(self, value, action, dim=None, keepdim=False):
        if type(action) is not int or action not in (1, 2):
            raise ValueError("index reduction selects native argmin or argmax")
        if type(keepdim) is not bool:
            raise TypeError("index reduction keepdim must be a bool")
        if isinstance(dim, Tensor):
            # Copy the dimension under its own Owner lock before taking the data Owner lock.
            dim = dim._live()._index(dim, dimension=True)
        if dim is not None:
            if not isinstance(dim, int) or isinstance(dim, bool):
                raise TypeError("index reduction dim must be None or a Python int, not bool")
            # PyLong input is read as its underlying integer, including subclasses.
            dim = int.__int__(dim)
            if not -(1 << 63) <= dim < (1 << 63):
                raise ValueError("index reduction dim must fit signed int64")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            if before["dtype_code"] not in (0, 2, 4, 5, 6):
                raise NotImplementedError(
                    "native argmin/argmax accepts F32/F64/F16/BF16/int64 tensors")
            rank = len(before["shape"])
            mode = 0 if dim is None else 1
            dimension_word = 0 if dim is None else dim & ((1 << 64) - 1)
            record, = self._exchange_locked([
                (60017, 1, action, value._handle, mode, dimension_word, int(keepdim), 0)])
            result = self._adopt_locked(record)
            try:
                if dim is None:
                    shape = (1,) * rank if keepdim else ()
                else:
                    effective_rank = max(rank, 1)
                    axis = dim + effective_rank if dim < 0 else dim
                    self._postcondition(
                        0 <= axis < effective_rank,
                        "native index reduction accepted an out-of-range axis",
                        stage="arg-reduce-commit-axis", committed=True)
                    shape = (tuple(1 if index == axis else size
                                   for index, size in enumerate(before["shape"])) if keepdim
                             else tuple(size for index, size in enumerate(before["shape"])
                                        if index != axis))
                strides, step = [], 1
                for size in reversed(shape):
                    strides.append(step)
                    step *= max(size, 1)
                fact = self._metadata_locked(result)
                self._postcondition(
                    fact["dtype_code"] == 2 and fact["dtype_width"] == 8
                    and fact["shape"] == shape and fact["strides"] == tuple(reversed(strides))
                    and fact["numel"] == math.prod(shape)
                    and fact["requires_grad"] == 0 and fact["is_leaf"] is True
                    and fact["storage_offset"] == 0 and fact["storage_numel"] == fact["numel"]
                    and fact["version"] == 0
                    and fact["storage"] != before["storage"]
                    and fact["version_handle"] != before["version_handle"],
                    "native index reduction returns its independent contiguous int64 leaf",
                    stage="arg-reduce-commit-metadata", committed=True)
                self._postcondition(
                    self._metadata_locked(value) == before,
                    "native index reduction preserves complete input metadata and Version",
                    stage="arg-reduce-commit-source", committed=True)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("index reduction wrapper cleanup also failed: " + repr(cleanup))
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
                source_after = self._metadata_locked(value)
                self._postcondition(source_after == original,
                      "native cumsum preserves the complete source metadata and Version")
                if original["dtype_code"] in (0, 4):
                    self._postcondition(
                          fact["dtype_code"] == original["dtype_code"]
                          and fact["dtype_width"] == original["dtype_width"]
                          and fact["version"] == 0,
                          "native floating cumsum preserves dtype/width with a fresh zero Version")
                self._postcondition(fact["shape"] == original["shape"] and fact["numel"] == original["numel"]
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

    def _isfinite(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            record, = self._exchange_locked([(122, value._handle, 0, 0, 0, 0, 0, 0)])
            result = self._adopt_locked(record)
            try:
                after = self._metadata_locked(result)
                source_after = self._metadata_locked(value)
                self._postcondition(after["dtype_code"] == 1 and after["dtype_width"] == 1
                      and after["shape"] == before["shape"]
                      and after["numel"] == before["numel"],
                      "native isfinite returns Bool with the complete input shape")
                self._postcondition(after["requires_grad"] == 0 and after["is_leaf"] is True,
                      "native isfinite has no autograd edge")
                self._postcondition(result._handle != value._handle
                      and after["storage"] != before["storage"]
                      and after["version_handle"] != before["version_handle"]
                      and after["version"] == 0
                      and after["storage_offset"] == 0
                      and after["storage_numel"] == after["numel"],
                      "native isfinite owns independent Storage and a fresh zero Version")
                self._postcondition(source_after == before,
                      "native isfinite leaves the complete source metadata unchanged")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native isfinite wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _numeric_predicate(self, value, opcode, name):
        if (type(opcode) is not int or type(name) is not str
                or (opcode, name) not in ((120, "isnan"), (121, "isinf"),
                    (123, "isposinf"), (124, "isneginf"), (126, "signbit"))):
            raise ValueError("unsupported native predicate entry")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            record, = self._exchange_locked([(opcode, value._handle, 0, 0, 0, 0, 0, 0)])
            result = self._adopt_locked(record)
            try:
                after = self._metadata_locked(result)
                source_after = self._metadata_locked(value)
                self._postcondition(after["dtype_code"] == 1 and after["dtype_width"] == 1
                      and after["shape"] == before["shape"]
                      and after["numel"] == before["numel"],
                      "native " + name + " returns Bool with the complete input shape")
                self._postcondition(after["requires_grad"] == 0 and after["is_leaf"] is True,
                      "native " + name + " has no autograd edge")
                self._postcondition(result._handle != value._handle
                      and after["storage"] != before["storage"]
                      and after["version_handle"] != before["version_handle"]
                      and after["version"] == 0
                      and after["storage_offset"] == 0
                      and after["storage_numel"] == after["numel"],
                      "native " + name + " owns independent Storage and a fresh zero Version")
                self._postcondition(source_after == before,
                      "native " + name + " leaves the complete source metadata unchanged")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native " + name + " wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _clone(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            expected, stride = [], 1
            for size in reversed(before["shape"]):
                expected.append(stride)
                stride *= max(size, 1)
            if (before["dtype_code"] not in (0, 4)
                    or before["strides"] != tuple(reversed(expected))):
                raise NotImplementedError(
                    "clone currently admits canonical contiguous F32/F64 tensors; "
                    "non-contiguous preserve_format is not qualified")
            record, = self._exchange_locked([(18, value._handle)])
            result = self._adopt_locked(record)
            try:
                after = self._metadata_locked(result)
                source_after = self._metadata_locked(value)
                self._postcondition(source_after == before,
                      "native clone leaves all source metadata and its Version unchanged")
                self._postcondition(all(after[key] == before[key] for key in
                      ("dtype_code", "dtype_width", "shape", "strides", "numel", "requires_grad")),
                      "native clone preserves the complete admitted typed layout")
                self._postcondition(result._handle != value._handle
                      and after["storage"] != before["storage"]
                      and after["version_handle"] != before["version_handle"]
                      and after["version"] == 0
                      and after["storage_offset"] == 0
                      and after["storage_numel"] == after["numel"],
                      "native clone owns independent Storage and a fresh zero Version")
                result._training_f64_graph = after["dtype_code"] == 4 and bool(after["requires_grad"])
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native clone wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _logical_reduce(self, value, opcode, name, dim=None, keepdim=False):
        """Allocate a native Bool result with the original logical reduction protocol."""
        if (type(opcode) is not int or type(name) is not str
                or (opcode, name) not in ((118, "any"), (119, "all"))):
            raise ValueError("unsupported native logical reduction entry")
        if type(keepdim) is not bool:
            raise TypeError(name + " keepdim must be a bool")
        if dim is None:
            dimensions = None
        elif type(dim) is int:
            dimensions = (dim,)
        elif type(dim) in (tuple, list):
            dimensions = tuple(dim)
        else:
            raise TypeError(name + " dim must be None, a Python int, or an axis list/tuple")
        if dimensions is not None:
            if len(dimensions) > 4:
                raise ValueError("native " + name + " accepts at most four axes")
            if any(type(axis) is not int and not (index > 0 and type(axis) is bool)
                   for index, axis in enumerate(dimensions)):
                raise TypeError(name + " dimensions must start with a Python int; later bool axes are accepted")
            dimensions = tuple(int(axis) for axis in dimensions)
            if any(not -(1 << 63) <= axis < (1 << 63) for axis in dimensions):
                raise ValueError(name + " dimension is outside signed int64")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            axes = (self._wire.Payload(struct.pack("<" + str(len(dimensions)) + "q", *dimensions))
                    if dimensions else 0)
            count = (1 << 64) - 1 if dimensions is None else len(dimensions)
            record, = self._exchange_locked([
                (opcode, value._handle, count, axes, int(keepdim), 1, 0, 0)])
            result = self._adopt_locked(record)
            try:
                # Duplicate/out-of-range axes are admitted or refused by native118/119.
                # Successful replies must still satisfy that original axis contract.
                rank = len(before["shape"])
                effective_rank = max(rank, 1)
                normalized = (tuple(axis + effective_rank if axis < 0 else axis
                                    for axis in dimensions) if dimensions is not None else ())
                self._postcondition(
                    all(0 <= axis < effective_rank for axis in normalized)
                    and len(set(normalized)) == len(normalized),
                    "native " + name + " accepted invalid or duplicate axes",
                    stage=name + "-commit-axes", committed=True)
                selected = (set(range(rank)) if dimensions is None
                            else set(normalized) if rank else set())
                shape = (tuple(1 if index in selected else size
                               for index, size in enumerate(before["shape"])) if keepdim
                         else tuple(size for index, size in enumerate(before["shape"])
                                    if index not in selected))
                after = self._metadata_locked(result)
                source_after = self._metadata_locked(value)
                self._postcondition(
                    after["dtype_code"] == 1 and after["dtype_width"] == 1
                    and after["shape"] == shape and after["numel"] == math.prod(shape),
                    "native " + name + " returns Bool with its exact reduction shape")
                self._postcondition(after["requires_grad"] == 0 and after["is_leaf"] is True,
                    "native " + name + " has no autograd edge")
                self._postcondition(
                    result._handle != value._handle and after["storage"] != before["storage"]
                    and after["version_handle"] != before["version_handle"]
                    and after["version"] == 0 and after["storage_offset"] == 0
                    and after["storage_numel"] == after["numel"],
                    "native " + name + " owns independent Storage and a fresh zero Version")
                self._postcondition(source_after == before,
                    "native " + name + " leaves the complete source metadata unchanged")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native " + name + " wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _sum(self, value, dim=None, keepdim=False):
        if type(keepdim) is not bool:
            raise TypeError("sum keepdim must be a bool")
        if dim is not None or keepdim:
            if dim is None:
                dimensions = None
            elif type(dim) is int:
                dimensions = (dim,)
            elif type(dim) in (tuple, list):
                dimensions = tuple(dim)
            else:
                raise TypeError("sum dim must be None, an integer, or an axis list/tuple")
            if dimensions is not None:
                if len(dimensions) > 4:
                    raise ValueError("native sum accepts at most four axes")
                if any(type(axis) is not int for axis in dimensions):
                    raise TypeError("native sum axes must be integers")
                if any(not -(1 << 63) <= axis < 1 << 63 for axis in dimensions):
                    raise ValueError("native sum axes must fit signed int64")
            with self._lock:
                self._check_open()
                self._drain_locked()
                self._require_tensor(value)
                before = self._metadata_locked(value)
                if before["dtype_code"] != 0:
                    raise NotImplementedError("dimensioned sum currently accepts native F32 tensors")
                axes = (self._wire.Payload(struct.pack("<" + str(len(dimensions)) + "q", *dimensions))
                        if dimensions else 0)
                count = (1 << 64) - 1 if dimensions is None else len(dimensions)
                record, = self._exchange_locked([
                    (115, value._handle, count, axes, int(keepdim), 0, 0, 0)])
                result = self._adopt_locked(record)
                try:
                    # Native115 validates signed axes and duplicates before commit.
                    # Recheck successful replies against that original admission.
                    rank = len(before["shape"])
                    effective_rank = max(rank, 1)
                    normalized = (tuple(axis + effective_rank if axis < 0 else axis
                                        for axis in dimensions) if dimensions else ())
                    self._postcondition(
                        all(0 <= axis < effective_rank for axis in normalized)
                        and len(set(normalized)) == len(normalized),
                        "native sum accepted invalid or duplicate axes",
                        stage="sum-dimensions-commit-axes", committed=True)
                    selected = (set(range(rank)) if not dimensions
                                else set(normalized) if rank else set())
                    shape = (tuple(1 if index in selected else size
                                   for index, size in enumerate(before["shape"])) if keepdim
                             else tuple(size for index, size in enumerate(before["shape"])
                                        if index not in selected))
                    fact = self._metadata_locked(result)
                    self._postcondition(
                        fact["dtype_code"] == 0 and fact["dtype_width"] == 4
                        and fact["shape"] == shape and fact["numel"] == math.prod(shape)
                        and fact["requires_grad"] == before["requires_grad"]
                        and fact["is_leaf"] == (not bool(before["requires_grad"]))
                        and fact["storage_offset"] == 0 and fact["version"] == 0
                        and fact["storage"] != before["storage"]
                        and fact["version_handle"] != before["version_handle"],
                        "native dimensioned sum returns its exact independent F32 result",
                        stage="sum-dimensions-commit-metadata", committed=True)
                    return result
                except BaseException as primary:
                    try:
                        result.close()
                    except BaseException as cleanup:
                        primary.add_note("dimensioned sum wrapper cleanup also failed: " + repr(cleanup))
                    raise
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
                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])
                return result
            except BaseException:
                result.close()
                raise

    def _mean(self, value, dim=None, keepdim=False):
        if type(keepdim) is not bool:
            raise TypeError("mean keepdim must be a bool")
        if dim is not None:
            if type(dim) in (tuple, list):
                return self._mean_dimensions(value, tuple(dim), keepdim)
            if type(dim) is not int:
                raise TypeError("mean dim must be None or a Python int, not bool")
            if not -(1 << 63) <= dim < (1 << 63):
                raise ValueError("native mean axis must fit signed int64")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            if before["dtype_code"] == 4:
                if dim is not None or keepdim:
                    raise NotImplementedError(
                        "native F64 mean currently requires dim=None and keepdim=False")
                return self._mean_f64_global_locked(value, before)
            if before["dtype_code"] != 0:
                raise NotImplementedError("mean currently accepts native F32 tensors")
            rank = len(before["shape"])
            command = ((4, 8, value._handle) if dim is None
                       else (20, 19, value._handle, dim & ((1 << 64) - 1), int(keepdim)))
            record, = self._exchange_locked([command])
            result = self._adopt_locked(record)
            shaped = None
            try:
                if dim is None:
                    shape = ()
                else:
                    effective_rank = max(rank, 1)
                    axis = dim + effective_rank if dim < 0 else dim
                    self._postcondition(
                        0 <= axis < effective_rank,
                        "native mean accepted an out-of-range axis",
                        stage="mean-commit-axis", committed=True)
                    shape = (tuple(1 if index == axis else size
                                   for index, size in enumerate(before["shape"])) if keepdim
                             else tuple(size for index, size in enumerate(before["shape"])
                                        if index != axis))
                fact = self._metadata_locked(result)
                self._postcondition(
                    fact["dtype_code"] == 0 and fact["dtype_width"] == 4
                    and fact["shape"] == shape and fact["numel"] == math.prod(shape)
                    and fact["requires_grad"] == before["requires_grad"]
                    and fact["is_leaf"] == (not bool(before["requires_grad"]))
                    and fact["storage_offset"] == 0 and fact["version"] == 0
                    and fact["storage"] != before["storage"]
                    and fact["version_handle"] != before["version_handle"],
                    "native mean returns its independent F32 result",
                    stage="mean-commit-metadata", committed=True)
                self._postcondition(
                    self._metadata_locked(value) == before,
                    "native mean preserves complete input metadata and Version",
                    stage="mean-commit-source", committed=True)
                if dim is None and keepdim and rank:
                    kept_shape = (1,) * rank
                    shaped = self._view(result, kept_shape)
                    kept = self._metadata_locked(shaped)
                    self._postcondition(
                        kept["dtype_code"] == 0 and kept["dtype_width"] == 4
                        and kept["shape"] == kept_shape and kept["numel"] == 1
                        and kept["requires_grad"] == fact["requires_grad"]
                        and kept["is_leaf"] == fact["is_leaf"]
                        and kept["storage_offset"] == 0 and kept["version"] == 0
                        and kept["storage"] == fact["storage"]
                        and kept["version_handle"] == fact["version_handle"],
                        "native all-mean keepdim is the exact original scalar view",
                        stage="mean-keepdim-view", committed=True)
                    result.close()
                    return shaped
                return result
            except BaseException as primary:
                for temporary in (shaped, result):
                    if temporary is not None:
                        try:
                            temporary.close()
                        except BaseException as cleanup:
                            primary.add_note("mean wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _mean_f64_global_locked(self, value, before):
        """Use the admitted all-element F64 mean without saving input values."""
        record, = self._exchange_locked([(4, 8, value._handle)])
        result = self._adopt_locked(record)
        try:
            fact = self._metadata_locked(result)
            self._postcondition(
                fact["dtype_code"] == 4 and fact["dtype_width"] == 8
                and fact["shape"] == () and fact["strides"] == ()
                and fact["numel"] == 1
                and fact["requires_grad"] == before["requires_grad"]
                and fact["is_leaf"] == (not bool(before["requires_grad"]))
                and fact["storage_offset"] == 0 and fact["version"] == 0
                and fact["storage"] != before["storage"]
                and fact["version_handle"] != before["version_handle"],
                "native global F64 mean returns its independent scalar result",
                stage="mean-f64-commit-metadata", committed=True)
            self._postcondition(
                self._metadata_locked(value) == before,
                "native global F64 mean preserves complete input metadata and Version",
                stage="mean-f64-commit-source", committed=True)
            result._training_f64_graph = bool(fact["requires_grad"])
            return result
        except BaseException as primary:
            try:
                result.close()
            except BaseException as cleanup:
                primary.add_note("F64 mean result cleanup also failed: " + repr(cleanup))
            raise

    def _mean_dimensions(self, value, dimensions, keepdim):
        """Use one original Owner frame for joint F32 sum, division and cleanup."""
        if type(keepdim) is not bool:
            raise TypeError("mean keepdim must be a bool")
        if type(dimensions) is not tuple or len(dimensions) > 4:
            raise ValueError("mean dim contains at most four dimensions")
        if any(type(axis) is not int and not (index > 0 and type(axis) is bool)
               for index, axis in enumerate(dimensions)):
            raise TypeError("mean dimensions must start with a Python int; later bool axes are accepted")
        dimensions = tuple(int(axis) for axis in dimensions)
        if any(not -(1 << 63) <= axis < (1 << 63) for axis in dimensions):
            raise ValueError("mean dimension is outside signed int64")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            if before["dtype_code"] != 0:
                raise NotImplementedError("dimensioned native mean currently supports float32")
            rank = len(before["shape"])
            effective_rank = max(rank, 1)
            normalized = tuple(axis + effective_rank if axis < 0 else axis
                               for axis in dimensions)
            valid_axes = (all(0 <= axis < effective_rank for axis in normalized)
                          and len(set(normalized)) == len(normalized))
            selected = tuple(range(rank)) if not dimensions else normalized
            divisor = 1
            # Invalid geometry is still sent first to the original 115 validator.
            # Its failed transaction cannot reach scalar creation or division.
            if valid_axes:
                for axis in (selected if rank else ()):
                    divisor *= before["shape"][axis]
            axes = (self._wire.Payload(struct.pack("<" + str(len(dimensions)) + "q",
                                                  *dimensions))
                    if dimensions else 0)
            sum_ref = self._wire.reference(1)
            divisor_ref = self._wire.reference(2)
            records = self._exchange_locked([
                (115, value._handle, len(dimensions), axes, int(keepdim), 0, 0, 0),
                self._wire.tensor((), [divisor], 0),
                (2, 4, sum_ref, divisor_ref),
                (41, sum_ref),
                (41, divisor_ref),
            ])
            result = self._adopt_locked(records[2])
            try:
                self._postcondition(valid_axes,
                    "native multi-axis mean accepted only unique in-range dimensions",
                    stage="mean-dimensions-commit-axes", committed=True)
                created = tuple(record["value"] for record in records[:3])
                self._postcondition(
                    all(not record["payload"] for record in records[:3])
                    and all(type(handle) is int and 0 < handle < (1 << 64)
                            and handle >> 32 and (handle >> 24) & 255 == 1
                            and handle & 0xffffff for handle in created)
                    and len(set(created)) == 3 and value._handle not in created,
                    "joint mean has distinct original sum, scalar and result handles",
                    stage="mean-dimensions-commit-handles", committed=True)
                self._postcondition(
                    all(record["value"] == 1 and not record["payload"]
                        for record in records[3:]),
                    "both temporary public handles were released in the committed mean frame",
                    stage="mean-dimensions-commit-temporaries", committed=True)
                selected_set = set(selected) if rank else set()
                expected_shape = tuple(1 if axis in selected_set else size
                                       for axis, size in enumerate(before["shape"])
                                       if keepdim or axis not in selected_set)
                expected_count = 1
                for size in expected_shape:
                    expected_count *= size
                fact = self._metadata_locked(result)
                self._postcondition(
                    fact["dtype_code"] == 0 and fact["dtype_width"] == 4
                    and fact["shape"] == expected_shape
                    and fact["numel"] == expected_count
                    and fact["requires_grad"] == before["requires_grad"]
                    and fact["is_leaf"] == (not bool(before["requires_grad"]))
                    and fact["storage_offset"] == 0 and fact["version"] == 0
                    and fact["storage"] != before["storage"]
                    and fact["version_handle"] != before["version_handle"],
                    "native multi-axis mean geometry, dtype, autograd and independent result",
                    stage="mean-dimensions-commit-metadata", committed=True)
                self._postcondition(self._metadata_locked(value) == before,
                    "multi-axis mean preserves complete original input metadata and Version",
                    stage="mean-dimensions-commit-source", committed=True)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup_error:
                    primary.add_note("mean result cleanup also failed: " + repr(cleanup_error))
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

    def _record_postcondition_failure(self, error, *, stage, committed=None):
        # A successful native frame cannot be rolled back by a Python observer.
        # Stop further public requests and preserve the original exception.
        self._broken = True
        self._errors.append(dict(stage=stage, type=type(error).__name__,
            message=str(error), native_frame=getattr(self._session, "frames", None),
            native_mutation_committed=committed, postcondition_failed=True,
            rollback_claimed=False))
        self._save_failure("FAIL_NATIVE_REPLY_OR_COMMIT_POSTCONDITION", error)

    def _postcondition(self, ok, message, *, stage="native-reply-invariant", committed=None):
        if not ok:
            error = RuntimeError("HeptaTorch Tensor: " + message)
            self._record_postcondition_failure(error, stage=stage, committed=committed)
            raise error

    # Module-state ownership extension; all flags come from public96/public13.
    def _typed_metadata_locked(self, value):
        self._require_tensor(value)
        record, = self._exchange_locked([(96, value._handle, 0)])
        self._postcondition(len(record["payload"]) == 32, "complete original public96 metadata")
        code, width, incarnation, leaf = struct.unpack("<4Q", record["payload"])
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        self._postcondition(code in widths and width == widths[code] and record["value"] == code
              and incarnation > 0 and leaf in (0, 1),
              "native dtype, byte width, incarnation and actual leaf flag")
        return dict(dtype_code=code, dtype_width=width, incarnation=incarnation,
                    is_leaf=bool(leaf), native_dtype_query=record["payload"].hex())

    def _typed_metadata(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            return self._typed_metadata_locked(value)

    def _dtype_object(self, code):
        names = {0: "float32", 1: "bool", 2: "int64", 4: "float64",
                 5: "float16", 6: "bfloat16"}
        if code not in names:
            raise TypeError("unsupported native dtype code")
        return getattr(self._dtypes, names[code])

    def _dtype_code(self, dtype):
        for code in (0, 1, 2, 4, 5, 6):
            if dtype is self._dtype_object(code):
                return code
        raise TypeError("dtype must be an original native dtype object from this Runtime")

    def _parameter_into(self, result, data, requires_grad):
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        if not isinstance(result, Tensor) or hasattr(result, "_runtime"):
            raise TypeError("Parameter construction needs one uninitialized native Tensor wrapper")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(data)
            before = self._metadata_locked(data)
            if requires_grad and before["dtype_code"] not in (0, 4, 5, 6):
                raise RuntimeError("only floating native Parameters can require gradients")
            records = self._exchange_locked([(19, data._handle),
                (90, self._wire.reference(1), int(requires_grad))])
            self._postcondition(records[1]["value"] == records[0]["value"] and not records[1]["payload"],
                  "native Parameter detach and leaf flag are one complete Owner frame")
            value = self._adopt_locked(records[0], instance=result)
            try:
                after = self._metadata_locked(value)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                             "storage_offset", "storage_numel", "storage", "version_handle", "version")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["is_leaf"] and after["requires_grad"] == int(requires_grad),
                      "Parameter shares original Storage/Version and is an actual native leaf")
                value._matmul_operand = after["dtype_code"] == 0
                value._grad_acquires = False
                return value
            except BaseException as primary:
                try:
                    value.close()
                except BaseException as cleanup:
                    primary.add_note("Parameter construction cleanup also failed: " + repr(cleanup))
                raise

    def _detach(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            record, = self._exchange_locked([(19, value._handle)])
            result = self._adopt_locked(record)
            try:
                after = self._metadata_locked(result)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                             "storage_offset", "storage_numel", "storage", "version_handle", "version")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["is_leaf"] and after["requires_grad"] == 0,
                      "native detach makes a new leaf capability sharing Storage and Version")
                result._matmul_operand = after["dtype_code"] == 0
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("detach wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _requires_grad(self, value, flag):
        if type(flag) is not bool:
            raise TypeError("requires_grad must be a bool")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if flag and self._typed_metadata_locked(value)["dtype_code"] not in (0, 4, 5, 6):
                raise RuntimeError("only floating native tensors can require gradients")
            record, = self._exchange_locked([(90, value._handle, int(flag))])
            self._postcondition(record["value"] == value._handle and not record["payload"],
                  "complete original public90 leaf requires-grad result")
            self._postcondition(self._metadata_locked(value)["requires_grad"] == int(flag),
                  "native requires-grad mutation is observable")
            return value

    @staticmethod
    def _shape_words(shape):
        if type(shape) not in (tuple, list) or len(shape) > 4:
            raise ValueError("shape must contain zero through four dimensions")
        shape = tuple(shape)
        if any(type(size) is not int or size < 0 or size > 262144 for size in shape):
            raise ValueError("native low-rank dimensions are integers in 0..262144")
        count = 1
        for size in shape:
            count *= size
        if count > 16777216:
            raise ValueError("the native low-rank element-count bound is 16777216")
        return shape, count

    def _literal_command(self, raw, shape, code, requires_grad, command_count=1):
        shape, count = self._shape_words(shape)
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        if code not in widths or type(requires_grad) is not bool:
            raise TypeError("original native dtype and boolean gradient flag required")
        if requires_grad and code not in (0, 4, 5, 6):
            raise RuntimeError("only floating native tensors can require gradients")
        if type(raw) is not bytes or len(raw) != count * widths[code]:
            raise ValueError("literal bytes must describe every typed native element")
        if type(command_count) is not int or not 1 <= command_count <= 16383:
            raise ValueError("native request command population")
        end = 32 + 64 * command_count
        if end + 64 + len(raw) > self._wire.MIB:
            raise ValueError("the complete native literal request must fit one MiB")
        config = struct.pack("<8Q", len(shape), int(requires_grad),
            *(shape + (0,) * (4 - len(shape))), end + 64, len(raw))
        return (97, code, self._wire.Payload(config + raw))

    def _logical_chunks_locked(self, value, fact):
        self._require_tensor(value)
        width, count = fact["dtype_width"], fact["numel"]
        step = (self._wire.MIB - 64) // width
        starts = range(0, count, step) if count else (0,)
        for start in starts:
            amount = min(step, count - start)
            record, = self._exchange_locked([(98, value._handle, start, amount)])
            self._postcondition(record["value"] == amount and len(record["payload"]) == amount * width,
                  "complete original public98 logical typed bytes")
            yield start, amount, record["payload"]

    def _to_bytes(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            result = b"".join(raw for unused, amount, raw in self._logical_chunks_locked(value, before))
            self._postcondition(len(result) == before["numel"] * before["dtype_width"]
                  and self._metadata_locked(value) == before,
                  "complete stable logical bytes, including signed zeros and native NaN words")
            return result

    def _from_bytes_locked(self, raw, shape, code, requires_grad):
        command = self._literal_command(raw, shape, code, requires_grad)
        record, = self._exchange_locked([command])
        result = self._adopt_locked(record)
        try:
            fact = self._metadata_locked(result)
            checked_shape, count = self._shape_words(shape)
            self._postcondition(fact["dtype_code"] == code and fact["shape"] == checked_shape
                  and fact["numel"] == count and fact["requires_grad"] == int(requires_grad)
                  and fact["is_leaf"] and fact["version"] == 0,
                  "one native literal frame creates an exact new leaf at Version0")
            result._matmul_operand = code == 0
            return result
        except BaseException as primary:
            try:
                result.close()
            except BaseException as cleanup:
                primary.add_note("typed literal wrapper cleanup also failed: " + repr(cleanup))
            raise

    def from_bytes(self, raw, shape, *, dtype=None, requires_grad=False):
        if type(raw) not in (bytes, bytearray, memoryview):
            raise TypeError("from_bytes requires a complete bytes-like literal")
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        with self._lock:
            self._check_open()
            self._drain_locked()
            code = 0 if dtype is None else self._dtype_code(dtype)
            return self._from_bytes_locked(bytes(raw), shape, code, requires_grad)

    def _allocate_stage_locked(self, shape, code):
        # This private staging leaf is never registered in the destination Module.
        shape, count = self._shape_words(shape)
        commands = [self._wire.full(shape, 0, 0)]
        if code != 0:
            commands.extend([(60018, 1, 1, self._wire.reference(1), code, 1),
                             (41, self._wire.reference(1))])
        records = self._exchange_locked(commands)
        record = records[0 if code == 0 else 1]
        if code != 0:
            self._postcondition(records[2]["value"] == 1 and not records[2]["payload"],
                  "release only the private F32 staging predecessor")
        result = self._adopt_locked(record)
        try:
            fact = self._metadata_locked(result)
            self._postcondition(fact["dtype_code"] == code and fact["shape"] == shape
                  and fact["numel"] == count and not fact["requires_grad"] and fact["is_leaf"],
                  "native typed staging Storage with no differentiable history")
            return result
        except BaseException as primary:
            try:
                result.close()
            except BaseException as cleanup:
                primary.add_note("private staging creation cleanup also failed: " + repr(cleanup))
            raise

    def _write_stage_chunk_locked(self, stage, code, start, amount, raw):
        # All five commands are one original Owner transaction; temporary public
        # aliases are released before this frame publishes its final success.
        literal = self._literal_command(raw, (amount,), code, False, command_count=5)
        config = struct.pack("<10Q", 1, amount, 0, 0, 0, 1, 0, 0, 0, start)
        records = self._exchange_locked([literal,
            (111, stage._handle, self._wire.Payload(config), len(config)),
            (60200, 1, 1, self._wire.reference(2), self._wire.reference(1), 1),
            (41, self._wire.reference(2)), (41, self._wire.reference(1))])
        self._postcondition(records[2]["value"] == records[1]["value"] and not records[2]["payload"]
              and all(record["value"] == 1 and not record["payload"] for record in records[3:]),
              "native staging copy and exact temporary capability releases")

    def _as_strided(self, value, shape, strides, storage_offset=None):
        shape, unused = self._shape_words(shape)
        if type(strides) not in (tuple, list) or len(strides) != len(shape):
            raise ValueError("one explicit stride per native dimension")
        strides = tuple(strides)
        if any(type(stride) is not int or not 0 <= stride < 1 << 63 for stride in strides):
            raise ValueError("this native view accepts nonnegative integer strides")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if storage_offset is None:
                storage_offset = self._metadata_locked(value)["storage_offset"]
            if type(storage_offset) is not int or not 0 <= storage_offset < 1 << 63:
                raise ValueError("native storage offset is a nonnegative element index")
            payload = struct.pack("<10Q", len(shape), *(shape + (0,) * (4 - len(shape))),
                *(strides + (0,) * (4 - len(shape))), storage_offset)
            record, = self._exchange_locked([(111, value._handle, self._wire.Payload(payload), len(payload))])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["shape"] == shape and fact["strides"] == strides
                      and fact["storage_offset"] == storage_offset,
                      "native as_strided publishes its actual requested layout")
                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native view wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _permute(self, value, dims):
        if type(dims) not in (tuple, list) or len(dims) > 4:
            raise ValueError("native permute accepts an explicit rank0..4 axis sequence")
        dims = tuple(dims)
        if any(type(dim) is not int for dim in dims):
            raise TypeError("native permute axes must be integers")
        if any(not -(1 << 63) <= dim < 1 << 63 for dim in dims):
            raise ValueError("native permute axes must fit signed int64")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            axes = (self._wire.Payload(struct.pack("<" + str(len(dims)) + "q", *dims))
                    if dims else 0)
            record, = self._exchange_locked([(116, value._handle, len(dims), axes)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                self._postcondition(
                    len(fact["shape"]) == len(fact["strides"]) == len(dims)
                    and all(fact[key] == before[key] for key in
                        ("dtype_code", "dtype_width", "numel", "storage_offset",
                         "storage_numel", "storage", "version_handle", "version",
                         "requires_grad")),
                    "native permute preserves its complete alias and dtype identity")
                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])
                result._permute_grad = fact["dtype_code"] in (0, 4) and bool(fact["requires_grad"])
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native permute wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _view(self, value, shape):
        shape, count = self._shape_words(shape)
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if self._metadata_locked(value)["numel"] != count:
                raise ValueError("view shape must preserve every native element")
            record, = self._exchange_locked([(17, value._handle, len(shape),
                *(shape + (0,) * (4 - len(shape))))])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["shape"] == shape,
                      "complete native view shape")
                result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("view wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _module_unary(self, value, operation):
        if operation not in (14, 15):
            raise ValueError("only the existing native sigmoid and tanh Module entries")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, operation, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("Module unary wrapper cleanup also failed: " + repr(cleanup))
                raise

    def mse_loss(self, value, target, reduction="mean"):
        if type(reduction) is not str:
            raise TypeError("MSE reduction must be a string")
        if reduction == "mean":
            return self._mse_mean(value, target)
        if reduction not in ("none", "sum"):
            raise ValueError("MSE reduction must be 'none', 'mean' or 'sum'")
        return self._mse_reduction(value, target, reduction)

    def _mse_scalar_geometry(self, left, right):
        if left["shape"] == right["shape"]:
            return left["shape"], left["numel"], False
        scalar_pair = (not left["shape"]) or (not right["shape"])
        f64_pair = left["dtype_code"] == right["dtype_code"] == 4
        if not scalar_pair or not f64_pair:
            # The original native guards retain their refusal and failure order.
            return left["shape"], left["numel"], False
        expected = dict(
            schema="heptatorch.f64-mse.scalar-broadcast-profile.v1",
            source=self._proof["source"],
            function_component=_MSE_SCALAR_BROADCAST_COMPONENT,
            profile_id="x86-avx2-f64-mse-scalar-broadcast-ilp4-serial-v1",
            effective_sum_lanes=4, reference_threads=1,
            dtype_code=4, dtype_width=8, ranks=[0, 1, 2, 3, 4],
            contiguous=True, max_numel=16777216,
            opcodes={"mean": 16, "none_sum": 60121},
            node_kind=63292, node_modes={"mean": 0, "none": 1, "sum": 2},
            scalar_gradient="direct-expanded-MSE-gradient-then-fixed-sum",
            public_wire_lane_argument=False)
        if self._spec.get("f64_mse_scalar_broadcast") != expected:
            raise NotImplementedError(
                "F64 scalar-broadcast MSE requires this image's exact admitted profile")
        import warnings
        input_size = "torch.Size(" + repr(list(left["shape"])) + ")"
        target_size = "torch.Size(" + repr(list(right["shape"])) + ")"
        warnings.warn(
            f"Using a target size ({target_size}) that is different to the input size ({input_size}). "
            "This will likely lead to incorrect results due to broadcasting. "
            "Please ensure they have the same size.",
            UserWarning, stacklevel=4)
        geometry = right if not left["shape"] else left
        return geometry["shape"], geometry["numel"], True

    def _mse_reduction(self, value, target, reduction):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            self._require_tensor(target)
            left = self._metadata_locked(value)
            right = self._metadata_locked(target)
            if left["dtype_code"] != 4 or right["dtype_code"] != 4:
                raise NotImplementedError(
                    "this native MSE none/sum entry requires two Float64 operands")
            expected_profile = dict(
                schema="heptatorch.f64-mse.reductions-profile.v1",
                source=self._proof["source"],
                function_component=_MSE_REDUCTIONS_COMPONENT,
                profile_id="x86-avx2-f64-mse-none-sum-ilp4-serial-v1",
                effective_sum_lanes=4, reference_threads=1,
                opcode=60121, wire_version=1, wire_format=1,
                reductions={"none": 0, "sum": 2},
                node_kind=63292, node_modes={"mean": 0, "none": 1, "sum": 2},
                public_wire_lane_argument=False)
            if self._spec.get("f64_mse_reductions") != expected_profile:
                raise NotImplementedError(
                    "F64 MSE none/sum requires this image's exact admitted reduction profile")
            mse_shape, mse_count, scalar_broadcast = self._mse_scalar_geometry(left, right)
            wire_mode = {"none": 0, "sum": 2}[reduction]
            record, = self._exchange_locked([
                (60121, 1, 1, value._handle, target._handle, wire_mode, 0, 0)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                left_after = self._metadata_locked(value)
                right_after = self._metadata_locked(target)
                self._postcondition(left_after == left and right_after == right,
                    "native F64 MSE preserves both complete source metadata and Versions")
                expected_grad = bool(left["requires_grad"] or right["requires_grad"])
                shape = mse_shape if reduction == "none" else ()
                count = mse_count if reduction == "none" else 1
                strides = []
                stride = 1
                for size in reversed(shape):
                    strides.append(stride)
                    stride *= max(size, 1)
                strides = tuple(reversed(strides))
                self._postcondition(
                    left["dtype_code"] == right["dtype_code"] == 4
                    and left["dtype_width"] == right["dtype_width"] == 8
                    and ((left["shape"] == right["shape"]
                          and left["numel"] == right["numel"])
                         or (scalar_broadcast and
                             ((not left["shape"]) or (not right["shape"])))),
                    "native F64 MSE binds exact-shape or admitted scalar-broadcast operands")
                self._postcondition(
                    fact["dtype_code"] == 4 and fact["dtype_width"] == 8
                    and fact["shape"] == shape and fact["strides"] == strides
                    and fact["numel"] == count
                    and bool(fact["requires_grad"]) == expected_grad
                    and fact["is_leaf"] == (not expected_grad),
                    "native F64 MSE returns the exact reduction geometry and gradient flags")
                self._postcondition(
                    fact["storage_offset"] == 0 and fact["storage_numel"] == count
                    and fact["version"] == 0
                    and fact["storage"] not in (left["storage"], right["storage"])
                    and fact["version_handle"] not in
                        (left["version_handle"], right["version_handle"]),
                    "native F64 MSE owns independent Storage and a fresh zero Version")
                result._training_f64_graph = expected_grad
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("MSE reduction wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _mse_mean(self, value, target):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            self._require_tensor(target)
            left = self._metadata_locked(value)
            f64 = left["dtype_code"] == 4
            right = None
            if f64:
                right = self._metadata_locked(target)
                expected_profile = dict(
                    schema="heptatorch.f64-mse.mean-profile.v1",
                    source=self._proof["source"],
                    function_component=_MSE_FUNCTION_COMPONENT,
                    profile_id="x86-avx2-f64-sum-ilp4-serial-v1",
                    effective_sum_lanes=4, reference_threads=1,
                    opcode=16, node_kind=63292,
                    public_wire_lane_argument=False)
                if self._spec.get("f64_mse_mean") != expected_profile:
                    raise NotImplementedError(
                        "F64 MSE requires this image's exact admitted sum profile")
                unused_shape, unused_count, scalar_broadcast = self._mse_scalar_geometry(left, right)
            record, = self._exchange_locked([(16, value._handle, target._handle)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["shape"] == (), "native mean MSE returns a scalar")
                if f64:
                    left_after = self._metadata_locked(value)
                    right_after = self._metadata_locked(target)
                    self._postcondition(left_after == left and right_after == right,
                        "native F64 MSE preserves both complete source metadata and Versions")
                    expected_grad = bool(left["requires_grad"] or right["requires_grad"])
                    self._postcondition(left["dtype_code"] == right["dtype_code"] == 4
                        and left["dtype_width"] == right["dtype_width"] == 8
                        and ((left["shape"] == right["shape"]
                              and left["numel"] == right["numel"])
                             or (scalar_broadcast and
                                 ((not left["shape"]) or (not right["shape"])))),
                        "native F64 MSE binds exact-shape or admitted scalar-broadcast operands")
                    self._postcondition(fact["dtype_code"] == 4 and fact["dtype_width"] == 8
                        and fact["strides"] == () and fact["numel"] == 1
                        and bool(fact["requires_grad"]) == expected_grad
                        and fact["is_leaf"] == (not expected_grad),
                        "native F64 mean MSE returns the exact scalar dtype and captured gradient flag")
                    self._postcondition(fact["storage_offset"] == 0
                        and fact["storage_numel"] == 1 and fact["version"] == 0
                        and fact["storage"] not in (left["storage"], right["storage"])
                        and fact["version_handle"] not in
                            (left["version_handle"], right["version_handle"]),
                        "native F64 MSE owns independent Storage and a fresh zero Version")
                    result._training_f64_graph = expected_grad
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("MSE wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _zero_grad_values(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(8, value._handle)])
            self._postcondition(record["value"] == 1 and not record["payload"],
                  "original native8 zero-gradient identity-preserving result")
            return None

    def _copy_same_owner_locked(self, destination, source, destination_fact, source_fact):
        self._require_tensor(destination)
        self._require_tensor(source)
        if destination_fact["dtype_code"] == source_fact["dtype_code"]:
            records = self._exchange_locked([
                (60200, 1, 1, destination._handle, source._handle, 1)])
            copied = records[0]
        else:
            # Detach, native cast, copy and temporary releases form one complete
            # original Owner transaction. No cast or value arithmetic runs here.
            ref = self._wire.reference
            records = self._exchange_locked([(19, source._handle),
                (60018, 1, 1, ref(1), destination_fact["dtype_code"], 1),
                (60200, 1, 1, destination._handle, ref(2), 1),
                (41, ref(2)), (41, ref(1))])
            copied = records[2]
            self._postcondition(all(row["value"] == 1 and not row["payload"] for row in records[3:]),
                  "exact native conversion temporary capability releases",
                  stage="state-copy-temporary-release-ack", committed=True)
        self._postcondition(copied["value"] == destination._handle and not copied["payload"],
              "60200 returns the existing destination public capability, not its Version",
              stage="state-copy-commit-ack", committed=True)

    def _copy_other_owner_locked(self, destination, source, destination_fact, source_fact):
        origin = source._runtime
        stage = None
        primary = None
        try:
            stage = self._allocate_stage_locked(source_fact["shape"], source_fact["dtype_code"])
            width = source_fact["dtype_width"]
            # 32-byte header, five64-byte records,64-byte literal config,
            #80-byte view config and up to seven alignment bytes remain within
            #the unchanged original one-MiB body.
            step = min(262144, (self._wire.MIB - 504) // width)
            count = source_fact["numel"]
            starts = range(0, count, step) if count else (0,)
            for start in starts:
                amount = min(step, count - start)
                record, = origin._exchange_locked([(98, source._handle, start, amount)])
                origin._postcondition(record["value"] == amount and len(record["payload"]) == amount * width,
                      "complete source-Owner logical raw bytes",
                      stage="cross-owner-source-read-reply", committed=False)
                self._write_stage_chunk_locked(stage, source_fact["dtype_code"],
                                               start, amount, record["payload"])
            origin._postcondition(origin._metadata_locked(source) == source_fact,
                  "source Owner capability, Storage, Version and metadata remain unchanged",
                  stage="cross-owner-source-stability", committed=False)
            staged = self._metadata_locked(stage)
            self._copy_same_owner_locked(destination, stage, destination_fact, staged)
        except BaseException as error:
            primary = error
            raise
        finally:
            if stage is not None:
                try:
                    stage.close()
                except BaseException as cleanup:
                    if primary is not None:
                        primary.add_note("private cross-Owner staging cleanup also failed: " + repr(cleanup))
                    else:
                        # The final native copy has already committed; do not
                        #label this subsequent cleanup error a destination rollback.
                        self._record_postcondition_failure(cleanup,
                            stage="cross-owner-staging-release-after-copy", committed=True)
                        raise

    def _copy_state(self, destination, source, *, no_grad=False):
        if no_grad is not True:
            raise RuntimeError("state copy requires explicit no_grad=True")
        if not isinstance(source, Tensor):
            raise TypeError("copy_ source must be a native Tensor")
        self._require_tensor(destination)
        origin = source._live()
        runtimes = sorted({self, origin}, key=id)
        with ExitStack() as stack:
            for runtime in runtimes:
                stack.enter_context(runtime._lock)
            for runtime in runtimes:
                runtime._check_open()
                runtime._drain_locked()
            self._require_tensor(destination)
            origin._require_tensor(source)
            before = self._metadata_locked(destination)
            source_fact = origin._metadata_locked(source)
            if before["shape"] != source_fact["shape"]:
                raise RuntimeError("state loading requires equal source and destination shapes")
            if origin is self:
                self._copy_same_owner_locked(destination, source, before, source_fact)
            else:
                self._copy_other_owner_locked(destination, source, before, source_fact)
            try:
                after = self._metadata_locked(destination)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                             "storage_offset", "storage_numel", "storage", "version_handle",
                             "requires_grad", "incarnation", "is_leaf")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["version"] == before["version"] + 1,
                      "copy preserves destination ownership/layout/AD flags and bumps shared Version once",
                      stage="state-copy-complete-readback", committed=True)
            except BaseException as primary:
                primary.add_note("state copy committed before the failed complete readback")
                self._record_postcondition_failure(primary,
                    stage="state-copy-readback-after-commit", committed=True)
                raise
            return destination

    def tensor(self, data, *, dtype=None, requires_grad=False, shape=None):
        self._check_open()
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        if dtype is None or dtype is self._dtypes.float32:
            # The entire original F32 constructor remains independently intact.
            return self._tensor_f32(data, dtype=dtype, requires_grad=requires_grad, shape=shape)
        code = self._dtype_code(dtype)

        def flatten(value):
            if type(value) in (bool, int, float):
                return (), [value]
            if type(value) not in (tuple, list):
                raise TypeError("literal tensor data must contain Python scalars, lists or tuples")
            if not value:
                return (0,), []
            child_shape, numbers = flatten(value[0])
            found = (len(value),) + child_shape
            if len(found) > 4:
                raise ValueError("this native literal entry accepts at most four dimensions")
            result = list(numbers)
            for child in value[1:]:
                current_shape, current = flatten(child)
                if current_shape != child_shape:
                    raise ValueError("literal tensor data must be rectangular")
                result.extend(current)
            return found, result

        inferred, flat = flatten(data)
        shape, count = self._shape_words(inferred if shape is None else shape)
        if count != len(flat):
            raise ValueError("shape must describe every literal element")
        if requires_grad and code not in (0, 4, 5, 6):
            raise RuntimeError("only floating native tensors can require gradients")
        with self._lock:
            self._check_open()
            self._drain_locked()
            if code in (1, 2, 4):
                fmt = {1: "?", 2: "q", 4: "d"}[code]
                values = [bool(x) for x in flat] if code == 1 else (
                    [int(x) for x in flat] if code == 2 else flat)
                raw = struct.pack("<" + fmt * count, *values)
                return self._from_bytes_locked(raw, shape, code, requires_grad)
            # Half/BFloat16 literal rounding is performed by native60018.
            # The F64 literal, conversion, optional leaf flag and release are
            #one original Owner frame; no caller observes a partially built
            #Parameter and the resulting leaf starts at Version0.
            raw = struct.pack("<" + "d" * count, *flat)
            command_count = 4 if requires_grad else 3
            commands = [self._literal_command(raw, shape, 4, False, command_count),
                (60018, 1, 1, self._wire.reference(1), code, 1)]
            if requires_grad:
                commands.append((90, self._wire.reference(2), 1))
            commands.append((41, self._wire.reference(1)))
            records = self._exchange_locked(commands)
            self._postcondition(records[-1]["value"] == 1 and not records[-1]["payload"],
                  "exact original F64 literal temporary release")
            if requires_grad:
                self._postcondition(records[2]["value"] == records[1]["value"] and not records[2]["payload"],
                      "native half leaf gradient flag belongs to the converted capability")
            result = self._adopt_locked(records[1])
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["dtype_code"] == code and fact["shape"] == shape
                      and fact["numel"] == count and fact["requires_grad"] == int(requires_grad)
                      and fact["is_leaf"] and fact["version"] == 0,
                      "exact single-frame converted native literal leaf at Version0")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("converted literal wrapper cleanup also failed: " + repr(cleanup))
                raise

    def linear(self, value, weight, bias=None):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            self._require_tensor(weight)
            if bias is not None:
                self._require_tensor(bias)
            record, = self._exchange_locked([(15, value._handle, weight._handle,
                                              0 if bias is None else bias._handle)])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                result._linear_f64 = fact["dtype_code"] == 4
                result._grad_acquires = False
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("linear wrapper cleanup also failed: " + repr(cleanup))
                raise

    # Original CPU Generator capabilities share this Runtime and Owner.
    @staticmethod
    def _seed_word(seed):
        value = operator.index(seed)
        if not -(1 << 63) <= value <= (1 << 64) - 1:
            raise RuntimeError("CPU Generator seed is outside the native uint64 input range")
        return value & ((1 << 64) - 1)

    def _require_generator(self, value):
        if not isinstance(value, Generator):
            raise TypeError("generator must be a native CPU Generator")
        if value._runtime is not self:
            raise ValueError("Tensor and Generator must share the same native Owner")
        value._live()
        _need(value._handle in self._handles
              and self._handles[value._handle]() is value,
              "a currently owned native Generator capability is required")

    def _adopt_generator_locked(self, record, *, instance=None):
        handle = record["value"]
        self._postcondition(not record["payload"] and type(handle) is int
              and 0 < handle < 1 << 64 and handle >> 32
              and (handle >> 24) & 255 == 7 and handle & 0xffffff,
              "the actual created public Generator capability",
              stage="generator-created-handle", committed=True)
        self._postcondition(handle not in self._handles,
              "native Generator creation returns a distinct public capability",
              stage="generator-created-owner", committed=True)
        self._handles[handle] = lambda: None
        try:
            value = Generator.__new__(Generator) if instance is None else instance
            value._runtime, value._handle, value._closed = self, handle, False
            value._finalizer = weakref.finalize(
                value, _queue_release, weakref.ref(self), handle)
            self._handles[handle] = weakref.ref(value)
            return value
        except BaseException as primary:
            try:
                self._release_generator_locked(handle)
            except BaseException as cleanup:
                primary.add_note("Generator adoption cleanup also failed: " + repr(cleanup))
            raise

    def _generator_into(self, instance, seed):
        if not isinstance(instance, Generator) or hasattr(instance, "_runtime"):
            raise TypeError("Generator creation needs one uninitialized wrapper")
        seed = self._seed_word(seed)
        with self._lock:
            self._check_open()
            self._drain_locked()
            created, observed = self._exchange_locked([
                (60, seed), (62, self._wire.reference(1))])
            self._postcondition(observed["value"] == seed and not observed["payload"],
                  "native Generator creation and complete uint64 seed readback",
                  stage="generator-create-seed", committed=True)
            return self._adopt_generator_locked(created, instance=instance)

    def _default_generator_locked(self):
        if self._default_generator is None or self._default_generator._closed:
            value = Generator.__new__(Generator)
            # Host entropy chooses only the seed. Every random draw and tensor
            # word is produced by the original HIA CPU Generator implementation.
            seed = int.from_bytes(os.urandom(8), "little")
            self._generator_into(value, seed)
            self._default_generator = value
        self._require_generator(self._default_generator)
        return self._default_generator

    def manual_seed(self, seed):
        seed = self._seed_word(seed)
        with self._lock:
            self._check_open()
            self._drain_locked()
            value = self._default_generator
            if value is None or value._closed:
                value = Generator.__new__(Generator)
                self._generator_into(value, seed)
                self._default_generator = value
            else:
                self._seed_generator(value, seed)
            return value

    def initial_seed(self):
        with self._lock:
            self._check_open()
            self._drain_locked()
            return self._generator_initial_seed(self._default_generator_locked())

    def get_rng_state_bytes(self):
        with self._lock:
            self._check_open()
            self._drain_locked()
            return self._generator_get_state_bytes(self._default_generator_locked())

    def set_rng_state_bytes(self, state):
        if not isinstance(state, (bytes, bytearray, memoryview)):
            raise TypeError("CPU Generator state must be complete bytes")
        state = bytes(state)
        if len(state) != 5056:
            raise ValueError("the original CPU Generator state has exactly 5056 bytes")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._generator_set_state_bytes(self._default_generator_locked(), state)

    def _seed_generator(self, value, seed):
        seed = self._seed_word(seed)
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_generator(value)
            changed, observed = self._exchange_locked([
                (61, value._handle, seed), (62, value._handle)])
            self._postcondition(changed["value"] == 1 and not changed["payload"]
                  and observed["value"] == seed and not observed["payload"],
                  "complete native Generator reseed and initial-seed readback",
                  stage="generator-seed-readback", committed=True)

    def _generator_initial_seed(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_generator(value)
            record, = self._exchange_locked([(62, value._handle)])
            self._postcondition(not record["payload"] and type(record["value"]) is int
                  and 0 <= record["value"] <= (1 << 64) - 1,
                  "complete uint64 native Generator initial seed")
            return record["value"]

    def _generator_get_state_bytes(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_generator(value)
            record, = self._exchange_locked([(63, value._handle)])
            self._postcondition(record["value"] == 5056 and len(record["payload"]) == 5056,
                  "complete original CPU Generator state bytes")
            return bytes(record["payload"])

    def _generator_set_state_bytes(self, value, state):
        if not isinstance(state, (bytes, bytearray, memoryview)):
            raise TypeError("CPU Generator state must be complete bytes")
        state = bytes(state)
        if len(state) != 5056:
            raise ValueError("the original CPU Generator state has exactly 5056 bytes")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_generator(value)
            changed, observed = self._exchange_locked([
                (64, value._handle, self._wire.Payload(state), len(state)),
                (63, value._handle)])
            # Original rng_restore validates and canonicalizes padding, low-word
            # fields and absent normal caches. The returned canonical state is
            # fully journaled; arbitrary valid input padding need not survive.
            self._postcondition(changed["value"] == 1 and not changed["payload"]
                  and observed["value"] == 5056 and len(observed["payload"]) == 5056,
                  "original native state validation and complete canonical readback",
                  stage="generator-restore-readback", committed=True)

    def _clone_generator(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_generator(value)
            source, created, observed = self._exchange_locked([
                (63, value._handle), (65, value._handle),
                (63, self._wire.reference(2))])
            self._postcondition(source["value"] == observed["value"] == 5056
                  and len(source["payload"]) == 5056
                  and observed["payload"] == source["payload"],
                  "native Generator clone owns the complete identical starting state",
                  stage="generator-clone-readback", committed=True)
            return self._adopt_generator_locked(created)

    def _release_generator_locked(self, handle):
        if handle not in self._handles:
            return
        record, = self._exchange_locked([(66, handle)])
        self._postcondition(record["value"] == 1 and not record["payload"],
              "actual original native Generator release",
              stage="generator-release", committed=True)
        reference = self._handles.pop(handle)
        value = reference()
        if value is not None:
            value._closed = True
            value._finalizer.detach()

    def _close_generator(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_generator(value)
            self._release_generator_locked(value._handle)

    def empty(self, shape, *, dtype=None, requires_grad=False, device=None):
        """Allocate through native full/cast; empty contents are unspecified."""
        if device is not None and device != "cpu":
            raise NotImplementedError("this Runtime owns CPU tensors")
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        shape, count = self._shape_words(shape)
        code = 0 if dtype is None else self._dtype_code(dtype)
        if requires_grad and code not in (0, 4, 5, 6):
            raise RuntimeError("only floating native tensors can require gradients")
        with self._lock:
            self._check_open()
            self._drain_locked()
            commands = [self._wire.full(shape, 0, 0)]
            chosen = 1
            if code != 0:
                commands.append((60018, 1, 1, self._wire.reference(1), code, 1))
                chosen = 2
            flag_index = None
            if requires_grad:
                flag_index = len(commands)
                commands.append((90, self._wire.reference(chosen), 1))
            release_index = None
            if code != 0:
                release_index = len(commands)
                commands.append((41, self._wire.reference(1)))
            records = self._exchange_locked(commands)
            created = records[chosen - 1]
            if flag_index is not None:
                flag = records[flag_index]
                self._postcondition(flag["value"] == created["value"] and not flag["payload"],
                      "empty native allocation keeps its requested leaf gradient flag",
                      stage="empty-gradient-flag", committed=True)
            if release_index is not None:
                released = records[release_index]
                self._postcondition(released["value"] == 1 and not released["payload"],
                      "typed empty allocation releases its private F32 staging tensor",
                      stage="empty-staging-release", committed=True)
            result = self._adopt_locked(created)
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["dtype_code"] == code and fact["shape"] == shape
                      and fact["numel"] == count and fact["is_leaf"]
                      and fact["requires_grad"] == int(requires_grad) and fact["version"] == 0,
                      "empty native allocation is the exact new typed leaf and Version",
                      stage="empty-metadata", committed=True)
                result._matmul_operand = code == 0
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("empty allocation cleanup also failed: " + repr(cleanup))
                raise

    def _uniform(self, value, from_, to, *, generator=None, no_grad=False):
        if type(no_grad) is not bool:
            raise TypeError("no_grad must be an explicit bool")
        low, high = float(from_), float(to)
        if not math.isfinite(low) or not math.isfinite(high):
            raise ValueError("uniform bounds must be finite")
        if low > high:
            raise ValueError("uniform bounds must be ordered")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            code = before["dtype_code"]
            if code not in (0, 4):
                raise NotImplementedError("this native68 image implements F32 and binary64 uniform")
            maximum = float.fromhex("0x1.fffffep+127" if code == 0 else "0x1.fffffffffffffp+1023")
            if low < -maximum or high > maximum or low > high or high - low > maximum:
                raise ValueError("uniform bounds must describe the finite destination-dtype interval")
            integer, floating = ("<I", "<f") if code == 0 else ("<Q", "<d")
            low_word = struct.unpack(integer, struct.pack(floating, low))[0]
            high_word = struct.unpack(integer, struct.pack(floating, high))[0]
            rng = self._default_generator_locked() if generator is None else generator
            self._require_generator(rng)
            record, = self._exchange_locked([
                (68, value._handle, rng._handle, low_word, high_word, int(no_grad))])
            # A successful frame has already committed both the Tensor Version
            # and Generator state. Protocol/readback failures poison this Owner;
            # an ordinary NativeError from the frame above keeps original rollback.
            try:
                self._postcondition(record["value"] == value._handle and not record["payload"],
                      "native uniform returns the destination public capability",
                      stage="uniform-commit-ack", committed=True)
                after = self._metadata_locked(value)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                    "storage_offset", "storage_numel", "storage", "version_handle",
                    "requires_grad", "incarnation", "is_leaf")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["version"] == before["version"] + 1,
                      "uniform preserves layout/Owner/leaf identity and bumps shared Version even when empty",
                      stage="uniform-commit-metadata", committed=True)
            except BaseException as primary:
                primary.add_note("native uniform succeeded before its complete postcondition readback")
                self._record_postcondition_failure(primary,
                    stage="uniform-readback-after-commit", committed=True)
                raise
            return value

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
                    self._default_generator = None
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
        raise RuntimeError("tensor() requires an active heptatorch.tensors.Runtime scope")
    return runtime.tensor(data, dtype=dtype, requires_grad=requires_grad, shape=shape)


def isfinite(input):
    """Return native finiteness classifications using the input Tensor's Runtime."""
    if not isinstance(input, Tensor):
        raise TypeError("isfinite input must be a native Tensor")
    return input.isfinite()


def isnan(input):
    """Return native isnan classifications using the input Tensor's Runtime."""
    if not isinstance(input, Tensor):
        raise TypeError("isnan input must be a native Tensor")
    return input.isnan()


def isinf(input):
    """Return native isinf classifications using the input Tensor's Runtime."""
    if not isinstance(input, Tensor):
        raise TypeError("isinf input must be a native Tensor")
    return input.isinf()


def isposinf(input):
    """Return native isposinf classifications using the input Tensor's Runtime."""
    if not isinstance(input, Tensor):
        raise TypeError("isposinf input must be a native Tensor")
    return input.isposinf()


def isneginf(input):
    """Return native isneginf classifications using the input Tensor's Runtime."""
    if not isinstance(input, Tensor):
        raise TypeError("isneginf input must be a native Tensor")
    return input.isneginf()


def signbit(input):
    """Return native signbit classifications using the input Tensor's Runtime."""
    if not isinstance(input, Tensor):
        raise TypeError("signbit input must be a native Tensor")
    return input.signbit()


def mean(input, dim=None, keepdim=False):
    """Reduce a native Tensor using its owning Runtime.

    F32 supports the existing dimension forms. F64 currently supports only
    dim=None with keepdim=False, including its admitted first-order gradient.
    """
    if not isinstance(input, Tensor):
        raise TypeError("mean input must be a native Tensor")
    return input.mean(dim=dim, keepdim=keepdim)


def _linear_active_runtime():
    runtime = _ACTIVE.get()
    if runtime is None:
        raise RuntimeError("this operation requires an active heptatorch Runtime scope")
    runtime._check_open()
    return runtime


def empty(*size, dtype=None, requires_grad=False, device=None):
    shape = size[0] if len(size) == 1 and isinstance(size[0], (tuple, list)) else size
    return _linear_active_runtime().empty(shape, dtype=dtype,
        requires_grad=requires_grad, device=device)


def manual_seed(seed):
    return _linear_active_runtime().manual_seed(seed)


def initial_seed():
    return _linear_active_runtime().initial_seed()


def get_rng_state_bytes():
    """Return complete native CPU state bytes; CPU ByteTensor is a separate API."""
    return _linear_active_runtime().get_rng_state_bytes()


def set_rng_state_bytes(state):
    return _linear_active_runtime().set_rng_state_bytes(state)
