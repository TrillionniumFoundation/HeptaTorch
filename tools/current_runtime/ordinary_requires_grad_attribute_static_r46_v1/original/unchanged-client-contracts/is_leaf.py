    @property
    def is_leaf(self):
        from ._grad_mode import enable_grad
        try:
            with self._session._gate, enable_grad():
                # Native physical metadata marks a stale no-grad-created view.
                # Check that marker without rebasing, then retain the actual
                # autograd getter's refresh for every admitted non-stale view.
                self._metadata_native(physical=True).is_leaf
                return self._metadata_native().is_leaf
        except NativeError as error:
            if error.status == 64115:
                raise RuntimeError(_NO_GRAD_VIEW_REBASE_ERROR) from None
            if error.status == 6:
                raise RuntimeError(str(error)) from None
            raise
