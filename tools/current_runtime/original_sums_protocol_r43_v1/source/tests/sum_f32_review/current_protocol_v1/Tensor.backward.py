def backward(self, gradient=None, *, retain_graph=False, create_graph=False):
        retain = _flag(retain_graph, "retain_graph")
        if _flag(create_graph, "create_graph"):
            raise NotImplementedError("higher-order graph construction requires a native backend")
        warning_message = None
        native_error = None
        semantic_error = 0
        failing_operation = 0
        saved_failure_message = None
        with self._session._gate:
            handle = self._session._handle(self)
            seed = 0 if gradient is None else self._session._handle(gradient)
            original_partial = self._session._requires_partial_backward
            partial = original_partial or getattr(self, "_native_selfmul_partial_backward", False)
            try:
                row = self._session.native.command(58 if partial else 57, handle, seed, retain)
            except NativeError as error:
                warning_message = self._session._take_gradient_layout_warning()
                native_error = error
            else:
                if partial:
                    if len(row.payload) != 32:
                        raise ProtocolError("incomplete native partial-backward result")
                    semantic_error, completed_nodes, completed_leaves, failing_operation = struct.unpack(
                        "<4Q", row.payload)
                    if semantic_error != row.value:
                        raise ProtocolError("inconsistent native partial-backward status")
                    if semantic_error == 6:
                        saved_failure_message = self._saved_failure_message()
                warning_message = self._session._take_gradient_layout_warning()
        # User warning hooks run after both session and once locks are released.
        # The native command and snapshot query remain in one session transaction.
        if native_error is not None:
            try:
                raise native_error.with_traceback(native_error.__traceback__)
            except NativeError as error:
                if warning_message is not None:
                    warnings.warn(warning_message, UserWarning, stacklevel=2)
                if error.status == 64114:
                    raise RuntimeError(
                        "unsupported operation: more than one element of the written-to tensor refers to a single memory location. "
                        "Please clone() the tensor before performing the operation.") from None
                if error.status == 12:
                    raise RuntimeError(
                        "element 0 of tensors does not require grad and does not have a grad_fn") from None
                if original_partial or error.status == 6:
                    raise RuntimeError(str(error)) from None
                raise
        if warning_message is not None:
            warnings.warn(warning_message, UserWarning, stacklevel=2)
        if saved_failure_message is not None:
            raise RuntimeError(saved_failure_message)
        if semantic_error == 64114:
            raise RuntimeError(
                "unsupported operation: more than one element of the written-to tensor refers to a single memory location. "
                "Please clone() the tensor before performing the operation.")
        if semantic_error:
            raise RuntimeError(
                f"HIA backward stopped with status {semantic_error} "
                f"at graph operation {failing_operation}")
