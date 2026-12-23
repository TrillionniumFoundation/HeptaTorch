    def copy_(self, src, non_blocking=False):
        """Copy admitted CPU real Tensor values through the native copy command."""
        non_blocking = _flag(non_blocking, "non_blocking")
        if not isinstance(src, Tensor):
            raise TypeError("copy_(): argument 'other' (position 1) must be Tensor, not " + type(src).__name__)
        with self._session._gate:
            handle = self._session._handle(self)
            source = self._session._handle(src)
            try:
                row = self._session.native.command(3, 60138, handle, source, non_blocking)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: ("A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                            "Given that this use case is ambiguous and error-prone, it is forbidden. "
                            "You can clarify your code by moving both the view and the inplace either both inside "
                            "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                            "(if you want the inplace to be tracked)."),
                    64114: ("unsupported operation: more than one element of the written-to tensor refers to a single memory location. "
                            "Please clone() the tensor before performing the operation."),
                    64139: ("unsupported operation: some elements of the input tensor and the written-to tensor refer to a single memory location. "
                            "Please clone() the tensor before performing the operation."),
                }
                if error.status in messages:
                    raise RuntimeError(messages[error.status]) from None
                if error.status == 2:
                    a, b = self.shape, src.shape
                    rank = max(len(a), len(b))
                    left, right = (1,) * (rank - len(a)) + a, (1,) * (rank - len(b)) + b
                    for axis in range(rank - 1, -1, -1):
                        if left[axis] != right[axis] and left[axis] != 1 and right[axis] != 1:
                            raise RuntimeError(
                                f"The size of tensor a ({left[axis]}) must match the size of tensor b ({right[axis]}) "
                                f"at non-singleton dimension {axis}") from None
                    broadcast = [right[i] if left[i] == 1 else left[i] for i in range(rank)]
                    raise RuntimeError(f"output with shape {list(a)} doesn't match the broadcast shape {broadcast}") from None
                if error.status == 4:
                    raise NotImplementedError(
                        "native copy_ currently admits equal float32/float64 dtypes, no differentiable copy graph, "
                        "and bounded exact checks for irregular overlapping storage layouts") from None
                raise
            if row.value != handle or row.payload:
                raise ProtocolError("native copy_ changed the destination handle or returned an unexpected payload")
            return self

