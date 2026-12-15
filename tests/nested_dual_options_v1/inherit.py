"""Preserve the complete dual2307 entry bodies and add explicitly counted nested populations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT_HELPER_SHA = "6b63efc729874c29a9f2574350bc9f391967161d9e96c49b2eb3b042d9928485"
PARENT_TRAINING_SHA = "e1dd48ad128fd8dd1960ece85d129a11509665d175cec96a22dbfc866b095590"
EDITS = {
    "run.py": [
        [
            "\"\"\"Execute coupled training and all original layout, AD and training populations on one image.\"\"\"",
            "\"\"\"Execute the complete original training/layout/AD gates plus nested graph and nested training on one image.\"\"\"",
            1
        ],
        [
            "profile=\"dualoptions2307\", functions=2307",
            "profile=\"nesteddual2330\", functions=2330",
            1
        ],
        [
            "heptatorch.dual-options-training.same-image.v1",
            "heptatorch.nested-dual-options.same-image.v1",
            1
        ],
        [
            "tests/dual_options_training_v1/",
            "tests/nested_dual_options_v1/",
            3
        ],
        [
            "PASS_DUAL_OPTIONS_SAME_IMAGE_TRAINING_LAYOUT_AND_AD_POPULATIONS",
            "PASS_NESTED_DUAL_OPTIONS_SAME_IMAGE_ALL_POPULATIONS",
            1
        ],
        [
            "FAIL_DUAL_OPTIONS_SAME_IMAGE_POPULATIONS",
            "FAIL_NESTED_DUAL_OPTIONS_SAME_IMAGE_POPULATIONS",
            1
        ],
        [
            "                     \"inherit.py\", \"training.py\", \"coupled.py\", \"reference.py\", \"cases.py\"):\n",
            "                     \"inherit.py\", \"training.py\", \"coupled.py\", \"reference.py\", \"cases.py\",\n                     \"integration.py\", \"prepare.py\", \"source-lock.json\", \"coexistence_scope.py\",\n                     \"build_bridge.py\", \"nested_gate.py\", \"gate_derivation.py\",\n                     \"nested_reference.py\", \"nested_coupled.py\", \"nested_training.py\"):\n",
            1
        ],
        [
            "        report[\"training\"] = training_result\n",
            "        report[\"training\"] = training_result\n        integration = load(HERE / \"integration.py\", \"complete_nested_training_integration\")\n        nested_result = integration.execute(stage, inputs, application, prefix, manifest, wheel, binary,\n                                            baseline, references, native, output)\n        report[\"nested_integration\"] = nested_result\n",
            1
        ],
        [
            "        required |= training.REQUIRED\n",
            "        required |= training.REQUIRED | integration.REQUIRED\n",
            1
        ],
        [
            "native_case_total_excluding_controls=13496",
            "native_case_total_excluding_controls=13672",
            1
        ],
        [
            "fresh_reference_cases=12712",
            "fresh_reference_cases=12888",
            1
        ],
        [
            "        report.update(native_training_cases=1396, fresh_training_reference_cases=1104)\n",
            "        report.update(native_training_cases=1484, fresh_training_reference_cases=1192,\n                      additional_mixed_nested_cases=88, additional_nested_training_cases=88)\n",
            1
        ]
    ],
    "fresh44.py": [],
    "ad_regressions.py": [
        [
            "default=\"dualoptions2307\"",
            "default=\"nesteddual2330\"",
            1
        ]
    ],
    "roll4602.py": [],
    "training.py": [
        [
            "tests/dual_options_training_v1/reference.py",
            "tests/nested_dual_options_v1/reference.py",
            1
        ],
        [
            "tests/dual_options_training_v1/coupled.py",
            "tests/nested_dual_options_v1/coupled.py",
            1
        ]
    ]
}


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(ok, message):
    if not ok:
        raise ValueError(message)


def changed(raw, edits):
    derived = raw
    positions = []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(a != b and derived.count(a) == count, "entire exact inherited source context")
        cursor = 0
        for _ in range(count):
            at = derived.index(a, cursor)
            derived = derived[:at] + b + derived[at + len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    inverse = derived
    for at, a, b in reversed(positions):
        need(inverse[at:at + len(b)] == b, "exact full inherited inverse offset")
        inverse = inverse[:at] + a + inverse[at + len(b):]
    need(inverse == raw, "whole predecessor entry restored byte for byte")
    return derived, dict(original=identity(raw), derived=identity(derived),
        whole_original_source_inverse=True,
        edits=[dict(offset=at, before=a.decode(), after=b.decode()) for at, a, b in positions])


def derive(name):
    need(__debug__ and name in EDITS, "fixed complete inherited entry")
    helper_path = ROOT / "tests/dual_options_training_v1/inherit.py"
    helper_raw = helper_path.read_bytes()
    need(identity(helper_raw)["sha256"] == PARENT_HELPER_SHA, "complete fixed dual2307 inheritance helper")
    helper = types.ModuleType("nested_original_complete_dual2307_helper")
    helper.__file__ = str(helper_path)
    exec(compile(helper_raw, str(helper_path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    if name == "training.py":
        original_path = ROOT / "tests/dual_options_training_v1/training.py"
        original = original_path.read_bytes()
        need(identity(original)["sha256"] == PARENT_TRAINING_SHA, "entire original19-stage training coordinator")
        parent = original
        previous = dict(original=identity(original), derived=identity(original), whole_original_source_inverse=True,
                        no_original_predicate_edits=True)
    else:
        original_path = ROOT / "tests/dual_roll_actual_v1" / name
        original = original_path.read_bytes()
        need(identity(original)["sha256"] == helper.PINS[name], "whole original2182 numerical entry")
        parent, previous = changed(original, helper.EDITS[name])
    derived, inverse = changed(parent, EDITS[name])
    proof = dict(schema="heptatorch.nested-dual-options.inherited-entry.v1",
        status="PASS_COMPLETE_ORIGINAL_AND_DUAL2307_SOURCE_INVERSES",
        original_path=str(original_path), original=identity(original), parent=identity(parent), derived=identity(derived),
        parent_helper=dict(path=str(helper_path), **identity(helper_raw)),
        original_to_dual2307=previous, dual2307_to_nested2330=inverse,
        complete_original_source_inverse=True,
        all_original_numerical_lifetime_owner_and_failure_predicates_preserved=True,
        additional_nested_graph_and_training_populations_independently_counted=True,
        old_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return original, derived, proof


def module(name, location):
    location = Path(location).resolve(strict=True)
    original, derived, proof = derive(name)
    value = types.ModuleType("nested2330_inherited_" + name.replace(".", "_"))
    value.__file__ = str(location)
    value._NESTED_SOURCE_PROOF = proof
    exec(compile(derived, proof["original_path"] + ":nested2330-explicit-binding", "exec",
                 dont_inherit=True, optimize=0), value.__dict__)
    return value, proof


def execute(name, location):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    location = Path(location).resolve(strict=True)
    own = location.read_bytes()
    helper = Path(__file__).read_bytes()
    value, proof = module(name, location)
    value.main()
    need(location.read_bytes() == own and Path(__file__).read_bytes() == helper
         and derive(name)[2] == proof, "whole entry and both source ancestry inverses unchanged")
    proof.update(producer=dict(path=str(location), **identity(own)),
                 helper=dict(path=str(Path(__file__).resolve()), **identity(helper)))
    with (args.output / "inherited-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n")
