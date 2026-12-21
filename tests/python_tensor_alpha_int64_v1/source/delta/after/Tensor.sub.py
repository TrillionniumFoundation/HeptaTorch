    def sub(self, other, *, alpha=1):
        """Return this Tensor minus a Tensor or numeric scalar."""
        from ._functional_binary import sub
        return sub(self, other, alpha=alpha)
