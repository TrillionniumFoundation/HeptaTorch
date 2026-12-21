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
