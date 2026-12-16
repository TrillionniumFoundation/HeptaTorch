"""Exact original typed3104 collector with only its supervised host deadline extended."""
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = HERE.parent / "typed_triangle60011_v2"
BUDGET_SECONDS = 7200
FROZEN = {
    "tests/typed_triangle60011_v2/cases.py": {
        "bytes": 11459,
        "sha256": "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c"
    },
    "tests/typed_triangle60011_v2/model.py": {
        "bytes": 20306,
        "sha256": "569a9a43a1699252cb9e8bd09a4999db37dff3b3dcb4e148b8bfbb5ef29ff371"
    },
    "tests/typed_triangle60011_v2/reference.py": {
        "bytes": 20826,
        "sha256": "1e37a39725aba067175bbe7bc20936b3faf37eaee037acb145b1f05cdced53f9"
    },
    "tests/typed_triangle60011_v2/reference_rows.py": {
        "bytes": 17098,
        "sha256": "d778d99971c054cb4f45125881ded418cb0e48c6eba18dc2ca165e7fdeadd1e0"
    },
    "tests/typed_triangle60011_v2/reference_admission.py": {
        "bytes": 5638,
        "sha256": "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de"
    },
    "tests/typed_triangle60011_v2/collect.py": {
        "bytes": 6403,
        "sha256": "2a9f1e0d122bebaf354598894457ab1afceb745aa9b9e0017dfd43d22118eac2"
    },
    "tests/typed_triangle60011_v2/reference_custody.py": {
        "bytes": 10748,
        "sha256": "328c85fff080cd9d1114742c73b3f354416b2f55182e10e37fb7be44fed5261e"
    },
    "tests/typed_triangle60011_v2/reference_check.py": {
        "bytes": 9523,
        "sha256": "f1e9b2be7d156c644eca014d709e803d45a249222d1922a8321de80d7cdd753f"
    },
    "tests/typed_triangle60011_v2/reference-edits.json": {
        "bytes": 67775,
        "sha256": "21b098bb2ce607019f0563fee899f46ed1deddc50537432ed078641410669483"
    },
    "tests/typed_triangle60011_v2/original/cases3040.py": {
        "bytes": 9045,
        "sha256": "142f8d273b904fc1180fde8cdbd2bed855e85ae42d76ceda12d56f3a6770674a"
    },
    "tests/typed_triangle60011_v2/README.md": {
        "bytes": 4506,
        "sha256": "fd48860b8adfef74d8371e54dbcde303f31fb177a11ce1e5c42223f776a8e42c"
    },
    ".github/workflows/hia-typed-triangle-reference.yml": {
        "bytes": 17458,
        "sha256": "c711f426dfa0f9626fab17d93e82a0b20a6eb6f63946cec9d50f44627e9aadc1"
    },
    "reports/typed_triangle60011_v2/reference-source-review.json": {
        "bytes": 20341,
        "sha256": "c9e68627cd2e98e1ef2607536146be3ff40ff02fc1941a8b3c68f653f61ce611"
    }
}
OWN_FILES = ("admission.py", "collect.py", "verify.py", "check.py", "source-edits.json", "workflow-edits.json", "README.md")
WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-reference-budget.yml"
PREDICATES = ROOT / "tests/typed_triangle60011_native_v1/predicates.py"
PREDICATES_SHA = "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
_path = REFERENCE_DIR / "reference_admission.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != FROZEN[_path.relative_to(ROOT).as_posix()]["sha256"]:
    raise ValueError("whole frozen reference admission")
_spec = importlib.util.spec_from_file_location("typed3104_budget_frozen_reference_admission", _path)
reference = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), reference.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("frozen reference admission changed during import")
need, sha, canonical = reference.need, reference.sha, reference.canonical
identity, Inputs = reference.byte_identity, reference.Inputs
predicates = reference.load(PREDICATES, "typed3104_budget_complete_CodeType_values", PREDICATES_SHA)


def producer_paths():
    return sorted({*reference.producer_paths(), *(ROOT / name for name in FROZEN),
                   *(HERE / name for name in OWN_FILES), WORKFLOW, PREDICATES})


def source_inventory(inputs):
    result = {}
    for path in producer_paths():
        name = path.relative_to(ROOT).as_posix()
        expected = FROZEN.get(name)
        if path == PREDICATES:
            expected = dict(sha256=PREDICATES_SHA)
        raw = inputs.read(path, expected)
        result[name] = identity(raw)
    return result


def rederive(inputs, ledger=None):
    original_path = REFERENCE_DIR / "collect.py"
    original = inputs.read(original_path, FROZEN[original_path.relative_to(ROOT).as_posix()])
    actual_ledger = inputs.json(HERE / "source-edits.json")
    ledger = actual_ledger if ledger is None else ledger
    before = "        receipt = supervisor.execute(argv, execution, 3600, cwd=ROOT)"
    after = "        receipt = supervisor.execute(argv, execution, 7200, cwd=ROOT)"
    need(ledger["schema"] == "heptatorch.typed3104-reference-host-budget.source.v1"
         and ledger["original"] == identity(original)
         and ledger["edit"] == dict(before=before, after=after, count=1)
         and ledger["original_timeout_seconds"] == 3600
         and ledger["actual_timeout_seconds"] == BUDGET_SECONDS == 7200,
         "one exact supervised host deadline edit on the full original collector")
    need(original.count(before.encode()) == 1 and after.encode() not in original,
         "unique original complete supervisor invocation")
    derived = original.replace(before.encode(), after.encode(), 1)
    need(identity(derived) == ledger["derived"] and derived.count(after.encode()) == 1
         and derived.replace(after.encode(), before.encode(), 1) == original,
         "all complete original collector bytes and predicates recovered exactly")
    filename = str(original_path) + ":whole-collector-host-deadline7200"
    compiled = compile(derived, filename, "exec", dont_inherit=True, optimize=0)
    return derived, compiled, dict(original_path=str(original_path), original=identity(original),
        actual_derived=identity(derived), compile_filename=filename, explicit_whole_source_edits=1,
        complete_original_source_inverse=True, original_timeout_seconds=3600,
        actual_timeout_seconds=BUDGET_SECONDS, original_actual_reference_producer_unchanged=True)


def collector_census(module, derived, proof):
    filename = proof["compile_filename"]
    compiled = compile(derived, filename, "exec", dont_inherit=True, optimize=0)
    expected = {value.co_name:value for value in compiled.co_consts
                if type(value) is predicates.types.CodeType}
    declared = {node.name for node in ast.parse(derived).body if isinstance(node, ast.FunctionDef)}
    actual = {name for name,value in vars(module).items() if inspect.isfunction(value)}
    need(actual == declared == {"dump", "main"},
         "every actual complete original collector function with no replacement or extra callable")
    result = {}
    for name in sorted(declared):
        function = getattr(module, name)
        need(function.__globals__ is module.__dict__
             and predicates.code_value(function.__code__) == predicates.code_value(expected[name]),
             "all19 fields and recursively typed constants of actual derived collector: " + name)
        result[name] = predicates.code_identity(function.__code__)
    need(module.HERE == REFERENCE_DIR and module.ROOT == ROOT
         and Path(module.__file__) == REFERENCE_DIR / "collect.py"
         and Path(module.admission.__file__) == REFERENCE_DIR / "reference_admission.py",
         "original collector resolves every unchanged reference file in its frozen namespace")
    return dict(complete_module_code=predicates.code_identity(compiled), callables=result,
                code_fields=sorted(predicates.CODE_FIELDS), compile_filename=filename,
                original_locator=str(module.__file__), actual_source=identity(derived))


def prepare(inputs):
    derived, compiled, proof = rederive(inputs)
    path = REFERENCE_DIR / "collect.py"
    spec = importlib.util.spec_from_file_location("typed3104_complete_collector_host_budget7200", path)
    module = importlib.util.module_from_spec(spec)
    exec(compiled, module.__dict__)
    proof["actual_collector_code"] = collector_census(module, derived, proof)
    proof["actual_predicate_code"] = predicates.assert_actual_module(predicates)
    return module, derived, proof


def completed(receipt, execution, inputs):
    need(receipt["timeout_seconds"] == BUDGET_SECONDS == 7200,
         "the actual supervisor receipt uses the exact new7200-second deadline")
    return reference.completed(receipt, execution, inputs)
