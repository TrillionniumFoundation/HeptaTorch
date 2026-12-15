"""Keep entire original gates and add complete genuine mixed training on one combined image."""
import argparse
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "run.py": "e15b0700f8686b3b5ab3fe7703c214a66c4aba3e65cddaba448e9cc69f1ac8ec",
    "fresh44.py": "cea5c62ac87f787b013c132c97e9b2387bdad5ef9a8d3c51e582041f721e79f8",
    "ad_regressions.py": "553f7aee3c7aa3dec51ca64e2bd56946ffab959ab4ab777b6cdb4d111e66ead2",
    "roll4602.py": "249413708c44cda3b4b760906fd92417217ffaadbd893c38d892a99c4a7fd071"
}
EDITS = {
    "run.py": [
        [
            "\"\"\"Execute complete published layout and AD populations on one newly built corrected dual image.\"\"\"",
            "\"\"\"Execute coupled training and all original layout, AD and training populations on one image.\"\"\"",
            1
        ],
        [
            "profile=\"dualactual2182\", functions=2182",
            "profile=\"dualoptions2307\", functions=2307",
            1
        ],
        [
            "heptatorch.dual-roll-actual.same-image.v1",
            "heptatorch.dual-options-training.same-image.v1",
            1
        ],
        [
            "tests/dual_roll_actual_v1/",
            "tests/dual_options_training_v1/",
            3
        ],
        [
            "PASS_CORRECTED_DUAL_SAME_IMAGE_PUBLISHED_POPULATIONS",
            "PASS_DUAL_OPTIONS_SAME_IMAGE_TRAINING_LAYOUT_AND_AD_POPULATIONS",
            1
        ],
        [
            "FAIL_CORRECTED_DUAL_SAME_IMAGE_POPULATIONS",
            "FAIL_DUAL_OPTIONS_SAME_IMAGE_POPULATIONS",
            1
        ],
        [
            "        for name in (\"binding.py\", \"ad_regressions.py\", \"fresh44.py\", \"roll4602.py\", \"run.py\"):\n",
            "        for name in (\"binding.py\", \"ad_regressions.py\", \"fresh44.py\", \"roll4602.py\", \"run.py\",\n                     \"inherit.py\", \"training.py\", \"coupled.py\", \"reference.py\", \"cases.py\"):\n",
            1
        ],
        [
            "        native.mkdir()\n",
            "        native.mkdir()\n        training = load(HERE / \"training.py\", \"combined_image_complete_training\")\n        training_result = training.execute(stage, inputs, application, prefix, wheel, binary,\n                                           baseline, references, native, output)\n        report[\"training\"] = training_result\n        report.update(native_training_cases=1396, fresh_training_reference_cases=1104)\n        checkpoint()\n",
            1
        ],
        [
            "        need(set(report[\"gates\"]) == required, \"entire required execution population without selection\")\n",
            "        required |= training.REQUIRED\n        need(set(report[\"gates\"]) == required, \"entire required execution population without selection\")\n",
            1
        ],
        [
            "native_case_total_excluding_controls=12100",
            "native_case_total_excluding_controls=13496",
            1
        ],
        [
            "fresh_reference_cases=11608",
            "fresh_reference_cases=12712",
            1
        ]
    ],
    "ad_regressions.py": [
        [
            "default=\"dualactual2182\"",
            "default=\"dualoptions2307\"",
            1
        ]
    ],
    "fresh44.py": [],
    "roll4602.py": []
}


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def execute(name, location):
    assert __debug__ and name in PINS
    location = Path(location).resolve(strict=True)
    original_path = ROOT / "tests/dual_roll_actual_v1" / name
    original = original_path.read_bytes()
    producer, helper = location.read_bytes(), Path(__file__).read_bytes()
    assert identity(original)["sha256"] == PINS[name]
    derived = original
    for before, after, count in EDITS[name]:
        a, b = before.encode(), after.encode()
        assert derived.count(a) == count
        derived = derived.replace(a, b)
    inverse = derived
    for before, after, count in reversed(EDITS[name]):
        a, b = before.encode(), after.encode()
        assert inverse.count(b) == count
        inverse = inverse.replace(b, a)
    assert inverse == original
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    arguments, _ = parser.parse_known_args()
    module = types.ModuleType("combined_image_inherited_" + name.replace(".", "_"))
    module.__file__ = str(location)
    exec(compile(derived, str(original_path) + ":combined-training-artifact-binding", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    module.main()
    assert original_path.read_bytes() == original and location.read_bytes() == producer
    assert Path(__file__).read_bytes() == helper
    proof = dict(schema="heptatorch.dual-options-training.inherited-entry.v1",
        status="PASS_ORIGINAL_GATE_WITH_EXPLICIT_COMBINED_IMAGE_BINDING",
        original_path=str(original_path), original=identity(original), derived=identity(derived),
        producer=dict(path=str(location), **identity(producer)),
        helper=dict(path=str(Path(__file__).resolve()), **identity(helper)),
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS[name]],
        all_original_numerical_lifetime_owner_and_failure_predicates_preserved=True,
        old_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    with (arguments.output / "inherited-entry-admission.json").open("x") as stream:
        json.dump(proof, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
