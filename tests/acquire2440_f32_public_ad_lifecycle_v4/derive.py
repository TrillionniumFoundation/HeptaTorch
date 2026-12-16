"""Six complete source inverses and actual callable bindings for the independent720 lifetime gate."""
import ast
import hashlib
import inspect
import json
import struct
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "3465e864084172a4b6bf92e4aa5611c91bbcbc251201be89140581b2f9be7ce4"
PARENTS = {
    "observer.py": {
        "parent_path": "tests/rankn_triangle_autograd_v1/observer.py",
        "parent_sha256": "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728",
        "parent_bytes": 4565,
        "derived_sha256": "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a",
        "derived_bytes": 5105,
        "changed_complete_definitions": [
            "Memory"
        ],
        "added_complete_definitions": []
    },
    "reference.py": {
        "parent_path": "tests/rankn_triangle_autograd_v1/reference.py",
        "parent_sha256": "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179",
        "parent_bytes": 13551,
        "derived_sha256": "e5eba8309d693cb30be9b66e86938e780cba8609547c30488e8864bcb7769067",
        "derived_bytes": 20213,
        "changed_complete_definitions": [
            "source_identities",
            "observe",
            "main"
        ],
        "added_complete_definitions": [
            "build_lifecycle_graph"
        ]
    },
    "reference_rows.py": {
        "parent_path": "tests/rankn_triangle_autograd_v1/reference_rows.py",
        "parent_sha256": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df",
        "parent_bytes": 14821,
        "derived_sha256": "a73a4bba938bf10e79580ae8edc5dae36064ed124b22cdeab5f978e0b160bd7f",
        "derived_bytes": 23893,
        "changed_complete_definitions": [
            "read"
        ],
        "added_complete_definitions": []
    },
    "collect.py": {
        "parent_path": "tests/nested_triangle_autograd_v1/collect.py",
        "parent_sha256": "0c59031792823f3fe389a85a04fb3c6b0dbc6699b31b8061065adcc6458dc35c",
        "parent_bytes": 6401,
        "derived_sha256": "89669a0cdaa188eb7784dfec6b9d1dc0495ff6bd2c59898c3d951ff504a20e01",
        "derived_bytes": 6357,
        "changed_complete_definitions": [
            "main"
        ],
        "added_complete_definitions": []
    },
    "reference_custody.py": {
        "parent_path": "tests/triangle_owned_training_v1/reference_custody.py",
        "parent_sha256": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
        "parent_bytes": 8251,
        "derived_sha256": "532f664f14ad7dce4b6cfc340352a213c7c3e278a14bfa417f9282ea1f81bdae",
        "derived_bytes": 10286,
        "changed_complete_definitions": [
            "main"
        ],
        "added_complete_definitions": []
    },
    "negative.py": {
        "parent_path": "tests/rankn_triangle_autograd_v1/negative.py",
        "parent_sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
        "parent_bytes": 4520,
        "derived_sha256": "a466978d1690d58ac24624a2b3cca3520e4fdff743519ad511123f35ff33dc07",
        "derived_bytes": 4521,
        "changed_complete_definitions": [
            "main"
        ],
        "added_complete_definitions": []
    }
}
CUSTODY_SPAN_SHA = "9efd25e71ba8325bb38324d8aced099bd1b6da215cb69bd4a50964cd77206913"


def need(value, reason):
    if not value:
        raise ValueError("F32 lifecycle whole-source admission: " + reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(raw):
    source = raw.decode()
    tree = ast.parse(source)
    compile(tree, "<full-lifecycle-source>", "exec", dont_inherit=True, optimize=0)
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique complete definition")
            result[node.name] = ast.get_source_segment(source, node)
    return result


def apply(name, original, row):
    need(name in PARENTS, "enumerated complete predecessor")
    parent = PARENTS[name]
    need(type(original) is bytes and len(original) == parent["parent_bytes"]
         and sha(original) == parent["parent_sha256"], "all frozen original source bytes")
    need({key: value for key, value in row.items() if key != "edits"} == parent,
         "entire independent source/target identities and allowed definition census")
    current = original
    for edit in row["edits"]:
        need(set(edit) == {"label", "before", "after", "count"}
             and type(edit["count"]) is int and edit["count"] > 0,
             "complete explicit reversible edit")
        before, after = edit["before"].encode(), edit["after"].encode()
        need(before and after and before != after and current.count(before) == edit["count"]
             and after not in current, "whole unique edit preimage: " + edit["label"])
        current = current.replace(before, after)
    need(len(current) == parent["derived_bytes"] and sha(current) == parent["derived_sha256"],
         "entire independently pinned resulting file")
    inverse = current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == edit["count"], "complete inverse occurrence count")
        inverse = inverse.replace(after, before)
    need(inverse == original, "all original source bytes recovered by complete inverse")
    old, new = definitions(original), definitions(current)
    allowed, added = set(parent["changed_complete_definitions"]), set(parent["added_complete_definitions"])
    need(set(new) == set(old) | added and not set(old).intersection(added)
         and {key for key in old if old[key] != new[key]} == allowed,
         "all complete original definitions outside explicit scope remain byte-identical")
    if name == "reference.py":
        need(new["main"].replace("FAIL_ACTUAL_PINNED_TORCH_F32_V2_LIFECYCLE720_REFERENCE",
                                "FAIL_ACTUAL_PINNED_TORCH_TRIANGLE_AUTOGRAD_REFERENCE") == old["main"],
             "entire original actual-reference main differs only in its explicit failure status literal")
    if name == "reference_rows.py":
        start = b'    need(report["actual_torch_executed"]'
        end = b'    counts=dict(success=0,error=0,backward_success=0,backward_error=0)'
        before = original[original.index(start):original.index(end)]
        after = current[current.index(start):current.index(end)]
        need(before == after, "complete original actual wheel, installed-member, source, process and artifact reader")
        first, last = b'    def state(value):', b'    def exception(value):'
        need(original[original.index(first):original.index(last)] ==
             current[current.index(first):current.index(last)],
             "whole original actual Tensor/Storage implementation and gradient snapshot validator")
    if name == "reference_custody.py":
        first = b'    before = read(evidence / "private-environment-before.json")'
        last = b'    bind(HERE / "reference_custody.py"'
        before = original[original.index(first):original.index(last)]
        after = current[current.index(first):current.index(last)]
        need(before == after and sha(before) == CUSTODY_SPAN_SHA,
             "entire original private installation, dependency, executable and wheel custody block")
    if name == "negative.py":
        need(allowed == {"main"} and not added
             and original.count(b"timeout=180, check=False") == 1
             and current.count(b"timeout=1800, check=False") == 1
             and current.replace(b"timeout=1800, check=False", b"timeout=180, check=False") == original,
             "whole original saved-gradient program recovered; only the bounded pure-host reader deadline changes")
    return current, dict(name=name, parent=parent["parent_path"],
        original=dict(bytes=len(original), sha256=sha(original)),
        current=dict(bytes=len(current), sha256=sha(current)),
        complete_original_source_inverse=True, edits=len(row["edits"]),
        unchanged_complete_definitions=sorted(set(old) - allowed),
        changed_complete_definitions=sorted(allowed), added_complete_definitions=sorted(added),
        actual_lifecycle_population_is_new=True, original906_numeric_pass_transferred=False,
        complete_private_custody_preserved=True, native_executed=False, torch_executed=False)


def derive_all():
    ledger_path = HERE / "source-edits.json"
    raw = ledger_path.read_bytes()
    need(sha(raw) == LEDGER_SHA, "entire pinned whole-source ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.f32-public-ad-v2.lifecycle-whole-source-edits.v1"
         and set(ledger["entries"]) == set(PARENTS)
         and ledger["scope"] == dict(new_fixed_cases=720, new_actual_backwards=4320,
             old906_numerical_qualification_transferred=False,
             original_private_custody_preserved=True, reference_simulator_used=False),
         "explicit complete new population and six predecessor source census")
    proofs = {}
    for name, parent in PARENTS.items():
        path, target = ROOT / parent["parent_path"], HERE / name
        original, actual = path.read_bytes(), target.read_bytes()
        derived, proof = apply(name, original, ledger["entries"][name])
        need(actual == derived and path.read_bytes() == original and target.read_bytes() == actual,
             "all original files remain unchanged and all current file bytes equal the full derivation")
        proofs[name] = proof
    need(ledger_path.read_bytes() == raw, "whole source ledger unchanged")
    return dict(status="PASS_F32_V2_LIFECYCLE720_COMPLETE_SOURCE_INVERSES",
        files=len(proofs), ledger_sha256=LEDGER_SHA, sources=proofs,
        complete_original_private_custody=True, complete_original_physical_decoder_predicates_retained=True,
        explicit_private_permission_and_rowless_parent_domains=True,
        native_executed=False, torch_executed=False, runtime_qualified=False)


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
