    @property
    def T(self):
        """Return a native view with all dimensions reversed."""
        with self._session._gate:
            rank = len(self.metadata().shape)
            if rank == 0:
                _warn_transpose_once(
                    "T_scalar",
                    "Tensor.T is deprecated on 0-D tensors. This function is the identity in these cases.",
                )
            elif rank != 2:
                _warn_transpose_once(
                    "T_other",
                    "The use of `x.T` on tensors of dimension other than 2 to reverse their shape is deprecated "
                    "and it will throw an error in a future release. Consider `x.mT` to transpose batches of matrices "
                    "or `x.permute(*torch.arange(x.ndim - 1, -1, -1))` to reverse the dimensions of a tensor.",
                )
            return self.permute(tuple(range(rank - 1, -1, -1)))

    @property
    def mT(self):
        """Transpose the last two dimensions through the native view operation."""
        with self._session._gate:
            rank = len(self.metadata().shape)
            if rank == 1:
                raise RuntimeError(
                    "tensor.mT is only supported on matrices or batches of matrices. Got 1-D tensor."
                )
            if rank == 0:
                _warn_transpose_once(
                    "mT_scalar",
                    "Tensor.mT is deprecated on 0-D tensors. This function is the identity in these cases.",
                )
                return self
            return self.transpose(-2, -1)

