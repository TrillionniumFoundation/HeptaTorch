    @property
    def real(self):
        """Return a native shared-storage real component view."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                return self
            return self._session._wrap(self._session.native.command(3, 60125, handle, 0))

    @property
    def imag(self):
        """Return a native shared-storage imaginary component view."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                raise RuntimeError("imag is only defined for complex tensors")
            return self._session._wrap(self._session.native.command(3, 60125, handle, 1))

