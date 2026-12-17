"""Check complete fixed source inverses before any application or Torch execution."""
import hashlib
import importlib.util
import json
from pathlib import Path

CI = "tools/ci/typed_leaf_four_axis2904_v1"
TEST = "tests/typed_leaf_four_axis2895_v1"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def ident(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(repo, name, pins):
    raw = (repo / name).read_bytes()
    need(ident(raw) == pins[name], "entire fixed source: " + name)
    return raw


def module(repo, name, pins, label):
    raw = read(repo, name, pins)
    spec = importlib.util.spec_from_file_location(label, repo / name)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(repo, name, pins) == raw, "entire imported source unchanged")
    return result


def inverse(current, edits, basis, expected_current=None, original=None):
    if expected_current is not None:
        need(ident(current) == expected_current, "whole current source identity")
    text = current.decode("utf-8")
    for edit in reversed(edits):
        need(text.count(edit["after"]) == edit["count"], "exact entire inverse selector")
        text = text.replace(edit["after"], edit["before"])
    recovered = text.encode()
    need(ident(recovered) == basis, "every byte of the complete original producer")
    if original is not None:
        need(recovered == original, "independent physical complete original equality")
    forward = recovered.decode()
    for edit in edits:
        need(forward.count(edit["before"]) == edit["count"], "exact entire forward selector")
        forward = forward.replace(edit["before"], edit["after"])
    need(forward.encode() == current, "complete source inverse independently reversible")
    return dict(current=ident(current), original=ident(recovered),
                edits=len(edits), whole_forward_and_inverse=True)


def verify(repo, pins):
    results = {}
    proof = json.loads(read(repo, CI + "/cold-source-inverse.json", pins))
    need(proof["schema"] == "heptatorch.actual2904.public-cold.complete-source-inverse.v1"
         and proof["complete_original_source_byte_inverse"]
         and proof["actual_cold_builds_planned"] == 1
         and proof["source_only_parent_chain"] == [2849, 2873, 2876, 2885, 2894, 2895],
         "one new cold after the complete source-only parent chain")
    results["cold"] = inverse(read(repo, proof["current_path"], pins), proof["edits"],
        proof["basis"], proof["current"], read(repo, proof["basis_path"], pins))
    need(proof["original_native_cold_execution_and_timeout_predicates_unchanged"]
         and proof["original_full_source_recomposition_and_all_admission_field_comparisons_unchanged"]
         and proof["original_public_capsule_member_and_CRC_EOF_predicates_unchanged"],
         "all complete original source and native producer assertions")
    parent = module(repo, "tools/ci/typed_leaf_hole2895_original56_v1/run.py",
                    pins, "quad2904_original56_complete_parent_inverses")
    results["original56_basis"] = parent.complete_inverses(repo, pins)
    original56 = module(repo, TEST + "/run-inherited56.py", pins, "quad2904_original56_source_inverses")
    need(original56.census(repo) == original56.PINS, "all25 exact inherited56 source inputs")
    results["original56_current"] = original56.inverses(repo)

    current_path = "tests/typed_leaf_four_active4_v1/fixture/four-active4.py"
    proof = json.loads(read(repo, "tests/typed_leaf_four_active4_v1/source-admission.json", pins))
    need(proof["complete_original_source_byte_inverse"] and proof["cases"] == 4
         and proof["original_numeric_version_physical_storage_owner_retained_release_assertions_changed"] is False,
         "only the four-axis population changed in the complete original observer")
    results["four_axis_fixture"] = inverse(read(repo, current_path, pins), proof["substitutions"],
        proof["basis"], proof["source"],
        read(repo, "tests/typed_leaf_interleave32_v1/fixture/interleaved32.py", pins))
    proof = json.loads(read(repo, "tests/typed_leaf_four_active4_v1/reference-source-inverse.json", pins))
    need(proof["complete_original_source_byte_inverse"]
         and proof["whole_wheel_three_loaded_members_four_helpers_before_after_unchanged"]
         and proof["original900_second_deadline_unchanged"],
         "entire original reference identity and deadline predicates")
    results["four_axis_reference"] = inverse(
        read(repo, "tests/typed_leaf_four_active4_v1/reference.py", pins),
        proof["edits"], proof["basis"], proof["source"])
    proof = json.loads(read(repo, TEST + "/run-four-source-inverse.json", pins))
    basis = read(repo, TEST + "/" + proof["basis"], pins)
    need(hashlib.sha256(basis).hexdigest() == proof["basis_sha256"]
         and proof["complete_original_source_byte_inverse"]
         and proof["original_case_counts_all_native_predicates_complete_Owner_full_binding_and_900_second_timeout_unchanged"],
         "full original four-case numerical and Owner supervisor")
    current = read(repo, TEST + "/run-four.py", pins)
    need(hashlib.sha256(current).hexdigest() == proof["derived_sha256"], "whole four-case supervisor")
    results["four_axis_native"] = inverse(current, proof["edits"], ident(basis), original=basis)

    proof = json.loads(read(repo, TEST + "/original816/source-inverses.json", pins))
    need(proof["entire_158_source_and_154_unchanged_population_assertions_preserved"]
         and proof["all_original_deadlines_and_pidfd_cleanup_predicates_unchanged"],
         "complete source population and exact process lifetime assertions")
    for label, filename in [("prepare", "prepare-inputs.py"), ("run", "run.py")]:
        row = proof[label]
        current = read(repo, TEST + "/original816/" + filename, pins)
        basis = read(repo, TEST + "/original816/basis2895-" + filename, pins)
        need(hashlib.sha256(current).hexdigest() == row["source_sha256"]
             and hashlib.sha256(basis).hexdigest() == row["basis_sha256"]
             and row["complete_original_source_byte_inverse"], "whole inherited816 producer identities")
        results["original816_" + label] = inverse(current, row["edits"], ident(basis), original=basis)
    return dict(status="PASS_COMPLETE2904_CI_SOURCE_INVERSES_ONLY",
                source_inverses=results, fixtures_and_original_numerical_observers_changed=False,
                explicit_profile_and_population_changes_preserved=True,
                native_executed=False, Torch_executed=False,
                previous_qualification_transferred=False)
