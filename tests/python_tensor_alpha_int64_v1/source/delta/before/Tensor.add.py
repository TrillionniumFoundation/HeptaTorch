    def add(self, other):
        """Return this Tensor plus a Tensor or numeric scalar."""
        from ._functional_binary import add
        return add(self, other)
