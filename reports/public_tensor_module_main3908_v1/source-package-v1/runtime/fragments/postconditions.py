    def _record_postcondition_failure(self, error, *, stage, committed=None):
        # A successful native frame cannot be rolled back by a Python observer.
        # Stop further public requests and preserve the original exception.
        self._broken = True
        self._errors.append(dict(stage=stage, type=type(error).__name__,
            message=str(error), native_frame=getattr(self._session, "frames", None),
            native_mutation_committed=committed, postcondition_failed=True,
            rollback_claimed=False))
        self._save_failure("FAIL_NATIVE_REPLY_OR_COMMIT_POSTCONDITION", error)

    def _postcondition(self, ok, message, *, stage="native-reply-invariant", committed=None):
        if not ok:
            error = RuntimeError("HeptaTorch Tensor: " + message)
            self._record_postcondition_failure(error, stage=stage, committed=committed)
            raise error

