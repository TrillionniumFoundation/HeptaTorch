"""Original typed optimizer backend plus original F64 Linear/Generator extension.
Both use the same public Runtime and its Owner. No numerical fallback is added.
"""
from types import SimpleNamespace

"""Own3924 public optimizer backends; every numerical operation stays in HIA or fixed Torch."""
import gc
from pathlib import Path

DTYPES = ("float32", "bool", "int64", "float64", "float16", "bfloat16")
CODES = {0:"float32", 1:"bool", 2:"int64", 4:"float64", 5:"float16", 6:"bfloat16"}


class NativeBackend:
    kind = "native"
    def __init__(self, ht, build, dtype_runtime, repository, side, output, C):
        self.nn, self.C, self.ht = ht.nn, C, ht
        self.optimizers = []
        self.arguments = dict(dtype_runtime=dtype_runtime, repository=repository, side=side)
        self.build, self.output = build, Path(output)
        self.runtimes = []
        self.runtime = self._new_owner()

    def scalar_default(self, dtype=None):
        codes = {"float32":0, "float64":4}
        with self.runtime._lock:
            self.runtime._check_open()
            self.runtime._drain_locked()
            if dtype is not None:
                if dtype not in codes:
                    raise TypeError("explicit original scalar default dtype")
                row, = self.runtime._exchange_locked([(60080,codes[dtype])])
                self.C.need(row["value"] == 1 and not row["payload"],
                            "whole original native default setter acknowledgement")
            row, = self.runtime._exchange_locked([(60081,)])
            self.C.need(row["value"] in (0,4) and not row["payload"]
                and (dtype is None or row["value"] == codes[dtype]),
                "whole original native scalar default getter")
            return CODES[row["value"]]

    def make_optimizer(self, algorithm, params, **options):
        value = getattr(self.ht.optim, algorithm)(params, **options)
        self.optimizers.append(value)
        return value

    def is_tensor(self, value):
        return isinstance(value, self.ht.Tensor)

    def frame_position(self):
        return self.runtime._session.frames

    def _new_owner(self):
        root = self.output / ("owner-" + str(len(self.runtimes)))
        runtime = self.ht.Runtime(self.build, journal=root, **self.arguments)
        self.runtimes.append((runtime, root))
        return runtime

    def tensor(self, values, shape, dtype, requires_grad=False):
        return self.runtime.tensor(values, shape=shape,
            dtype=getattr(self.runtime.dtypes,dtype), requires_grad=requires_grad)

    def foreign_tensor(self, values, shape, dtype):
        other = self._new_owner()
        return other.tensor(values, shape=shape, dtype=getattr(other.dtypes,dtype))

    def snapshot(self, value):
        origin = value._live()
        first_frame = origin._session.frames + 1
        before = origin._metadata(value)
        raw = value.to_bytes()
        after = origin._metadata(value)
        self.C.need(before == after and len(raw) == before["numel"] * before["dtype_width"],
                    "whole native logical read has stable metadata and original byte count")
        return dict(dtype=CODES[before["dtype_code"]], shape=list(before["shape"]),
            strides=list(before["strides"]), numel=before["numel"], offset=before["storage_offset"],
            requires_grad=bool(before["requires_grad"]), leaf=before["is_leaf"],
            version=before["version"], tensor_identity=str(value._handle),
            storage_identity=str(before["storage"]), version_identity=str(before["version_handle"]),
            logical_hex=raw.hex(), complete_native_metadata=before,
            owner_root=str(next(root for runtime,root in self.runtimes if runtime is origin)),
            query_first_frame=first_frame, query_last_frame=origin._session.frames)

    def same_storage(self, left, right):
        return (left._runtime is right._runtime and
                left._runtime._metadata(left)["storage"] == right._runtime._metadata(right)["storage"])

    def copy_no_grad(self, destination, source):
        return destination.copy_(source, no_grad=True)

    def copy_without_no_grad(self, destination, source):
        return destination.copy_(source)

    def collect(self):
        gc.collect()
        for runtime, unused in self.runtimes:
            runtime.collect()

    def close(self, primary=None):
        errors = []
        for optimizer in reversed(self.optimizers):
            try:
                optimizer.close()
            except BaseException as error:
                errors.append(error)
                if primary is not None:
                    primary.add_note("native optimizer cleanup also failed: " + repr(error))
        self.optimizers.clear()
        for runtime, unused in reversed(self.runtimes):
            try:
                runtime.close()
            except BaseException as error:
                errors.append(error)
                if primary is not None:
                    primary.add_note("Module native Owner cleanup also failed: " + repr(error))
        if errors and primary is None:
            first = errors[0]
            for other in errors[1:]:
                first.add_note("another native Owner cleanup failed: " + repr(other))
            raise first


class TorchBackend:
    kind = "pinned-Torch"
    def __init__(self, torch):
        self.torch, self.nn = torch, torch.nn

    def scalar_default(self, dtype=None):
        if dtype is not None:
            if dtype not in ("float32","float64"):
                raise TypeError("explicit original scalar default dtype")
            self.torch.set_default_dtype(getattr(self.torch,dtype))
        return str(self.torch.get_default_dtype()).removeprefix("torch.")

    def make_optimizer(self, algorithm, params, **options):
        return getattr(self.torch.optim, algorithm)(params, **options)

    def is_tensor(self, value):
        return isinstance(value, self.torch.Tensor)

    def frame_position(self):
        return None

    def tensor(self, values, shape, dtype, requires_grad=False):
        value = self.torch.tensor(values, dtype=getattr(self.torch,dtype)).reshape(shape)
        return value.requires_grad_(requires_grad)

    def foreign_tensor(self, values, shape, dtype):
        return self.tensor(values, shape, dtype)

    def snapshot(self, value):
        storage = value.untyped_storage()
        raw = bytes(value.detach().contiguous().reshape(-1).view(self.torch.uint8).tolist())
        return dict(dtype=str(value.dtype).removeprefix("torch."), shape=list(value.shape),
            strides=list(value.stride()), numel=value.numel(), offset=value.storage_offset(),
            requires_grad=value.requires_grad, leaf=value.is_leaf, version=value._version,
            tensor_identity=str(value._cdata), storage_identity=str(storage._cdata),
            version_identity=None, logical_hex=raw.hex(),
            complete_reference_storage_bytes=storage.nbytes())

    def same_storage(self, left, right):
        return left.untyped_storage()._cdata == right.untyped_storage()._cdata

    def copy_no_grad(self, destination, source):
        with self.torch.no_grad():
            return destination.copy_(source)

    def copy_without_no_grad(self, destination, source):
        return destination.copy_(source)

    def collect(self):
        gc.collect()

    def close(self, primary=None):
        gc.collect()


"""Extend the complete Module backends; no alternate Runtime or Tensor engine."""


def extend(Parent):
    class NativeBackend(Parent.NativeBackend):
        def linear64(self, inputs, outputs, bias=True):
            return self.nn.Linear(inputs, outputs, bias=bias, runtime=self.runtime,
                                  dtype=self.runtime.dtypes.float64)

        def empty64(self, shape, requires_grad=False):
            return self.runtime.empty(tuple(shape), dtype=self.runtime.dtypes.float64,
                                      requires_grad=requires_grad)

        def affine(self, value, weight, bias=None):
            return self.runtime.linear(value, weight, bias)

        def seed(self, value):
            return self.runtime.manual_seed(value)

        def linear(self, inputs, outputs, bias=True):
            return self.nn.Linear(inputs, outputs, bias=bias, runtime=self.runtime,
                                  dtype=self.runtime.dtypes.float32)

        def empty(self, shape, requires_grad=False):
            return self.runtime.empty(tuple(shape), requires_grad=requires_grad)

        def uniform(self, tensor, a, b, *, generator=None, no_grad=True):
            return tensor.uniform_(a, b, generator=generator, no_grad=no_grad)

        def generator(self, seed=None):
            value = self.ht.Generator(runtime=self.runtime)
            if seed is not None:
                value.manual_seed(seed)
            return value

        def restore(self, raw, generator=None):
            if generator is None:
                self.runtime.set_rng_state_bytes(raw)
            else:
                generator.set_state_bytes(raw)

        def state(self, generator=None):
            owner = self.runtime if generator is None else generator._runtime
            first = owner._session.frames + 1
            raw = owner.get_rng_state_bytes() if generator is None else generator.get_state_bytes()
            actual = owner._default_generator if generator is None else generator
            self.C.need(len(raw) == 5056, "whole original native CPU Generator state")
            return dict(kind="CPU_GENERATOR_BYTES", bytes=len(raw), state_hex=raw.hex(),
                generator_identity=str(actual._handle),
                owner_root=str(next(root for runtime, root in self.runtimes if runtime is owner)),
                query_first_frame=first, query_last_frame=owner._session.frames)

        def seed_value(self, generator=None):
            value = self.runtime.initial_seed() if generator is None else generator.initial_seed()
            return str(value)

    class TorchBackend(Parent.TorchBackend):
        def linear64(self, inputs, outputs, bias=True):
            return self.nn.Linear(inputs, outputs, bias=bias, dtype=self.torch.float64, device="cpu")

        def empty64(self, shape, requires_grad=False):
            return self.torch.empty(tuple(shape), dtype=self.torch.float64, device="cpu",
                                    requires_grad=requires_grad)

        def affine(self, value, weight, bias=None):
            return self.torch.nn.functional.linear(value, weight, bias)

        def seed(self, value):
            return self.torch.manual_seed(value)

        def linear(self, inputs, outputs, bias=True):
            return self.nn.Linear(inputs, outputs, bias=bias, dtype=self.torch.float32, device="cpu")

        def empty(self, shape, requires_grad=False):
            return self.torch.empty(tuple(shape), dtype=self.torch.float32, device="cpu",
                                    requires_grad=requires_grad)

        def uniform(self, tensor, a, b, *, generator=None, no_grad=True):
            if no_grad:
                with self.torch.no_grad():
                    return tensor.uniform_(a, b, generator=generator)
            return tensor.uniform_(a, b, generator=generator)

        def generator(self, seed=None):
            value = self.torch.Generator(device="cpu")
            if seed is not None:
                value.manual_seed(seed)
            return value

        def restore(self, raw, generator=None):
            state = self.torch.tensor(list(raw), dtype=self.torch.uint8, device="cpu")
            if generator is None:
                self.torch.set_rng_state(state)
            else:
                generator.set_state(state)

        def state(self, generator=None):
            state = self.torch.get_rng_state() if generator is None else generator.get_state()
            raw = bytes(state.tolist())
            if len(raw) != 5056:
                raise ValueError("pinned original CPU Generator state must contain5056 bytes")
            return dict(kind="CPU_GENERATOR_BYTES", bytes=len(raw), state_hex=raw.hex(),
                        complete_reference_state_dtype=str(state.dtype),
                        complete_reference_state_shape=list(state.shape))

        def seed_value(self, generator=None):
            return str(self.torch.initial_seed() if generator is None else generator.initial_seed())

    return NativeBackend, TorchBackend


NativeBackend, TorchBackend = extend(SimpleNamespace(
    NativeBackend=NativeBackend, TorchBackend=TorchBackend))
