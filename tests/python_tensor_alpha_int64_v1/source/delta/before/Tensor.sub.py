    def sub(self, other):
        """Return this Tensor minus a Tensor or numeric scalar."""
        from ._functional_binary import sub
        return sub(self, other)
