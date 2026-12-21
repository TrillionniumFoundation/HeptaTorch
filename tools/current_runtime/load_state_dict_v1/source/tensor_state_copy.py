    def _copy_state_no_grad_(self, source):
        """Copy an admitted state tensor without replacing this native Tensor.

        This private entry is for default module state loading. It does not
        implement the autograd contract of public Tensor.copy_. Native code
        checks the bounded dtype, shape, layout and overlap domain before any
        data write, then increments the existing shared Version once.
        """
        with self._session._gate:
            destination_handle = self._session._handle(self)
            source_handle = self._session._handle(source)
            row = self._session.native.command(3, 60126, destination_handle, source_handle)
            if row.value != destination_handle or row.payload:
                raise ProtocolError("state copy changed the public Tensor handle")
            return self

