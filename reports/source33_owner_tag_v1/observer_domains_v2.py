"""Keep original ViewInfo pins while admitting the explicit actual27 proof.

The sole observer edit consumes the independently checked constructor domain.
Original Owner equations, all84-word observations, transitions and numerical
recipes remain byte-for-byte outside configure. Whole206 inverses are retained.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

RELATIVE = "tests/current_runtime_original35/observer.py"
CANONICAL_OBSERVER = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
BEFORE = '''    viewinfo_pins = {}
    for name in VIEWINFO_ROOT_FUNCTIONS:
        expected = config["function_pins"][name]
        require(name in bodies and sha(bodies[name]) == expected, "ViewInfo root contract changed: " + name)
        viewinfo_pins[name] = expected
    viewinfo = extend_viewinfo(module, original_raw)
    viewinfo["published_HIA_root_body_pins"] = viewinfo_pins
'''
PREVIOUS_AFTER = '''    require(constructor_transition is not None
            and constructor_transition["selected_whole_bodies"] == 27
            and constructor_transition["source_admission_only"] is True
            and constructor_transition["native_execution_performed"] is False
            and constructor_transition["numerical_qualification_transferred"] is False,
            "explicit actual27 source-domain proof remains separate from execution")
    actual_selected = constructor_transition["actual_selected_function_pins"]
    historical_selected = constructor_transition["historical_selected_function_pins"]
    require(len(actual_selected) == len(historical_selected) == 27
            and actual_selected.keys() == historical_selected.keys()
            and all(config["function_pins"][name] == expected
                    for name, expected in historical_selected.items()),
            "all original published27 pins stay bound to their historical subject")
    require(all(name in bodies and sha(bodies[name]) == expected
                for name, expected in actual_selected.items())
            and constructor_pins == {name: actual_selected[name] for name in CONSTRUCTORS},
            "all actual27 bodies and all20 returned constructor pins are the complete checked source")
    viewinfo_pins, historical_viewinfo_pins = {}, {}
    for name in VIEWINFO_ROOT_FUNCTIONS:
        expected = actual_selected[name]
        require(name in bodies and sha(bodies[name]) == expected, "actual ViewInfo root contract changed: " + name)
        viewinfo_pins[name] = expected
        historical_viewinfo_pins[name] = historical_selected[name]
    viewinfo = extend_viewinfo(module, original_raw)
    viewinfo["published_HIA_root_body_pins"] = historical_viewinfo_pins
    viewinfo["actual_HIA_root_body_pins"] = viewinfo_pins
    viewinfo["actual_constructor_domain"] = constructor_transition["actual_constructor_domain"]
'''
AFTER = '''    require(constructor_transition is not None
            and constructor_transition["selected_whole_bodies"] == 27
            and constructor_transition["source_admission_only"] is True
            and constructor_transition["native_execution_performed"] is False
            and constructor_transition["numerical_qualification_transferred"] is False,
            "explicit actual27 source-domain proof remains separate from execution")
    actual_selected = constructor_transition["actual_selected_function_pins"]
    historical_selected = constructor_transition["historical_selected_function_pins"]
    required_helpers = {"linear_bias_output_version", "normalization_output_layout"}
    required_reverse_edits = {"linear", "layernorm", "batchnorm_eval"}
    required_selected = set(CONSTRUCTORS) | set(VIEWINFO_ROOT_FUNCTIONS) | required_helpers
    require(len(CONSTRUCTORS) == 20 and len(VIEWINFO_ROOT_FUNCTIONS) == 6
            and len(required_selected) == len(actual_selected) == len(historical_selected) == 27
            and set(actual_selected) == set(historical_selected) == required_selected,
            "the complete20 constructor, six ViewInfo and two helper subjects select exactly27 bodies")
    historical_reverse = constructor_transition["constructor_reverse_edits"]
    historical_helpers = constructor_transition["observed_helper_pins"]
    require(set(historical_reverse) == required_reverse_edits
            and set(historical_helpers) == required_helpers
            and constructor_transition["previously_qualified_runtime_result_transferred"] is False,
            "all three original whole-body inverses and two canonical helper subjects remain explicit")
    require(all(set(historical_reverse[name]) ==
                    {"observed_sha256", "inverse_sha256", "exact_whole_body_inverse"}
                and historical_reverse[name]["exact_whole_body_inverse"] is True
                and historical_reverse[name]["observed_sha256"] == historical_selected[name]
                and historical_reverse[name]["inverse_sha256"] == config["function_pins"][name]
                for name in required_reverse_edits),
            "canonical800 constructor bodies retain their complete inverses to the published profile")
    require(all(name not in config["function_pins"]
                and historical_helpers[name] == historical_selected[name]
                for name in required_helpers),
            "the two canonical helper bodies are explicit additions to the published profile")
    historical_unchanged = required_selected - required_reverse_edits - required_helpers
    require(len(historical_unchanged) == 22
            and {name for name in required_selected if name in config["function_pins"]} ==
                required_selected - required_helpers
            and all(config["function_pins"][name] == historical_selected[name]
                    for name in historical_unchanged),
            "all22 unchanged selected bodies and the exact25 published subjects remain bound")
    require(all(historical_selected[name] == config["function_pins"][name]
                for name in VIEWINFO_ROOT_FUNCTIONS),
            "all six original published ViewInfo pins retain their historical subject")
    require(all(name in bodies and sha(bodies[name]) == expected
                for name, expected in actual_selected.items())
            and constructor_pins == {name: actual_selected[name] for name in CONSTRUCTORS},
            "all actual27 bodies and all20 returned constructor pins are the complete checked source")
    viewinfo_pins, historical_viewinfo_pins = {}, {}
    for name in VIEWINFO_ROOT_FUNCTIONS:
        expected = actual_selected[name]
        require(name in bodies and sha(bodies[name]) == expected, "actual ViewInfo root contract changed: " + name)
        viewinfo_pins[name] = expected
        historical_viewinfo_pins[name] = historical_selected[name]
    viewinfo = extend_viewinfo(module, original_raw)
    viewinfo["published_HIA_root_body_pins"] = historical_viewinfo_pins
    viewinfo["actual_HIA_root_body_pins"] = viewinfo_pins
    viewinfo["actual_constructor_domain"] = constructor_transition["actual_constructor_domain"]
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual observer domain binding: " + message)


def adapt(raw, rewrite):
    need(raw.count(BEFORE.encode()) == 1 and AFTER.encode() not in raw,
         "one complete original ViewInfo pin block")
    proposed = raw.replace(BEFORE.encode(), AFTER.encode(), 1)
    old, new = rewrite.definitions(raw), rewrite.definitions(proposed)
    need(old.keys() == new.keys() and {name for name in old if old[name] != new[name]} == {"configure"},
         "the entire observer changes only its explicit configuration boundary")
    current, proof = rewrite.derive(raw, [dict(label="bind actual and historical27 pins to separate subjects",
        before=BEFORE, after=AFTER, count=1)], ["configure"])
    need(current == proposed and current.replace(AFTER.encode(), BEFORE.encode(), 1) == raw,
         "whole observer forward and inverse, including every numerical predicate")
    return current, proof


def reconcile_previous(raw, rewrite):
    """Correct the prior subject relation through a complete observer inverse."""
    need(raw.count(PREVIOUS_AFTER.encode()) == 1 and AFTER.encode() not in raw,
         "one exact previous actual27 ViewInfo subject block")
    current, proof = rewrite.derive(raw, [
        dict(label="canonical27 equals published22 plus three full inverses and two helpers",
             before=PREVIOUS_AFTER, after=AFTER, count=1)
    ], ["configure"])
    need(current.replace(AFTER.encode(), PREVIOUS_AFTER.encode(), 1) == raw
         and proof["whole_file_inverse_exact"] is True,
         "every previous observer byte recovered, including all original numerical predicates")
    return current, proof


def apply(derived, records, rewrite):
    raw = derived[RELATIVE]
    need(RELATIVE in records["files"] and records["files"][RELATIVE]["derived_sha256"] == sha(raw),
         "complete prior observer derivation remains bound")
    new, proof = adapt(raw, rewrite)
    records["files"][RELATIVE]["stages"].append(proof)
    records["files"][RELATIVE]["derived_sha256"] = sha(new)
    derived[RELATIVE] = new
    return proof


def load(path, name):
    raw = path.read_bytes()
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "whole source helper unchanged")
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--stage-one", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source-only inverse execution")
    stage = args.stage_one.resolve(strict=True)
    preparation = json.loads((stage / "preparation.json").read_bytes())
    need(preparation["status"] == "PASS_COMPLETE206_SOURCE_INVERSES_ONLY"
         and preparation["original_files"] == preparation["derived_files"] == 206
         and preparation["original_groups"] == 35 and preparation["original_cases"] == 16365,
         "all original206 source bytes and full35 denominators, without physical qualification reuse")
    source = {name: (stage / "original" / name).read_bytes()
              for name in preparation["original_file_sha256"]}
    derived = {name: (stage / "candidate" / name).read_bytes()
               for name in preparation["derived_file_sha256"]}
    need(len(source) == len(derived) == 206
         and {name: sha(raw) for name, raw in source.items()} == preparation["original_file_sha256"]
         and {name: sha(raw) for name, raw in derived.items()} == preparation["derived_file_sha256"],
         "all206 original and all206 predecessor derived whole bytes")
    records = json.loads((stage / "derivations.json").read_bytes())
    preparer = load(stage / "metadata/prepare.py", "whole206_original_preparer")
    rewrite = load(stage / "metadata/rewrite.py", "whole206_frozen_rewrite")
    preparer.verify_derivations(source, derived, records)
    proof = apply(derived, records, rewrite)
    preparer.verify_derivations(source, derived, records)
    need(sha(source[RELATIVE]) == CANONICAL_OBSERVER, "complete original constructor observer")
    out = args.output.absolute()
    need(not out.exists() and out.resolve() == out, "new independent source-only result")
    out.mkdir(parents=True)
    (out / "observer.py").write_bytes(derived[RELATIVE])
    (out / "derivations.json").write_text(json.dumps(records, sort_keys=True, indent=2) + "\n")
    result = dict(schema="heptatorch.successor-image16.original35-observer-domain-adapter.v1",
        status="PASS_COMPLETE206_INVERSES_WITH_EXPLICIT_ACTUAL27_VIEWINFO_BINDING",
        original_files=206, whole_inverses=206, original_groups=35, original_cases=16365,
        original_observer_sha256=CANONICAL_OBSERVER, actual_derived_observer_sha256=sha(derived[RELATIVE]),
        new_derivation=proof, complete_derivations_sha256=sha((out / "derivations.json").read_bytes()),
        actual_constructor_domain_required=True, historical_canonical27_body_pins_preserved=True,
        original_published25_subjects_preserved=True, original_three_whole_body_inverses_required=True,
        actual27_body_pins_and_actual20_returned_pins_checks_emitted=True,
        actual_observer_configure_executed=False,
        all_original_Owner_numeric_and_resource_bodies_outside_configure_unchanged=True,
        recovered_previous_physical_profile_reused=False, native_executed=False,
        Torch_executed=False, runtime_qualification_transferred=False, full_original35_qualified=False)
    (out / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "original_files", "whole_inverses")}, sort_keys=True))


if __name__ == "__main__":
    main()
