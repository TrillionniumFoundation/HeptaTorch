    def softmax(self, dim, dtype=None):
        """Apply native softmax along an explicit dimension."""
        from ._functional import softmax
        return softmax(self, dim, dtype=dtype)

    def log_softmax(self, dim, dtype=None):
        """Apply native log-softmax along an explicit dimension."""
        from ._functional import log_softmax
        return log_softmax(self, dim, dtype=dtype)

