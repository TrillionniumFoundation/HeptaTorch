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

    def detach(self):
        return self._live()._detach(self)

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

