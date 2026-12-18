"""Observe the entire fixed ScalarType product; do not compute expected answers."""
import builtins
import hashlib
import json
import os
import re
from pathlib import Path


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def observe(torch, here, plan):
    need(plan["schema"] == "heptatorch.complete-scalartype-enumeration.r129.v2",
         "complete fixed ScalarType plan")
    header = (here / "official-ScalarType-headeronly.h").read_bytes()
    names_cpp = (here / "official-ScalarType.cpp").read_bytes()
    lock = json.loads((here / "official-sources.json").read_bytes())
    for filename in ("official-ScalarType-headeronly.h", "official-ScalarType.cpp",
                     "official-ScalarType.h", "official-TypeProperties.cpp"):
        need(pin((here / filename).read_bytes()) == lock["local_files"][filename]["pin"],
             "whole fixed official implementation source")
    text = header.decode()
    macro = text.split("#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)", 1)[1].split("\n\n", 1)[0]
    enum = [(m.group(1), int(m.group(2))) for m in re.finditer(
        r"_\([^\n]*,\s*(\w+)\)\s*/\*\s*(\d+)\s*\*/", macro)]
    need(enum == [(row["cpp"], row["value"]) for row in plan["types"]]
         and [v for _, v in enum] == list(range(47)), "all 47 original declared enum values in order")
    cases = re.findall(
        r'case c10::ScalarType::(\w+):\n(?:\s*//[^\n]*\n)*\s*return \{"([^"]*)", "([^"]*)"\};',
        names_cpp.decode())
    names = {cpp: (primary, alias) for cpp, primary, alias in cases}
    need(all(names[row["cpp"]] == (row["python"], row["legacy"]) for row in plan["types"]),
         "all primary names and legacy aliases come from the full fixed implementation")
    by_value = {}
    by_object = {}
    declared_names = {}
    for row in plan["types"]:
        value = getattr(torch, row["python"])
        need(isinstance(value, torch.dtype), "each declared dtype is an actual fixed Torch dtype")
        need(id(value) not in by_object, "47 distinct official dtype objects")
        by_value[row["value"]] = value
        by_object[id(value)] = row["value"]
        declared_names[row["python"]] = value
        if row["legacy"]:
            alias = getattr(torch, row["legacy"])
            need(alias is value, "official legacy dtype alias preserves actual object identity")
            declared_names[row["legacy"]] = value
    actual_names = {name: value for name, value in vars(torch).items() if isinstance(value, torch.dtype)}
    need(set(actual_names) == set(declared_names)
         and all(actual_names[name] is value for name, value in declared_names.items()),
         "whole actual Torch dtype namespace, no missing or extra public dtype aliases")
    arguments = []
    for spec in plan["public_arguments"]:
        value = (getattr(torch, spec["argument"]) if spec["kind"] == "dtype"
                 else getattr(builtins, spec["argument"]))
        arguments.append((dict(spec), value))
    need(len(arguments) == 61 and len(plan["types"]) == 47
         and len(arguments) ** 2 == plan["public_pair_count"] == 3721
         and len(plan["types"]) ** 2 == plan["canonical_pair_count"] == 2209,
         "entire ordered pair populations")
    functions = {name: getattr(torch, name) for name in plan["operations"]}
    native = {name: getattr(getattr(torch.ops.aten, name), "default") for name in plan["operations"]}
    schemas = {name: str(torch._C._get_schema("aten::" + name, "")) for name in plan["operations"]}
    overloads = {name: list(getattr(torch.ops.aten, name).overloads()) for name in plan["operations"]}
    need(all(value == ["default"] for value in overloads.values()), "one complete frozen native overload per selected declaration")
    need(set(plan["operations"]) == {"can_cast", "promote_types"}, "two fixed pure-type contracts")
    default_before = torch.get_default_dtype()
    grad_before = torch.is_grad_enabled()
    rows = []

    def record(surface, operation, identity, function, args, kwargs):
        row = dict(surface=surface, operation=operation, identity=identity, actual_pid=os.getpid())
        try:
            result = function(*args, **kwargs)
        except Exception as error:
            row.update(status="RAISED", exception=dict(module=type(error).__module__,
                       type=type(error).__name__, message=str(error)))
        else:
            if type(result) is bool:
                encoded = dict(kind="bool", value=result)
            elif isinstance(result, torch.dtype):
                need(id(result) in by_object, "returned official dtype belongs to the complete enum")
                encoded = dict(kind="dtype", scalar_type=by_object[id(result)], name=str(result))
            elif type(result) is int:
                encoded = dict(kind="int", value=result)
            else:
                raise TypeError("unexpected observed result object: " + type(result).__name__)
            row.update(status="RETURNED", result=encoded)
        rows.append(row)

    for operation in plan["operations"]:
        for left in plan["types"]:
            for right in plan["types"]:
                record("aten.default", operation, dict(left=left["value"], right=right["value"]),
                       native[operation], (by_value[left["value"]], by_value[right["value"]]), {})
        for left, lhs in arguments:
            for right, rhs in arguments:
                record("torch.public", operation, dict(left=left, right=right),
                       functions[operation], (lhs, rhs), {})

    need(plan["native_enum_values"] == list(range(48))
         and plan["native_enum_count"] == 48
         and plan["native_schema_pair_count"] == 2304
         and plan["undefined_enum_value"] == 47
         and plan["num_options_sentinel"] == 48,
         "all legal native enum values, including Undefined and excluding NumOptions")
    enum_tail = text.split("enum class ScalarType : int8_t {", 1)[1].split("};", 1)[0]
    need(enum_tail.strip() == "#define DEFINE_ST_ENUM_VAL_(_1, n) n,\n"
         "  AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(DEFINE_ST_ENUM_VAL_)\n"
         "#undef DEFINE_ENUM_ST_ENUM_VAL_\n      Undefined,\n  NumOptions",
         "original full enum declaration assigns Undefined=47 and sentinel=48")
    for operation in plan["operations"]:
        for left in plan["native_enum_values"]:
            for right in plan["native_enum_values"]:
                record("aten.native-enum", operation, dict(left=left, right=right),
                       native[operation], (left, right), {})

    import numpy
    wrong = {
        "None": None, "int_zero": 0, "int_negative": -1, "int_huge": 1 << 100,
        "bool_true": True, "float_one": 1.0, "complex_one": 1.0 + 2.0j,
        "string_dtype": "torch.float32", "empty_list": [], "empty_tuple": (),
        "empty_dict": {}, "plain_object": object(), "numpy_float32_class": numpy.float32,
        "numpy_dtype_float32": numpy.dtype("float32"),
    }
    need(set(wrong) == set(plan["frontend_wrong_values"]), "whole frozen malformed Python-value population")
    for operation in plan["operations"]:
        function = functions[operation]
        first, second = (("from_", "to") if operation == "can_cast" else ("type1", "type2"))
        a, b = torch.float32, torch.int64
        for label, value in wrong.items():
            record("python.boundary", operation, dict(case="wrong-left:" + label),
                   function, (value, b), {})
            record("python.boundary", operation, dict(case="wrong-right:" + label),
                   function, (a, value), {})
        forms = [
            ("missing-both", (), {}), ("missing-second", (a,), {}),
            ("extra-positional", (a, b, a), {}),
            ("keyword-both", (), {first: a, second: b}),
            ("keyword-reversed-order", (), {second: b, first: a}),
            ("keyword-second", (a,), {second: b}),
            ("duplicate-first", (a, b), {first: a}),
            ("duplicate-second", (a, b), {second: b}),
            ("invalid-keyword-name", (a, b), {"unknown": a}),
            ("no-out-argument", (a, b), {"out": a}),
            ("no-dtype-argument", (a, b), {"dtype": a}),
            ("no-device-argument", (a, b), {"device": "cpu"}),
            ("no-layout-argument", (a, b), {"layout": torch.strided}),
            ("no-gradient-argument", (a, b), {"requires_grad": False}),
            ("no-shape-argument", (a, b), {"size": (1,)}),
        ]
        for label, args, kwargs in forms:
            record("python.boundary", operation, dict(case=label), function, args, kwargs)
    need(len(rows) == 2 * (2209 + 2304 + 3721 + 28 + 15) == 16554,
         "every planned actual invocation was recorded exactly once")
    need(torch.get_default_dtype() is default_before and torch.is_grad_enabled() == grad_before,
         "global default dtype and grad mode unchanged")
    need(all(getattr(torch, name) is value for name, value in functions.items())
         and all(getattr(getattr(torch.ops.aten, name), "default") is value for name, value in native.items()),
         "actual public and dispatcher callables unchanged")
    return dict(rows=rows, cases=len(rows), enum_count=47, public_dtype_names=57,
                accepted_argument_spellings=61, canonical_pairs_per_operator=2209,
                native_enum_count=48, native_enum_pairs_per_operator=2304,
                native_enum_values=list(range(48)), undefined_enum_value=47,
                num_options_sentinel=48, public_pairs_per_operator=3721,
                frontend_boundary_cases_per_operator=43,
                schemas=schemas, overloads=overloads,
                dtype_namespace={name: by_object[id(value)] for name, value in sorted(actual_names.items())},
                default_dtype=str(default_before), gradient_mode=grad_before,
                observed_successes=sum(row["status"] == "RETURNED" for row in rows),
                observed_exceptions=sum(row["status"] == "RAISED" for row in rows),
                unsupported_native_enum_values_executed=False,
                native_answers_calculated=False, formal_native_qualification=False)
