#!/usr/bin/env python3
"""Explicit source-only controls; no original206 execution or numerical credit."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    path.chmod(0o644)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, required=True)
    args = p.parse_args()
    root = args.root.resolve(strict=True)
    candidate, originals_root = root / "repo", root / "originals"
    output = root / "controls-v1"
    output.mkdir()
    source = candidate / "tools/current_runtime/successor_image16_v1/prepare_full35_process_sources.py"
    mod = load(source, "actual_eight_subject_source_producer")
    base = load(candidate / mod.EXTRA / "prepare_f64_process_identity.py", "source_control_physical_reader")
    rewrite = load(candidate / "tools/current_runtime/canonical972_admission/metadata/rewrite.py", "original_rewrite")
    inventory_raw = (candidate / mod.PREFIX / "original-inputs.json").read_bytes()
    inventory = json.loads(inventory_raw)
    fixed_sources = {str(path):base.physical(path)[1] for path in mod.source_paths()}
    fixed_sources[str(Path(__file__).resolve())] = base.physical(Path(__file__).resolve())[1]
    for fixed_path in sorted((root / "originals").rglob("*.py")) + sorted((root / "fixed-predecessors").glob("*.py")) + [
        candidate / "tools/current_runtime/canonical972_admission/metadata/rewrite.py",
        candidate / mod.PREFIX / "original-inputs.json"]:
        fixed_sources[str(fixed_path)] = base.physical(fixed_path)[1]
    helpers = {str(path.relative_to(candidate)):sha(path.read_bytes()) for path in mod.source_paths()}
    selected = {**inventory["original_files"], mod.CONSTRUCTOR:mod.CONSTRUCTOR_SHA}
    old = {relative:(originals_root / relative).read_bytes()
           for relative in set(mod.TARGETS) - {mod.CURRENT}}
    assert all(sha(raw) == selected[relative] for relative, raw in old.items())
    prior = dict(old)
    prior[mod.CURRENT] = (root / "fixed-predecessors/current35.py").read_bytes()
    prior["tests/current_runtime_live32.py"] = (root / "fixed-predecessors/live32.py").read_bytes()
    fixture = "tests/current_runtime_generator_fixtures.py"
    assert prior[fixture].count(b"heptatorch.generator800-original-qualification-source.v1") == 1
    prior[fixture] = prior[fixture].replace(
        b"heptatorch.generator800-original-qualification-source.v1",
        b"heptatorch.generator2831-original-qualification-source.v1", 1)
    qualification = "tests/qualify_current_runtime.py"
    old_linker = b'LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"'
    cold_linker = b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"'
    assert prior[qualification].count(old_linker) == 1
    prior[qualification] = prior[qualification].replace(old_linker, cold_linker, 1)

    def stage(old_raw, new_raw, label):
        a, b = rewrite.definitions(old_raw), rewrite.definitions(new_raw)
        changed = sorted(name for name in a if a[name] != b[name])
        value, proof = rewrite.derive(old_raw, [dict(label=label,
            before=old_raw.decode(), after=new_raw.decode(), count=1)], changed)
        assert value == new_raw
        return proof

    records = dict(files={}, total_original_files_verified=206,
        additional_original_inputs={mod.CONSTRUCTOR:mod.CONSTRUCTOR_SHA},
        explicitly_synthetic_API_projection=True,
        original206_executed=False, no_numerical_qualification=True)
    for relative, raw in old.items():
        if raw != prior[relative]:
            proof = stage(raw, prior[relative], "explicit control-only predecessor projection")
            records["files"][relative] = dict(original_sha256=sha(raw),
                derived_sha256=sha(prior[relative]), stages=[proof])
    profile = dict(functions=2831, units=54, source_sha256=mod.SOURCE,
        native_sha256=mod.IMAGE, source_only_control_parameter=True)
    profile_raw, records_raw = enc(profile), enc(records)
    config = dict(schema="heptatorch.canonical-current-isolated-admission.v1",
        derivations_sha256=sha(records_raw), actual_profile_sha256=sha(profile_raw),
        original_repository=str(originals_root), helper_inputs={},
        additional_original_inputs={mod.CONSTRUCTOR:mod.CONSTRUCTOR_SHA},
        full_original35_execution_inputs_complete=True, full_validation2829_materialized=True,
        all33_source_gates_executed=False, independently_required_family_observation="PENDING",
        native_execution_performed_by_preparation=False, whole_pytorch_rewrite_complete=False,
        explicitly_synthetic_API_projection=True, no_physical_materialization_claim=True)
    config_raw = enc(config)
    standard = dict(candidate=str(candidate), source_only_control_parameter=True, domains={
        "f64":dict(capture_root=str(root / "f64-capture"), transport_root=str(root / "f64-native")),
        "full35":dict(capture_root=str(root / "full35-standard"), transport_root=str(root / "full35-native"))})
    policy = mod.make_policy(candidate, standard, root / "packets", root / "legacy")
    for relative, raw in prior.items():
        write(candidate / relative, raw)
    write(candidate / mod.PREFIX / "actual-profile.json", profile_raw)
    arguments = dict(candidate=candidate, prior=prior, originals=old, config_raw=config_raw,
        records_raw=records_raw, profile_raw=profile_raw, inventory_raw=inventory_raw,
        rewrite=rewrite, policy=policy, helper_pins=helpers)
    results = {"positive":[], "rejected":[]}

    def positive(name, detail):
        results["positive"].append(dict(name=name, detail=detail))

    def refuse(name, fn):
        try:
            fn()
        except (ValueError, AssertionError, KeyError, TypeError, SyntaxError) as error:
            results["rejected"].append(dict(name=name, error_type=type(error).__name__,
                                            message=str(error)))
        else:
            raise AssertionError("accepted negative: " + name)

    consumer = load(candidate / mod.EXTRA / "full35_process_family_binding.py", "actual_final_consumer_closure")
    closure = set(consumer.source_paths()) | set(mod.source_paths())
    for name in consumer.FIXED:
        if name.endswith(".py"):
            helper = load(candidate / mod.EXTRA / name, "actual_final_closure_" + name[:-3])
            if hasattr(helper, "source_paths"):
                closure.update(helper.source_paths())
    closure_rows = {}
    for path in sorted(closure, key=str):
        relative = path.relative_to(candidate).as_posix()
        assert relative in helpers
        raw, row = base.physical(path, helpers[relative])
        if path.suffix == ".py": ast.parse(raw, filename=str(path))
        closure_rows[relative] = row
    assert len(closure_rows) == len(helpers) and set(closure_rows) == set(helpers)
    positive("all_actual_final_consumer_dependencies_in_frozen_helper_population", closure_rows)

    changed, extra, ledger = mod.plan(**arguments)
    assert set(changed) == set(mod.TARGETS) | {mod.PREFIX+"run-config.json", mod.PREFIX+"derivations.json"}
    assert set(ledger["stages"]) == set(mod.TARGETS) and ledger["registered_original_sources"] == 206
    assert ledger["additional_subjects"][mod.CURRENT]["counted_in_original206"] is False
    assert mod.CURRENT not in json.loads(changed[mod.PREFIX+"derivations.json"])["files"]
    for relative in mod.TARGETS:
        assert mod.inverse_stage(changed[relative], ledger["stages"][relative]) == prior[relative]
        compile(changed[relative], str(candidate / relative), "exec", dont_inherit=True, optimize=0)
    positive("all_eight_whole_source_inverses", {"subjects":list(mod.TARGETS),"source206_unchanged":True})
    restored = json.loads(changed[mod.PREFIX+"derivations.json"])
    for relative, raw in old.items():
        assert mod.restore(changed[relative], restored["files"][relative], selected[relative]) == raw
    positive("all_seven_registered_subjects_recover_complete_frozen_originals", {"registered":7})
    defs_before, defs_after = rewrite.definitions(prior[mod.CONSTRUCTOR]), rewrite.definitions(changed[mod.CONSTRUCTOR])
    assert sorted(name for name in defs_before if defs_before[name] != defs_after[name]) == ["configure"]
    assert changed[mod.CONSTRUCTOR].count(b"verify_additional_launcher(") == 1
    assert changed[mod.CONSTRUCTOR].count(b"complete original launcher recovered before actual loading") == 1
    positive("constructor_preserves_all_other_whole_methods_and_consumes_extra_inverse", {"changed":["configure"]})
    for relative, raw in {**changed, **extra}.items():
        write(candidate / relative, raw)

    def bind(path, expected=None):
        return base.physical(Path(path), expected)[0]
    a, p1 = mod.verify_additional_launcher(candidate, candidate / mod.CURRENT, mod.CURRENT_SHA, bind)
    b, p2 = mod.verify_additional_launcher(candidate, candidate / mod.CURRENT, mod.CURRENT_SHA, bind)
    assert a == b == prior[mod.CURRENT] and mod.same(p1,p2)
    positive("complete_additional_actual_file_readback_twice", {"bytes":len(a),"proof_equal":True})

    def argument_change(name, target, edit):
        cloned = dict(arguments)
        if target in ("config_raw", "records_raw", "profile_raw"):
            value = json.loads(cloned[target])
            edit(value)
            cloned[target] = enc(value)
            if target in ("records_raw","profile_raw"):
                cfg = json.loads(cloned["config_raw"])
                cfg["derivations_sha256" if target=="records_raw" else "actual_profile_sha256"] = sha(cloned[target])
                cloned["config_raw"] = enc(cfg)
        else:
            cloned[target] = copy.deepcopy(cloned[target])
            edit(cloned[target])
        refuse(name, lambda:mod.plan(**cloned))

    argument_change("missing_target","prior",lambda x:x.pop(mod.CONSTRUCTOR))
    argument_change("extra_target","prior",lambda x:x.update({"undeclared.py":b"x\n"}))
    argument_change("wrong_original_launcher","prior",lambda x:x.update({mod.CURRENT:x[mod.CURRENT]+b"#changed\n"}))
    argument_change("functions_bool","profile_raw",lambda x:x.update(functions=True))
    argument_change("wrong_units","profile_raw",lambda x:x.update(units=53))
    argument_change("wrong_HIA_source","profile_raw",lambda x:x.update(source_sha256="0"*64))
    argument_change("wrong_native_image","profile_raw",lambda x:x.update(native_sha256="0"*64))
    argument_change("native_previously_promoted","config_raw",lambda x:x.update(native_execution_performed_by_preparation=True))
    argument_change("source_gate_previously_promoted","config_raw",lambda x:x.update(all33_source_gates_executed=True))
    argument_change("family_previously_promoted","config_raw",lambda x:x.update(independently_required_family_observation="PASS"))
    argument_change("new_unregistered_original","config_raw",lambda x:x["additional_original_inputs"].update({"extra.py":"0"*64}))
    argument_change("unknown_record","records_raw",lambda x:x["files"].update({"extra.py":{}}))
    argument_change("wrong_existing_derived_hash","records_raw",lambda x:x["files"][fixture].update(derived_sha256="0"*64))
    argument_change("old_stage_not_exact","records_raw",lambda x:x["files"][fixture]["stages"][0].update(whole_file_inverse_exact=False))
    argument_change("boolean_old_replacement_count","records_raw",lambda x:x["files"][fixture]["stages"][0]["replacements"][0].update(count=True))
    argument_change("missing_original","originals",lambda x:x.pop(fixture))
    argument_change("wrong_original_bytes","originals",lambda x:x.update({fixture:x[fixture]+b"\n"}))
    argument_change("wrong_helper_pin","helper_pins",lambda x:x.update({mod.GENERATOR+"source.py":"0"*64}))
    argument_change("wrong_population_helper_pin","helper_pins",lambda x:x.update({mod.GENERATOR+"process_population.py":"0"*64}))
    argument_change("wrong_whole_birth_helper_pin","helper_pins",lambda x:x.update({mod.GENERATOR+"process_births.py":"0"*64}))
    argument_change("extra_helper","helper_pins",lambda x:x.update({"extra.py":"0"*64}))
    argument_change("wrong_policy_source","policy",lambda x:x.update(source_sha256="0"*64))
    argument_change("overlapping_capture","policy",lambda x:x.update(packet_capture_root=x["legacy_capture_root"]))
    argument_change("preexisting_join","config_raw",lambda x:x.update(full35_process_source_preparation={}))
    refuse("strict_duplicate_json_field", lambda:mod.strict(b'{"x":1,"x":2}'))
    refuse("strict_nonfinite_json", lambda:mod.strict(b'{"x":NaN}'))

    def semantic_predecessor(name, relative, change):
        cloned = dict(arguments)
        cloned["prior"] = dict(prior)
        altered = change(prior[relative])
        assert altered != prior[relative]
        cloned["prior"][relative] = altered
        table = json.loads(records_raw)
        proof = stage(old[relative], altered, "explicit refreshed control predecessor")
        table["files"][relative] = dict(original_sha256=sha(old[relative]),
            derived_sha256=sha(altered),stages=[proof])
        cloned["records_raw"] = enc(table)
        cfg = json.loads(config_raw); cfg["derivations_sha256"] = sha(cloned["records_raw"])
        cloned["config_raw"] = enc(cfg)
        refuse(name,lambda:mod.plan(**cloned))

    semantic_predecessor("missing_Generator_tool_anchor_after_valid_whole_predecessor_inverse",qualification,
        lambda raw:raw.replace(cold_linker,b'LINKER = "'+b"0"*64+b'"',1))
    semantic_predecessor("missing_original_launcher_pin_site_after_valid_whole_inverse",mod.CONSTRUCTOR,
        lambda raw:raw.replace(b"    inputs.bind(LAUNCHER, LAUNCHER_SHA)\n",b"    inputs.bind(LAUNCHER)\n",1))
    semantic_predecessor("legacy_mutated_body_after_valid_whole_inverse","tests/current_runtime_live32.py",
        lambda raw:raw+b"\n# direct predecessor body control\n")

    stable = {relative:(candidate/relative).read_bytes() for relative in changed|extra}
    def rollback():
        for relative,raw in stable.items():
            write(candidate/relative,raw)
    def refresh_ledger(value):
        raw = enc(value); write(candidate/mod.LEDGER,raw)
        cfg=json.loads(stable[mod.PREFIX+"run-config.json"])
        cfg["full35_process_source_preparation"]["ledger_sha256"]=sha(raw)
        cfg["helper_inputs"][mod.LEDGER]=sha(raw)
        write(candidate/(mod.PREFIX+"run-config.json"),enc(cfg))
    def extra_reject(name, edit):
        try:
            value=json.loads(stable[mod.LEDGER]); edit(value); refresh_ledger(value)
            refuse(name,lambda:mod.verify_additional_launcher(
                candidate,candidate/mod.CURRENT,mod.CURRENT_SHA,bind))
        finally:
            rollback()
    extra_reject("extra_proof_field_with_refreshed_outer_ledger",
        lambda x:(x["stages"][mod.CURRENT].update(unapproved=True),
                  x["additional_subjects"][mod.CURRENT]["stage"].update(unapproved=True)))
    extra_reject("boolean_additional_count_with_refreshed_outer_ledger",
        lambda x:x.update(additional_source_subjects=True))
    extra_reject("boolean_inverse_count_with_refreshed_outer_ledger",
        lambda x:(x["stages"][mod.CURRENT]["replacements"][0].update(count=True),
                  x["additional_subjects"][mod.CURRENT]["stage"]["replacements"][0].update(count=True)))
    extra_reject("wrong_original_bytes_with_refreshed_outer_ledger",
        lambda x:x["additional_subjects"][mod.CURRENT].update(original_bytes=1))
    extra_reject("extra_additional_subject_with_refreshed_outer_ledger",
        lambda x:x["additional_subjects"].update({"extra.py":{}}))
    extra_reject("wrong_current_source_with_refreshed_outer_ledger",
        lambda x:x.update(source_sha256="0"*64))
    extra_reject("false_scope_promotion_with_refreshed_outer_ledger",
        lambda x:x["additional_subjects"][mod.CURRENT].update(counted_in_original206=True))
    refuse("wrong_historical_pin",lambda:mod.verify_additional_launcher(candidate,
        candidate/mod.CURRENT,"0"*64,bind))
    refuse("wrong_current_launcher_path",lambda:mod.verify_additional_launcher(candidate,
        candidate/mod.CONSTRUCTOR,mod.CURRENT_SHA,bind))
    try:
        write(candidate/mod.CURRENT,stable[mod.CURRENT]+b"\n")
        refuse("complete_actual_wrapper_tamper",lambda:mod.verify_additional_launcher(
            candidate,candidate/mod.CURRENT,mod.CURRENT_SHA,bind))
    finally:
        rollback()
    try:
        write(candidate/(mod.BASIS+mod.CURRENT),prior[mod.CURRENT]+b"\n")
        refuse("complete_historical_wrapper_tamper",lambda:mod.verify_additional_launcher(
            candidate,candidate/mod.CURRENT,mod.CURRENT_SHA,bind))
    finally:
        rollback()
    repeated=mod.verify_additional_launcher(candidate,candidate/mod.CURRENT,mod.CURRENT_SHA,bind)
    assert repeated[0]==a and mod.same(repeated[1],p1)
    positive("full_additional_readback_after_all_refreshed_negative_controls", {"whole_proof_equal":True})
    assert all(base.physical(Path(path))[1] == row for path,row in fixed_sources.items())
    positive("complete_all_producer_inputs_unchanged", {"source_files":len(fixed_sources)})
    report=dict(schema="heptatorch.full35.eight-source-projection-controls.v1",status="PASS",
        source=dict(path=str(source),bytes=len(source.read_bytes()),sha256=sha(source.read_bytes())),
        positive_controls=len(results["positive"]),rejected_controls=len(results["rejected"]),
        controls=results, complete_source_plan=ledger,
        additional_readback=p1,source_inputs_before=fixed_sources,
        source_inputs_after={path:base.physical(Path(path))[1] for path in fixed_sources},
        control_only_predecessor_projections=True, physical_materialization_executed=False,
        full_original206_executed=False, original33_executed=False,
        numerical_cases_executed=0,native_processes=0,Torch_imports=0,
        production_prepare_complete_candidate_still_required=True,
        all_original35_or_F64_qualification=False)
    write(output/"report.json",enc(report))
    print(json.dumps({key:report[key] for key in
        ("status","positive_controls","rejected_controls","native_processes","Torch_imports",
         "full_original206_executed")},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
