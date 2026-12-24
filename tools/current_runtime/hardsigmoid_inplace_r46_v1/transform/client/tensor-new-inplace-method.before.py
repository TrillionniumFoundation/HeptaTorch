def _silu_inplace(self):
        """Apply SiLU in native storage and preserve this public Tensor."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 60131, handle)
            except NativeError as error:
                raise RuntimeError(str(error)) from error
            if row.value != handle or row.payload:
                raise ProtocolError("in-place SiLU changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self