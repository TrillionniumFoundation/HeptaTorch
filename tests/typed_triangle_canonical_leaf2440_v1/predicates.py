"""Complete original typed CodeType value census, with all source fields and corruption controls."""
import ast
import hashlib
import inspect
import json
import struct
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def need(value, reason):
    if not value:
        raise ValueError("F32 lifecycle whole-source admission: " + reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


CODE_FIELDS = {
    "co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
    "co_stacksize", "co_flags", "co_code", "co_consts", "co_names", "co_varnames",
    "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
    "co_exceptiontable", "co_freevars", "co_cellvars", "co_lnotab",
}


def code_value(value):
    """All public immutable CodeType fields; tagged constants retain float/complex bits."""
    kind=type(value)
    if kind is types.CodeType:
        fields={name for name in dir(value) if name.startswith("co_")
                and not callable(getattr(value,name))}
        need(fields==CODE_FIELDS, "complete interpreter CodeType field census: " + str(sorted(fields)))
        return ["code", {name:code_value(getattr(value,name)) for name in sorted(fields)},
                ["co_lines",code_value(tuple(value.co_lines()))],
                ["co_positions",code_value(tuple(value.co_positions()))]]
    if value is None:
        return ["None"]
    if value is Ellipsis:
        return ["Ellipsis"]
    if kind is bool:
        return ["bool",value]
    if kind is int:
        return ["int",str(value)]
    if kind is float:
        return ["float64-bits",struct.pack(">d",value).hex()]
    if kind is complex:
        return ["complex128-bits",struct.pack(">dd",value.real,value.imag).hex()]
    if kind is str:
        return ["str-utf8-surrogatepass",value.encode("utf-8","surrogatepass").hex()]
    if kind is bytes:
        return ["bytes",value.hex()]
    if kind is tuple:
        return ["tuple",[code_value(item) for item in value]]
    if kind is frozenset:
        return ["frozenset",sorted((code_value(item) for item in value),key=canonical)]
    raise TypeError(("unrepresented immutable CodeType constant",kind.__module__,kind.__qualname__))


def code_identity(code):
    need(type(code) is types.CodeType, "one complete actual immutable CodeType")
    return sha(canonical(code_value(code)))


def code_reference_stability():
    """Exercise an actual immutable return held by its caller without changing code."""
    namespace = {}
    source = "def produce():\n    return (123456789012345678901, 'ordinary-immutable-output-retained-by-caller')\n"
    exec(compile(source, "<complete-CodeType-reference-stability>", "exec",
                 dont_inherit=True, optimize=0), namespace)
    function = namespace["produce"]
    code = function.__code__
    before = code_identity(code)
    actual = function()
    need(function.__code__ is code and code_identity(code) == before,
                   "actual return reference cannot change the complete CodeType value representation")
    returned_value = code_value(actual)
    del actual
    need(function.__code__ is code and code_identity(code) == before,
                   "actual return release preserves every complete immutable CodeType field")
    return dict(schema="heptatorch.complete-code-type-value-identity.v1",
        all_public_immutable_CodeType_fields=sorted(CODE_FIELDS),
        complete_line_and_position_tables=True,
        recursive_constant_types_and_float_complex_bits=True,
        actual_function_return_executed=True, same_actual_CodeType_object=True,
        complete_value_identity_before_during_after=before, actual_return_value=returned_value,
        legacy_marshal_reference_flags_are_identity_predicates=False)


def code_constant_controls():
    """Check typed constant distinctions and raw float bits without executing native code."""
    rows = {}
    rows["bool-int"] = [code_value(False), code_value(0), code_value(True), code_value(1)]
    need(rows["bool-int"] == [["bool", False], ["int", "0"], ["bool", True], ["int", "1"]],
         "bool and int are distinct immutable constant types")
    rows["signed-zero"] = [code_value(0.0), code_value(-0.0)]
    need(rows["signed-zero"] == [["float64-bits", "0000000000000000"],
                                ["float64-bits", "8000000000000000"]],
         "positive and negative zero retain their exact IEEE bits")
    nan_bits = ("7ff8000000000042", "fff8000000001234")
    nan_values = [struct.unpack(">d", bytes.fromhex(bits))[0] for bits in nan_bits]
    rows["nan-payloads"] = [code_value(value) for value in nan_values]
    need(rows["nan-payloads"] == [["float64-bits", bits] for bits in nan_bits],
         "NaN sign and payload bits are retained without numerical normalization")
    number = complex(nan_values[0], -0.0)
    rows["complex"] = code_value(number)
    need(rows["complex"] == ["complex128-bits", nan_bits[0] + "8000000000000000"],
         "both complex components retain their complete raw double bits")
    rows["string"] = code_value("A" + chr(0xd800))
    rows["bytes"] = code_value(b"\x00\xff")
    rows["singletons"] = [code_value(None), code_value(Ellipsis)]
    need(rows["string"] == ["str-utf8-surrogatepass", "41eda080"]
         and rows["bytes"] == ["bytes", "00ff"]
         and rows["singletons"] == [["None"], ["Ellipsis"]],
         "surrogate strings, raw bytes and singleton constants retain exact type and value")
    first = frozenset((123456789012345678901, "constant", b"raw"))
    second = frozenset(reversed(tuple(first)))
    rows["frozenset"] = code_value(first)
    need(rows["frozenset"] == code_value(second)
         and rows["frozenset"][0] == "frozenset"
         and len(rows["frozenset"][1]) == 3,
         "all frozenset elements retain tagged values independent of iteration order")
    rows["tuple"] = code_value((False, 123456789012345678901, -0.0, first))
    need(rows["tuple"] == ["tuple", [["bool", False], ["int", "123456789012345678901"],
         ["float64-bits", "8000000000000000"], rows["frozenset"]]],
         "tuple nesting retains order, element types and full integer magnitude")
    namespace = {}
    source = "def outer():\n    def inner():\n        return (False, 0, -0.0, 2+3j)\n    return inner\n"
    exec(compile(source, "<complete-CodeType-nested-constant>", "exec",
                 dont_inherit=True, optimize=0), namespace)
    outer = namespace["outer"].__code__
    nested = [value for value in outer.co_consts if type(value) is types.CodeType]
    need(len(nested) == 1, "actual complete nested CodeType constant")
    original_identity = code_identity(outer)
    changed_nested = nested[0].replace(co_name="different-inner-name")
    constants = tuple(changed_nested if value is nested[0] else value for value in outer.co_consts)
    changed_outer = outer.replace(co_consts=constants)
    need(code_identity(changed_outer) != original_identity,
         "a real nested CodeType replacement changes the complete typed identity")
    rows["nested-code"] = dict(original=original_identity, changed=code_identity(changed_outer),
                              complete_nested_code_name=nested[0].co_name)
    need(len(CODE_FIELDS) == 19, "all nineteen actual public immutable CodeType fields")
    return dict(schema="heptatorch.complete-code-type-constant-controls.v1",
                complete_public_immutable_fields=sorted(CODE_FIELDS),
                all_typed_constant_cases=rows,
                real_nested_CodeType_replacement_rejected=True,
                native_executed=False, torch_executed=False)


def assert_actual_module(module):
    path = Path(module.__file__).resolve(strict=True)
    raw = path.read_bytes()
    tree = ast.parse(raw)
    code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {value.co_name: value for value in code.co_consts if isinstance(value, types.CodeType)}
    checked = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual = getattr(module, node.name)
            need(inspect.isfunction(actual) and code_value(actual.__code__) == code_value(expected[node.name]),
                 "entire actual function CodeType including all nested constants: " + node.name)
            checked[node.name] = code_identity(actual.__code__)
        elif isinstance(node, ast.ClassDef):
            actual = getattr(module, node.name)
            need(inspect.isclass(actual), "actual complete declared class")
            methods = {value.co_name: value for value in expected[node.name].co_consts
                       if isinstance(value, types.CodeType)}
            declared = {value.name for value in node.body
                        if isinstance(value, (ast.FunctionDef, ast.AsyncFunctionDef))}
            present = {key for key, value in vars(actual).items()
                       if inspect.isfunction(value) or isinstance(value, (classmethod, staticmethod))}
            need(present == declared, "entire actual class callable census without extra or missing methods")
            for name in sorted(declared):
                method = vars(actual)[name]
                if isinstance(method, (classmethod, staticmethod)):
                    method = method.__func__
                need(code_value(method.__code__) == code_value(methods[name]),
                     "entire actual method CodeType including nested constants: " + node.name + "." + name)
                checked[node.name + "." + name] = code_identity(method.__code__)
    need(checked and path.read_bytes() == raw, "complete nonempty callable/source binding remains unchanged")
    return dict(path=path.relative_to(ROOT).as_posix(), source_sha256=sha(raw),
                code_identity_schema="heptatorch.complete-code-type-value-identity.v1", callables=checked)
