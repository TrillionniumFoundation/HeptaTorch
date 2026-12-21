    def movedim(self, source, destination):
        """Move dimensions through the existing native permutation command."""
        source_list = isinstance(source, (tuple, list))
        destination_list = isinstance(destination, (tuple, list))
        if source_list != destination_list:
            raise TypeError("movedim(): source and destination must both be integers or sequences")
        if source_list:
            sources = tuple(_integer(value, "source") for value in source)
            destinations = tuple(_integer(value, "destination") for value in destination)
        else:
            sources = (_integer(source, "source"),)
            destinations = (_integer(destination, "destination"),)
        if len(sources) != len(destinations):
            raise RuntimeError("movedim(): source and destination must contain the same number of dims")
        with self._session._gate:
            rank = len(self.metadata().shape)
            sources = tuple(_axis(value, rank, scalar=True) for value in sources)
            destinations = tuple(_axis(value, rank, scalar=True) for value in destinations)
            if len(set(sources)) != len(sources):
                raise RuntimeError("movedim(): repeated dim in source")
            if len(set(destinations)) != len(destinations):
                raise RuntimeError("movedim(): repeated dim in destination")
            if not rank:
                return self.permute(())
            order = [axis for axis in range(rank) if axis not in sources]
            for destination_axis, source_axis in sorted(zip(destinations, sources)):
                order.insert(destination_axis, source_axis)
            return self.permute(order)

    def moveaxis(self, source, destination):
        """Alias for movedim."""
        return self.movedim(source, destination)

    def swapdims(self, dim0, dim1):
        """Exchange dimensions through the existing native transpose command."""
        first, second = _integer(dim0, "dim0"), _integer(dim1, "dim1")
        with self._session._gate:
            rank = len(self.metadata().shape)
            first = _axis(first, rank, scalar=True)
            second = _axis(second, rank, scalar=True)
            return self.transpose(first, second)

    def swapaxes(self, axis0, axis1):
        """Alias for swapdims."""
        return self.swapdims(axis0, axis1)

