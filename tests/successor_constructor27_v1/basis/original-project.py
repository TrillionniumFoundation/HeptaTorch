#!/usr/bin/env python3
"""Explicit original35 constructor admission for the qualified 933 source.

This is source admission only. Every original35 native/reference case and the
unchanged observe_frozen_domain journal census must execute on the actual image.
The historical owner800 image is never passed to a native build reader.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
CONTRACT_SHA256 = "0a2f4d699a7c4269b15edfc17f4e798d84357aeb281516861d93feaed8402840"
SOURCE = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE = "955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
BUILD = "f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
HISTORICAL_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
OBSERVER_SHA = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
TRANSITION_SHA = "08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3"
PROFILE_SHA = "1e5e8db18a2e9a7bc4b98ac1063a427eb0e60613781962371dacafc76414529f"
TARGET = "tests/current_runtime_original35/observer.py"
BEFORE = (
    '    constructor_pins, constructor_transition = checked_transition(\n'
    '        build, bodies, config["function_pins"], CONSTRUCTORS)\n'
)
AFTER = (
    '    current_constructor_admission = load(\n'
    '        ROOT / "tools/current_runtime/canonical933_constructor_admission/project.py",\n'
    '        "current35_explicit933_constructor_admission")\n'
    '    constructor_pins, constructor_transition = current_constructor_admission.checked_transition(\n'
    '        build, bodies, config["function_pins"], CONSTRUCTORS,\n'
    '        ROOT, directory, inputs, checked_transition)\n'
)
FUNCTION = re.compile(
    rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)",
    re.M | re.S,
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, raw, name):
    path = Path(path).absolute()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def contract(bind):
    bind(HERE / "project.py")
    raw = bind(HERE / "source-contract.json", CONTRACT_SHA256)
    data = json.loads(raw)
    need(data["schema"] == "heptatorch.canonical933-original35-constructor-admission.v1"
         and data["actual"] == dict(source_sha256=SOURCE, native_sha256=IMAGE,
                                    build_sha256=BUILD, functions=933, units=17)
         and data["historical"]["source_sha256"] == CANONICAL
         and data["historical"]["native_sha256"] == HISTORICAL_IMAGE
         and data["observer"]["sha256"] == OBSERVER_SHA
         and data["transition"]["sha256"] == TRANSITION_SHA
         and data["profile"]["sha256"] == PROFILE_SHA
         and data["native_execution_performed"] is False
         and data["numerical_qualification_transferred"] is False,
         "the exact declared actual933 and historical source-only contract")
    return data


def parse_functions(raw, count):
    rows = [(name.decode(), body) for body, name in FUNCTION.findall(raw)]
    need(len(rows) == len(dict(rows)) == count, "complete unique native function inventory")
    return dict(rows)


def fixed_build(build, raw_build):
    need(sha(raw_build) == BUILD and json.loads(raw_build) == build,
         "the exact actual cold-build metadata; no historical build substitution")
    need((build["source_sha256"], build["native_sha256"], build["functions"],
          build["units_planned"], build["complete_core_bodies_matched"])
         == (SOURCE, IMAGE, 933, 17, 933),
         "the exact actual933 source/image/17-object build")


def lineage(inverse, canonical):
    need(sha(canonical) == CANONICAL
         and inverse["source_sha256"] == SOURCE
         and inverse["canonical_source_sha256"] == CANONICAL
         and inverse["functions"] == 933 and inverse["canonical_functions"] == 800
         and inverse["all_definitions_and_order_accounted_for"] is True
         and inverse["whole_round_trip_exact"] is True
         and inverse["whole_source_inverse_exact"] is True
         and inverse["source_lineage_only"] is True
         and inverse["native_execution_performed"] is False
         and inverse["numerical_qualification_transferred"] is False,
         "complete933-to800 source inverse with no numerical-result transfer")


def semantic_domain(actual, historical, published_pins, constructor_names, profile, data):
    need(list(constructor_names) == data["constructor_names"]
         and len(constructor_names) == len(set(constructor_names)) == 20,
         "all original20 constructor names in their original order")
    need(published_pins == profile["function_pins"]
         and {n: published_pins[n] for n in constructor_names} == data["published_constructor_pins"],
         "the complete original published profile and all20 constructor pins")
    names = sorted(set(constructor_names) | set(data["viewinfo_root_names"])
                   | set(data["expected_helpers"]))
    need(len(names) == 27 and set(names) == set(data["body_pins"]),
         "the complete27 constructor/helper/ViewInfo body domain")
    for name in names:
        need(name in actual and name in historical
             and actual[name] == historical[name]
             and sha(actual[name]) == data["body_pins"][name],
             "unchanged whole actual933/canonical800 body: " + name)
    return {name: sha(actual[name]) for name in names}


def checked_transition(build, bodies, published_pins, constructor_names,
                       repository, directory, inputs, original_checked_transition):
    """Bind the real933 build, then prove the original800 source transition.

    The old helper is invoked solely as a labelled historical source proof on
    recovered800 bytes. The returned pins are independently checked against the
    actual933 bodies. No alternative image is executed or admitted as current.
    """
    repository, directory = Path(repository).resolve(), Path(directory).resolve()
    data = contract(inputs.bind)
    raw_build = inputs.bind(directory / "build.json", BUILD)
    fixed_build(build, raw_build)
    raw_source = inputs.bind(directory / "runtime.hepta", SOURCE)
    inputs.bind(directory / "heptatorch", IMAGE)
    actual = parse_functions(raw_source, 933)
    need(bodies == actual, "every passed body equals the actual933 physical source")
    runtime_path = repository / "tools/current_runtime/canonical933_admission/runtime.py"
    runtime_raw = inputs.bind(runtime_path)
    runtime = load(runtime_path, runtime_raw, "current35_complete933_build_and_lineage")
    actual_build, canonical, inverse = runtime.bind_actual_build(directory, inputs)
    need(actual_build == build, "the complete17-object reader admitted this exact actual build")
    lineage(inverse, canonical)
    historical = parse_functions(canonical, 800)
    profile_path = repository / data["profile"]["relative"]
    profile_raw = inputs.bind(profile_path, PROFILE_SHA)
    need(len(profile_raw) == data["profile"]["bytes"], "complete original profile bytes")
    profile = json.loads(profile_raw)
    selected = semantic_domain(actual, historical, published_pins,
                               constructor_names, profile, data)
    transition_path = repository / data["transition"]["relative"]
    transition_raw = inputs.bind(transition_path, TRANSITION_SHA)
    need(len(transition_raw) == data["transition"]["bytes"], "complete original transition helper")
    original = load(transition_path, transition_raw, "current35_original800_source_transition")
    need(original.OWNER800 == (CANONICAL, HISTORICAL_IMAGE)
         and original.HELPERS == data["expected_helpers"]
         and set(original.EDITS) == set(data["required_reverse_edits"]),
         "the original exact owner800 source transition and three edit domains")
    need(original_checked_transition.__code__ == original.checked_transition.__code__
         and original_checked_transition.__globals__["EDITS"] == original.EDITS
         and original_checked_transition.__globals__["HELPERS"] == original.HELPERS
         and original_checked_transition.__globals__["OWNER800"] == original.OWNER800,
         "the caller still supplies the complete unchanged original transition helper")
    historical_build = dict(source_sha256=CANONICAL, native_sha256=HISTORICAL_IMAGE)
    pins, old_proof = original.checked_transition(
        historical_build, historical, profile["function_pins"], tuple(constructor_names))
    need(old_proof is not None
         and old_proof["constructor_reverse_edits"] == data["required_reverse_edits"]
         and old_proof["observed_helper_pins"] == data["expected_helpers"]
         and old_proof["previously_qualified_runtime_result_transferred"] is False
         and pins == {name: sha(actual[name]) for name in constructor_names},
         "all three complete historical inverses yield the actual933 constructor pins")
    proof = dict(old_proof)
    proof.update(
        schema="heptatorch.current933-original35-constructor-source-proof.v1",
        actual_build_sha256=BUILD, actual_source_sha256=SOURCE,
        actual_native_sha256=IMAGE, actual_functions=933, actual_units=17,
        actual_build_directory=str(directory),
        historical_subject="recovered canonical800 source only; historical image not executed",
        historical_source_sha256=CANONICAL, historical_image_sha256=HISTORICAL_IMAGE,
        complete_actual_source_inverse=inverse,
        unchanged_actual_and_recovered_body_sha256=selected,
        selected_whole_bodies=27, original_transition_helper_sha256=TRANSITION_SHA,
        original_profile_sha256=PROFILE_SHA,
        physical_observation_still_required=data["physical_domain"],
        original_observe_frozen_domain_unchanged=True,
        source_admission_only=True, native_execution_performed=False,
        numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False,
    )
    return pins, proof


def restore(derived, proof=None):
    need(isinstance(derived, bytes) and derived.count(AFTER.encode()) == 1,
         "one exact explicit933 constructor call inverse")
    raw = derived.replace(AFTER.encode(), BEFORE.encode(), 1)
    need(sha(raw) == OBSERVER_SHA, "the whole original observer is restored byte-for-byte")
    if proof is not None:
        need(proof["target"] == TARGET and proof["original_sha256"] == OBSERVER_SHA
             and proof["derived_sha256"] == sha(derived)
             and proof["whole_file_inverse_exact"] is True,
             "the complete recorded constructor observer derivation")
    return raw


def apply(raw):
    need(isinstance(raw, bytes) and sha(raw) == OBSERVER_SHA,
         "the complete original observer is the only accepted parent")
    need(raw.count(BEFORE.encode()) == 1 and raw.count(AFTER.encode()) == 0,
         "one original constructor call site")
    derived = raw.replace(BEFORE.encode(), AFTER.encode(), 1)
    compile(derived, TARGET, "exec", dont_inherit=True, optimize=0)
    need(restore(derived) == raw, "whole observer byte inverse")
    old_tree, new_tree = ast.parse(raw), ast.parse(derived)
    functions = lambda tree: {n.name: ast.dump(n, include_attributes=False)
                             for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    old_functions, new_functions = functions(old_tree), functions(new_tree)
    need(old_functions.keys() == new_functions.keys(), "all observer functions preserved")
    changed = sorted(n for n in old_functions if old_functions[n] != new_functions[n])
    need(changed == ["configure"], "only the explicit constructor admission call is adapted")
    site = dict(label="explicit-actual933-constructor-source-lineage",
                before=BEFORE, after=AFTER, expected_count=1, count=1)
    proof = dict(
        schema="heptatorch.canonical933-constructor-observer-derivation.v1",
        target=TARGET, input_sha256=sha(raw), original_sha256=sha(raw),
        derived_sha256=sha(derived), whole_file_inverse_exact=True,
        affected_functions=changed, unique_replacement_sites=[site],
        replacements=[dict(before=BEFORE, after=AFTER, count=1)],
        unchanged_functions=sorted(set(old_functions) - set(changed)),
        original_constructor_transition_unchanged=True,
        original_frozen_domain_census_unchanged=True,
        numeric_reference_owner_or_EOF_assertions_changed=False,
        native_execution_performed=False, numerical_qualification_transferred=False,
    )
    return derived, proof


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--proof", required=True, type=Path)
    args = parser.parse_args()
    derived, proof = apply(args.input.read_bytes())
    for path, raw in ((args.output, derived),
                      (args.proof, (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode())):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    print(json.dumps(dict(status="PASS_SOURCE_DERIVATION_ONLY", **proof)), flush=True)


if __name__ == "__main__":
    main()
