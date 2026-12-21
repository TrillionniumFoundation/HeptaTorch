    def _binary(self, operation, other, reverse=False):
        with self._session._gate:
            handle = self._session._handle(self)
            if isinstance(other, Tensor):
                other_handle = self._session._handle(other)
                left, right = (other_handle, handle) if reverse else (handle, other_handle)
                if self.dtype in (complex64, complex128) or other.dtype in (complex64, complex128):
                    operation += 256
                return self._session._wrap(self._session.native.command(2, operation, left, right))
            if not isinstance(other, numbers.Complex):
                return NotImplemented
            meta = self.metadata()
            dtype = meta.dtype
            complex_input = dtype in (complex64, complex128)
            if complex_input:
                if meta.requires_grad or self._rankn:
                    raise NotImplementedError(
                        "complex scalar arithmetic requires an untracked rank-0..4 Tensor")
                if isinstance(other, bool) and operation == 2:
                    raise NotImplementedError(
                        "Subtraction, the `-` operator, with a bool tensor is not supported. "
                        "If you are trying to invert a mask, use the `~` or `logical_not()` operator instead.")
                if isinstance(other, numbers.Integral):
                    scalar_integer = operator.index(other)
                    if scalar_integer < -(1 << 63):
                        raise OverflowError("can't convert negative int to unsigned")
                    if scalar_integer >= (1 << 64):
                        raise OverflowError("int too big to convert")
                # Python reverse addition follows the same tensor-first add path.
                if operation == 1:
                    reverse = False
                if operation == 4 and reverse:
                    one = self._session.full((), 1, dtype=dtype)
                    try:
                        inverse = one / self
                    finally:
                        one.release()
                    try:
                        return inverse._binary(3, other)
                    finally:
                        inverse.release()
                operation += 256
            elif not isinstance(other, numbers.Real):
                if dtype not in (float32, float64) or meta.requires_grad or self._rankn:
                    raise NotImplementedError(
                        "complex scalar arithmetic requires an untracked rank-0..4 F32/F64 Tensor")
                dtype = complex64 if dtype is float32 else complex128
            elif dtype not in (float32, float64) and not isinstance(other, numbers.Integral):
                raise TypeError("floating scalar promotion for integral tensors is not exposed")
            if complex_input and dtype is complex64:
                scalar = complex(other)
                components = []
                for component in (scalar.real, scalar.imag):
                    try:
                        components.append(struct.pack("<f", component))
                    except OverflowError:
                        components.append(struct.pack("<f", math.copysign(math.inf, component)))
                raw = b"".join(components)
            else:
                raw = _pack([other], dtype)
            literal = _literal(raw, (), dtype, 0, command_count=3)
            left, right = (reference(1), handle) if reverse else (handle, reference(1))
            rows = self._session.native.request(
                [literal, (2, operation, left, right), (41, reference(1))])
            return self._session._wrap(rows[1])
