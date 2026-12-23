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
                if partial or error.status == 6:
                    raise RuntimeError(str(error)) from None
                raise
