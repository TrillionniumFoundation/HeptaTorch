"""Four unchanged original noncontiguous inputs plus four separately counted nonuniform companions."""
import hashlib
import json
import struct

TOTAL = 8
ORIGINAL_TOTAL = 4
COMPANION_TOTAL = 4
BACKWARDS = 6
BACKWARD_INDICES = (0, 1, 4, 5, 6, 7)
PHASES = 16
GEOMETRY_FIELDS = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def population():
    rows = []
    for dtype in (5, 6):
        one = 0x3c00 if dtype == 5 else 0x3f80
        for rank in (5, 64):
            shape = [1] * (rank - 2) + [2, 3]
            contiguous = [6] * (rank - 2) + [3, 1]
            strides = [6] * (rank - 2) + [1, 2]
            values = struct.pack("<6H", *([one] * 6)).hex()
            root = dict(dtype=dtype, shape=shape, strides=strides, offset=0,
                        storage_elements=6, width=2, physical_hex=values)
            seed = dict(root, strides=contiguous)
            rows.append(dict(id=f"noncontiguous-dtype{dtype}-rank{rank}", root=root, seed=seed,
                             unsupported_direct_VJP=True, domain_expanded_by_this_test=False))
    return rows


def integer_word(value, dtype):
    assert type(value) is int and dtype in (5, 6) and -128 <= value <= 128
    if value == 0:
        return 0
    sign, number = (0x8000 if value < 0 else 0), abs(value)
    exponent = number.bit_length() - 1
    fraction_bits, bias = (10, 15) if dtype == 5 else (7, 127)
    scaled = (number - (1 << exponent)) << fraction_bits
    assert scaled % (1 << exponent) == 0
    return sign | ((exponent + bias) << fraction_bits) | (scaled >> exponent)


def cases():
    result = []
    for category in ("original", "nonuniform-companion"):
        for original in population():
            root, seed = original["root"], original["seed"]
            if category == "nonuniform-companion":
                dtype = root["dtype"]
                root = dict(root, physical_hex=struct.pack("<6H", *[
                    integer_word(value, dtype) for value in (-2, -1, 0, 1, 2, 3)]).hex())
                seed = dict(seed, physical_hex=struct.pack("<6H", *[
                    integer_word(value, dtype) for value in (1, 2, 4, 8, 16, 32)]).hex())
            index = len(result)
            row = dict(id=original["id"] if category == "original" else "nonuniform-" + original["id"],
                index=index, category=category, original=original, root=root, seed=seed, dtype=root["dtype"],
                backward_targets=["tril", "tril", "tril", "tril", "triu", "triu", "tril", "triu"],
                backward_opcodes=[217, 221, 217, 221, 217, 221, 217, 221],
                backward_versions=[3] * 8, seed_indices=[0] * 8, keeps=[1] * 8,
                lifetime="gradient_first" if index % 2 == 0 else "graph_first")
            result.append(row)
    assert len(result) == TOTAL
    assert [row["original"] for row in result[:4]] == population()
    assert all(row["root"] == row["original"]["root"] and row["seed"] == row["original"]["seed"]
               for row in result[:4])
    return result


def commands(root, seed):
    return [
        (60011, 2, 1, root, 0, 0, 0, 0), (60011, 2, 2, root, 0, 0, 0, 0),
        (217, 3, 1, root, seed, 1, 0, 0), (221, 3, 1, root, seed, 1, 0, 0),
        (221, 1, 1, root, seed, 1, 0, 0), (60011, 1, 1, root, 0, 0, 0, 0)]


def target_name(row, index):
    assert index in BACKWARD_INDICES and row in cases()
    return row["backward_targets"][index]


def phase_names(row):
    result = ["inputs", "tril-forward", "constructed", "backward-0", "backward-1",
              "cleared-root", "backward-4", "backward-5", "old-gradient-release",
              "root-public-release", "backward-6", "tril-public-release", "backward-7"]
    result.extend(["new-gradient-release", "triu-public-release"] if row["lifetime"] == "gradient_first"
                  else ["triu-public-release", "new-gradient-release"])
    result.append("seed-release")
    assert len(result) == PHASES
    return result


def contiguous(shape):
    result = [0] * len(shape)
    count = 1
    for index in range(len(shape) - 1, -1, -1):
        result[index] = count
        count *= shape[index]
    return result


def terminal_names(row):
    return ["tril", "triu"]


def coverage(rows):
    assert rows == cases()
    return dict(cases=TOTAL, native_sessions=TOTAL, original_inputs=ORIGINAL_TOTAL,
        companion_inputs=COMPANION_TOTAL, original_command_inputs=24, companion_command_inputs=24,
        original_supported_forward_requests=8, companion_supported_forward_requests=8,
        original_refused_requests=16, companion_refused_requests=16,
        supported_forward_requests=16, refused_requests=32,
        backward_calls=BACKWARDS * TOTAL, actual_lifetime_phases=PHASES * TOTAL,
        dtypes=[5, 6], ranks=[5, 64], original_late_failures_preserved=12,
        original_stale_permissions_preserved=8, current_late_failures=16 * TOTAL,
        current_stale_permissions=6 * TOTAL, current_total_failed_frames=26 * TOTAL,
        gradient_publications=2 * TOTAL,
        original_unsupported_metadata_is_historical=True,
        current_direct_tril_triu_domain_is_explicit=True)
