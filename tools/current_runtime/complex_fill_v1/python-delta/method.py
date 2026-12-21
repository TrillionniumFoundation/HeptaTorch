    def fill_(self, value):
        """Fill an admitted complex Tensor in place through the native runtime."""
        if not isinstance(value, numbers.Complex):
            raise TypeError("fill_ requires a numeric scalar")
        with self._session._gate:
            handle = self._session._handle(self)
            dtype = self.dtype
            if dtype not in (complex64, complex128):
                raise TypeError("native fill_ currently supports complex64 and complex128")
            raw = _pack([value], dtype)
            real, imag = struct.unpack("<II" if dtype is complex64 else "<QQ", raw)
            row = self._session.native.command(3, 60124, handle, real, imag)
            if row.value != handle or row.payload:
                raise ProtocolError("fill_ changed the public handle")
            return self

