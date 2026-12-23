    def zero_grad(self, *, set_to_none=True):
        _flag(set_to_none, "set_to_none")
        with self._session._gate:
            if set_to_none:
                self.grad = None
            else:
                self._session.native.command(8, self._session._handle(self))
