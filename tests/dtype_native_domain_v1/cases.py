#!/usr/bin/env python3
"""Complete native enum requests; valid answers come only from actual C++ rows."""
import itertools
import struct

SYMBOLS = ("heptatorch_native_can_cast", "heptatorch_native_promote_types")
INVALID = (48, 63, 64, 255, 65535, 2**32-1, 2**32, 2**63-1, 2**63, 2**64-1)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def requests():
    values = tuple(range(48)) + INVALID
    need(len(values) == len(set(values)) == 58, "all native enum and independent raw ABI values")
    rows = []
    for api, left, right in itertools.product(range(2), values, values):
        rows.append(dict(index=len(rows), request=[api, left, right],
            kind=("actual-Cpp-native-reference" if left < 48 and right < 48
                  else "independent-raw-ABI-control")))
    need(len(rows) == 6728
         and sum(row["kind"] == "actual-Cpp-native-reference" for row in rows) == 4608
         and sum(row["kind"] == "independent-raw-ABI-control" for row in rows) == 2120,
         "all two complete native domains and every declared raw invalid pair")
    return rows


def fixtures(actual_packed):
    need(type(actual_packed) is bytes and len(actual_packed) == 4608 * 40,
         "complete source-bound actual C++ reference encoding")
    actual = {}
    for index, row in enumerate(struct.iter_unpack("<5Q", actual_packed)):
        source_index, api, left, right, packed = row
        wanted_api, within = divmod(index, 48 * 48)
        wanted_left, wanted_right = divmod(within, 48)
        need((source_index, api, left, right) == (index, wanted_api, wanted_left, wanted_right),
             "all independent actual native reference inputs in exact order")
        status, value = packed >> 32, packed & 0xffffffff
        need((status == 0 and (value in (0, 1) if api == 0 else value < 47))
             or (api == 1 and status in (2, 3, 4, 5, 6, 7) and value == 0),
             "complete actual packed result/error domain")
        actual[(api, left, right)] = packed
    result = []
    for row in requests():
        api, left, right = row["request"]
        expected = actual[(api, left, right)] if left < 48 and right < 48 else 1 << 32
        result.append(dict(**row, expected=expected))
    need(len(actual) == 4608 and len(result) == 6728,
         "all semantic expectations use actual C++ calls; invalid raw ABI controls stay separate")
    return result
