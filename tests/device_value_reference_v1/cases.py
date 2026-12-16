"""Result-free requests for actual C10 and public torch.device observations.

Names and inputs enumerate a declared test domain. No returned value, error text,
layout rule, descriptor result, HIA source or scalar model is used as an oracle.
"""
NAMES = ("cpu", "cuda", "mkldnn", "opengl", "opencl", "ideep", "hip",
         "fpga", "maia", "xla", "vulkan", "metal", "xpu", "mps", "meta",
         "hpu", "ve", "lazy", "ipu", "mtia", "privateuseone")
COMPARISONS = ("eq", "ne", "lt", "le", "gt", "ge")


def scalar(kind, value=None):
    result = dict(kind=kind)
    if value is not None:
        result["value"] = value
    return result


def cpp_parser_inputs():
    result = [b"", b":", b"0", b"_", b"CPU", b"metal", b"unknown",
              b"unknown:2147483648", b"unknown:2147483648x",
              b"privateuseone" * 8, b"cuda:" + b"9" * 1024]
    endings = (b"", b":0", b":1", b":9", b":10", b":99", b":127",
               b":128", b":254", b":255", b":256", b":511", b":65535",
               b":2147483647", b":2147483648", b":4294967296",
               b":", b":00", b":01", b":-1", b":+1", b": 1", b":1x", b"::1")
    for name in NAMES:
        for ending in endings:
            result.append(name.encode("ascii") + ending)
    for byte in range(256):
        for prefix, suffix in ((b"", b""), (b"cu", b"da"), (b"cuda:", b""),
                               (b"cuda:1", b""), (b"cuda:0", b"")):
            result.append(prefix + bytes((byte,)) + suffix)
    return tuple(dict.fromkeys(result))


def requests():
    rows, selected = [], []
    def add(group, operation, args, kwargs=()):
        index = len(rows)
        rows.append(dict(index=index, group=group, operation=operation,
                         args=args, kwargs=list(kwargs)))
        return index
    def text(value):
        return scalar("str", value)
    def integer(value):
        return scalar("int", str(value))
    def ref(index):
        return scalar("device_ref", index)

    for name in NAMES:
        absent = add("named-default", "construct", [text(name)])
        add("named-none", "construct", [text(name), scalar("none")])
        add("named-keyword", "construct", [], [(text("type"), text(name)),
                                               (text("index"), scalar("none"))])
        chosen = [absent]
        for index in range(256):
            add("string-int8-domain", "construct", [text(name + ":" + str(index))])
            explicit = add("explicit-int8-domain", "construct", [text(name), integer(index)])
            if index in (0, 1, 127, 128, 255):
                chosen.append(explicit)
        if name != "metal":
            selected.extend(chosen)

    for raw in cpp_parser_inputs():
        add("raw-latin1-as-unicode", "construct", [text(raw.decode("latin1"))])
    for value in ("cudá", "ｃｕｄａ", "cuda:١", "cuda:１", "cuda:\u22121", "cuda:\u00a01",
                  "\U0001f642", "\ud800", "cuda:\udfff", "cuda\x00:1", "cuda:1\x00"):
        add("unicode-not-raw-bytes", "construct", [text(value)])

    boundaries = (-2**80, -2**63-1, -2**63, -257, -256, -129, -128, -2, -1,
                  0, 1, 127, 128, 255, 256, 257, 511, 65535, 65536,
                  2**31-1, 2**31, 2**32-1, 2**32, 2**63-1, 2**63, 2**64-1, 2**80)
    for name in ("cpu", "cuda", "metal", "privateuseone", "unknown"):
        for index in boundaries:
            add("explicit-integer-boundary", "construct", [text(name), integer(index)])
            add("text-integer-boundary", "construct", [text(name + ":" + str(index))])
        for suffix in ("0", "1", "255", "256", "2147483648"):
            for index in (scalar("none"), integer(0), integer(-1), integer(2**63)):
                add("index-in-type-error-order", "construct", [text(name + ":" + suffix), index])

    values = [
        scalar("none"), scalar("bool", False), scalar("bool", True),
        integer(0), integer(1), integer(-1), integer(2**63), integer(2**80),
        scalar("float", "0.0"), scalar("float", "1.5"), scalar("float", "nan"),
        scalar("str", "cpu"), scalar("str_subclass", "cpu"), scalar("bytes", "637075"),
        scalar("bytearray", "637075"), scalar("memoryview", "637075"),
        scalar("tuple"), scalar("list"), scalar("dict"), scalar("object"),
        scalar("index_only", "1"), scalar("int_only", "1"), scalar("str_only", "cpu"),
        scalar("int_subclass", "1"), scalar("float_subclass", "1.0"),
    ]
    for value in values:
        add("same-input-different-python-type", "construct", [value])
        add("same-index-different-python-type", "construct", [text("cpu"), value])
        add("same-type-keyword-python-type", "construct", [], [(text("type"), value)])
        add("same-index-keyword-python-type", "construct", [text("cpu")], [(text("index"), value)])
    for args, kwargs in (
        ([], []), ([text("cpu"), integer(0), integer(1)], []),
        ([text("cpu")], [(text("type"), text("cuda"))]),
        ([text("cpu"), integer(0)], [(text("index"), integer(1))]),
        ([], [(text("device"), text("cpu"))]),
        ([text("cpu")], [(text("unused"), scalar("none"))]),
        ([text("cpu")], [(integer(0), integer(1))]),
        ([text("cpu")], [(scalar("bytes", "696e646578"), integer(1))]),
    ):
        add("call-shape-and-keyword-order", "construct", args, kwargs)
    for index in selected:
        add("device-copy", "construct", [ref(index)])
        add("device-plus-none-index", "construct", [ref(index), scalar("none")])
    for left in selected:
        for right in selected:
            for operation in ("eq", "ne"):
                add("complete-selected-device-equality", operation, [ref(left), ref(right)])
    for position, left in enumerate(selected):
        for right in (left, selected[(position+1) % len(selected)]):
            for operation in ("lt", "le", "gt", "ge"):
                add("device-ordering", operation, [ref(left), ref(right)])
    for device in (selected[1], selected[7]):
        for value in values:
            for operation in COMPARISONS:
                add("device-versus-other", operation, [ref(device), value])
                add("other-versus-device", operation, [value, ref(device)])
    return rows


def census():
    rows = requests()
    groups, operations = {}, {}
    for row in rows:
        groups[row["group"]] = groups.get(row["group"], 0) + 1
        operations[row["operation"]] = operations.get(row["operation"], 0) + 1
    return dict(cpp_descriptors=21*256, cpp_types=21, cpp_index_bytes=256,
                cpp_parser_calls=len(cpp_parser_inputs()), python_requests=len(rows),
                python_request_groups=groups, python_primary_operations=operations,
                selected_equality_devices=120, selected_equality_pairs=120*120,
                raw_parser_bytes_are_not_unicode=True,
                no_expected_values_or_errors_in_requests=True)
