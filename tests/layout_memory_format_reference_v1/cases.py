"""Complete result-free layout/memory-format requests; no Torch import or expected outcomes."""
from collections import Counter
import hashlib
import json

BINDINGS = json.loads(r'''[{"family":"layout","name":"strided"},{"family":"layout","name":"sparse_coo"},{"family":"layout","name":"sparse_csr"},{"family":"layout","name":"_mkldnn"},{"family":"layout","name":"sparse_csc"},{"family":"layout","name":"sparse_bsr"},{"family":"layout","name":"sparse_bsc"},{"family":"layout","name":"jagged"},{"family":"memory_format","name":"contiguous_format"},{"family":"memory_format","name":"legacy_contiguous_format"},{"family":"memory_format","name":"preserve_format"},{"family":"memory_format","name":"channels_last"},{"family":"memory_format","name":"channels_last_3d"}]''')
FOREIGN = json.loads(r'''[{"kind":"none"},{"kind":"bool","value":false},{"kind":"bool","value":true},{"kind":"int","value":"-1"},{"kind":"int","value":"0"},{"kind":"int","value":"1"},{"kind":"int","value":"9223372036854775808"},{"kind":"int","value":"18446744073709551615"},{"kind":"float","value":"0"},{"kind":"float","value":"1.5"},{"kind":"str","value":""},{"kind":"str","value":"strided"},{"kind":"str","value":"torch.strided"},{"kind":"str","value":"contiguous_format"},{"kind":"str","value":"\u5e03\u5c40"},{"kind":"str","value":"x\u0000y"},{"kind":"str_codepoints","value":[55296]},{"kind":"str_subclass","value":"strided"},{"kind":"int_subclass","value":"0"},{"kind":"bytes","value":"73747269646564"},{"kind":"bytearray","value":"73747269646564"},{"kind":"memoryview","value":"73747269646564"},{"kind":"tuple"},{"kind":"list"},{"kind":"dict"},{"kind":"object"},{"kind":"index_only","value":"0"},{"kind":"int_only","value":"0"},{"kind":"str_only","value":"strided"},{"kind":"dtype","value":"float32"},{"kind":"public_type","value":"layout"},{"kind":"public_type","value":"memory_format"}]''')
CPP_REQUESTS = json.loads(r'''[{"index":0,"kind":"enum","family":"layout","enumerator":"Strided"},{"index":1,"kind":"enum","family":"layout","enumerator":"Sparse"},{"index":2,"kind":"enum","family":"layout","enumerator":"SparseCsr"},{"index":3,"kind":"enum","family":"layout","enumerator":"Mkldnn"},{"index":4,"kind":"enum","family":"layout","enumerator":"SparseCsc"},{"index":5,"kind":"enum","family":"layout","enumerator":"SparseBsr"},{"index":6,"kind":"enum","family":"layout","enumerator":"SparseBsc"},{"index":7,"kind":"enum","family":"layout","enumerator":"Jagged"},{"index":8,"kind":"enum","family":"memory_format","enumerator":"Contiguous"},{"index":9,"kind":"enum","family":"memory_format","enumerator":"Preserve"},{"index":10,"kind":"enum","family":"memory_format","enumerator":"ChannelsLast"},{"index":11,"kind":"enum","family":"memory_format","enumerator":"ChannelsLast3d"},{"index":12,"kind":"alias","family":"layout","expression":"c10::kStrided"},{"index":13,"kind":"alias","family":"layout","expression":"c10::kSparse"},{"index":14,"kind":"alias","family":"layout","expression":"c10::kSparseCsr"},{"index":15,"kind":"alias","family":"layout","expression":"c10::kMkldnn"},{"index":16,"kind":"alias","family":"layout","expression":"c10::kSparseCsc"},{"index":17,"kind":"alias","family":"layout","expression":"c10::kSparseBsr"},{"index":18,"kind":"alias","family":"layout","expression":"c10::kSparseBsc"},{"index":19,"kind":"alias","family":"layout","expression":"c10::kJagged"},{"index":20,"kind":"alias","family":"memory_format","expression":"c10::get_contiguous_memory_format()"},{"index":21,"kind":"alias","family":"memory_format","expression":"LEGACY_CONTIGUOUS_MEMORY_FORMAT"},{"index":22,"kind":"count","family":"layout","enumerator":"NumOptions"},{"index":23,"kind":"count","family":"memory_format","enumerator":"NumOptions"}]''')
COMPARISONS = ("eq", "ne", "lt", "le", "gt", "ge")
INTRINSICS = ("repr", "str", "hash", "bool", "int", "float", "index",
              "reduce", "copyreg_reduce", "copy", "deepcopy",
              "isinstance_layout", "isinstance_memory_format", "setattr_probe", "delattr_probe")
MEMBERS = ("__class__", "__reduce__", "__reduce_ex__", "__module__",
           "__dict__", "name", "value", "is_signed")
SHAPES = ((0,), (1, 1, 1, 0), (1, 1, 1, 1, 0))


def scalar(kind, value=None):
    result = dict(kind=kind)
    if value is not None:
        result["value"] = value
    return result


def cpp_requests():
    return json.loads(json.dumps(CPP_REQUESTS, sort_keys=True, separators=(",", ":"), allow_nan=False))


def requests():
    result = []
    def add(group, operation, args=(), kwargs=(), **details):
        result.append(dict(index=len(result), group=group, operation=operation,
            args=list(args), kwargs=[list(pair) for pair in kwargs], details=details))
    values = [scalar("binding", index) for index in range(len(BINDINGS))]
    for index, value in enumerate(values):
        for operation in INTRINSICS:
            add("intrinsic", operation, (value,))
        for specification in ("", "s", ">12"):
            add("format", "format", (value, scalar("str", specification)))
        for protocol in range(-1, 8):
            add("reduce_ex", "reduce_ex", (value, scalar("int", str(protocol))))
        for protocol in (-1, 0, 1, 2, 3, 4, 5, 6):
            add("pickle", "pickle_roundtrip", (value, scalar("int", str(protocol))))
        for name in MEMBERS:
            add("attribute", "getattr", (value, scalar("str", name)))
    for left in values:
        for right in values + FOREIGN:
            for operation in COMPARISONS:
                add("comparison", operation, (left, right))
    for left in FOREIGN:
        for right in values:
            for operation in COMPARISONS:
                add("comparison", operation, (left, right))
    for family in ("layout", "memory_format"):
        operation = "construct_" + family
        add("constructor", operation)
        for value in values + FOREIGN:
            add("constructor", operation, (value,))
            add("constructor_keyword", operation, kwargs=((scalar("str", "value"), value),))
        add("constructor_arity", operation, (values[0], values[1]))
        add("constructor_keyword", operation, kwargs=((scalar("int", "0"), values[0]),))
        add("constructor_keyword", operation,
            kwargs=((scalar("str", "value"), values[0]), (scalar("int", "0"), values[1])))
        add("subclass", "subclass_" + family)
    for shape in SHAPES:
        for value in values + FOREIGN:
            add("factory_argument", "empty_layout", (value,), shape=list(shape))
            add("factory_argument", "empty_memory_format", (value,), shape=list(shape))
    for binding in BINDINGS:
        add("layout_cache", "layout_lookup", (scalar("str", "torch." + binding["name"]),))
    for value in (scalar("str", ""), scalar("str", "torch.unknown_layout"),
                  scalar("str", "\u5e03\u5c40"), scalar("none"), scalar("int", "0")):
        add("layout_cache", "layout_lookup", (value,))
    return result


def census():
    rows, cpp = requests(), cpp_requests()
    counts = dict(python_requests=len(rows), cpp_requests=len(cpp),
        cpp_enum_rows=sum(row["kind"] == "enum" for row in cpp),
        cpp_alias_rows=sum(row["kind"] == "alias" for row in cpp),
        cpp_count_rows=sum(row["kind"] == "count" for row in cpp),
        binding_input_names=len(BINDINGS), foreign_argument_recipes=len(FOREIGN),
        python_groups=dict(sorted(Counter(row["group"] for row in rows).items())),
        python_operations=dict(sorted(Counter(row["operation"] for row in rows).items())),
        no_expected_results=True, actual_result_filtering=False)
    counts["python_requests_sha256"] = hashlib.sha256(
        json.dumps(rows, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")).hexdigest()
    counts["cpp_requests_sha256"] = hashlib.sha256(
        json.dumps(cpp, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")).hexdigest()
    return counts
