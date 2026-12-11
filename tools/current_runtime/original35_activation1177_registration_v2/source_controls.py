#!/usr/bin/env python3
"""Reproduce the failed source-plan registration and verify every original source inverse."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "tools/current_runtime/original35_activation1177_v1"
BASE = ROOT.parent
ADMISSION = BASE / "original35-final1177-baseline-chain-v1/admission/admission.json"
ADMISSION_SHA = "5af936c71a53ba6a0c581791de0a0dda2a0f4e2e0f91a72ef8284eed2f0dfdeb"
LEGACY = "tests/current_runtime_legacy/run.py"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def load(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def emit(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)

def production_block(raw, first, last):
    tree = ast.parse(raw)
    fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "prepare")
    texts = [ast.get_source_segment(raw.decode(), x) for x in fn.body]
    begin = next(i for i, text in enumerate(texts) if text.startswith(first))
    finish = next(i for i, text in enumerate(texts) if i >= begin and text.startswith(last))
    return ast.fix_missing_locations(ast.Module(body=fn.body[begin:finish + 1], type_ignores=[]))

def main():
    need(not sys.flags.optimize and __debug__ and sys.version_info[:2] == (3, 12), "fixed CPython3.12")
    need(len(sys.argv) == 3 and sys.argv[1] == "--output", "one new output directory")
    output = Path(sys.argv[2]).absolute()
    need(not output.exists() and output.resolve() == output and not output.is_relative_to(ROOT), "fresh isolated output")
    output.mkdir(parents=True)
    raw = (HERE / "prepare_execution.py").read_bytes()
    old = (OLD / "prepare_execution.py").read_bytes()
    deriv = json.loads((HERE / "source-derivation.json").read_bytes())
    need(sha(old) == deriv["original_sha256"] == "648b6c1f7f04f8eb550b3c729bdb0c7f8383386143d67368a3c5eea4eb4530ba", "whole failed source")
    need(sha(raw) == deriv["derived_sha256"] == "48babb60276da9713c17abbc6b3540d2a16ac48dc5fccaa8d66147fcb1af006c", "whole corrected source")
    restored = raw
    for row in reversed(deriv["edits"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(row["count"] == 1 and restored.count(after) == 1, "one complete source inverse anchor")
        restored = restored.replace(after, before, 1)
    need(restored == old, "the complete failed driver is recovered byte for byte")
    p = load(HERE / "prepare_execution.py", raw, "final1177_registered_original76_prepare")
    profile_path = ROOT / "tools/current_runtime/successor_admission/profile.py"
    profile_module = load(profile_path, profile_path.read_bytes(), "final1177_registration_profile")
    inputs = profile_module.Inputs()
    inputs.bind(HERE / "prepare_execution.py", sha(raw))
    inputs.bind(HERE / "source-derivation.json")
    inputs.bind(Path(__file__).resolve())
    inputs.bind(OLD / "prepare_execution.py", sha(old))
    locked = profile_module.pins(inputs)
    observer_pins = json.loads(inputs.bind(p.HERE / "frozen-observer-inputs.json", p.OBSERVER_INPUTS_SHA))
    receipt = json.loads(inputs.bind(ADMISSION, ADMISSION_SHA))
    need(receipt["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY" and receipt["numerical_qualification_transferred"] is False,
         "bind the original successful physical admission receipt without replacing or rerunning its cold builds")
    profile = receipt["profile"]
    need((profile["source_sha256"], profile["functions"], profile["units"]) ==
         ("9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36", 1177, 24), "same actual source and unit population")
    build = json.loads(inputs.bind(Path(profile["build_directory"]) / "build.json", profile["build_sha256"]))
    manifests = [Path(path) for path, row in build["inputs"].items()
                 if Path(path).name == "manifest.json" and row["sha256"] == profile["manifest_sha256"]]
    need(len(manifests) == 1, "same complete original partition manifest")
    inputs.bind(manifests[0], profile["manifest_sha256"])
    metadata_profile = dict(profile, source_manifest=str(manifests[0]), cold_build_manifest=profile["source_manifest"],
                            source_manifest_role="actual original source-partition input from the cold producer receipt")
    original_raw = inputs.bind(p.METADATA / "original-inputs.json", p.ORIGINALS_SHA)
    inventory = json.loads(original_raw)
    need((inventory["original_group_count"], inventory["original_case_count"], inventory["additional_f64_view_cases"],
          inventory["additional_f64_view_sessions"], len(inventory["original_files"])) == (35, 16365, 1124, 1175, 205),
         "all unchanged original denominators")
    originals = {relative: inputs.bind(ROOT / relative, digest) for relative, digest in inventory["original_files"].items()}
    originals[p.CONSTRUCTOR_OBSERVER] = inputs.bind(ROOT / p.CONSTRUCTOR_OBSERVER, p.CONSTRUCTOR_SHA)
    need(len(originals) == 206, "all original source files are physically rebound")
    rewrite_path = p.METADATA / "rewrite.py"
    rewrite = load(rewrite_path, inputs.bind(rewrite_path, locked[rewrite_path.relative_to(ROOT).as_posix()]), "registration_original_rewrite")
    olddefs, newdefs = rewrite.definitions(old), rewrite.definitions(raw)
    need(olddefs.keys() == newdefs.keys() and sorted(k for k in olddefs if olddefs[k] != newdefs[k]) == ["prepare"],
         "only the source-plan registration inside prepare changes")
    env = dict(p.__dict__)
    env.update(inputs=inputs, locked=locked, observer_pins=observer_pins, profile=profile, metadata_profile=metadata_profile,
               inventory=inventory, original_raw=original_raw, originals=originals, rewrite=rewrite,
               output=output / "source-plan")
    env["output"].mkdir()
    prefix = production_block(raw, 'metadata_dir = output / "metadata"', "derived, records, extra_files, coordinator_proof = coordinator.apply(")
    exec(compile(prefix, str(HERE / "prepare_execution.py") + ":actual-source-plan", "exec", dont_inherit=True, optimize=0), env)
    derived, records = env["derived"], env["records"]
    need(LEGACY not in records["files"] and derived[LEGACY] == originals[LEGACY]
         and sha(derived[LEGACY]) == "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42",
         "reproduce the precise missing-record state from the actual 206-file plan")
    env["preparer"].verify_derivations(originals, derived, records)
    prior_records = copy.deepcopy(records)
    prior_derived = dict(derived)
    first = 'need(profile["source_sha256"] == "9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"'
    last = "preparer.verify_derivations(originals, derived, records)"
    oldblock, newblock = production_block(old, first, last), production_block(raw, first, last)
    oldenv = dict(env, records=copy.deepcopy(records), derived=dict(derived), extra_files=dict(env["extra_files"]))
    try:
        exec(compile(oldblock, str(OLD / "prepare_execution.py") + ":actual-failed-stage", "exec", dont_inherit=True, optimize=0), oldenv)
    except KeyError as error:
        need(error.args == (LEGACY,), "exact original KeyError, not a substitute failure")
        reproduced = dict(type=type(error).__name__, message=str(error), key=error.args[0])
    else:
        raise ValueError("the original missing-registration defect was not reproduced")
    expected_writes = {}
    def capture(path, value):
        need(path == env["output"] / "original76-getter-source-derivation.json" and path not in expected_writes,
             "only the original explicit getter derivation output")
        expected_writes[path] = value
    newenv = dict(env, records=copy.deepcopy(records), derived=dict(derived), extra_files=dict(env["extra_files"]), write=capture)
    exec(compile(newblock, str(HERE / "prepare_execution.py") + ":actual-fixed-stage", "exec", dont_inherit=True, optimize=0), newenv)
    fixed_derived, fixed_records = newenv["derived"], newenv["records"]
    need(len(fixed_derived) == 206 and len(fixed_records["files"]) == len(prior_records["files"]) + 1,
         "only the previously unchanged original76 driver adds one inverse record")
    need(set(fixed_records["files"]) - set(prior_records["files"]) == {LEGACY}, "no unrelated observer record changed")
    need(all(fixed_derived[k] == prior_derived[k] for k in fixed_derived if k != LEGACY), "all other 205 complete derived source files unchanged")
    need(all(fixed_records["files"][k] == prior_records["files"][k] for k in prior_records["files"]),
         "all prior complete stage chains unchanged")
    need(newenv["explicit_proof"]["changed_definitions"] == ["main"], "existing explicit getter transport remains confined to main")
    need(fixed_derived[LEGACY] == oldenv["derived"][LEGACY], "fixed registration does not alter the already produced observer bytes")
    registered = dict(env, records=copy.deepcopy(prior_records), derived=dict(prior_derived), extra_files=dict(env["extra_files"]))
    registered["records"]["files"][LEGACY] = dict(original_sha256=sha(originals[LEGACY]), derived_sha256=sha(originals[LEGACY]), stages=[])
    registered["write"] = lambda path, value: need(value == next(iter(expected_writes.values())), "same explicit getter proof for an existing exact record")
    exec(compile(newblock, str(HERE / "prepare_execution.py") + ":preexisting-record", "exec", dont_inherit=True, optimize=0), registered)
    need(registered["records"] == fixed_records and registered["derived"] == fixed_derived,
         "existing exact registrations and missing registrations produce identical complete source plans")
    controls = []
    def refused(label, mutate):
        o, d, r = dict(originals), dict(fixed_derived), copy.deepcopy(fixed_records)
        mutate(o, d, r)
        try:
            env["preparer"].verify_derivations(o, d, r)
        except (ValueError, KeyError, SyntaxError, TypeError) as error:
            controls.append(dict(label=label, rejected=True, error_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("complete original inverse accepted corruption: " + label)
    refused("remove first observer record", lambda o,d,r: r["files"].pop(LEGACY))
    refused("wrong registered physical original", lambda o,d,r: r["files"][LEGACY].__setitem__("original_sha256", "0"*64))
    refused("wrong final source digest", lambda o,d,r: r["files"][LEGACY].__setitem__("derived_sha256", "0"*64))
    refused("wrong stage predecessor", lambda o,d,r: r["files"][LEGACY]["stages"][-1].__setitem__("original_sha256", "0"*64))
    refused("wrong stage final digest", lambda o,d,r: r["files"][LEGACY]["stages"][-1].__setitem__("derived_sha256", "0"*64))
    refused("drop entire stage", lambda o,d,r: r["files"][LEGACY].__setitem__("stages", []))
    refused("nonunique inverse count", lambda o,d,r: r["files"][LEGACY]["stages"][-1]["replacements"][0].__setitem__("count", 2))
    refused("alter inverse predecessor bytes", lambda o,d,r: r["files"][LEGACY]["stages"][-1]["replacements"][0].__setitem__("before", "corrupted-original\n"))
    refused("alter inverse successor bytes", lambda o,d,r: r["files"][LEGACY]["stages"][-1]["replacements"][0].__setitem__("after", "missing-successor\n"))
    refused("alter original76 observer bytes", lambda o,d,r: d.__setitem__(LEGACY, d[LEGACY] + b"\n"))
    refused("alter physical original76", lambda o,d,r: o.__setitem__(LEGACY, o[LEGACY] + b"\n"))
    other = next(k for k in originals if k not in fixed_records["files"])
    refused("alter an unrecorded other original", lambda o,d,r: d.__setitem__(other, d[other] + b"\n"))
    refused("omit a mandatory original source", lambda o,d,r: o.pop(other))
    refused("omit a mandatory derived source", lambda o,d,r: d.pop(other))
    need(len(controls) == 14, "all independently executed whole-file corruption controls")
    for path, value in expected_writes.items():
        emit(path, value)
    emit(output / "actual-original-registration-failure.json", encoded(reproduced))
    emit(output / "all206-derivations.json", encoded(fixed_records))
    emit(output / "all206-source-identities.json", encoded({k:dict(original_sha256=sha(originals[k]), derived_sha256=sha(fixed_derived[k])) for k in sorted(originals)}))
    emit(output / "negative-controls.json", encoded(controls))
    emit(output / "corrected-original76-run.py", fixed_derived[LEGACY])
    emit(output / "failed-driver-original.py", old)
    inputs.recheck()
    report = dict(schema="heptatorch.original35.first-observer-registration-source-controls.v2",
        status="PASS_ALL206_ORIGINAL_SOURCE_INVERSES_AND_FIRST_STAGE_REGISTRATION_ONLY",
        original_driver_sha256=sha(old), corrected_driver_sha256=sha(raw), exact_original_failure=reproduced,
        physical_admission_sha256=ADMISSION_SHA, source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        original_files=206, original_groups=35, original_cases=16365, additional_F64_cases=1124, additional_F64_sessions=1175,
        validation_files_required=12570, validation_tree_materialized_by_this_source_control=False,
        original_record_count=len(prior_records["files"]), corrected_record_count=len(fixed_records["files"]),
        all206_complete_source_inverses_replayed=True, other205_derived_source_bytes_unchanged=True,
        all_prior_recorded_stages_unchanged=True, original76_observer_source_bytes_identical_to_failed_plan=True,
        existing_record_positive=True, source_corruption_refusals=len(controls),
        original_timeouts_or_expected_values_changed=False, full_cold_admission_reexecuted=False,
        native_or_reference_execution_performed=False, numerical_qualification_transferred=False,
        source_inputs=inputs.records)
    emit(output / "report.json", encoded(report))
    print(json.dumps({k:report[k] for k in ("status", "original_files", "source_corruption_refusals", "corrected_driver_sha256")}, sort_keys=True))

if __name__ == "__main__":
    main()
