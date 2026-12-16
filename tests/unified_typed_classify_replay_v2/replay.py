#!/usr/bin/env python3
"""Complete2193 replay with the exact seven-record / twenty-one-call census."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_typed_classify_v1/replay.py"
ORIGINAL_SHA256 = "d915124ee00bc64d50459e7e6c3d01ef99200b3ad11ff4584dcc723dae164f42"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def original():
    raw = ORIGINAL.read_bytes()
    need(sha(raw) == ORIGINAL_SHA256, "complete frozen first classification pure reader")
    spec = importlib.util.spec_from_file_location("classification2678_complete_first_pure", ORIGINAL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive():
    previous = original()
    source, inherited = previous.derive()
    before = "and len(resources['recoveries']) == resources['smaller_recovery_calls'] == original['smaller_recovery_calls'] == 21"
    after = ("and len(resources['recoveries']) == 7\n"
             "         and all(row['calls'] == row['success_calls'] == 3 and row['error_calls'] == 0\n"
             "                 for row in resources['recoveries'])\n"
             "         and sum(row['calls'] for row in resources['recoveries'])\n"
             "             == resources['smaller_recovery_calls'] == original['smaller_recovery_calls'] == 21")
    census = "    source_before = {str(p): identity(p) for p in sorted(source_paths)}"
    edits = ((before, after), (census, "    source_paths.add(PURE_REPAIR_PATH)\n" + census))
    derived = source
    for old, new in edits:
        need(derived.count(old) == 1 and new not in derived, "one complete aggregate/producer-census adaptation")
        derived = derived.replace(old, new)
    inverse = derived
    for old, new in reversed(edits):
        need(inverse.count(new) == 1, "one complete aggregate adapter inverse site")
        inverse = inverse.replace(new, old)
    need(inverse == source, "every byte of the failed first pure reader restores")
    proof = dict(schema="heptatorch.common2678.complete-classification-pure-census-repair.v2",
        original_wrapper_sha256=ORIGINAL_SHA256, original_effective_sha256=sha(source.encode()),
        repaired_effective_sha256=sha(derived.encode()), complete_first_pure_reader_inverse=True,
        original_native_producers_and_report_unchanged=True, original_seven_producer_census_unchanged=True,
        first_pure_attempt_remains_failed=True, complete_whole_population_replay_required=True,
        recovery_records=7, actions_per_recovery_record=3, successful_recovery_calls=21,
        full_per_action_wire_numerical_owner_and_resource_functions_unchanged=True,
        original_complete_report_sha256_requirement_unchanged=True,
        edits=[dict(before=a, after=b, occurrences=1) for a,b in edits], inherited=inherited)
    return derived, proof


def main():
    source, proof = derive()
    previous = original()
    scope = dict(__name__="__main__", __file__=str(ROOT / "tests/rankn_logical_not_v2/replay.py"),
        ADAPTER=ORIGINAL.parent, CLASSIFICATION_PACKAGE=ROOT / "tests/rankn_typed_classify_v1",
        WORKSPACE=previous.previous().workspace, COMMON_REPLAY_DERIVATION=proof,
        PURE_REPAIR_PATH=Path(__file__).resolve())
    exec(compile(source, str(HERE / "derived-complete2193-pure.py"), "exec"), scope)


if __name__ == "__main__":
    main()
