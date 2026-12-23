    @grad.setter
    def grad(self, value):
        with self._session._gate:
            self._session.native.command(
                92, self._session._handle(self),
                0 if value is None else self._session._handle(value))
