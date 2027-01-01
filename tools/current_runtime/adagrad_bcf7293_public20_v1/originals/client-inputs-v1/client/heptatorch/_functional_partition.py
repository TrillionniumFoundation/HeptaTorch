"""Partition tensors into native Storage aliases.

Python computes only interval boundaries. Each result is a native ``narrow``
view; data, Storage ownership, versions and supported gradients stay in HIA.
"""

from ._tensor import Tensor, _axis, _integer, int64, float64
from ._native import NativeError, ProtocolError


def _input(value, operation):
    if not isinstance(value, Tensor):
        raise TypeError(operation + "(): input must be a Tensor")
    return value


def _index(value, name):
    value = _integer(value, name)
    if not -(1 << 63) <= value < 1 << 63:
        raise RuntimeError(name + " is outside the signed 64-bit range")
    return value


def _dimension(input, dim, operation):
    meta = input.metadata()
    if not meta.shape:
        raise RuntimeError(operation + " expects at least a 1-dimensional tensor")
    axis = _axis(dim, len(meta.shape))
    return axis, meta.shape[axis]


def _f64_selection_features(value, metadata, *, grouped=False):
    """Read the runtime's explicit, versioned selection capabilities."""
    from ._grad_mode import is_grad_enabled
    if (metadata.dtype is not float64 or not metadata.requires_grad
            or not 1 <= len(metadata.shape) <= 4 or metadata.numel > 256
            or not is_grad_enabled()):
        return False
    try:
        row = value._session.native.command(61000, 1)
    except NativeError as error:
        if error.status == 4:
            return False
        raise
    if row.payload or row.value >> 32 != 0x48544331:
        raise ProtocolError("invalid native capability response")
    required = 32 | (4096 if grouped else 0)
    return (row.value & 0xffffffff) if row.value & required == required else 0


def _f64_selection_enabled(value, metadata, *, grouped=False):
    return bool(_f64_selection_features(value, metadata, grouped=grouped))


def _views(input, axis, intervals, operation, group_kind=1):
    from ._grad_mode import is_grad_enabled
    from ._tensor import float32
    outputs = []
    group = None
    f64_group = False
    source = input
    try:
        meta = input.metadata()
        f64_features = (_f64_selection_features(input, meta, grouped=True)
                        if operation in ("split", "chunk") else 0)
        if (is_grad_enabled() and operation in ("split", "chunk")
                and meta.dtype is float32 and meta.requires_grad and not input._rankn):
            group = input._session._wrap(input._session.native.command(
                60136, 1, 3, input._session._handle(input), axis, 0, 0, 0))
            source = group
        elif f64_features:
            named_group = bool(f64_features & 8192)
            group = input._session._wrap(input._session.native.command(
                61134, 2 if named_group else 1, 3,
                input._session._handle(input), axis,
                group_kind if named_group else 0, 0, 0))
            f64_group = True
            source = group
        for start, length in intervals:
            outputs.append(source.narrow(axis, start, length))
        if f64_group and group is not None:
            group.release()
            group = None
    except BaseException as error:
        for result in reversed(outputs):
            try:
                result.release()
            except BaseException as cleanup_error:
                error.add_note("native " + operation + " cleanup failed: "
                               + repr(cleanup_error))
        if f64_group and group is not None:
            try:
                group.release()
            except BaseException as cleanup_error:
                error.add_note("native partition group cleanup failed: "
                               + repr(cleanup_error))
        raise
    finally:
        if group is not None and not f64_group:
            group.release()
    return tuple(outputs)


def split(tensor, split_size_or_sections, dim=0):
    """Split into native views by a chunk size or exact per-view sizes."""
    tensor = _input(tensor, "split")
    dim = _index(dim, "dim")
    if isinstance(split_size_or_sections, Tensor):
        # Tensor.split converts a one-element Tensor to an integer before
        # dispatch. Read it before taking the data-session lock; it may belong
        # to another session. This reads API metadata, never tensor arithmetic.
        try:
            value = split_size_or_sections.item()
            if isinstance(value, complex):
                if value.imag != 0:
                    raise RuntimeError("value cannot be converted to type int64_t without overflow")
                value = value.real
            split_size_or_sections = int(value)
        except ValueError:
            raise TypeError("split sizes must be integers or a list of integers") from None
    if isinstance(split_size_or_sections, (tuple, list)):
        sizes = tuple(_index(value, "split size")
                      for value in split_size_or_sections)
        size = None
    else:
        size = _index(split_size_or_sections, "split size")
        sizes = None
    with tensor._session._gate:
        axis, extent = _dimension(tensor, dim, "split")
        if sizes is not None:
            if any(value < 0 for value in sizes):
                raise RuntimeError("split_with_sizes expects only non-negative sizes")
            if sum(sizes) != extent:
                raise RuntimeError("split_with_sizes expects sizes to sum exactly to "
                                   + str(extent))
            intervals = []
            start = 0
            for length in sizes:
                intervals.append((start, length))
                start += length
        else:
            if size < 0:
                raise RuntimeError("split expects split_size to be non-negative")
            if size == 0 and extent != 0:
                raise RuntimeError("split_size can only be 0 if dimension size is 0")
            intervals = ((start, min(size, extent - start))
                         for start in range(0, extent, size)) if extent else ((0, 0),)
        return _views(tensor, axis, intervals, "split",
                      2 if sizes is not None else 1)


def chunk(input, chunks, dim=0):
    """Split into at most ``chunks`` native views; retain empty cardinality."""
    input = _input(input, "chunk")
    chunks, dim = _index(chunks, "chunks"), _index(dim, "dim")
    with input._session._gate:
        axis, extent = _dimension(input, dim, "chunk")
        if chunks <= 0:
            raise RuntimeError("chunk expects chunks to be greater than 0")
        if extent == 0:
            intervals = ((0, 0) for _ in range(chunks))
        else:
            size = (extent + chunks - 1) // chunks
            intervals = ((start, min(size, extent - start))
                         for start in range(0, extent, size))
        return _views(input, axis, intervals, "chunk", 2 if extent == 0 else 1)


def tensor_split(input, indices_or_sections, dim=0):
    """Split into an exact section count or slices delimited by indices.

CPU int64 Tensor indices may be scalar or one dimensional, including strided
indices and indices owned by a different session. Their values are read before
locking the data session, so concurrent reciprocal calls do not invert locks.
"""
    input = _input(input, "tensor_split")
    dim = _index(dim, "dim")
    if isinstance(indices_or_sections, Tensor):
        with indices_or_sections._session._gate:
            meta = indices_or_sections.metadata()
            if meta.dtype is not int64:
                raise RuntimeError("tensor_split expects int64 Tensor indices or sections")
            if len(meta.shape) > 1:
                raise RuntimeError("tensor_split expects scalar or one-dimensional Tensor indices")
            indices_or_sections = indices_or_sections.tolist()
    if isinstance(indices_or_sections, (tuple, list)):
        indices = tuple(_index(value, "split index") for value in indices_or_sections)
        sections = None
    else:
        sections = _index(indices_or_sections, "sections")
        indices = None
    with input._session._gate:
        axis, extent = _dimension(input, dim, "tensor_split")
        if sections is not None:
            if sections <= 0:
                raise RuntimeError("number of sections must be larger than 0")
            minimum, extra = divmod(extent, sections)
            intervals = ((index * minimum + min(index, extra),
                          minimum + int(index < extra))
                         for index in range(sections))
        else:
            # Slice bounds are normalized independently: decreasing indices
            # produce empty slices, and the following slice can overlap an
            # earlier one. Sorting or accumulating lengths would be incorrect.
            intervals = []
            start = 0
            for end in (*indices, extent):
                lower, upper, _ = slice(start, end).indices(extent)
                intervals.append((lower, max(upper - lower, 0)))
                start = end
        return _views(input, axis, intervals, "tensor_split")
