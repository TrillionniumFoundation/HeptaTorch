    def permute(self, *dims):
        """Return a native Storage alias with the axes in the requested order."""
        if len(dims) == 1 and isinstance(dims[0], (tuple, list)):
            dims = dims[0]
        dims = tuple(_integer(x, "dimension") for x in dims)
        if len(dims) > 64:
            raise ValueError("a native permutation has at most 64 axes")
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            rank = len(meta.shape)
            if len(dims) != rank:
                raise ValueError("permute requires one dimension per Tensor axis")
            axes = tuple(_axis(x, rank) for x in dims)
            if len(set(axes)) != rank:
                raise ValueError("permute dimensions must be unique")
            payload = Payload(struct.pack("<" + str(rank) + "q", *axes))
            command = ((116, handle, rank, payload if rank else 0)
                       if meta.dtype is float32 and not self._rankn
                       else (159, 1, 2, handle, payload, rank))
            return self._session._wrap(self._session.native.command(*command), rankn=self._rankn)
