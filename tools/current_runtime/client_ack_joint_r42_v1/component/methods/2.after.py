    def retain_grad(self):
        with self._session._gate:
            row = self._session.native.command(93, self._session._handle(self))
            if row.value != 1 or row.payload:
                raise ProtocolError("native retain_grad returned an invalid acknowledgement")
