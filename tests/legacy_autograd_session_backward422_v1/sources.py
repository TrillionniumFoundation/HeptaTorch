#!/usr/bin/env python3
"""Check the entire repaired legacy-session receiver and whole unchanged original backward422 source gate."""
import argparse
import ast
import contextlib
import hashlib
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_GUARD = "tests/canonical_leaf2483_backward422_v1/sources.py"
ORIGINAL_GUARD_PIN = dict(bytes=77889, sha256="dfab081bf3bf4ab69ae34761a43a81fbea3a7d4af697a4b1f3cecb9567fb5825")
ORIGINAL_WORKFLOW = ".github/workflows/hia-canonical-leaf2483-backward422.yml"
WORKFLOW = ".github/workflows/hia-legacy-autograd-session-backward422.yml"
CORE = "tools/current_runtime/legacy_autograd_session_v1/"
CURRENT = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
PARENT = dict(bytes=7734059, sha256="43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284")
ORIGINAL_NATIVE = dict(bytes=9396224, sha256="acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd")
ADDITIONAL_PINS = {
    "tests/canonical_leaf2483_backward422_v1/README.md": {
        "bytes": 12142,
        "sha256": "ba4078c87e1a3d30d08321039f052c69ea3edef61856057d40720ea0c258b052"
    },
    "tests/canonical_leaf2483_backward422_v1/binding.py": {
        "bytes": 7838,
        "sha256": "03808870f860a96f1491151376f0762d1d009784f49611aafb5dc6d19eebf509"
    },
    "tests/canonical_leaf2483_backward422_v1/download-source.json": {
        "bytes": 3937,
        "sha256": "3cd2f829a97b73f1e19f696ab0d89c4302d72edd8644abe26258aaebba0310dd"
    },
    "tests/canonical_leaf2483_backward422_v1/family94-inputs.json": {
        "bytes": 7252,
        "sha256": "637f76ae080f26004c9cabc46a0d464a52c2e034e4a60ed174e03f074ab52129"
    },
    "tests/canonical_leaf2483_backward422_v1/family94.py": {
        "bytes": 19581,
        "sha256": "3bf4a0cba7e5d74e99ec3918cf4b708c7ee02b63ffbdd9ac01a82e46371ae9ff"
    },
    "tests/canonical_leaf2483_backward422_v1/finite284-inputs.json": {
        "bytes": 4934,
        "sha256": "f9210404897e7086eaf611cdb4786179a765b08d0f53bbe5dd36cac7fe1e7ac4"
    },
    "tests/canonical_leaf2483_backward422_v1/finite284.py": {
        "bytes": 9912,
        "sha256": "dee5840b7becd586a03f851fedaccf78b7cc7e45a13920a511ad975243870336"
    },
    "tests/canonical_leaf2483_backward422_v1/native44-inputs.json": {
        "bytes": 15340,
        "sha256": "6a5f8aaf49652bc4d7d820b398323487f9d62dbd3a9ef4dd2afa4e243d72f166"
    },
    "tests/canonical_leaf2483_backward422_v1/native44.py": {
        "bytes": 8200,
        "sha256": "9a3e74aa8f4c51e3074788a7041009652973c4b72d2300aac369da47f6494358"
    },
    "tests/canonical_leaf2483_backward422_v1/native44_replay.py": {
        "bytes": 11645,
        "sha256": "78225c16919f174f904d1ccadcb6295785adcbb02daa1274ec699270b6134184"
    },
    "tests/canonical_leaf2483_backward422_v1/prepare.py": {
        "bytes": 18466,
        "sha256": "260e3dc7692f3ca170e48053ebd10b106d7d0af671c7abfd7a92ffda8c8ee9a8"
    },
    "tests/canonical_leaf2483_backward422_v1/qualify.py": {
        "bytes": 17612,
        "sha256": "01f5da33dae4670d018c8054ff8ee3dd93701e05dd2cf937cfad5d09ae6b8e3f"
    },
    "tests/canonical_leaf2483_backward422_v1/reference-origin.json": {
        "bytes": 459565,
        "sha256": "68fadeeb80a3a42e9f3d2fcf68789dcf25c1cc0cceb5e7d8f3d7ecff5f89394c"
    },
    "tests/canonical_leaf2483_backward422_v1/source-edits.json": {
        "bytes": 133042,
        "sha256": "6d101d2b1f65a63d57547e23505ae092ad4ff7279e097f629b13edf84b786e63"
    },
    "tests/canonical_leaf2483_backward422_v1/sources.py": {
        "bytes": 77889,
        "sha256": "dfab081bf3bf4ab69ae34761a43a81fbea3a7d4af697a4b1f3cecb9567fb5825"
    },
    "tests/canonical_leaf2483_backward422_v1/workflow-edits.json": {
        "bytes": 269202,
        "sha256": "8958c927b25356a660ed60a46f4eec6057e3a49229a3620fe14997fb8a2f3c61"
    },
    ".github/workflows/hia-canonical-leaf2483-backward422.yml": {
        "bytes": 69634,
        "sha256": "875c1b21e80073d7f121bc85a9934655d33c18b41441c912d03159d9ac0b6463"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "reports/legacy_autograd_session_v1/original2483.hepta": {
        "bytes": 7734059,
        "sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
    },
    "reports/legacy_autograd_session_v1/candidate2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/README.md": {
        "bytes": 9142,
        "sha256": "71d000aa287b549fcbeec858f66674180ff11e9584f36b9073fa6651e079b1e3"
    },
    "tools/current_runtime/legacy_autograd_session_v1/contract.json": {
        "bytes": 11936,
        "sha256": "b7e41f65eacbfa99f686c19ba097df7f04ca5b2d594b9679312984a61951de3c"
    },
    "reports/legacy_autograd_session_v1/author-source-review.json": {
        "bytes": 26228,
        "sha256": "e4eb60376341e78d90ac44d4a4b935cfe9b7e33675389eea2c5397623d129817"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    }
}
REQUIRED_PYTHON = frozenset([
    "tools/current_runtime/legacy_autograd_session_v1/build.py",
    "tests/legacy_autograd_session_backward422_v1/native_binding.py",
    "tests/legacy_autograd_session_backward422_v1/binding.py",
    "tests/legacy_autograd_session_backward422_v1/finite284.py",
    "tests/legacy_autograd_session_backward422_v1/family94.py",
    "tests/legacy_autograd_session_backward422_v1/native44.py",
    "tests/legacy_autograd_session_backward422_v1/native44_replay.py",
    "tests/legacy_autograd_session_backward422_v1/prepare.py",
    "tests/legacy_autograd_session_backward422_v1/qualify.py",
    "tests/legacy_autograd_session_backward422_v1/sources.py"
])
RECEIVED_FILES = frozenset([
    "tools/current_runtime/legacy_autograd_session_v1/build.py",
    "tests/legacy_autograd_session_backward422_v1/native_binding.py",
    "tests/legacy_autograd_session_backward422_v1/binding.py",
    "tests/legacy_autograd_session_backward422_v1/finite284-inputs.json",
    "tests/legacy_autograd_session_backward422_v1/family94-inputs.json",
    "tests/legacy_autograd_session_backward422_v1/native44-inputs.json",
    "tests/legacy_autograd_session_backward422_v1/finite284.py",
    "tests/legacy_autograd_session_backward422_v1/family94.py",
    "tests/legacy_autograd_session_backward422_v1/native44.py",
    "tests/legacy_autograd_session_backward422_v1/native44_replay.py",
    "tests/legacy_autograd_session_backward422_v1/prepare.py",
    "tests/legacy_autograd_session_backward422_v1/qualify.py",
    "tests/legacy_autograd_session_backward422_v1/download-source.json",
    "tests/legacy_autograd_session_backward422_v1/reference-origin.json"
])
NEW_SUPPORT_FILES = frozenset([
    "tests/legacy_autograd_session_backward422_v1/sources.py",
    "tests/legacy_autograd_session_backward422_v1/README.md"
])

def need(ok, message):
    if not ok:
        raise AssertionError("complete canonical2483 backward422 sources: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load(path, raw):
    path = Path(path).resolve(strict=True)
    name = "canonical422_source_" + hashlib.sha256(str(path).encode()).hexdigest()[:20]
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


original_raw = (ROOT / ORIGINAL_GUARD).read_bytes()
need(identity(original_raw) == ORIGINAL_GUARD_PIN, "whole immutable original backward422 source checker")
ORIGINAL = load(ROOT / ORIGINAL_GUARD, original_raw)
need((ROOT / ORIGINAL_GUARD).read_bytes() == original_raw, "original checker unchanged through import")
SUPPORT_PINS = dict(ORIGINAL.SUPPORT_PINS, **ADDITIONAL_PINS)
transform = ORIGINAL.transform
code_record = ORIGINAL.code_record
live_code = ORIGINAL.live_code
steps = ORIGINAL.steps


def definition(raw, qualified):
    names = qualified.split(".")
    need(all(name.isidentifier() for name in names), "complete qualified lexical definition")
    nodes = ast.parse(raw).body
    selected = None
    for index, name in enumerate(names):
        matches = []
        def visit(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name == name:
                    matches.append(node)
                return
            for child in ast.iter_child_nodes(node):
                visit(child)
        for node in nodes:
            visit(node)
        need(len(matches) == 1, "one entire declared source definition: " + qualified)
        selected = matches[0]
        if index + 1 < len(names):
            nodes = selected.body
    return b"".join(raw.splitlines(keepends=True)[selected.lineno - 1:selected.end_lineno])


def whole(original, current, item):
    need(identity(original) == item["original"] and identity(current) == item["derived"],
         "both complete source identities")
    emitted, positions = transform(original, item["edits"])
    need(emitted == current and positions == item["positions"],
         "all and only the declared whole-source edits at their original sequential positions")
    protected = {}
    for name, pin in item["protected_definitions"].items():
        before, after = definition(original, name), definition(current, name)
        need(before == after and identity(before) == pin,
             "complete original function or class retained: " + name)
        protected[name] = pin
    return dict(original=item["original"], current=item["derived"],
                edits=len(item["edits"]), positions=len(positions),
                whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
                protected_complete_definitions=protected)


def source_admission_repair(read, ledger):
    path = "tests/legacy_autograd_session_backward422_v1/sources.py"
    item = ledger["source_admission_repair"]
    prior = item["original_source"].encode()
    current = read(ROOT / path)
    expected = dict(bytes=30527, sha256="a2aa46764fcfcba92f2a627dca4b499b6b2d59e2423fec71299bf2cb4701cb68")
    need(item["path"] == item["current_path"] == path and item["original"] == expected
         and identity(prior) == expected
         and item["original_git_blob"] == "4a2ed746a9844f494ae84c6b519f6faa683090a6",
         "complete exact source-admission parent from the failed run")
    inverse = whole(prior, current, item)
    need(definition(current, "whole") == ORIGINAL.definition(original_raw, "whole")
         and ORIGINAL.definition is ORIGINAL.whole.__globals__["definition"]
         and definition is whole.__globals__["definition"] and definition is not ORIGINAL.definition,
         "whole original inverse validator has a local lexical resolver without changing the parent module")
    rows = [
        ("direct", "main.execute", b"def main():\n    def execute():\n        return 7\n",
         b"    def execute():\n        return 7\n"),
        ("try_body", "main.execute",
         b"def main():\n    try:\n        def execute():\n            return 7\n    except Exception:\n        pass\n",
         b"        def execute():\n            return 7\n"),
        ("except_body", "main.execute",
         b"def main():\n    try:\n        pass\n    except Exception:\n        def execute():\n            return 7\n",
         b"        def execute():\n            return 7\n"),
        ("finally_body", "main.execute",
         b"def main():\n    try:\n        pass\n    finally:\n        def execute():\n            return 7\n",
         b"        def execute():\n            return 7\n"),
        ("nested_controls", "main.execute",
         b"def main():\n    if True:\n        for value in values:\n            with resource:\n                def execute():\n                    return 7\n",
         b"                def execute():\n                    return 7\n"),
        ("match_case", "main.execute",
         b"def main():\n    match value:\n        case 1:\n            def execute():\n                return 7\n",
         b"            def execute():\n                return 7\n"),
        ("async_function", "main.execute",
         b"def main():\n    async def execute():\n        return 7\n",
         b"    async def execute():\n        return 7\n"),
        ("qualified_class_method", "main.Holder.execute",
         b"def main():\n    class Holder:\n        def execute(self):\n            return 7\n",
         b"        def execute(self):\n            return 7\n"),
        ("other_scope_excluded", "main.execute",
         b"def main():\n    def other():\n        def execute():\n            return 8\n    def execute():\n        return 7\n",
         b"    def execute():\n        return 7\n"),
        ("missing", "main.execute", b"def main():\n    pass\n", None),
        ("ambiguous_control_branches", "main.execute",
         b"def main():\n    if condition:\n        def execute():\n            return 7\n    else:\n        def execute():\n            return 8\n", None),
        ("function_scope_boundary", "main.execute",
         b"def main():\n    def other():\n        def execute():\n            return 7\n", None),
        ("class_scope_boundary", "main.execute",
         b"def main():\n    class Holder:\n        def execute(self):\n            return 7\n", None),
    ]
    controls = {}
    for name, qualified, raw, expected_body in rows:
        if expected_body is None:
            try:
                definition(raw, qualified)
            except AssertionError:
                rejected = True
            else:
                rejected = False
            need(rejected, "missing or ambiguous lexical source definition rejected: " + name)
        else:
            need(definition(raw, qualified) == expected_body,
                 "complete exact source body across control containers: " + name)
        controls[name] = dict(source=identity(raw), qualified=qualified,
            rejected=expected_body is None,
            complete_body=None if expected_body is None else identity(expected_body))
    need(len(controls) == 13 and sum(row["rejected"] for row in controls.values()) == 4,
         "complete lexical source-control population")
    return dict(schema="heptatorch.legacy-session2487.backward422.source-admission-repair.v1",
        original_failed_run=49951763808, original_failed_job=153965142542,
        original_run_conclusion="failure", original_failure_reclassified=False,
        whole_source_inverse=inverse, whole_original_inverse_function_retained=True,
        original_checker_module_unchanged=True, complete_ordinary_source_controls=controls,
        source_controls=13, source_controls_rejected=4,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False)


def workflow(read, expected_pins):
    ledger = json.loads(read(HERE / "workflow-edits.json"))
    need(ledger["schema"] == "heptatorch.legacy-session2487.backward422.workflow-source-inverse.v1"
         and ledger["path"] == ORIGINAL_WORKFLOW and ledger["current_path"] == WORKFLOW,
         "complete original backward422 workflow and independent repaired receiver")
    original = read(ROOT / ORIGINAL_WORKFLOW, ledger["original"])
    current = read(ROOT / WORKFLOW, ledger["derived"])
    emitted, positions = transform(original, ledger["edits"])
    need(emitted == current and positions == ledger["positions"],
         "entire workflow forward, sequential occurrence inverse and global inverse")
    old_steps = steps(original)
    remapped = steps(original.replace(b"hia-canonical-leaf2483-backward422",
                                     b"hia-legacy-autograd-session-backward422"))
    current_steps = steps(current)
    need(len(old_steps) == 17 and len(current_steps) == 20
         and current.count(b"timeout-minutes: 360") == 1,
         "all original stages and three additive source/cold stages retain the six-hour job")
    preserved = {}
    for name, fact in ledger["complete_preserved_steps"].items():
        need(name in remapped and name in current_steps
             and remapped[name] == current_steps[name] and identity(current_steps[name]) == fact,
             "entire original source/cold/publication stage: " + name)
        preserved[name] = fact
    need(set(preserved) == {
        "Check out every complete original and current backward source",
        "Bind every complete original and current backward422 source before construction",
        "Check out the pinned HIA compiler source",
        "Rebuild the pinned compiler and both required native linkers",
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
        "Build the canonical-leaf2483 candidate twice with the original native deadlines",
        "Admit every full canonical-leaf2483 source and both cold images without numerical qualification",
        "Upload complete source build reference and replay evidence",
        "Retry a failed evidence upload once"},
        "all nine original complete setup/source/cold/upload stages are preserved")
    pairs = re.findall(r"^\s*([0-9a-f]{64}) ([^\s]+)\s*$", current.decode(), re.M)
    actual_pins = {path: digest for digest, path in pairs}
    need(len(actual_pins) == len(pairs) == len(expected_pins)
         and actual_pins == {path: fact["sha256"] for path, fact in expected_pins.items()}
         and ledger["new_complete_source_pins"] == actual_pins,
         "one whole literal pin per original, repair, receiving source and complete source ledger")
    checkout = current_steps["Check out every complete original and current backward source"].decode()
    sparse = checkout.split("          sparse-checkout: |\n", 1)[1]
    roots = [line.strip() for line in sparse.splitlines() if line.startswith("            ") and line.strip()]
    admission = current_steps["Bind every complete additive legacy-session source and all source inverses"].decode()
    need(admission.count("git sparse-checkout add reports/legacy_autograd_session_v1") == 1,
         "the additive source step checks out every complete repaired-source and evidence input")
    roots.append("reports/legacy_autograd_session_v1")
    archive = current_steps["Preserve complete original inputs actual streams all physical records and partial failures"].decode()
    retained = re.findall(r"--include workspace/([^\s]+)", archive)
    required_paths = set(expected_pins) | {WORKFLOW, (HERE / "workflow-edits.json").relative_to(ROOT).as_posix()}
    covered = lambda path, locations: any(path == root or path.startswith(root + "/") for root in locations)
    need(all(covered(path, roots) and covered(path, retained) for path in required_paths)
         and "for part in ancestry2483 application legacy-application toolchain linker32 linker16 prepared evidence;" in archive,
         "all old and repaired applications, inputs, workflow and full inverses are retained")
    need(ledger["all_original_backward_numerical_Owner_version_error_resource_and_reference_gates_retained"] is True
         and ledger["original_child_timeout_seconds"] == 1800 and ledger["original_family_workers"] == 2
         and ledger["ancestry_source_timeout_seconds"] == 7200
         and ledger["original_candidate_stage_deadlines_seconds"] == [600, 600, 7200, 7200]
         and ledger["repaired_candidate_stage_deadlines_seconds"] == [600, 600, 7200, 7200]
         and ledger["original_cold_images"] == ledger["repaired_cold_images"] == 2
         and ledger["complete_native_tool_processes"] == 180
         and ledger["job_timeout_minutes"] == 360
         and ledger["original_failed_run"] == 49930625347
         and ledger["original_failure_reclassified"] is False
         and ledger["old_numerical_qualification_transferred"] is False,
         "all original populations and resource boundaries remain required on the repaired image")
    need(current.count(b"--timeout 1800") == 3 and current.count(b"--workers 2") == 1
         and current.count(b'tests/legacy_autograd_session_backward422_v1/finite284.py --application') == 1
         and current.count(b'tests/legacy_autograd_session_backward422_v1/family94.py --application') == 1
         and current.count(b'tests/legacy_autograd_session_backward422_v1/native44.py --application') == 1
         and b'--reference-root "$root/prepared/references/fresh30"' in current
         and b'--reference-root "$root/prepared/references"' in current
         and b'--finite284 "$root/evidence/finite284"' in current
         and b'--family94 "$root/evidence/family94"' in current
         and b'--native44 "$root/evidence/native44"' in current
         and b'--case ' not in current
         and current.count(b"continue-on-error: true") == 2,
         "the complete three original populations and final pure reader execute with unchanged CLI budgets")
    return dict(original=ledger["original"], current=ledger["derived"],
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        edits=len(ledger["edits"]), positions=len(positions), original_steps=17, current_steps=20,
        complete_preserved_steps=preserved, complete_literal_pins=len(actual_pins),
        checkout_and_archive_paths=len(required_paths), original_cold_images=2, repaired_cold_images=2,
        complete_native_tool_processes=180, original_child_timeout_seconds=1800, original_family_workers=2,
        ancestry_source_timeout_seconds=7200, candidate_stage_deadlines_seconds=[600, 600, 7200, 7200],
        job_timeout_minutes=360, historical_qualification_transferred=False)


def check(inputs=None):
    need(__debug__ and not sys.flags.optimize, "complete unoptimized original and current source predicates")
    need((ROOT / ORIGINAL_GUARD).read_bytes() == original_raw,
         "whole original checker is unchanged before the complete original source gate")
    original_proof = ORIGINAL.check(inputs)
    need(original_proof["status"] == "PASS_COMPLETE_CANONICAL2483_BACKWARD422_RECEIVING_SOURCES_ONLY"
         and original_proof["complete_python_sources"] == 8
         and original_proof["complete_receiving_inverse_count"] == 7
         and original_proof["original_primary_cases"] == 422
         and original_proof["expected_actual_native_sessions"] == 424
         and original_proof["original_source_files"] == 79
         and original_proof["historical_reference_files"] == 23
         and original_proof["all19_CodeType_fields_checked"] is True
         and original_proof["old_numerical_qualification_transferred"] is False
         and original_proof["original_isolation_and_refusal_expectations_unchanged"] is True,
         "the whole immutable original backward422 checker and all original source gates run first")
    records, blobs = {}, {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_relative_to(ROOT) and not path.is_symlink(), "complete ordinary repository source")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "whole regular source")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable complete source read")
        fact = identity(raw)
        if isinstance(expected, str):
            expected = dict(sha256=expected)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "entire fixed source identity: " + str(path.relative_to(ROOT)))
        relative = path.relative_to(ROOT).as_posix()
        need(records.setdefault(relative, fact) == fact, "whole repeated source identity unchanged")
        blobs[relative] = raw
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    for path, fact in SUPPORT_PINS.items():
        read(ROOT / path, fact)
    need(set(original_proof["files"]) <= set(SUPPORT_PINS)
         and all(SUPPORT_PINS[path] == fact for path, fact in original_proof["files"].items()),
         "every complete original checker input is separately retained by the new source closure")
    ledger_raw = read(HERE / "source-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.legacy-session2487.backward422.receiving-source-inverses.v1"
         and set(ledger["files"]) == RECEIVED_FILES and len(RECEIVED_FILES) == 14
         and set(ledger["required_python"]) == REQUIRED_PYTHON and len(REQUIRED_PYTHON) == 10
         and set(ledger["support"]) == NEW_SUPPORT_FILES
         and ledger["complete_existing_source_pins"] == SUPPORT_PINS
         and ledger["original_failed_run"] == 49930625347
         and ledger["original_failure_reclassified"] is False
         and ledger["old_numerical_qualification_transferred"] is False,
         "complete independent receiver, unchanged original failure and fourteen full source inverses")
    need({path.relative_to(ROOT).as_posix() for path in HERE.glob("*.py")}
         == REQUIRED_PYTHON - {CORE + "build.py"}, "complete exact receiving Python census")
    inverses = {}
    for path, item in ledger["files"].items():
        old = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        need(item["current_path"] == path and item["original_source"].encode() == old,
             "whole immutable parent source is retained explicitly in every inverse")
        inverses[path] = whole(old, current, item)
    for path, pin in ledger["support"].items():
        read(ROOT / path, pin)
    admission_repair = source_admission_repair(read, ledger)
    modules, callables = {}, {}
    for path in sorted(REQUIRED_PYTHON):
        raw = read(ROOT / path)
        module = load(ROOT / path, raw)
        modules[path] = module
        callables[path] = live_code(module, raw, ROOT / path)
    local = lambda name: modules[(HERE / name).relative_to(ROOT).as_posix()]
    binding, native_binding, prepare = local("binding.py"), local("native_binding.py"), local("prepare.py")
    builder = modules[CORE + "build.py"]
    need(binding.SOURCE == native_binding.CURRENT == builder.CURRENT == CURRENT
         and binding.ORIGINAL_NATIVE == native_binding.ORIGINAL_NATIVE == ORIGINAL_NATIVE
         and native_binding.ORIGINAL_CANONICAL == builder.PARENT == PARENT
         and native_binding.FUNCTIONS == 2487
         and native_binding.PROFILE == builder.PROFILE == "legacy-autograd-session2487-v1"
         and native_binding.PREFIX == builder.PREFIX == "hialegacysession"
         and binding.CANONICAL_PIN == identity(read(ROOT / binding.CANONICAL))
         and native_binding.PINS[native_binding.CANONICAL_BINDING] == SUPPORT_PINS[native_binding.CANONICAL_BINDING]
         and binding.PHYSICAL_PIN == SUPPORT_PINS[binding.PHYSICAL]
         and binding.NATIVE_IDENTITY_BINDING == "complete-original-and-repaired-two-cold-admission"
         and "NATIVE" not in binding.__dict__,
         "current source and literal original provenance with an explicitly evidence-bound new ELF identity")
    for module in (native_binding, builder):
        for path, pin in module.PINS.items():
            need(identity(read(ROOT / path, pin)) == pin, "every complete builder/admission module pin")
    constructor_path = ROOT / (CORE + "compose.py")
    constructor = load(constructor_path, read(constructor_path))
    parent = read(ROOT / "reports/legacy_autograd_session_v1/original2483.hepta", PARENT)
    candidate, core_proof = constructor.compose(parent)
    need(candidate == read(ROOT / "reports/legacy_autograd_session_v1/candidate2487.hepta", CURRENT)
         and core_proof["functions"] == 2487 and core_proof["unchanged_function_count"] == 2480
         and core_proof["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY"
         and core_proof["full_forward"] and core_proof["full_position_inverse"] and core_proof["full_global_inverse"]
         and core_proof["new_version_and_explicit_mixed_routes_excluded"] is True
         and core_proof["old_tests_or_expected_errors_changed"] is False
         and core_proof["original_failure_reclassified"] is False,
         "whole actual HIA source constructor and all four complete source inverses")
    for path, pin in core_proof["complete_support_sources"].items():
        read(ROOT / path, pin)
    partitioner = native_binding.partitioner
    rng = read(ROOT / native_binding.ANCESTRY_PATHS["rng"])
    owners = read(ROOT / native_binding.ANCESTRY_PATHS["owners"])
    units = partitioner.partition(candidate, rng, owners, native_binding.PREFIX)
    need(len(units) == 44, "the repaired source still uses all forty-four original-budget compilation units")
    partition_proof = {name: identity(raw) for name, raw in units}
    for name, raw in units:
        parsed = partitioner.build.parse_source(raw, unit=True)
        need(parsed["definitions"], "each complete partition has real source definitions")
    originals, references, locks = prepare.inventories()
    old_prepare_path = ROOT / "tests/canonical_leaf2483_backward422_v1/prepare.py"
    old_prepare = load(old_prepare_path, read(old_prepare_path))
    old_originals, old_references, _ = old_prepare.inventories()
    need(originals == old_originals and references == old_references
         and len(originals) == 79 and len(references) == 23
         and ledger["original_input_files"] == originals
         and ledger["historical_actual_reference_files"] == references,
         "every original numerical source and all twenty-three whole historical actual reference files")
    lock_proofs = {}
    for name in prepare.LOCKS:
        path = HERE / (name + "-inputs.json")
        previous_path = ROOT / "tests/canonical_leaf2483_backward422_v1" / path.name
        previous, current = json.loads(read(previous_path)), json.loads(read(path))
        unchanged = set(previous) - {"schema", "source_sha256", "native_sha256", "qualification_sources"}
        expected = dict(previous["qualification_sources"])
        for relative in (binding.CANONICAL, (HERE / "binding.py").relative_to(ROOT).as_posix()):
            expected[relative] = identity(read(ROOT / relative))
        need(set(current) == set(previous) | {"native_identity_binding", "original_native_identity"}
             and all(current[key] == previous[key] for key in unchanged)
             and current["schema"] == previous["schema"].replace("canonical2483", "legacy-session2487")
             and current["source_sha256"] == CURRENT["sha256"] and current["native_sha256"] is None
             and current["native_identity_binding"] == binding.NATIVE_IDENTITY_BINDING
             and current["original_native_identity"] == ORIGINAL_NATIVE
             and current["qualification_sources"] == expected,
             "only explicit image binding metadata changes in the complete original input locks")
        lock_proofs[name] = dict(original=identity(read(previous_path)), current=identity(read(path)),
            complete_unchanged_fields=sorted(unchanged),
            original_source_files=len(current["original_sources"]),
            original_actual_reference_files=len(current.get("actual_reference_files", {})),
            actual_native_identity_not_predicted=True)
    old_family_path = ROOT / "tests/canonical_leaf2483_backward422_v1/family94.py"
    old_family = load(old_family_path, read(old_family_path))
    need(local("family94.py").GATES == old_family.GATES
         and [row[4] for row in old_family.GATES.values()] == [12, 52, 8, 6, 16],
         "all original family routes, statuses, interfaces and complete populations")
    for name in ("finite284.py", "family94.py", "native44.py"):
        need(read(HERE / name).count(b'parser.add_argument("--timeout", type=int, default=1800)') == 1,
             "every original numerical child deadline remains 1800 seconds")
    need(read(HERE / "family94.py").count(b'parser.add_argument("--workers", type=int, default=2)') == 1,
         "original two-worker family execution")
    old_replay_path = ROOT / "tests/canonical_leaf2483_backward422_v1/native44_replay.py"
    old_replay = load(old_replay_path, read(old_replay_path))
    replay_path = ROOT / "tools/ci/typed_view_chain218_2077_add_v1/native/replay.py"
    old_derived, old_proof = old_replay.derive(replay_path)
    derived, replay_proof = local("native44_replay.py").derive(replay_path)
    need(derived == old_derived and replay_proof == old_proof,
         "the entire original native44 semantic replay and its whole source inverses remain unchanged")
    _, downloader_source, downloader_proof = prepare.downloader()
    _, old_downloader_source, old_downloader_proof = old_prepare.downloader()
    need(downloader_source == old_downloader_source and downloader_proof == old_downloader_proof
         and prepare.historical_origin() == old_prepare.historical_origin(),
         "whole original historical download and all complete recorded reference origin fields")
    expected_pins = dict(SUPPORT_PINS)
    expected_pins.update({path: item["derived"] for path, item in ledger["files"].items()})
    expected_pins.update(ledger["support"])
    expected_pins[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = identity(ledger_raw)
    workflow_proof = workflow(read, expected_pins)
    for path, fact in list(records.items()):
        need(identity((ROOT / path).read_bytes()) == fact, "every whole source unchanged after complete admission")
    need("torch" not in sys.modules, "source admission imports no actual reference runtime")
    result = dict(schema="heptatorch.legacy-session2487.backward422.complete-receiving-source-proof.v1",
        status="PASS_COMPLETE_LEGACY_SESSION2487_BACKWARD422_RECEIVING_SOURCES_ONLY",
        source=CURRENT, source_sha256=CURRENT["sha256"], expected_native_sha256=None,
        native_identity_binding=binding.NATIVE_IDENTITY_BINDING,
        functions=2487, cold_units=44, original_cold_images=2, repaired_cold_images=2,
        complete_python_sources=10, complete_receiving_inverse_count=14,
        complete_original_source_proof=original_proof, complete_source_inverses=inverses,
        complete_source_admission_repair=admission_repair,
        complete_HIA_source_proof=core_proof, complete_source_partition=partition_proof,
        actual_complete_callable_CodeTypes=callables, all19_CodeType_fields_checked=True,
        complete_original_input_locks=lock_proofs, original_source_files=79, historical_reference_files=23,
        original_primary_cases=422, original_extra_empty_refusal_sessions=2,
        expected_actual_native_sessions=424, original_child_timeout_seconds=1800, original_family_workers=2,
        complete_original_native44_replay_inverse=replay_proof,
        complete_original_download_source_inverse=downloader_proof,
        complete_workflow_source_inverse=workflow_proof, files=records, all_source_inputs_unchanged=True,
        original_numerical_recipes_and_expected_values_unchanged=True,
        original_isolation_and_refusal_expectations_unchanged=True,
        original_OPEN_obligations_unchanged=True, original_failed_run=49930625347,
        original_failure_reclassified=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, current_cold_image_admitted=False,
        numerical_qualification_granted=False, new_explicit_routes_regression_qualified=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False,
        old_numerical_qualification_transferred=False)
    return json.loads(encoded(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "complete_python_sources",
        "complete_receiving_inverse_count", "original_source_files", "historical_reference_files",
        "original_primary_cases", "native_executed", "actual_Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
