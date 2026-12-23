    def retain_grad(self):
        with self._session._gate:
            self._session.native.command(93, self._session._handle(self))
