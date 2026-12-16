"""Whole original104 reference sources, current operand model and explicit pure-consumer identity."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = ROOT / "tests/typed_triangle_direct_layout_v1"
MODEL_DIR = ROOT / "tests/typed_triangle_direct_layout_ieee_v1"
FIXED = {
    "tests/typed_triangle_direct_layout_v1/cases.py": {
        "bytes": 8979,
        "sha256": "6e973d1cac73c06bd9197a783e58a8892107bf4efb72fe80f0d94f2e732324e4"
    },
    "tests/typed_triangle_direct_layout_v1/model.py": {
        "bytes": 22512,
        "sha256": "8314d7e71dba0b73cf5c93b740b5743602e5c945181daac71486b05e32287a28"
    },
    "tests/typed_triangle_direct_layout_v1/reference.py": {
        "bytes": 22509,
        "sha256": "7d44e0ac50993f37ff01de0b3f4616f53de83c1a71bd1417d38e2f5177d91a24"
    },
    "tests/typed_triangle_direct_layout_v1/reference_rows.py": {
        "bytes": 17700,
        "sha256": "2a5ca9896a605e3d081503477ab962e54d9d5e196a1fc7c4d31dfeb5dea26950"
    },
    "tests/typed_triangle_direct_layout_v1/reference_admission.py": {
        "bytes": 8185,
        "sha256": "7351ba128983125e7b34d8bb2e7c7546880d93be128eee3efc06aef54b6eb703"
    },
    "tests/typed_triangle_direct_layout_v1/collect.py": {
        "bytes": 6514,
        "sha256": "5436c708772ed5ec53f92cdb9fd7efe732d0dd035d4831b67b922d26916fb053"
    },
    "tests/typed_triangle_direct_layout_v1/reference_custody.py": {
        "bytes": 11166,
        "sha256": "f458e2c476427039785d93d60a3c18ea14fff1afe0e7f6d5918876776ecc4b88"
    },
    "tests/typed_triangle_direct_layout_v1/reference_check.py": {
        "bytes": 11528,
        "sha256": "4a85f688689d5c27c7b866304bb480c67bba1fc44443fe7b715e1ce85c329b58"
    },
    "tests/typed_triangle_direct_layout_v1/reference-edits.json": {
        "bytes": 48946,
        "sha256": "2a2eb4fd91203af04f74f2ce3409dfb07f50810bb762fa3cec8875f1ecfb57ec"
    },
    "tests/typed_triangle_direct_layout_v1/README.md": {
        "bytes": 4754,
        "sha256": "441b3c76ecc33dc256b33b6a250acfd95b8eee19c4182c3c9c6821cb3bf5028b"
    },
    "tests/typed_triangle_direct_layout_v1/reference-workflow-edits.json": {
        "bytes": 12919,
        "sha256": "624f9d92781baed5c0beb494babab1655ab9daa1c833265e28facc5f4a392f34"
    },
    ".github/workflows/hia-typed-triangle-direct-layout-reference.yml": {
        "bytes": 25891,
        "sha256": "475297e7cb404e30658ad328e64cdec6eff339f41708dfaf5682552a70a81d75"
    },
    "tests/typed_triangle_direct_layout_ieee_v1/model.py": {
        "bytes": 24005,
        "sha256": "d95c106559ba2bcfd192de9e7a9698515e97e59224934f24b40e06b1d6154657"
    },
    "tests/typed_triangle_direct_layout_ieee_v1/source-edits.json": {
        "bytes": 5031,
        "sha256": "437d5f542cfdaba3e41876859bda7aa61b6019a8b509130f029467ea0f18e890"
    },
    "tests/typed_triangle_direct_layout_ieee_v1/check.py": {
        "bytes": 9962,
        "sha256": "5514986bcde49201b60c0043ce9dc4a67db98de26120e7401374967ca16b4bd5"
    },
    "tests/typed_triangle60011_native_v1/predicates.py": {
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    },
    "tools/current_runtime/rankn_half_arithmetic_v1/added/rankn_half_arithmetic_inner_extent.hepta": {
        "bytes": 3552,
        "sha256": "d7b9d915b93ae02d5487927f3c2acb0c986efdf338dcc2c6528cf8869b54f770"
    }
}
LOCAL = ("reference_admission.py", "reference_rows.py", "collect.py",
         "reference_custody.py", "reference_check.py", "source-edits.json",
         "workflow-edits.json", "README.md")
WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-direct-ieee-reference.yml"


def fixed_module(path, label, expected):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete direct104 successor source pin: " + str(path))
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    if path.read_bytes() != raw:
        raise ValueError("complete imported source changed")
    return value


original = fixed_module(REFERENCE_DIR / "reference_admission.py",
    "direct104_ieee_complete_original_reference_admission",
    "7351ba128983125e7b34d8bb2e7c7546880d93be128eee3efc06aef54b6eb703")
predicates = fixed_module(ROOT / "tests/typed_triangle60011_native_v1/predicates.py",
    "direct104_ieee_complete_actual_CodeType",
    "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2")
need, canonical, sha = original.need, original.canonical, original.sha
identity, byte_identity = original.identity, original.byte_identity
load, Inputs, completed = original.load, original.Inputs, original.completed
ORIGINAL_PINS = dict(original.ORIGINAL_PINS)
ORIGINAL_PINS.update({path: fact["sha256"] for path, fact in FIXED.items()})


def producer_paths():
    paths = set(original.producer_paths())
    paths.update(ROOT / name for name in FIXED)
    paths.add(ROOT / "tools/current_runtime/direct104_reference_failure_diagnostic_v1/read.py")
    paths.update(HERE / name for name in LOCAL)
    paths.add(WORKFLOW)
    return tuple(sorted(paths, key=str))


def whole_source(row, source=None, target=None):
    source = (ROOT / row["source"]).read_bytes() if source is None else source
    target = (ROOT / row["target"]).read_bytes() if target is None else target
    need(byte_identity(source) == row["source_identity"] and byte_identity(target) == row["target_identity"],
         "both complete original and current consumer source identities")
    need(row["source"] in FIXED and FIXED[row["source"]] == row["source_identity"]
         and row["target"].startswith("tests/typed_triangle_direct_ieee_reference_v1/"),
         "one exact frozen original source and current explicit consumer")
    current, positions = source, []
    for part in row["edits"]:
        before, after, count = part["before"].encode(), part["after"].encode(), part["count"]
        need(type(count) is int and count > 0 and before and after and before != after
             and current.count(before) == count, "every full-source literal edit has its exact positive census")
        cursor = 0
        for _ in range(count):
            at = current.index(before, cursor)
            current = current[:at] + after + current[at+len(before):]
            positions.append((at,before,after))
            cursor = at + len(after)
    need(current == target, "the entire current consumer equals the explicit complete predecessor derivation")
    for at,before,after in reversed(positions):
        need(current[at:at+len(after)] == after, "exact whole inverse byte position")
        current = current[:at] + before + current[at+len(after):]
    need(current == source, "every original consumer byte and predicate recovered")
    for raw in (source,target):
        compile(ast.parse(raw), "<whole-direct104-reference-inverse>", "exec", dont_inherit=True, optimize=0)
    return dict(source=row["source"], target=row["target"], original=byte_identity(source),
                current=byte_identity(target), edits=len(row["edits"]), complete_forward=True,
                complete_original_source_inverse=True)


def sources():
    need(__debug__ and "torch" not in sys.modules, "unoptimized pure consumer admission")
    need({path.name for path in HERE.iterdir()} == set(LOCAL),
         "complete current consumer directory without missing or extra files")
    inputs = Inputs()
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = FIXED.get(relative)
        if expected is None and relative in ORIGINAL_PINS:
            expected = dict(sha256=ORIGINAL_PINS[relative])
        if relative == "tools/current_runtime/direct104_reference_failure_diagnostic_v1/read.py":
            expected = dict(sha256="2a9aea246a42f34f351bec023c2cf0056fa23169f638e46c4258e5e2fe9722f7")
        raw = inputs.read(path, expected)
        if path.suffix == ".py":
            compile(ast.parse(raw, filename=str(path)), str(path), "exec", dont_inherit=True, optimize=0)
    ledger = inputs.json(HERE / "source-edits.json")
    need(ledger["schema"] == "heptatorch.direct104-ieee-reference.complete-consumer-inverse.v1"
         and ledger["actual_producer"] == "tests/typed_triangle_direct_layout_v1/reference.py"
         and ledger["actual_producer_identity"] == FIXED[ledger["actual_producer"]]
         and ledger["actual_input_cases"] == "tests/typed_triangle_direct_layout_v1/cases.py"
         and ledger["actual_input_cases_identity"] == FIXED[ledger["actual_input_cases"]]
         and ledger["current_mathematical_model"] == "tests/typed_triangle_direct_layout_ieee_v1/model.py"
         and ledger["current_mathematical_model_identity"] == FIXED[ledger["current_mathematical_model"]]
         and ledger["frozen_actual_producer_and_all104_inputs_unchanged"]
         and ledger["all_original_private_reference_custody_predicates_preserved"]
         and ledger["all_original_observed_lifetime_and_physical_byte_predicates_preserved"]
         and ledger["original7200_budget_unchanged"] and ledger["host_deadline_seconds"] == 7200
         and not ledger["old_reference_failure_reclassified"]
         and not ledger["old_native_qualification_transferred"],
         "actual original public graph producer with an explicitly identified current pure mathematical consumer")
    rows = ledger["whole_source_inverses"]
    need(len(rows) == 3 and [Path(row["target"]).name for row in rows] ==
         ["reference_rows.py","collect.py","reference_custody.py"],
         "three complete reader/collector/custody predecessor inverses")
    proofs = [whole_source(row) for row in rows]
    whole_original = predicates.assert_actual_module(original)
    own_predicates = predicates.assert_actual_module(predicates)
    need(whole_original["source_sha256"] == FIXED["tests/typed_triangle_direct_layout_v1/reference_admission.py"]["sha256"],
         "every actual original private-process and Inputs method remains its full source CodeType")
    return dict(schema="heptatorch.direct104-ieee-reference.complete-source-admission.v1",
        whole_source_inverses=proofs, complete_original_admission_CodeTypes=whole_original,
        complete_actual_CodeType_implementation=own_predicates,
        frozen_actual_producer=ledger["actual_producer"],
        frozen_actual_producer_identity=ledger["actual_producer_identity"],
        frozen_actual_cases=ledger["actual_input_cases"],
        frozen_actual_cases_identity=ledger["actual_input_cases_identity"],
        current_model=ledger["current_mathematical_model"],
        current_model_identity=ledger["current_mathematical_model_identity"],
        complete_inputs=inputs.recheck(), native_executed=False, Torch_executed=False,
        old_failure_reclassified=False)


def actual(namespace):
    proof = sources()
    current = types.SimpleNamespace(**namespace)
    proof["actual_consumer_CodeTypes"] = predicates.assert_actual_module(current)
    proof["actual_admission_CodeTypes"] = predicates.assert_actual_module(types.SimpleNamespace(**globals()))
    # This is the JSON report ABI boundary; all fields are retained, including all CodeType constants.
    return json.loads(canonical(proof))


def recheck(proof, namespace):
    need(actual(namespace) == proof, "all original and current source bytes and actual full CodeTypes unchanged")
    return proof


def source_controls():
    before = sources()
    previous = fixed_module(REFERENCE_DIR / "reference_check.py",
        "direct104_ieee_complete_original104_source_controls",
        FIXED["tests/typed_triangle_direct_layout_v1/reference_check.py"]["sha256"])
    inherited = previous.check()
    current = fixed_module(MODEL_DIR / "check.py",
        "direct104_ieee_complete_corrected_model_controls",
        FIXED["tests/typed_triangle_direct_layout_ieee_v1/check.py"]["sha256"])
    model, reader, code, diagnostic, mathematical = current.check()
    need(inherited["status"] == "PASS_COMPLETE_DIRECT_LAYOUT104_REFERENCE_SOURCE_AND_MODEL_CONTROLS"
         and inherited["cases"] == 104 and inherited["whole_source_edits"] == 75
         and len(inherited["whole_source_inverses"]) == 7 and len(inherited["source_corruptions"]) == 28
         and inherited["exact_original192_probe_preserved"]
         and inherited["exact_original_four_refusal_inputs_preserved"]
         and inherited["all_inputs_unchanged"] and not inherited["native_executed"]
         and not inherited["actual_Torch_executed"],
         "the complete frozen seven-source/75-edit/28-negative reference admission remains unchanged")
    need(mathematical["status"] == "PASS_DIRECT104_COMPLETE_ACTUAL_OPERAND_MODEL_SOURCE"
         and mathematical["full_source_inverse"] and mathematical["exact_edits"] == 6
         and mathematical["changed_original_definitions"] == ["gradients"]
         and mathematical["added_definitions"] == ["accumulation_inner"]
         and mathematical["original_IEEE_and_all_actual_lifetime_predicates_unchanged"]
         and mathematical["actual_changed_CodeType_rejected"]
         and not mathematical["native_executed"] and not mathematical["Torch_executed"],
         "the whole frozen22512-byte model is retained behind the exact corrected real-operand mathematical inverse")
    need(sources() == before, "all complete reference sources remain unchanged after predecessor and current controls")
    return dict(schema="heptatorch.direct104-ieee-reference.complete-source-controls.v1",
        status="PASS_COMPLETE_DIRECT_IEEE104_REFERENCE_SOURCE_AND_MODEL_CONTROLS",
        complete_current_source_admission=before,
        complete_original104_source_controls=inherited,
        complete_current_operand_model_controls=mathematical,
        cases=104, backwards=832, phases=1664, native_sessions_required=16,
        actual_reference_required=True, actual_Torch_executed=False, native_executed=False,
        original_failed_reference_reclassified=False, native_qualified=False)
