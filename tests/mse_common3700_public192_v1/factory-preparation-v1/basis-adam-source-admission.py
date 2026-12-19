#!/usr/bin/env python3
"""Bind the complete fresh Adam3695 source to the unchanged common3692 admission."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

SOURCE = dict(bytes=11881356, sha256="7049c2cea429ba39588158e8423b5e8bd133df9a0cec43a87874e6c7bc180fc2")
PROOF = dict(bytes=851465, sha256="5dc080c8f27e033c9f48a3d5fc29bc654b15f6645122dc591d8ce94be98e5000")
PARENT = dict(bytes=11877133, sha256="24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3")
PARENT_PROOF = dict(bytes=691935, sha256="4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870")
SAVED = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
COMMON = dict(bytes=11825347, sha256="35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06")
CHANGED = ["owned_adam_new_step", "owned_adam_step_exponent", "owned_adam_apply"]
ADDED = ["adam_default_previous_step_exponent", "adam_default_f64_step_exponent", "adam_default_increment_step"]
BASIS_MANIFEST = dict(bytes=73023, sha256="52c2653f9a0b229ffa70a743cb84e9cd812085bd5c0c6b2ba1c3852761bd5a10")
BASIS_ADMISSION = dict(bytes=17601, sha256="faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def validate(document, original_admission):
    d = document
    need(d["schema"] == "heptatorch.adam-default-step3695.source.v1" and
         d["status"] == "PASS_COMPLETE_ADAM_DEFAULT_STEP3695_SOURCE_ONLY" and
         d["source"] == SOURCE and d["parent"] == PARENT and d["parent_proof"] == PARENT_PROOF and
         d["saved_parent"] == SAVED and d["functions"] == 3695 and
         d["changed_functions"] == CHANGED and d["added_functions"] == ADDED and
         d["unchanged_parent_functions"] == 3689, "complete exact Adam3695 source identity")
    for key in (
        "complete_original_functions_verified_before_mutation", "actual_original_source_reproduced",
        "whole_common3692_source_inverse", "exact_original_F32_exponent_alias_inverse",
        "original_parameter_and_pow_math_unchanged", "original_step_exponent_domain_unchanged",
        "all40_Adagrad_bodies_unchanged", "all22_MSE_bodies_unchanged",
        "all_RMSprop_math_and_default_dtype_bodies_unchanged",
        "complete_original_common3692_composer_executed", "all_original_source_controls_reexecuted",
        "all_inputs_unchanged", "all_source_modes_preserved", "source_inputs_only",
        "old_Adagrad48_cases_and_original_reference_unchanged", "original_failure_evidence_retained"):
        need(d[key] is True, "complete source predicate: " + key)
    for key in ("native_compilation_executed", "fixed_torch_reference_executed",
        "numerical_tests_executed", "numerical_qualification_transferred",
        "old14_field_Owner_qualification_complete", "full_PyTorch_rewrite_complete"):
        need(d[key] is False, "no unsupported qualification transfer: " + key)
    need(d["highest_SSA_slot"] <= 2047 and d["original_SSA_ceiling"] == 2047 and
         d["original_max_block_arguments"] == 16 and d["dense_envelope"]["functions"] == 3695 and
         d["complete_call_ABI_and_DAG"], "whole source and unchanged original ABI/SSA limits")
    need(len(d["source_inputs"]) == 12 and len(d["original_basis_source_inputs"]) == 353,
         "complete12 plus353 source population")
    controls = d["negative_controls"]
    need(len(controls) == 4 and {r["name"] for r in controls} == {
        "missing_exact_F32_predecessor", "increment_wrong_ABI", "duplicate_F64_helper",
        "removed_default_dtype_constructor"} and
        all(r["status"] == "REJECTED" and r["error"] for r in controls),
        "all four actual new source corruption controls")
    old = d["complete_original_common3692_source_proof"]
    need(pin(encode(old)) == PARENT_PROOF and old["source"] == PARENT and
         old["source_inputs"] == d["original_basis_source_inputs"] and
         old["all_seventeen_whole_source_inverses"] == d["all_seventeen_parent_whole_source_inverses"],
         "entire691935-byte original proof and all original17 inverses retained")
    common = original_admission.validate(old)
    need(common["source"] == COMMON and common["functions"] == 3675,
         "unchanged complete original3675 gate result")
    return common

def admit_basis(root, capture):
    root = Path(root)
    raw = capture(root / "native-source-manifest.json", BASIS_MANIFEST)
    manifest = json.loads(raw)
    expected = {**manifest["files"], "native-source-manifest.json": BASIS_MANIFEST}
    paths = list(root.rglob("*"))
    need(all(not p.is_symlink() for p in paths), "no original native-package symlinks")
    need(len(expected) == 364 and
         {p.relative_to(root).as_posix() for p in paths if p.is_file()} == set(expected) and
         manifest["source"] == PARENT and manifest["functions"] == 3692 and
         manifest["source_input_count"] == 353, "exact complete immutable original364-file native package")
    for name, wanted in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == name,
             "ordinary original native-package path")
        capture(root / relative, wanted)
        need(stat.S_IMODE((root / relative).stat().st_mode) == 0o644,
             "all original source permissions unchanged")
    capture(root / "source_admission.py", BASIS_ADMISSION)
    return manifest

def admit(output, source_root, basis_native, capture):
    output, source_root, basis_native = Path(output), Path(source_root), Path(basis_native)
    admit_basis(basis_native, capture)
    old_admission = module(basis_native / "source_admission.py", "adam3695_original_source_admission")
    raw = capture(output / "source-admission.json", PROOF)
    document = json.loads(raw)
    need(encode(document) == raw, "entire canonical actual fresh source proof")
    common = validate(document, old_admission)
    capture(output / "aggregate.hepta", SOURCE)
    lock_raw = capture(source_root / "source-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.adam-default-step3695.source-lock.v1", "actual component source-lock")
    expected = {**lock["files"], "source-lock.json": pin(lock_raw)}
    paths = list(source_root.rglob("*"))
    need(all(not p.is_symlink() for p in paths) and
         {p.relative_to(source_root).as_posix() for p in paths if p.is_file()} == set(expected) and
         len(expected) == 12 and document["source_inputs"] == expected, "all12 complete actual component inputs")
    for name, wanted in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "ordinary component source path")
        capture(source_root / relative, wanted)
        need(stat.S_IMODE((source_root / relative).stat().st_mode) == 0o644, "component source modes unchanged")
    whole_old = capture(output / "common3692/source-admission.json", PARENT_PROOF)
    need(whole_old == encode(document["complete_original_common3692_source_proof"]),
         "entire embedded original proof equals fresh physical proof")
    capture(output / "common3692/aggregate.hepta", PARENT)
    original_common, original_report = old_admission.admit(
        output / "common3692", basis_native / "source-package", capture)
    need(original_common == common, "complete actual original source admission and original3675 result")
    report = dict(schema="heptatorch.adam3695.complete-build-source-admission.v1",
        status="PASS_COMPLETE_FRESH3695_AND_UNCHANGED_COMPLETE3692_ADMISSION",
        source=SOURCE, source_proof=PROOF, original_source=PARENT, original_source_proof=PARENT_PROOF,
        component_source_inputs=expected, original_basis_source_inputs=document["original_basis_source_inputs"],
        complete_original_source_admission=original_report,
        all12_component_inputs_reread=True, all353_original_source_inputs_reread=True,
        all364_original_native_package_inputs_reread=True, whole_common3692_source_inverse=True,
        all17_original_source_inverses_retained=True, original3675_builder_gate_still_required=True,
        original_parameter_and_pow_math_unchanged=True, original_F32_exponent_alias_unchanged=True,
        actual_new_native_built=False, numerical_qualification_transferred=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False)
    return common, report
