"""Raw uint64 device ABI controls, kept outside all actual Torch/C10 requests."""
U64 = (1 << 64) - 1
BAD_STATE = (1 << 63) | 13
BAD_BYTE = (1 << 63) | 9
INVALID_TYPES = (21, 31, 32, 255, 65535, 1 << 32, 1 << 63, U64)
INVALID_DESCRIPTORS = (256, 257, 65535, 21 << 16, 31 << 16, 1 << 21,
                       1 << 32, 1 << 63, U64)
INDICES = (0, 1, 127, 128, 255, 256, (1 << 31)-1, 1 << 32,
           (1 << 63)-1, 1 << 63, U64)
NEGATIVE_INDICES = (1 << 63, (1 << 63)+1, U64-256, U64-127, U64)
INVALID_OPERATIONS = (9, 10, 255, 65535, 1 << 32, (1 << 63)-1, 1 << 63, U64)
INVALID_COMPARISONS = (6, 7, 8, 9, 255, 65535, 1 << 32, 1 << 63, U64)
INVALID_STYLES = (4, 5, 255, 65535, 1 << 32, (1 << 63)-1, 1 << 63, U64)
INVALID_MODES = (3, 4, 255, 1 << 32, 1 << 63, U64)
INVALID_PRESENT = (2, 3, 255, 1 << 32, 1 << 63, U64)
STATE_INVALID = (1 << 60, 1 << 61, 1 << 62, 1 << 63, U64)
INVALID_BYTES = (256, 257, 65535, 1 << 32, 1 << 63, U64)
BYTE_REPRESENTATIVES = (0, 1, 127, 128, 254, 255)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def fixtures():
    result, counts, keys = [], {}, set()
    def add(kind, symbol, args, expected):
        key = (symbol, *args)
        need(key not in keys, "one declared raw ABI expectation per complete input")
        keys.add(key)
        need(8 <= symbol <= 14 and type(expected) is int and 0 <= expected <= U64
             and all(type(value) is int and 0 <= value <= U64 for value in args),
             "entire raw ABI words are uint64 values")
        result.append(dict(label="device-raw-" + str(len(result)), symbol=symbol,
            args=list(args), expected=expected, reference_index=None,
            device_reference=None, expected_opaque_state=False, kind="device/raw-" + kind))
        counts[kind] = counts.get(kind, 0) + 1

    for state in STATE_INVALID:
        for byte in (0, 65, 255, *INVALID_BYTES):
            add("state-precedence", 8, [state, byte], BAD_STATE)
        add("finish-invalid-state", 9, [state], 13 << 32)
    for state in (BAD_STATE, BAD_BYTE):
        for byte in (0, 65, 255, *INVALID_BYTES):
            add("pending-error-preserved", 8, [state, byte], state)
        add("finish-pending-error", 9, [state], (13 if state == BAD_STATE else 9) << 32)
    for byte in INVALID_BYTES:
        add("invalid-byte", 8, [0, byte], BAD_BYTE)
    add("empty-finish", 9, [0], 2 << 32)

    modes = (0, 1, 2, *INVALID_MODES)
    for kind in INVALID_TYPES:
        for mode in modes:
            for index in INDICES:
                add("parts-type-precedence", 10, [kind, index, mode], 1 << 32)
    for kind in range(21):
        for mode in INVALID_MODES:
            for index in INDICES:
                add("parts-mode", 10, [kind, index, mode], 8 << 32)
        for index in NEGATIVE_INDICES:
            add("parts-negative-index", 10, [kind, index, 1], 7 << 32)
        for index in INDICES:
            add("parts-absent-ignores-index", 10, [kind, index, 2], (kind << 16) | 255)
        for index in ((1 << 32)+127, (1 << 63)+128, U64-256):
            add("parts-c10-low8", 10, [kind, index, 0], (kind << 16) | (index & 255))

    for value in INVALID_DESCRIPTORS:
        for present in (0, 1, *INVALID_PRESENT):
            for index in INDICES:
                add("explicit-descriptor-precedence", 11, [value, index, present], 10 << 32)
    for kind in range(21):
        for byte in BYTE_REPRESENTATIVES:
            value = (kind << 16) | byte
            for present in INVALID_PRESENT:
                for index in INDICES:
                    add("explicit-presence-mode", 11, [value, index, present], 8 << 32)
            if byte != 255:
                for present in (0, 1):
                    for index in INDICES:
                        add("explicit-already-indexed", 11, [value, index, present], 6 << 32)
            else:
                for index in NEGATIVE_INDICES:
                    add("explicit-negative-index", 11, [value, index, 1], 7 << 32)
                for index in INDICES:
                    add("explicit-none-ignores-index", 11, [value, index, 0], value)

    descriptors = tuple((kind << 16) | byte for kind in range(21)
                        for byte in BYTE_REPRESENTATIVES)
    for value in INVALID_DESCRIPTORS:
        for operation in (*range(9), *INVALID_OPERATIONS):
            add("property-descriptor-precedence", 12, [value, operation], 10 << 32)
        for style in (*range(4), *INVALID_STYLES):
            for offset in (0, 1, U64):
                add("format-descriptor-precedence", 13, [value, style, offset], 10 << 32)
    for value in descriptors:
        for operation in INVALID_OPERATIONS:
            add("property-operation", 12, [value, operation], 11 << 32)
        add("notice-kind-not-warning-state", 12, [value, 8], int((value >> 16) == 2))
        for style in INVALID_STYLES:
            for offset in (0, 1, U64):
                add("format-operation", 13, [value, style, offset], 11 << 32)
        for style in range(4):
            add("format-outside-complete-string", 13, [value, style, U64], 12 << 32)

    comparable = (0, 255, (1 << 16) | 1, (2 << 16) | 128,
                  (11 << 16) | 127, (14 << 16) | 255)
    operations = (*range(6), *INVALID_COMPARISONS)
    for left in INVALID_DESCRIPTORS:
        for right in (*comparable, *INVALID_DESCRIPTORS):
            for operation in operations:
                add("comparison-left-invalid", 14, [left, right, operation], 10 << 32)
    for left in comparable:
        for right in INVALID_DESCRIPTORS:
            for operation in operations:
                add("comparison-right-invalid", 14, [left, right, operation], 10 << 32)
    for left in comparable:
        for right in comparable:
            for operation in range(2, 6):
                add("comparison-ordering", 14, [left, right, operation], 14 << 32)
            for operation in INVALID_COMPARISONS:
                add("comparison-operation", 14, [left, right, operation], 11 << 32)
            for operation in (0, 1):
                expected = int((left == right) if operation == 0 else (left != right))
                add("comparison-value-bits", 14, [left, right, operation], expected)
    return result, dict(raw_ABI_controls=len(result), by_partition=counts,
        all_inputs_unique=True, raw_controls_passed_to_actual_Torch=0,
        errors_are_ABI_contract_controls_not_public_observations=True,
        notice_kind_does_not_qualify_process_warning_state=True)
