    def metadata(self):
        """Read physical fields while preserving native autograd metadata errors."""
        with self._session._gate:
            try:
                return self._metadata_native(physical=True)
            except NativeError as error:
                if error.status not in (6, 64115):
                    raise
                from ._grad_mode import is_grad_enabled, no_grad
                if not is_grad_enabled():
                    raise RuntimeError(str(error)) from None
                try:
                    with no_grad():
                        physical = self._metadata_native(physical=True)
                except NativeError as inner:
                    raise RuntimeError(str(inner)) from None
                if error.status == 64115:
                    return _InvalidNoGradViewMetadata(**vars(physical))
                return physical
