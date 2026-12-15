"""Preserve every complete nested2330 entry and append both entire logical populations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT_HELPER_SHA = "1a439763632fb1b89137e9f49ab74880a70d0b605f27cd5a2da93c7f536d0b2b"
RECEIVER_LEDGER_SHA = "1b583eab29c041bbd72525f338039586044c347f3b1521fc091ebaeea3eb910a"
PARENT_DERIVED = {
    "run.py": {
        "bytes": 32823,
        "sha256": "723a2a6b761308e57b2ca75ace4bc974967820a9dcb6808b3b99cb4117223d2d"
    },
    "training.py": {
        "bytes": 12731,
        "sha256": "d9d8cdcc14f0406638227807281de8f1f6005abb865e07dcebf1586bcfb4de4b"
    },
    "fresh44.py": {
        "bytes": 4129,
        "sha256": "cea5c62ac87f787b013c132c97e9b2387bdad5ef9a8d3c51e582041f721e79f8"
    },
    "ad_regressions.py": {
        "bytes": 4069,
        "sha256": "e3a97c5f269322d376225e67d9161a2f3d330998f7c7491ecee2c72d38fa56bc"
    },
    "roll4602.py": {
        "bytes": 3873,
        "sha256": "249413708c44cda3b4b760906fd92417217ffaadbd893c38d892a99c4a7fd071"
    }
}
DERIVED = {
    "run.py": {
        "bytes": 33599,
        "sha256": "c51b89418ef7389a942a0dfeaf315b56ab53218dc7020038bbd8a66ed07ccb3b"
    },
    "training.py": {
        "bytes": 12737,
        "sha256": "cc3f2c23d783c22304ce1c804060f7393d0fbcc60f55a074195441fa8f9dbb9e"
    },
    "fresh44.py": {
        "bytes": 4129,
        "sha256": "cea5c62ac87f787b013c132c97e9b2387bdad5ef9a8d3c51e582041f721e79f8"
    },
    "ad_regressions.py": {
        "bytes": 4072,
        "sha256": "97834b51e9e84f2d879f8a569326547652a93c1205621ea356d8279d2e3a3596"
    },
    "roll4602.py": {
        "bytes": 3873,
        "sha256": "249413708c44cda3b4b760906fd92417217ffaadbd893c38d892a99c4a7fd071"
    }
}
EDITS = {
    "run.py": [
        [
            "\"\"\"Execute the complete original training/layout/AD gates plus nested graph and nested training on one image.\"\"\"",
            "\"\"\"Execute every original nested/training/layout/AD gate and both complete logical populations on one image.\"\"\"",
            1
        ],
        [
            "profile=\"nesteddual2330\", functions=2330",
            "profile=\"nestedlogical2345\", functions=2345",
            1
        ],
        [
            "heptatorch.nested-dual-options.same-image.v1",
            "heptatorch.nested-options-logical.same-image.v1",
            1
        ],
        [
            "tests/nested_dual_options_v1/",
            "tests/nested_options_logical_v1/",
            3
        ],
        [
            "PASS_NESTED_DUAL_OPTIONS_SAME_IMAGE_ALL_POPULATIONS",
            "PASS_NESTED_OPTIONS_LOGICAL_SAME_IMAGE_ALL_POPULATIONS",
            1
        ],
        [
            "FAIL_NESTED_DUAL_OPTIONS_SAME_IMAGE_POPULATIONS",
            "FAIL_NESTED_OPTIONS_LOGICAL_SAME_IMAGE_POPULATIONS",
            1
        ],
        [
            "                     \"nested_reference.py\", \"nested_coupled.py\", \"nested_training.py\"):\n",
            "                     \"nested_reference.py\", \"nested_coupled.py\", \"nested_training.py\",\n                     \"logical.py\", \"adapters.py\", \"source-edits.json\", \"receiver-edits.json\", \"preflight.py\"):\n",
            1
        ],
        [
            "native_case_total_excluding_controls=13672,",
            "native_case_total_excluding_controls=14456,",
            1
        ],
        [
            "fresh_reference_cases=12888, native_controls_executed=True)",
            "fresh_reference_cases=13777, native_controls_executed=True)",
            1
        ],
        [
            "        report[\"nested_integration\"] = nested_result\n",
            "        report[\"nested_integration\"] = nested_result\n        logical = load(HERE / \"logical.py\", \"complete_logical_populations_on_nested_image\")\n        logical_result = logical.execute(stage, inputs, application, prefix, wheel, binary,\n                                         baseline, references, native, output)\n        report[\"logical_integration\"] = logical_result\n        report.update(native_logical_input_cases=784, fresh_logical_input_cases=784,\n                      fresh_logical_reference_cases=889, fresh_axis_refusal_cases=105,\n                      receiving_native_case_total_excluding_controls=13672,\n                      receiving_fresh_reference_cases=12888)\n",
            1
        ],
        [
            "        required |= training.REQUIRED | integration.REQUIRED\n",
            "        required |= training.REQUIRED | integration.REQUIRED | logical.REQUIRED\n",
            1
        ]
    ],
    "fresh44.py": [],
    "ad_regressions.py": [
        [
            "default=\"nesteddual2330\"",
            "default=\"nestedlogical2345\"",
            1
        ]
    ],
    "roll4602.py": [],
    "training.py": [
        [
            "tests/nested_dual_options_v1/reference.py",
            "tests/nested_options_logical_v1/reference.py",
            1
        ],
        [
            "tests/nested_dual_options_v1/coupled.py",
            "tests/nested_options_logical_v1/coupled.py",
            1
        ]
    ]
}


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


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


def receiver_inverses():
    path = HERE / "receiver-edits.json"
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == RECEIVER_LEDGER_SHA, "whole exact receiving source-edit ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.nested-options-logical.receiving-producer-edits.v1"
         and len(ledger["files"]) == 14, "every entire copied/adapted receiving producer")
    proofs = {}
    for name, row in ledger["files"].items():
        original_path, current_path = ROOT / row["original_path"], HERE / name
        original, current = original_path.read_bytes(), current_path.read_bytes()
        need(identity(original) == row["original"] and identity(current) == row["derived"],
             "whole exact receiving original/current source: " + name)
        edits = [(item["before"], item["after"], item["count"]) for item in row["edits"]]
        derived, proof = changed(original, edits)
        need(derived == current and original_path.read_bytes() == original
             and current_path.read_bytes() == current, "complete receiving source inverse and custody: " + name)
        proofs[name] = dict(original_path=str(original_path), current_path=str(current_path), **proof)
    need(path.read_bytes() == raw, "entire receiving ledger unchanged")
    return dict(ledger=identity(raw), files=proofs, whole_original_source_inverses=True)


def derive(name):
    need(__debug__ and name in EDITS, "complete explicitly declared inherited entry")
    receiver_proof = receiver_inverses()
    path = ROOT / "tests/nested_dual_options_v1/inherit.py"
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == PARENT_HELPER_SHA, "whole fixed receiving entry constructor")
    spec = importlib.util.spec_from_file_location("logical_complete_receiving_entry_constructor", path)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, parent, parent_proof = previous.derive(name)
    need(identity(parent) == PARENT_DERIVED[name], "complete fixed receiving entry body")
    derived, inverse = previous.changed(parent, EDITS[name])
    need(identity(derived) == DERIVED[name] and path.read_bytes() == raw,
         "whole explicit derived entry and stable original constructor")
    proof = dict(schema="heptatorch.nested-options-logical.inherited-entry.v1",
        status="PASS_COMPLETE_ORIGINAL_NESTED_AND_LOGICAL_SOURCE_INVERSES",
        original_path=parent_proof["original_path"], original=identity(original),
        parent=identity(parent), derived=identity(derived),
        parent_helper=dict(path=str(path), **identity(raw)),
        original_to_nested2330=parent_proof, nested2330_to_logical2345=inverse,
        complete_receiving_file_inverses=receiver_proof,
        complete_original_source_inverse=True,
        all_original_numerical_lifetime_owner_and_failure_predicates_preserved=True,
        complete_existing_nested_and_training_populations_preserved=True,
        additional_complete_logical_populations_independently_counted=True,
        old_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return original, derived, proof


def module(name, location):
    location = Path(location).resolve(strict=True)
    _, derived, proof = derive(name)
    value = types.ModuleType("nestedlogical2345_inherited_" + name.replace(".", "_"))
    value.__file__ = str(location)
    value._LOGICAL_SOURCE_PROOF = proof
    value._NESTED_SOURCE_PROOF = proof["original_to_nested2330"]
    exec(compile(derived, proof["original_path"] + ":logical2345-explicit-binding", "exec",
                 dont_inherit=True, optimize=0), value.__dict__)
    return value, proof


def execute(name, location):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    location = Path(location).resolve(strict=True)
    own, helper = location.read_bytes(), Path(__file__).read_bytes()
    value, proof = module(name, location)
    value.main()
    need(location.read_bytes() == own and Path(__file__).read_bytes() == helper
         and derive(name)[2] == proof, "every complete inherited producer and source inverse unchanged")
    proof.update(producer=dict(path=str(location), **identity(own)),
                 helper=dict(path=str(Path(__file__).resolve()), **identity(helper)))
    with (args.output / "inherited-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
