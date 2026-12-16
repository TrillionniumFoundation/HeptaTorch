"""Exact2388 cold-pair admission plus all complete lifecycle and predecessor producers."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE_PATH = ROOT / "tests/f32_public_ad_interop_v2/admission.py"
CORE_SHA = "43ab135ea25204ebf9572a99d09fdbfaaa4a980606661619c98c4d20c13e45bf"
_raw = CORE_PATH.read_bytes()
assert hashlib.sha256(_raw).hexdigest() == CORE_SHA
_spec = importlib.util.spec_from_file_location("f32_lifecycle_complete2388_admission", CORE_PATH)
core = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(CORE_PATH), "exec", dont_inherit=True, optimize=0), core.__dict__)
assert CORE_PATH.read_bytes() == _raw

need, sha, canonical, load = core.need, core.sha, core.canonical, core.load
current_binding, completed, gate_identity = core.current_binding, core.completed, core.gate_identity
ORIGINAL_PINS = dict(core.ORIGINAL_PINS)
ORIGINAL_PINS[CORE_PATH.relative_to(ROOT).as_posix()] = CORE_SHA
OWN_FILES = (
    "admission.py",
    "cases.py",
    "reference.py",
    "reference_rows.py",
    "observer.py",
    "derive.py",
    "source-edits.json",
    "collect.py",
    "reference_custody.py",
    "lifecycle.py",
    "native.py",
    "replay.py",
    "negative.py",
    "check.py",
    "launch.py",
    "qualify.py",
    "README.md",
)


def producer_paths():
    return sorted({*core.producer_paths(), CORE_PATH, *(HERE / name for name in OWN_FILES)})


def source_inventory(inputs):
    rows = {}
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = ORIGINAL_PINS.get(relative)
        raw = inputs.read(path, None if expected is None else dict(sha256=expected))
        rows[relative] = gate_identity(raw)
    return rows


def bind(binary, candidate):
    """Keep the complete original current-image admission, then bind this entire new gate."""
    result = core.bind(binary, candidate)
    gate = current_binding()
    inputs = gate.Inputs()
    producers = source_inventory(inputs)
    inventory = inputs.recheck()
    result["lifecycle_admission"] = dict(
        schema="heptatorch.f32-public-ad-v2.complete-lifecycle-admission.v1",
        complete_predecessor_admission=gate_identity(inputs.read(CORE_PATH, dict(sha256=CORE_SHA))),
        complete_producer_files=len(producers), complete_producer_identities=producers,
        complete_bound_input_count=len(inventory),
        complete_bound_inputs_sha256=sha(canonical(inventory)),
        complete_current_source_and_cold_pair_preserved=True,
        all_bound_inputs_unchanged=True, old_numerical_qualification_transferred=False)
    need(inputs.recheck() == inventory, "all complete lifecycle producers unchanged across admission")
    return result
