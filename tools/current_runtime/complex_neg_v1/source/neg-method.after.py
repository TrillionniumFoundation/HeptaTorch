    def __neg__(self):
        with self._session._gate:
            operation = 60123 if self.dtype in (complex64, complex128) else 6
            return self._unary(operation)

    def neg(self):
        """Return the native elementwise negative."""
        return -self
