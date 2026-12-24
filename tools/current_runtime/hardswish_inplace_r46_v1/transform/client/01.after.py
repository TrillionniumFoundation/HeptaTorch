def _hardsigmoid_inplace(self):
        """Apply native Hardsigmoid in this Tensor's shared storage."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 64160, handle)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: (
                        "A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                        "Given that this use case is ambiguous and error-prone, it is forbidden. "
                        "You can clarify your code by moving both the view and the inplace either both inside "
                        "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                        "(if you want the inplace to be tracked)."),
                    64114: (
                        "unsupported operation: more than one element of the written-to tensor refers to "
                        "a single memory location. Please clone() the tensor before performing the operation."),
                }
                raise RuntimeError(messages.get(error.status, str(error))) from None
            if row.value != handle or row.payload:
                raise ProtocolError("in-place Hardsigmoid changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self

    def _hardswish_inplace(self):
        """Apply native Hardswish in this Tensor's shared storage."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 64164, handle)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: (
                        "A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                        "Given that this use case is ambiguous and error-prone, it is forbidden. "
                        "You can clarify your code by moving both the view and the inplace either both inside "
                        "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                        "(if you want the inplace to be tracked)."),
                    64114: (
                        "unsupported operation: more than one element of the written-to tensor refers to "
                        "a single memory location. Please clone() the tensor before performing the operation."),
                }
                raise RuntimeError(messages.get(error.status, str(error))) from None
            if row.value != handle or row.payload:
                raise ProtocolError("in-place Hardswish changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self