def _binary(self, operation, other, reverse=False):
        with self._session._gate:
            handle = self._session._handle(self)
            if isinstance(other, Tensor):
                other_handle = self._session._handle(other)
                left, right = (other_handle, handle) if reverse else (handle, other_handle)
                left_dtype = self.dtype
                if left_dtype is int64 and operation in (1, 2, 3):
                    right_dtype = other.dtype
                    if right_dtype is int64:
                        if self._rankn or other._rankn:
                            raise NotImplementedError("int64 add/sub/mul requires rank-0..4 operands")
                        return self._session._wrap(self._session.native.command(103, operation, left, right))
                    complex_pair = right_dtype in (complex64, complex128)
                else:
                    complex_pair = left_dtype in (complex64, complex128) or other.dtype in (complex64, complex128)
                if complex_pair:
                    operation += 256
                result = self._session._wrap(self._session.native.command(2, operation, left, right))
                if operation == 3 and left == right and left_dtype is float64:
                    source = self.metadata()
                    if source.is_leaf and source.requires_grad and 4 < len(source.shape) <= 64 \
                            and 0 < source.numel <= 256:
                        result._native_selfmul_partial_backward = True
                return result
            if not isinstance(other, numbers.Complex):
                return NotImplemented
            meta = self.metadata()
            dtype = meta.dtype
            opcode = 2
            if dtype is int64 and operation in (1, 2, 3):
                if isinstance(other, bool):
                    raise NotImplementedError("int64 scalar arithmetic excludes Boolean scalars")
                if isinstance(other, numbers.Integral):
                    if self._rankn:
                        raise NotImplementedError("int64 add/sub/mul requires rank-0..4 operands")
                    other = operator.index(other)
                    if not -(1 << 63) <= other < (1 << 63):
                        raise OverflowError("other is outside the signed int64 range")
                    opcode = 103
            complex_input = dtype in (complex64, complex128)
            if complex_input:
                if (meta.requires_grad and operation != 3) or self._rankn:
                    raise NotImplementedError(
                        "complex tracked scalar arithmetic supports multiplication on owned rank-0..4 tensors")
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
                [literal, (opcode, operation, left, right), (41, reference(1))])
            return self._session._wrap(rows[1])