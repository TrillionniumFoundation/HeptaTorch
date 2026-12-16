"""Requests only: all47 public dtype objects and seven actual public members."""

TYPES = (
    (0, "Byte", "uint8"),
    (1, "Char", "int8"),
    (2, "Short", "int16"),
    (3, "Int", "int32"),
    (4, "Long", "int64"),
    (5, "Half", "float16"),
    (6, "Float", "float32"),
    (7, "Double", "float64"),
    (8, "ComplexHalf", "complex32"),
    (9, "ComplexFloat", "complex64"),
    (10, "ComplexDouble", "complex128"),
    (11, "Bool", "bool"),
    (12, "QInt8", "qint8"),
    (13, "QUInt8", "quint8"),
    (14, "QInt32", "qint32"),
    (15, "BFloat16", "bfloat16"),
    (16, "QUInt4x2", "quint4x2"),
    (17, "QUInt2x4", "quint2x4"),
    (18, "Bits1x8", "bits1x8"),
    (19, "Bits2x4", "bits2x4"),
    (20, "Bits4x2", "bits4x2"),
    (21, "Bits8", "bits8"),
    (22, "Bits16", "bits16"),
    (23, "Float8_e5m2", "float8_e5m2"),
    (24, "Float8_e4m3fn", "float8_e4m3fn"),
    (25, "Float8_e5m2fnuz", "float8_e5m2fnuz"),
    (26, "Float8_e4m3fnuz", "float8_e4m3fnuz"),
    (27, "UInt16", "uint16"),
    (28, "UInt32", "uint32"),
    (29, "UInt64", "uint64"),
    (30, "UInt1", "uint1"),
    (31, "UInt2", "uint2"),
    (32, "UInt3", "uint3"),
    (33, "UInt4", "uint4"),
    (34, "UInt5", "uint5"),
    (35, "UInt6", "uint6"),
    (36, "UInt7", "uint7"),
    (37, "Int1", "int1"),
    (38, "Int2", "int2"),
    (39, "Int3", "int3"),
    (40, "Int4", "int4"),
    (41, "Int5", "int5"),
    (42, "Int6", "int6"),
    (43, "Int7", "int7"),
    (44, "Float8_e8m0fnu", "float8_e8m0fnu"),
    (45, "Float4_e2m1fn_x2", "float4_e2m1fn_x2"),
    (46, "BComplex32", "bcomplex32"),
)
MEMBERS = ("is_floating_point", "is_complex", "is_signed", "itemsize",
           "to_real", "to_complex", "abbr")
METHODS = frozenset(("to_real", "to_complex"))


def requests():
    if (len(TYPES) != 47 or [row[0] for row in TYPES] != list(range(47))
            or len({row[1] for row in TYPES}) != 47
            or len({row[2] for row in TYPES}) != 47 or len(MEMBERS) != 7):
        raise ValueError("complete result-free public dtype binding and member population")
    return [dict(index=7*dtype+operation, dtype=dtype, enum_name=enum_name,
                 python_name=python_name, member=member, operation=operation,
                 invoke_method=member in METHODS)
            for dtype, enum_name, python_name in TYPES
            for operation, member in enumerate(MEMBERS)]
