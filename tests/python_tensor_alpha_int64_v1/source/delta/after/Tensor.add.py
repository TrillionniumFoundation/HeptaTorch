    def add(self, other, *, alpha=1):
        """Return this Tensor plus a Tensor or numeric scalar."""
        from ._functional_binary import add
        return add(self, other, alpha=alpha)
