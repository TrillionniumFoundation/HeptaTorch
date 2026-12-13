#!/usr/bin/env python3
"""Exact builder-provenance extension of the completed1445 original206 source."""
import ast
import copy
import hashlib
import json
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUALIFICATION = "tools/current_runtime/qualification.py"
F64_FIXTURE = "tests/current_runtime_f64_fixtures.py"
OLD_F64_FIXTURE = "f575db3d1ff6527a8d0274cfe3242abf51807a02b8b90dac659995d5215f046f"
NEW_F64_FIXTURE = "cdddd1664a09cbaaf1492b8cb724a737f220a0b6af9743874bcf0a4922205529"
SOURCE = "a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"
IMAGE = "d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c"
OLD_QUALIFICATION = "1f92744597a34a98af493ecc3635e68b9fdbcdb35b96d862cb790302524ce89a"
NEW_QUALIFICATION = "50e3a8add6d7d022d0a585cd70afe58b0ac50dbefecf94fdd0e96a9d921b68f3"
BUILDER = "/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py"
BUILDER_SHA = "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
OLD_BUILDER_SHA = "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
OLD_OWNER = "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
NEW_OWNER = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
CURRENT = "candidate/tools/current_runtime/successor_admission/"
PATCHED = frozenset(("candidate/" + QUALIFICATION, "candidate/" + F64_FIXTURE, CURRENT + "run-config.json",
    CURRENT + "actual-profile.json", CURRENT + "derivations.json",
    "profile.json", "derivations.json", "fixture-inputs.json", "preparation.json"))


def need(value, message):
    if not value:
        raise ValueError("actual1445 builder identity: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def verify_derivation(before, after, row):
    need(sha(before) == row["before_sha256"] and sha(after) == row["after_sha256"]
         and before.decode() == row["before_complete_text"]
         and after.decode() == row["after_complete_text"], "both complete module endpoints")
    current = before
    for change in row["edits"]:
        a, b = change["before"].encode(), change["after"].encode()
        need(change["count"] == 1 and a and b and current.count(a) == 1 and b not in current,
             "unique complete forward anchor")
        current = current.replace(a, b, 1)
    need(current == after, "whole forward module")
    for change in reversed(row["edits"]):
        a, b = change["before"].encode(), change["after"].encode()
        need(current.count(b) == 1, "unique complete inverse anchor")
        current = current.replace(b, a, 1)
    need(current == before, "whole original module inverse")


def qualification(before, original_builder, actual_builder, derivation, rewrite):
    need(sha(before) == OLD_QUALIFICATION and sha(original_builder) == OLD_BUILDER_SHA
         and sha(actual_builder) == BUILDER_SHA, "the three actual fixed original modules")
    builder_row = derivation["builder"]
    verify_derivation(original_builder, actual_builder, builder_row)
    need(len(builder_row["edits"]) == 2
         and rewrite.definitions(original_builder) == rewrite.definitions(actual_builder),
         "all fourteen complete original builder definitions, including all nested functions")
    before_tree, after_tree = ast.parse(original_builder), ast.parse(actual_builder)
    need(len(before_tree.body) == len(after_tree.body), "same complete top-level declarations")
    changed = []
    for old, new in zip(before_tree.body, after_tree.body):
        if ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False):
            continue
        need(isinstance(old, ast.Assign) and isinstance(new, ast.Assign)
             and len(old.targets) == len(new.targets) == 1
             and isinstance(old.targets[0], ast.Name) and isinstance(new.targets[0], ast.Name)
             and old.targets[0].id == new.targets[0].id, "only two named module assignments")
        changed.append(old.targets[0].id)
    need(changed == ["ROOT", "SUPPORT"], "explicit relocation and actual fixed support pin only")
    row = derivation["qualification"]
    changed_source, stage = rewrite.derive(before, row["edits"], ["admit_build"])
    verify_derivation(before, changed_source, row)
    need(sha(changed_source) == NEW_QUALIFICATION
         and len(row["edits"]) == 3
         and stage == derivation["qualification_stage"], "the whole original reader and all three exact edits")
    return changed_source, stage


def metadata(before, new_qualification, stage, new_f64_fixture, f64_stage, original_root, destination):
    need(set(before) == PATCHED and sha(before["candidate/" + QUALIFICATION]) == OLD_QUALIFICATION
         and sha(new_qualification) == NEW_QUALIFICATION
         and sha(before["candidate/" + F64_FIXTURE]) == OLD_F64_FIXTURE
         and sha(new_f64_fixture) == NEW_F64_FIXTURE, "the exact nine predecessor and successor files")
    need(before["profile.json"] == before[CURRENT + "actual-profile.json"]
         and before["derivations.json"] == before[CURRENT + "derivations.json"],
         "complete original duplicate profile and derivation identities")
    old_base = json.loads(before["preparation.json"])
    old_profile = json.loads(before["profile.json"])
    old_records = json.loads(before["derivations.json"])
    old_config = json.loads(before[CURRENT + "run-config.json"])
    old_fixture = json.loads(before["fixture-inputs.json"])
    need(old_base["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and (old_base["source_sha256"], old_base["native_sha256"], old_base["functions"], old_base["units"])
             == (SOURCE, IMAGE, 1445, 28)
         and old_base["original_files"] == old_base["whole_file_inverse_files"] == 206,
         "actual complete206 predecessor, without any inherited numerical result")
    need(len(old_base["original_files_sha256"]) == len(old_base["derived_files_sha256"]) == 206
         and old_base["derived_files_sha256"][QUALIFICATION] == OLD_QUALIFICATION
         and old_base["derived_files_sha256"][F64_FIXTURE] == OLD_F64_FIXTURE
         and old_profile["derived_qualification_sha256"] == OLD_QUALIFICATION
         and old_config["derived_qualification_sha256"] == OLD_QUALIFICATION,
         "all three exact original qualification identities")
    need(old_base["original_files_sha256"].keys() == old_base["derived_files_sha256"].keys()
         and (old_base["original_groups"], old_base["original_cases"], old_base["additional_f64_cases"],
              old_base["additional_f64_sessions"]) == (35, 16365, 1124, 1175),
         "the complete original source domain and numerical denominators")
    need(all(old_base[key] is False for key in ("native_execution_performed", "reference_execution_performed",
         "numerical_qualification_transferred", "original35_numerically_qualified", "f64_view_numerically_qualified",
         "full_pytorch_rewrite_complete")), "source preparation has no inherited numerical qualification")
    need(old_base["profile_sha256"] == old_config["actual_profile_sha256"] == sha(before["profile.json"])
         and old_base["derivations_sha256"] == old_config["derivations_sha256"] == sha(before["derivations.json"])
         and old_base["fixture_preparation_sha256"] == sha(before["fixture-inputs.json"]),
         "all original complete metadata references")
    need(old_config["original_repository"] == str(Path(original_root) / "original")
         and old_config["component_admission_inputs"][BUILDER] == BUILDER_SHA,
         "the genuine original repository and already-declared actual builder are retained")
    need(old_fixture["candidate"] == str(Path(original_root) / "candidate")
         and old_fixture["matched_files"] == old_fixture["expected_files"] == len(old_fixture["files"]) == 2829
         and old_fixture["expected_bytes"] == old_base["fixed_validation_bytes"] == 708963896,
         "the complete unchanged validation denominator")
    records = copy.deepcopy(old_records)
    entry = records["files"][QUALIFICATION]
    need(entry["derived_sha256"] == stage["original_sha256"] == OLD_QUALIFICATION
         and stage["derived_sha256"] == NEW_QUALIFICATION
         and stage["whole_file_inverse_exact"] is True, "one exact appended stage")
    entry["stages"].append(stage)
    entry["derived_sha256"] = NEW_QUALIFICATION
    f64_entry = records["files"][F64_FIXTURE]
    need(f64_entry["derived_sha256"] == f64_stage["original_sha256"] == OLD_F64_FIXTURE
         and f64_stage["derived_sha256"] == NEW_F64_FIXTURE
         and f64_stage["changed_definitions"] == [], "one F64 identity assignment with no body changes")
    f64_entry["stages"].append(f64_stage)
    f64_entry["derived_sha256"] = NEW_F64_FIXTURE
    records_raw = encoded(records)
    profile = copy.deepcopy(old_profile)
    profile["derived_qualification_sha256"] = NEW_QUALIFICATION
    profile_raw = encoded(profile)
    config = copy.deepcopy(old_config)
    config["derived_qualification_sha256"] = NEW_QUALIFICATION
    config["derivations_sha256"] = sha(records_raw)
    config["actual_profile_sha256"] = sha(profile_raw)
    fixture = copy.deepcopy(old_fixture)
    fixture["candidate"] = str(Path(destination) / "candidate")
    fixture_raw = encoded(fixture)
    base = copy.deepcopy(old_base)
    base["derived_files_sha256"][QUALIFICATION] = NEW_QUALIFICATION
    base["derived_files_sha256"][F64_FIXTURE] = NEW_F64_FIXTURE
    base["profile_sha256"] = sha(profile_raw)
    base["derivations_sha256"] = sha(records_raw)
    base["fixture_preparation_sha256"] = sha(fixture_raw)
    need("explicit_build_identity_source_extension" not in base, "one new separately declared extension")
    base["explicit_build_identity_source_extension"] = dict(
        predecessor_preparation_sha256=sha(before["preparation.json"]),
        predecessor_complete206_job="1a26cb1367c-10ced-10357",
        predecessor_root=str(original_root), successor_root=str(destination),
        predecessor_qualification_sha256=OLD_QUALIFICATION,
        successor_qualification_sha256=NEW_QUALIFICATION,
        actual_builder_path=BUILDER, actual_builder_sha256=BUILDER_SHA,
        complete206_generator_reexecuted=False, original_source_and_validation_bytes_preserved=True,
        numerical_qualification_transferred=False)
    result = {
        "candidate/" + QUALIFICATION:new_qualification,
        "candidate/" + F64_FIXTURE:new_f64_fixture,
        CURRENT + "run-config.json":encoded(config),
        CURRENT + "actual-profile.json":profile_raw,
        CURRENT + "derivations.json":records_raw,
        "profile.json":profile_raw, "derivations.json":records_raw,
        "fixture-inputs.json":fixture_raw, "preparation.json":encoded(base),
    }
    restored_records = copy.deepcopy(records)
    need(restored_records["files"][QUALIFICATION]["stages"].pop() == stage, "the one appended complete inverse")
    restored_records["files"][QUALIFICATION]["derived_sha256"] = OLD_QUALIFICATION
    need(restored_records["files"][F64_FIXTURE]["stages"].pop() == f64_stage, "one F64 assignment stage inverse")
    restored_records["files"][F64_FIXTURE]["derived_sha256"] = OLD_F64_FIXTURE
    restored_profile = copy.deepcopy(profile)
    restored_profile["derived_qualification_sha256"] = OLD_QUALIFICATION
    restored_config = copy.deepcopy(config)
    for key in ("derived_qualification_sha256", "derivations_sha256", "actual_profile_sha256"):
        restored_config[key] = old_config[key]
    restored_fixture = copy.deepcopy(fixture)
    restored_fixture["candidate"] = old_fixture["candidate"]
    restored_base = copy.deepcopy(base)
    del restored_base["explicit_build_identity_source_extension"]
    restored_base["derived_files_sha256"][QUALIFICATION] = OLD_QUALIFICATION
    restored_base["derived_files_sha256"][F64_FIXTURE] = OLD_F64_FIXTURE
    for key in ("profile_sha256", "derivations_sha256", "fixture_preparation_sha256"):
        restored_base[key] = old_base[key]
    for old, restored, raw in ((old_records, restored_records, before["derivations.json"]),
                              (old_profile, restored_profile, before["profile.json"]),
                              (old_config, restored_config, before[CURRENT + "run-config.json"]),
                              (old_fixture, restored_fixture, before["fixture-inputs.json"]),
                              (old_base, restored_base, before["preparation.json"])):
        need(restored == old and encoded(restored) == raw, "every entire original JSON byte and field restored")
    need(base["inputs"] == old_base["inputs"]
         and config["helper_inputs"] == old_config["helper_inputs"]
         and config["component_admission_inputs"] == old_config["component_admission_inputs"]
         and base["original_files_sha256"] == old_base["original_files_sha256"],
         "all14801 source origins,113 helpers,337 component inputs and206 originals unchanged")
    return result


def f64_fixture(before, derivation, rewrite):
    row = derivation["f64_fixture"]
    need(sha(before) == OLD_F64_FIXTURE and len(row["edits"]) == 1, "one actual complete F64 fixture")
    after, stage = rewrite.derive(before, row["edits"], [])
    verify_derivation(before, after, row)
    need(sha(after) == NEW_F64_FIXTURE and stage == derivation["f64_fixture_stage"]
         and rewrite.definitions(before) == rewrite.definitions(after),
         "all complete F64 functions, references, comparisons and physical125 predicates unchanged")
    return after, stage
