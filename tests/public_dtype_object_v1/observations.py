"""Result-free object observations shared by actual Torch and the HIA object route.

These requests contain names and operations, never result values. Every raw
address, hash, returned value, exception and warning is retained. Address/hash
numbers describe one process; identity and equality matrices are compared
between independent processes without pretending their addresses are equal.
"""
import copy
import warnings
import weakref

BINDINGS = [
  [
    "uint8",
    0
  ],
  [
    "int8",
    1
  ],
  [
    "int16",
    2
  ],
  [
    "short",
    2
  ],
  [
    "int32",
    3
  ],
  [
    "int",
    3
  ],
  [
    "int64",
    4
  ],
  [
    "long",
    4
  ],
  [
    "float16",
    5
  ],
  [
    "half",
    5
  ],
  [
    "float32",
    6
  ],
  [
    "float",
    6
  ],
  [
    "float64",
    7
  ],
  [
    "double",
    7
  ],
  [
    "complex32",
    8
  ],
  [
    "chalf",
    8
  ],
  [
    "complex64",
    9
  ],
  [
    "cfloat",
    9
  ],
  [
    "complex128",
    10
  ],
  [
    "cdouble",
    10
  ],
  [
    "bool",
    11
  ],
  [
    "qint8",
    12
  ],
  [
    "quint8",
    13
  ],
  [
    "qint32",
    14
  ],
  [
    "bfloat16",
    15
  ],
  [
    "quint4x2",
    16
  ],
  [
    "quint2x4",
    17
  ],
  [
    "bits1x8",
    18
  ],
  [
    "bits2x4",
    19
  ],
  [
    "bits4x2",
    20
  ],
  [
    "bits8",
    21
  ],
  [
    "bits16",
    22
  ],
  [
    "float8_e5m2",
    23
  ],
  [
    "float8_e4m3fn",
    24
  ],
  [
    "float8_e5m2fnuz",
    25
  ],
  [
    "float8_e4m3fnuz",
    26
  ],
  [
    "uint16",
    27
  ],
  [
    "uint32",
    28
  ],
  [
    "uint64",
    29
  ],
  [
    "uint1",
    30
  ],
  [
    "bit",
    30
  ],
  [
    "uint2",
    31
  ],
  [
    "uint3",
    32
  ],
  [
    "uint4",
    33
  ],
  [
    "uint5",
    34
  ],
  [
    "uint6",
    35
  ],
  [
    "uint7",
    36
  ],
  [
    "int1",
    37
  ],
  [
    "int2",
    38
  ],
  [
    "int3",
    39
  ],
  [
    "int4",
    40
  ],
  [
    "int5",
    41
  ],
  [
    "int6",
    42
  ],
  [
    "int7",
    43
  ],
  [
    "float8_e8m0fnu",
    44
  ],
  [
    "float4_e2m1fn_x2",
    45
  ],
  [
    "bcomplex32",
    46
  ]
]

MEMBERS = ("is_floating_point", "is_complex", "is_signed", "itemsize", "abbr")
METHODS = ("__reduce__", "to_real", "to_complex")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def requests():
    result = []
    def add(kind, dtype=None, member=None, argument=None):
        result.append(dict(index=len(result), kind=kind, dtype=dtype,
                           member=member, argument=argument))
    for dtype in range(47):
        for kind in ("reduce", "copy", "deepcopy", "truth",
                     "set-instance", "delete-instance", "weakref"):
            add(kind, dtype)
        for protocol in (0, 4, 5):
            add("reduce-ex", dtype, argument=protocol)
        for member in MEMBERS:
            add("set-property", dtype, member)
            add("delete-property", dtype, member)
        for member in METHODS:
            add("method-positional", dtype, member)
            add("method-keyword", dtype, member)
    for kind in ("construct-empty", "construct-positional", "construct-keyword",
                 "subclass", "set-type", "delete-type"):
        add(kind)
    for member in MEMBERS + METHODS:
        for receiver in ("text", "integer", "plain-object"):
            add("wrong-descriptor-receiver", member=member, argument=receiver)
    need(len(result) == 1252 and len(BINDINGS) == 57
         and len({row[0] for row in BINDINGS}) == 57
         and {row[1] for row in BINDINGS} == set(range(47)),
         "complete result-free47-object,57-binding and1252-control request population")
    return result


def invoke(namespace, dtypes, request):
    kind, scalar, member = request["kind"], request["dtype"], request["member"]
    value = None if scalar is None else dtypes[scalar]
    if kind == "reduce":
        return value.__reduce__()
    if kind == "reduce-ex":
        return value.__reduce_ex__(request["argument"])
    if kind == "copy":
        return copy.copy(value)
    if kind == "deepcopy":
        return copy.deepcopy(value)
    if kind == "truth":
        return bool(value)
    if kind == "set-instance":
        return setattr(value, "_hia_object_test_attribute", 1)
    if kind == "delete-instance":
        return delattr(value, "_hia_object_test_attribute")
    if kind == "weakref":
        return weakref.ref(value)
    if kind == "set-property":
        return setattr(value, member, 1)
    if kind == "delete-property":
        return delattr(value, member)
    if kind == "method-positional":
        return getattr(value, member)(1)
    if kind == "method-keyword":
        return getattr(value, member)(value=1)
    if kind == "construct-empty":
        return namespace.dtype()
    if kind == "construct-positional":
        return namespace.dtype(1)
    if kind == "construct-keyword":
        return namespace.dtype(value=1)
    if kind == "subclass":
        return type("DTypeChild", (namespace.dtype,), {})
    if kind == "set-type":
        return setattr(namespace.dtype, "_hia_object_test_attribute", 1)
    if kind == "delete-type":
        return delattr(namespace.dtype, "is_complex")
    need(kind == "wrong-descriptor-receiver", "every object-control operation has one explicit invocation")
    receiver = {"text": "wrong receiver", "integer": 1, "plain-object": object()}[request["argument"]]
    descriptor = vars(namespace.dtype)[member]
    if member in MEMBERS:
        return descriptor.__get__(receiver, type(receiver))
    return descriptor(receiver)


def outcome(namespace, dtypes, request, returned, exception_record):
    with warnings.catch_warnings(record=True) as observed:
        warnings.simplefilter("always")
        try:
            result = invoke(namespace, dtypes, request)
        except Exception as error:
            actual = dict(kind="raised", exception=exception_record(error, dtypes))
        else:
            actual = dict(kind="returned", result=returned(result, dtypes))
    captured = [dict(category=dict(module=item.category.__module__, name=item.category.__name__,
                                   qualname=item.category.__qualname__),
                     message=str(item.message), message_repr=repr(item.message),
                     filename=item.filename, lineno=item.lineno, line=item.line,
                     source_repr=repr(item.source)) for item in observed]
    return actual, captured


def observe(namespace, dtypes, returned, exception_record, python_type, before=None):
    need(type(dtypes) in (tuple, list) and len(dtypes) == 47,
         "47 actually obtained canonical objects, not source-model values")
    bound = [getattr(namespace, name) for name, _ in BINDINGS]
    all_names = sorted(name for name, value in vars(namespace).items()
                       if type(value) is namespace.dtype)
    bindings = []
    for index, ((name, requested), value) in enumerate(zip(BINDINGS, bound)):
        matches = [scalar for scalar, item in enumerate(dtypes) if value is item]
        first_hash, second_hash = hash(value), hash(value)
        bindings.append(dict(index=index, name=name, requested_dtype=requested,
            canonical_indices=matches, python_type=python_type(value),
            repr=repr(value), str=str(value), exact_dtype=type(value) is namespace.dtype,
            address=id(value), hash_decimal=str(first_hash),
            repeated_hash_decimal=str(second_hash), hash_stable=first_hash == second_hash,
            set_retains_identity=next(iter({value})) is value,
            dict_key_retains_identity=next(iter({value: 1})) is value))
    identity = [[left is right for right in bound] for left in bound]
    equal = [[left == right for right in bound] for left in bound]
    unequal = [[left != right for right in bound] for left in bound]
    records = []
    for request in requests():
        if before is not None:
            before(request["index"])
        actual, captured = outcome(namespace, dtypes, request, returned, exception_record)
        records.append(dict(index=request["index"], request=request,
                            outcome=actual, warnings=captured))
    return dict(schema="heptatorch.public-dtype-object.actual-surface.v1",
        names=all_names, bindings=bindings, identity=identity, equality=equal,
        inequality=unequal, distinct_set_size=len(set(bound)),
        distinct_dict_keys=len(dict.fromkeys(bound)),
        dtype_type=dict(python_type=python_type(namespace.dtype),
            module=namespace.dtype.__module__, name=namespace.dtype.__name__,
            qualname=namespace.dtype.__qualname__, repr=repr(namespace.dtype)),
        requests=requests(), observations=records, object_controls=len(records),
        raw_addresses_and_hashes_retained=True,
        cross_process_numeric_address_or_hash_equality_required=False,
        global_torch_installation_or_pickle_executed=False,
        static_type_or_immortal_reference_count_parity_qualified=False)
