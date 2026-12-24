"""Rank-N geometry and byte transport for the native Tensor client."""
import math
import struct

from ._native import MAX_BODY_BYTES, Payload, ProtocolError, reference


def contiguous_strides(shape):
    strides, current = [], 1
    for extent in reversed(shape):
        if current >= 1 << 63:
            raise ValueError("native contiguous stride exceeds the signed 64-bit bound")
        strides.append(current)
        current *= max(extent, 1)
    return tuple(reversed(strides))


def geometry(shape, strides, dtype, offset, storage_elements):
    return struct.pack("<" + str(4 + 2 * len(shape)) + "Q",
                       dtype.value, len(shape), offset, storage_elements, *shape, *strides)


def alias_command(handle, config, dtype):
    """Select the native alias command for the tensor dtype."""
    if dtype.value in (1, 2):
        return (147, 1, 6, handle, Payload(config), len(config))
    return (60014, 1, 1, handle, Payload(config), len(config))


def literal_commands(raw, shape, dtype, requires_grad, legacy):
    if len(shape) <= 4:
        return [legacy(raw, shape, dtype, requires_grad)]
    count = math.prod(shape)
    if len(raw) != count * dtype.itemsize:
        raise ValueError("complete literal byte extent does not match its shape")
    if requires_grad and dtype.value not in (0, 4):
        raise TypeError("only floating-point tensors can require gradients")
    config = geometry(shape, contiguous_strides(shape), dtype, 0, count)
    if 32 + 64 * (1 + requires_grad) + len(config) + len(raw) > MAX_BODY_BYTES:
        raise ValueError("literal data exceeds the native request bound")
    commands = [(147, 1, 1, Payload(config), len(config), Payload(raw), len(raw), 0)]
    if requires_grad:
        commands.append((90, reference(1), 1))
    return commands


def metadata(tensor, handle, *, physical=False):
    from ._tensor import DType, TensorMetadata, _InvalidNoGradViewMetadata
    native = tensor._session.native
    row = native.command(147, 1, 2, handle)
    if row.value != handle or len(row.payload) < 112 or len(row.payload) % 8:
        raise ProtocolError("incomplete native rank-N metadata")
    words = struct.unpack("<" + str(len(row.payload) // 8) + "Q", row.payload)
    version, code, rank, count, offset, elements, storage, version_id, current_version, requires, view, base, geometry_hold, geometry_bytes = words[:14]
    try:
        dtype = DType(code)
    except ValueError as error:
        raise ProtocolError("unsupported native dtype in Tensor client") from error
    if version != 1 or rank > 64 or len(words) != 14 + 2 * rank \
            or requires not in (0, 1) or view not in (0, 1) or not storage or not version_id:
        raise ProtocolError("invalid native rank-N metadata")
    shape, strides = words[14:14 + rank], words[14 + rank:]
    if math.prod(shape) != count or count > 16777216 or any(x > 262144 for x in shape) \
            or any(x >= 1 << 63 for x in strides) or offset >= 1 << 63 or elements >= 1 << 63 \
            or (count and offset > elements):
        raise ProtocolError("inconsistent native rank-N geometry")
    prefix_count = 1
    for size in shape:
        if prefix_count and size > ((1 << 64) - 1) // prefix_count:
            raise ProtocolError("inconsistent native rank-N geometry")
        prefix_count *= size
    if count and offset + sum((size - 1) * step for size, step in zip(shape, strides)) >= elements:
        raise ProtocolError("native rank-N geometry exceeds initialized Storage")
    typed = native.command(96, handle, 6 if physical else 2)
    if len(typed.payload) != 40:
        raise ProtocolError("incomplete native rank-N dtype metadata")
    type_code, width, incarnation, leaf, typed_view = struct.unpack("<5Q", typed.payload)
    if typed.value != code or type_code != code or width != dtype.itemsize \
            or not incarnation or leaf not in (0, 1, 2) or typed_view != view \
            or (leaf == 2 and (dtype not in (DType.float32, DType.float64) or requires != 1 or view != 1)):
        raise ProtocolError("inconsistent native rank-N dtype metadata")
    metadata_type = _InvalidNoGradViewMetadata if leaf == 2 else TensorMetadata
    return metadata_type(shape, strides, count, dtype, bool(requires), bool(leaf),
                         incarnation, storage, version_id, current_version,
                         offset * width, elements * width)


def values(tensor, meta):
    native = tensor._session.native
    handle = tensor._session._handle(tensor)
    width = meta.dtype.itemsize
    per_frame = (MAX_BODY_BYTES - 64) // width
    if meta.numel <= per_frame:
        row = native.command(147, 1, 3, handle)
        if row.value != handle or len(row.payload) != meta.numel * width:
            raise ProtocolError("incomplete native rank-N values")
        return row.payload
    # The atomic alias/read/release transaction carries three response rows.
    per_frame = (MAX_BODY_BYTES - 128) // width
    shape, strides = meta.shape, meta.strides
    split, suffix_count = len(shape), 1
    while split and suffix_count * shape[split - 1] <= per_frame:
        split -= 1
        suffix_count *= shape[split]
    if split == len(shape):
        prefix_shape, chunk_shape, chunk_strides = shape[:-1], (min(shape[-1], per_frame),), strides[-1:]
    else:
        prefix_shape, chunk_shape, chunk_strides = shape[:split], shape[split:], strides[split:]
    data = bytearray()
    for prefix_index in range(math.prod(prefix_shape)):
        index, offset = prefix_index, meta.storage_offset_bytes // width
        for axis in range(len(prefix_shape) - 1, -1, -1):
            index, coordinate = divmod(index, prefix_shape[axis])
            offset += coordinate * strides[axis]
        starts = range(0, shape[-1], per_frame) if split == len(shape) else (0,)
        for start in starts:
            dimensions = (min(per_frame, shape[-1] - start),) if split == len(shape) else chunk_shape
            absolute_offset = offset + (start * strides[-1] if split == len(shape) else 0)
            config = geometry(dimensions, chunk_strides, meta.dtype,
                              absolute_offset, meta.storage_bytes // width)
            alias, row, released = native.request([
                alias_command(handle, config, meta.dtype),
                (147, 1, 3, reference(1)), (147, 1, 5, reference(1))])
            expected = math.prod(dimensions) * width
            if alias.payload or not alias.value or row.value != alias.value \
                    or len(row.payload) != expected or released.value != 1 or released.payload:
                raise ProtocolError("incomplete native rank-N chunk read")
            data.extend(row.payload)
    if len(data) != meta.numel * width:
        raise ProtocolError("incomplete full native rank-N read")
    return bytes(data)
