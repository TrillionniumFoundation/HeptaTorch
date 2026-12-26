    def requires_grad_(self, requires_grad=True):
        flag = _flag(requires_grad, "requires_grad")
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(90, handle, flag)
            except NativeError as error:
                if error.status == 13:
                    raise RuntimeError(
                        "you can only change requires_grad flags of leaf variables. "
                        "If you want to use a computed variable in a subgraph that "
                        "doesn't require differentiation use var_no_grad = var.detach().") from None
                raise
            if row.value != handle or row.payload:
                raise ProtocolError("requires_grad_ changed the public handle")
            return self
