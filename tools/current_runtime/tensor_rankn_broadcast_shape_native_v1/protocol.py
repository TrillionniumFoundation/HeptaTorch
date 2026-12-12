#!/usr/bin/env python3
"""Independent bounded shape-packet arithmetic and complete response image."""
import struct


def expected(body):
    count = len(body)
    if not 96 <= count <= 4096 or count % 8:
        return 1, None, b""
    (magic, version, opcode, left_rank, right_rank, capacity, reserved_a,
     left_at, right_at, output_at, declared, reserved_b) = struct.unpack_from("<8s11Q", body)
    if (magic, version, opcode, reserved_a, declared, reserved_b) != (
            b"HNBRSHP1", 1, 1, 0, count, 0):
        return 1, None, b""
    if left_rank > 64 or right_rank > 64:
        return 0, None, body
    ranges = ((left_at, left_rank), (right_at, right_rank), (output_at, capacity))
    if any(at < 96 or at > count or at % 8 or words > (count - at) // 8
           for at, words in ranges) or capacity < max(left_rank, right_rank):
        return 2, None, b""
    input_locations = set(range(left_at, left_at + 8 * left_rank))
    input_locations.update(range(right_at, right_at + 8 * right_rank))
    if input_locations.intersection(range(output_at, output_at + 8 * capacity)):
        return 3, None, b""
    left = struct.unpack_from("<" + "Q" * left_rank, body, left_at)
    right = struct.unpack_from("<" + "Q" * right_rank, body, right_at)
    rank = max(left_rank, right_rank)
    merged = []
    for axis in range(1, rank + 1):
        a = left[-axis] if axis <= left_rank else 1
        b = right[-axis] if axis <= right_rank else 1
        if a == b:
            value = a
        elif a == 1:
            value = b
        elif b == 1:
            value = a
        else:
            return 0, None, body
        merged.append(value)
    shape = tuple(reversed(merged))
    image = bytearray(body)
    for axis, dimension in enumerate(shape):
        struct.pack_into("<Q", image, output_at + axis * 8, dimension)
    return 0, shape, bytes(image)


def response(body):
    status, shape, image = expected(body)
    encoded = 0 if shape is None else len(shape) + 1
    return struct.pack("<8s3Q", b"HNSHRS01", status, encoded, len(body)) + image
