#!/usr/bin/env python3
"""Explicit final1300 admission; original numerical and replay predicates remain in their frozen package."""
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tools/current_runtime/softmin_f32_qualification_exact1247_v1"
ORIGINAL_CONTRACT = "8bfad0829847cc58e0d2274faa1463fb728d317bcb6b3fe3756b9e21b0a58091"
SOURCE = "3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
ORIGINS = {
    "qualify.py": "aca9f9eb64159322b25e0a4a5528a3bbdc0b32a265c0918d22cf0ad27a7e4056",
    "read_record.py": "01fa65f03c7ee502e13aba337e90a2303c328d5bd0c0f29861a3353c36941a53",
}
LOCAL = {
    "common.py", "qualify.py", "read_record.py", "admission.py", "source_controls.py",
    "derivation.json", "framework-original/qualify.py", "framework-original/read_record.py",
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def hexadecimal(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def inverse(before, after, row, digest):
    need(digest(before) == row["original_sha256"] and digest(after) == row["derived_sha256"],
         "both entire observer identities")
    forward = before.decode()
    for edit in row["edits"]:
        need(set(edit) == {"before", "after", "count"} and type(edit["count"]) is int
             and edit["count"] > 0 and edit["before"] and edit["after"],
             "nonempty exact literal edit")
        need(forward.count(edit["before"]) == edit["count"], "complete forward edit multiplicity")
        forward = forward.replace(edit["before"], edit["after"])
    need(forward.encode() == after, "complete forward derivation")
    reverse = after.decode()
    for edit in reversed(row["edits"]):
        need(reverse.count(edit["after"]) == edit["count"], "complete inverse edit multiplicity")
        reverse = reverse.replace(edit["after"], edit["before"])
    need(reverse.encode() == before, "complete original observer restored")


def verify(contract, common, bind):
    need(contract["schema"] == "heptatorch.softmin-final1300.native-and-pure-inputs.v1"
         and type(contract["candidate_functions"]) is int and contract["candidate_functions"] == 1300
         and contract["candidate_source_sha256"] == SOURCE
         and contract["native_sha256"] is None and contract["external_native_sha256_required"] is True
         and contract["native_executed"] is False
         and contract["qualification_of_other_candidates_transferred"] is False
         and contract["source_binding_fresh800_required"] is True
         and type(contract["independent_cold_builds"]) is int and contract["independent_cold_builds"] == 1
         and contract["two_cold_qualification_claimed"] is False,
         "exact final1300 declaration and honest independent-cold scope")
    need(contract["original_qualification_directory"] == str(ORIGINAL)
         and contract["original_qualification_contract_sha256"] == ORIGINAL_CONTRACT,
         "entire original17 qualification is retained")
    original = json.loads(bind(ORIGINAL / "source-contract.json", ORIGINAL_CONTRACT))
    need(len(original["local_inputs"]) == 17 and original["shared_sources"] == common.FIXED,
         "all original17 inputs and unchanged shared helper identities")
    for relative, pin in original["local_inputs"].items():
        bind(ORIGINAL / relative, pin)
    for field in ("scope", "cases_sha256", "lifecycle_sha256", "alias_specifications_sha256",
                  "reference_contract_sha256", "shared_sources"):
        need(contract[field] == original[field], "entire original reference/predicate scope: " + field)
    need(set(contract["local_inputs"]) == LOCAL, "closed final observer source inventory")
    local = {name: bind(HERE / name, pin) for name, pin in contract["local_inputs"].items()}
    need(local["common.py"] == bind(ORIGINAL / "common.py", original["local_inputs"]["common.py"]),
         "whole common utilities unchanged")
    derivation = json.loads(local["derivation.json"])
    need(derivation["schema"] == "heptatorch.softmin-final1300.complete-observer-inverse.v1"
         and derivation["original_contract_sha256"] == ORIGINAL_CONTRACT
         and derivation["candidate_source_sha256"] == SOURCE
         and set(derivation["files"]) == set(ORIGINS),
         "one complete explicit observer derivation")
    for name, pin in ORIGINS.items():
        row = derivation["files"][name]
        need(row["origin_path"] == str(ORIGINAL / name) and row["original_sha256"] == pin
             and row["derived_sha256"] == contract["local_inputs"][name],
             "exact original and new complete observer source identities")
        before = bind(ORIGINAL / name, pin)
        need(local["framework-original/" + name] == before, "whole original observer physically retained")
        inverse(before, local[name], row, common.sha)
    need(set(contract["profile_module"]) == {"path", "sha256"}
         and hexadecimal(contract["profile_module"]["sha256"]),
         "one complete explicit profile module")
    module_path = Path(contract["profile_module"]["path"])
    need(module_path.is_absolute() and module_path == module_path.resolve(strict=True)
         and module_path.parent == ROOT.parent / "continuation-inputs"
         and contract["profile_inputs"].get(str(module_path)) == contract["profile_module"]["sha256"],
         "absolute canonical profile in the fixed continuation-inputs directory")
    c = ROOT.parent / "continuation-inputs"
    names = {
        "admit-integrated-retaintrue1300-full800-v1.py": "a38e0e1a276e0f684011dbd4b88bd7844175cd89f6de4b1b2476626d3eb07a5a",
        "admit-integrated-retaintrue1300-full800-v2.py": "af276a23cee7b1aee8a21bedfc4a0e12ca77152a77068af4b05c666088a561e7",
        "admit-integrated-retaintrue1300-full800-v2-derivation.json": "445adfe78a5414631029b9706a5e95b21c7e42a1504552c39352c55d98fbc08f",
        "admit-integrated-retaintrue1300-full800-v3.py": "e59ffd9bb43b24b31750e00b199971a2bfcf84aaf643e4d6237ea8f5fbfa49b7",
        "admit-integrated-retaintrue1300-full800-v3-derivation.json": "c84c1831132e798c56b9cd68fada0655abe82a30568285fdee45f1b6ef50b46c",
    }
    pins = {str(c / name): pin for name, pin in names.items()}
    need(contract["profile_inputs"] == pins
         and module_path == c / "admit-integrated-retaintrue1300-full800-v3.py",
         "all and only three fixed profile versions and both complete inverses")
    captured = {}
    for spelling, pin in pins.items():
        path = Path(spelling)
        need(path.is_absolute() and path == path.resolve(strict=True) and hexadecimal(pin),
             "every explicit profile source has a canonical full identity")
        captured[spelling] = bind(path, pin)
    for version in (2, 3):
        old_path = c / ("admit-integrated-retaintrue1300-full800-v%d.py" % (version - 1))
        new_path = c / ("admit-integrated-retaintrue1300-full800-v%d.py" % version)
        record_path = c / ("admit-integrated-retaintrue1300-full800-v%d-derivation.json" % version)
        record = json.loads(captured[str(record_path)])
        need(record["original_path"] == str(old_path) and record["candidate_path"] == str(new_path)
             and record["original_sha256"] == pins[str(old_path)]
             and record["candidate_sha256"] == pins[str(new_path)]
             and record["whole_original_module_inverse"] is True
             and record["native_execution_performed"] is record["numerical_qualification_transferred"] is False,
             "every complete original source-profile module restored")
        if version == 2:
            need(record["schema"] == "heptatorch.final1300.deterministic-physical-profile.v2"
                 and record["all_source_build_capture_and_refusal_predicates_unchanged"] is True
                 and record["removed_field"] == "physical.seconds", "timing-only v2 profile derivation")
        else:
            need(record["schema"] == "heptatorch.final1300.stable-source-proof-and-separate-observations.v3"
                 and record["original_all56_full800_inverses_unchanged"] is True
                 and record["all_original_build_predicates_unchanged"] is True
                 and record["complete_original_metadata_preserved"] is True
                 and record["diagnostic_execution_seconds_in_optional_observations_only"] is True
                 and record["no_source_proof_memoization"] is True,
                 "all original56 full800 inverses and physical metadata retained")
        inverse(captured[str(old_path)], captured[str(new_path)],
                dict(original_sha256=record["original_sha256"], derived_sha256=record["candidate_sha256"],
                     edits=record["edits"]), common.sha)
    return original


def load_profile(contract, common, bind):
    for spelling, pin in contract["profile_inputs"].items():
        bind(Path(spelling), pin)
    row = contract["profile_module"]
    path = Path(row["path"])
    bind(path, row["sha256"])
    return common.load(path, "softmin_final1300_complete_source_and_cold_profile", row["sha256"])


def check_profile(profile, physical, contract, build, build_sha256, native_sha256):
    need(hexadecimal(build_sha256) and hexadecimal(native_sha256), "mandatory actual build and image identities")
    build = Path(build).resolve(strict=True)
    need(profile["build_directory"] == str(build)
         and profile["build_sha256"] == build_sha256
         and profile["source_sha256"] == contract["candidate_source_sha256"] == SOURCE
         and profile["native_sha256"] == native_sha256
         and type(profile["functions"]) is int and profile["functions"] == 1300,
         "one exact final source, independent build, image and function count")
    need(type(physical["independent_cold_builds"]) is int and physical["independent_cold_builds"] == 1
         and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True,
         "entire new-source inverse through original800 and one actual independent cold build")
