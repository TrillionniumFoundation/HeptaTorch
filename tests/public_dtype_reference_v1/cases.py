#!/usr/bin/env python3
"""Complete frozen dtype domain and real public-call observation recipes.

This module records actual Python behavior. It does not implement native
type rules or predict promotion exceptions.
"""
import itertools

DTYPES = [[0,"uint8",""],[1,"int8",""],[2,"int16","short"],[3,"int32","int"],[4,"int64","long"],[5,"float16","half"],[6,"float32","float"],[7,"float64","double"],[8,"complex32","chalf"],[9,"complex64","cfloat"],[10,"complex128","cdouble"],[11,"bool",""],[12,"qint8",""],[13,"quint8",""],[14,"qint32",""],[15,"bfloat16",""],[16,"quint4x2",""],[17,"quint2x4",""],[18,"bits1x8",""],[19,"bits2x4",""],[20,"bits4x2",""],[21,"bits8",""],[22,"bits16",""],[23,"float8_e5m2",""],[24,"float8_e4m3fn",""],[25,"float8_e5m2fnuz",""],[26,"float8_e4m3fnuz",""],[27,"uint16",""],[28,"uint32",""],[29,"uint64",""],[30,"uint1","bit"],[31,"uint2",""],[32,"uint3",""],[33,"uint4",""],[34,"uint5",""],[35,"uint6",""],[36,"uint7",""],[37,"int1",""],[38,"int2",""],[39,"int3",""],[40,"int4",""],[41,"int5",""],[42,"int6",""],[43,"int7",""],[44,"float8_e8m0fnu",""],[45,"float4_e2m1fn_x2",""],[46,"bcomplex32",""]]
BUILTINS = (("int", 4), ("float", 7), ("bool", 11), ("complex", 10))
FUNCTIONS = ("can_cast", "promote_types")
FORMS = ("positional", "keywords", "keywords-reversed", "mixed")
BAD = ("none", "false", "integer", "float", "complex", "string", "dtype-string",
       "list", "tuple", "dict", "object", "dtype-class", "int-instance-subclass",
       "float-instance-subclass", "int-class-subclass", "float-class-subclass")
MODES = ("return", "delegate", "nested-delegate-return", "nested-return-delegate",
         "notimplemented", "raise", "disabled")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def names():
    return [(name, number) for number, primary, alias in DTYPES
            for name in (primary, alias) if name]


def tokens():
    return [(("dtype:" + name), number) for name, number in names()] + \
           [(("builtin:" + name), number) for name, number in BUILTINS]


def recipes():
    result = []
    def add(**value):
        result.append(dict(index=len(result), **value))
    for function, (left, left_id), (right, right_id), form in itertools.product(
            FUNCTIONS, tokens(), tokens(), FORMS):
        add(kind="pair", function=function, left=left, right=right,
            left_id=left_id, right_id=right_id, form=form)
    for function, bad, side, form in itertools.product(FUNCTIONS, BAD, (0, 1), FORMS):
        values = ["dtype:float32", "dtype:int64"]
        values[side] = "bad:" + bad
        add(kind="bad-value", function=function, left=values[0], right=values[1], form=form)
    for function, shape in itertools.product(FUNCTIONS, (
            "zero", "one", "three", "first-only", "second-only", "duplicate-first",
            "duplicate-second", "unknown", "unknown-with-valid", "wrong-first-name",
            "wrong-second-name", "none-kwargs", "nonstring-key")):
        add(kind="arity-keywords", function=function, shape=shape)
    for function, form, mode in itertools.product(FUNCTIONS, FORMS, MODES):
        add(kind="mode", function=function, left="dtype:float32", right="dtype:int64",
            form=form, mode=mode)
    for function, form, pair in itertools.product(FUNCTIONS, FORMS, (
            ("base", "dtype"), ("dtype", "base"), ("base", "base"),
            ("base", "subclass"), ("subclass", "base"), ("notimplemented", "base"),
            ("base", "notimplemented"), ("notimplemented", "notimplemented"),
            ("raise", "dtype"))):
        add(kind="override", function=function, form=form,
            left=("dtype:float32" if pair[0] == "dtype" else "override:" + pair[0]),
            right=("dtype:int64" if pair[1] == "dtype" else "override:" + pair[1]))
    for function, form in itertools.product(FUNCTIONS, FORMS):
        add(kind="mode-bad-value", function=function, left="bad:object",
            right="dtype:float32", form=form, mode="return")
    need(len(result) == 30186 and len(tokens()) == 61 and len(names()) == 57,
         "complete47 dtypes, ten aliases, four builtin types and all argument cases")
    return result


def counts(rows):
    groups = {}
    for row in rows:
        key = row["kind"]
        groups[key] = groups.get(key, 0) + 1
    return groups


def encoded(torch, value):
    for number, primary, alias in DTYPES:
        if value is getattr(torch, primary):
            return dict(kind="dtype", id=number, name=primary, repr=repr(value))
    for name, number in BUILTINS:
        if value is {"int": int, "float": float, "bool": bool, "complex": complex}[name]:
            return dict(kind="builtin-type", name=name, id=number)
    if value is None:
        return dict(kind="none")
    if value is NotImplemented:
        return dict(kind="notimplemented")
    if type(value) in (bool, int, str):
        return dict(kind=type(value).__name__, value=value)
    if type(value) is float:
        return dict(kind="float", hex=value.hex())
    if type(value) is complex:
        return dict(kind="complex", real=value.real.hex(), imag=value.imag.hex())
    if type(value) in (list, tuple):
        return dict(kind=type(value).__name__, values=[encoded(torch, part) for part in value])
    if type(value) is dict:
        return dict(kind="dict", values=[[encoded(torch, key), encoded(torch, part)]
                                        for key, part in value.items()])
    if isinstance(value, type):
        return dict(kind="type", module=value.__module__, name=value.__qualname__)
    return dict(kind="object", module=type(value).__module__, name=type(value).__qualname__)


def observe_call(torch, call):
    try:
        value = call()
    except Exception as error:
        return dict(kind="raised", exception=dict(module=type(error).__module__,
            name=type(error).__qualname__, message=str(error),
            args=[encoded(torch, value) for value in error.args]))
    return dict(kind="returned", value=encoded(torch, value))


def dtype_census(torch):
    actual = {name: value for name, value in vars(torch).items() if type(value) is torch.dtype}
    expected = {name for name, number in names()}
    need(set(actual) == expected and len({id(value) for value in actual.values()}) == 47,
         "actual public dtype singleton census equals frozen47 plus ten aliases")
    result = []
    for number, primary, alias in DTYPES:
        value = actual[primary]
        row = dict(id=number, primary=primary, alias=alias, repr=repr(value), str=str(value),
                   type=dict(module=type(value).__module__, name=type(value).__qualname__),
                   alias_is_primary=(not alias or actual[alias] is value),
                   self_equal=value == value, self_is=value is value,
                   primary_is_singleton=value is getattr(torch, primary))
        row["properties"] = {name: observe_call(torch, lambda name=name: getattr(value, name))
                             for name in ("is_floating_point", "is_complex", "is_signed", "itemsize", "abbr")}
        row["methods"] = {name: observe_call(torch, lambda name=name: getattr(value, name)())
                          for name in ("__reduce__", "to_real", "to_complex")}
        result.append(row)
    construction = dict(
        empty=observe_call(torch, lambda: torch.dtype()),
        int_argument=observe_call(torch, lambda: torch.dtype(0)),
        dtype_argument=observe_call(torch, lambda: torch.dtype(torch.float32)),
        subclass=observe_call(torch, lambda: type("DtypeSubclass", (torch.dtype,), {})))
    return dict(types=result, construction=construction,
                public_names=sorted(actual), unique_dtype_objects=47)


def actual(torch, recipe):
    from torch.overrides import TorchFunctionMode
    events = []
    function = getattr(torch, recipe["function"])

    def event(tag, func, types, args, kwargs):
        events.append(dict(handler=tag, function=func.__name__, function_is_requested=func is function,
            types=[dict(module=kind.__module__, name=kind.__qualname__) for kind in types],
            args=[encoded(torch, value) for value in args],
            kwargs=[[name, encoded(torch, value)] for name, value in (kwargs or {}).items()]))

    class NoDtype:
        pass

    class IntSubclass(int):
        pass

    class FloatSubclass(float):
        pass

    class DtypeOverride:
        @classmethod
        def __torch_function__(cls, func, types, args=(), kwargs=None):
            event(cls.__name__, func, types, args, kwargs)
            return "handled:" + cls.__name__

    class DtypeOverrideSubclass(DtypeOverride):
        pass

    class DtypeNotImplemented:
        @classmethod
        def __torch_function__(cls, func, types, args=(), kwargs=None):
            event(cls.__name__, func, types, args, kwargs)
            return NotImplemented

    class DtypeRaises:
        @classmethod
        def __torch_function__(cls, func, types, args=(), kwargs=None):
            event(cls.__name__, func, types, args, kwargs)
            raise LookupError("dtype override deliberate observation")

    def resolve(token):
        category, name = token.split(":", 1)
        if category == "dtype":
            return getattr(torch, name)
        if category == "builtin":
            return {"int": int, "float": float, "bool": bool, "complex": complex}[name]
        if category == "override":
            return {"base": DtypeOverride, "subclass": DtypeOverrideSubclass,
                    "notimplemented": DtypeNotImplemented, "raise": DtypeRaises}[name]()
        bad = dict(none=None, false=False, integer=1, float=1.0, complex=1+2j,
                   string="float32", **{"dtype-string": "torch.float32"},
                   list=[torch.float32], tuple=(torch.float32,), dict={"dtype": torch.float32},
                   object=NoDtype(), **{"dtype-class": torch.dtype,
                   "int-instance-subclass": IntSubclass(1),
                   "float-instance-subclass": FloatSubclass(1),
                   "int-class-subclass": IntSubclass, "float-class-subclass": FloatSubclass})
        return bad[name]

    first, second = ("from_", "to") if recipe["function"] == "can_cast" else ("type1", "type2")
    if recipe["kind"] == "arity-keywords":
        a, b = torch.float32, torch.int64
        shape = recipe["shape"]
        args, kwargs = {
            "zero": ((), {}), "one": ((a,), {}), "three": ((a, b, a), {}),
            "first-only": ((), {first: a}), "second-only": ((), {second: b}),
            "duplicate-first": ((a, b), {first: a}),
            "duplicate-second": ((a, b), {second: b}),
            "unknown": ((), {"unknown": a}),
            "unknown-with-valid": ((a, b), {"unknown": a}),
            "wrong-first-name": ((), {"from" if first == "from_" else "dtype1": a, second: b}),
            "wrong-second-name": ((), {first: a, "dtype2" if second == "type2" else "target": b}),
            "none-kwargs": ((), {first: None, second: None}),
            "nonstring-key": ((), {0: a}),
        }[shape]
    else:
        a, b = resolve(recipe["left"]), resolve(recipe["right"])
        args, kwargs = {
            "positional": ((a, b), {}),
            "keywords": ((), {first: a, second: b}),
            "keywords-reversed": ((), {second: b, first: a}),
            "mixed": ((a,), {second: b}),
        }[recipe["form"]]
    actual_arguments = dict(args=[encoded(torch, value) for value in args],
        kwargs=[[encoded(torch, key), encoded(torch, value)] for key, value in kwargs.items()])

    class ObservingMode(TorchFunctionMode):
        def __init__(self, label, operation):
            self.label, self.operation = label, operation
        def __torch_function__(self, func, types, args=(), kwargs=None):
            event("mode:" + self.label, func, types, args, kwargs)
            if self.operation == "delegate":
                return func(*args, **(kwargs or {}))
            if self.operation == "notimplemented":
                return NotImplemented
            if self.operation == "raise":
                raise LookupError("dtype mode deliberate observation")
            return "handled:mode:" + self.label

    def invoke():
        mode = recipe.get("mode")
        if mode is None:
            return function(*args, **kwargs)
        if mode == "nested-delegate-return":
            with ObservingMode("outer", "return"):
                with ObservingMode("inner", "delegate"):
                    return function(*args, **kwargs)
        if mode == "nested-return-delegate":
            with ObservingMode("outer", "delegate"):
                with ObservingMode("inner", "return"):
                    return function(*args, **kwargs)
        if mode == "disabled":
            with ObservingMode("disabled", "return"):
                with torch._C.DisableTorchFunction():
                    return function(*args, **kwargs)
        with ObservingMode("single", mode):
            return function(*args, **kwargs)

    before = observe_call(torch, lambda: function(torch.float32, torch.int64))
    need(events == [], "plain pre-call did not enter any case mode or override")
    outcome = observe_call(torch, invoke)
    recorded_events = list(events)
    after = observe_call(torch, lambda: function(torch.float32, torch.int64))
    need(events == recorded_events and before == after,
         "all modes restored after success/error; actual ordinary call remains unchanged")
    return dict(recipe=recipe, arguments=actual_arguments, outcome=outcome,
                dispatch_events=recorded_events, plain_before=before, plain_after=after,
                actual_torch_executed=True, native_executed=False)


def validate_encoded(value):
    need(type(value) is dict and type(value.get("kind")) is str, "encoded actual value")
    kind = value["kind"]
    if kind == "dtype":
        need(set(value) == {"kind", "id", "name", "repr"}
             and type(value["id"]) is int and 0 <= value["id"] < 47
             and value["name"] == DTYPES[value["id"]][1]
             and value["repr"] == "torch." + value["name"], "complete public dtype value")
    elif kind == "builtin-type":
        need(set(value) == {"kind", "name", "id"}
             and (value["name"], value["id"]) in BUILTINS, "exact accepted builtin class identity")
    elif kind in ("none", "notimplemented"):
        need(set(value) == {"kind"}, "exact singleton encoding")
    elif kind in ("bool", "int", "str"):
        expected = {"bool": bool, "int": int, "str": str}[kind]
        need(set(value) == {"kind", "value"} and type(value["value"]) is expected,
             "exact actual scalar type without integer/bool coercion")
    elif kind == "float":
        need(set(value) == {"kind", "hex"} and type(value["hex"]) is str, "literal float hex")
    elif kind == "complex":
        need(set(value) == {"kind", "real", "imag"}
             and all(type(value[key]) is str for key in ("real", "imag")), "literal complex hex")
    elif kind in ("list", "tuple"):
        need(set(value) == {"kind", "values"} and type(value["values"]) is list, "complete actual sequence")
        for item in value["values"]:
            validate_encoded(item)
    elif kind == "dict":
        need(set(value) == {"kind", "values"} and type(value["values"]) is list, "complete ordered actual dict")
        for item in value["values"]:
            need(type(item) is list and len(item) == 2, "actual encoded dictionary entry")
            for part in item:
                validate_encoded(part)
    else:
        need(kind in ("type", "object") and set(value) == {"kind", "module", "name"}
             and all(type(value[key]) is str for key in ("module", "name")), "actual object/type descriptor")


def validate_outcome(value):
    need(type(value) is dict and value.get("kind") in ("returned", "raised"),
         "actual returned value or complete actual exception")
    if value["kind"] == "returned":
        need(set(value) == {"kind", "value"}, "complete returned encoded value")
        validate_encoded(value["value"])
    else:
        error = value["exception"]
        need(set(value) == {"kind", "exception"} and set(error) == {"module", "name", "message", "args"}
             and all(type(error[name]) is str for name in ("module", "name", "message"))
             and type(error["args"]) is list, "all literal exception fields without normalization")
        for item in error["args"]:
            validate_encoded(item)


def validate_rows(rows, census):
    expected = recipes()
    need(type(rows) is list and len(rows) == len(expected), "complete actual public-call population")
    need([row["recipe"] for row in rows] == expected, "every ordered full recipe preserved")
    need(set(census) == {"types", "construction", "public_names", "unique_dtype_objects"}
         and census["public_names"] == sorted(name for name, number in names())
         and census["unique_dtype_objects"] == 47 and len(census["types"]) == 47,
         "complete actual dtype census and aliases")
    for row, (number, primary, alias) in zip(census["types"], DTYPES):
        need(set(row) == {"id", "primary", "alias", "repr", "str", "type", "alias_is_primary",
                         "self_equal", "self_is", "primary_is_singleton", "properties", "methods"}
             and row["id"] == number and row["primary"] == primary and row["alias"] == alias
             and row["repr"] == row["str"] == "torch." + primary
             and row["type"] == {"module": "torch", "name": "dtype"}
             and row["alias_is_primary"] is True and row["self_equal"] is True
             and row["self_is"] is True and row["primary_is_singleton"] is True,
             "actual dtype singleton and exact primary name")
        need(set(row["properties"]) == {"is_floating_point", "is_complex", "is_signed", "itemsize", "abbr"}
             and set(row["methods"]) == {"__reduce__", "to_real", "to_complex"},
             "every declared dtype property and method actually observed")
        for outcome in list(row["properties"].values()) + list(row["methods"].values()):
            validate_outcome(outcome)
    need(set(census["construction"]) == {"empty", "int_argument", "dtype_argument", "subclass"},
         "actual dtype constructor and subtype observations")
    for outcome in census["construction"].values():
        validate_outcome(outcome)
    for row in rows:
        need(set(row) == {"recipe", "arguments", "outcome", "dispatch_events", "plain_before", "plain_after",
                         "actual_torch_executed", "native_executed"}
             and row["actual_torch_executed"] is True and row["native_executed"] is False,
             "exact actual public-call record fields")
        validate_outcome(row["outcome"])
        validate_outcome(row["plain_before"])
        validate_outcome(row["plain_after"])
        need(row["plain_before"] == row["plain_after"] and type(row["dispatch_events"]) is list,
             "actual mode restoration and unprojected dispatch events")
        need(set(row["arguments"]) == {"args", "kwargs"}, "complete actual call arguments")
        for item in row["arguments"]["args"]:
            validate_encoded(item)
        for key, value in row["arguments"]["kwargs"]:
            validate_encoded(key)
            validate_encoded(value)
        for event in row["dispatch_events"]:
            need(set(event) == {"handler", "function", "function_is_requested", "types", "args", "kwargs"}
                 and event["function"] == row["recipe"]["function"] and event["function_is_requested"] is True,
                 "actual __torch_function__ / mode receives the requested public function")
            for kind in event["types"]:
                need(set(kind) == {"module", "name"}
                     and all(type(kind[key]) is str for key in kind), "actual dispatch class order")
            for value in event["args"]:
                validate_encoded(value)
            for key, value in event["kwargs"]:
                need(type(key) is str, "actual dispatch keyword name")
                validate_encoded(value)
    return dict(cases=len(rows), groups=counts(expected), dtypes=47, names=57, builtins=4,
                complete_names_builtin_ordered_pairs_per_API=3721, argument_forms=4,
                complete_pair_calls=29768, expected_numeric_or_error_values_assumed=False)
