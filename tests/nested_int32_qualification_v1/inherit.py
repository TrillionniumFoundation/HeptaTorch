"""Preserve all54 original stages and append all15 complete Int32 integration stages."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT_HELPER_SHA = "e11c67983c167fc51beb67a9cefcc6d395b32542d01b5d4e615425a617ea073e"
RECEIVER_LEDGER_SHA = "344b5b50241d8c45c380f25c246ce742a2677e6150a9f94481b3b838a020858a"
PARENT_DERIVED = {
    "run.py": {
        "bytes": 33599,
        "sha256": "c51b89418ef7389a942a0dfeaf315b56ab53218dc7020038bbd8a66ed07ccb3b"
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
    },
    "training.py": {
        "bytes": 12737,
        "sha256": "cc3f2c23d783c22304ce1c804060f7393d0fbcc60f55a074195441fa8f9dbb9e"
    }
}
DERIVED = {
    "run.py": {
        "bytes": 36996,
        "sha256": "1e9442d44b7e7bb1ca21f706fe68261aeb11559e8f3b5f060a83cafc071ec85d"
    },
    "fresh44.py": {
        "bytes": 4129,
        "sha256": "cea5c62ac87f787b013c132c97e9b2387bdad5ef9a8d3c51e582041f721e79f8"
    },
    "ad_regressions.py": {
        "bytes": 4071,
        "sha256": "d7bd768d5eeb327f66e9b745a3212f756453ec9cc04582f3644808f4c5cef3d2"
    },
    "roll4602.py": {
        "bytes": 3873,
        "sha256": "249413708c44cda3b4b760906fd92417217ffaadbd893c38d892a99c4a7fd071"
    },
    "training.py": {
        "bytes": 12745,
        "sha256": "735f34ec0a7077290c8ce342c4629733776a94c3d5c74c7437a120cdc2081b3e"
    }
}
EDITS = {
    "run.py": [
        [
            "\"\"\"Execute every original nested/training/layout/AD gate and both complete logical populations on one image.\"\"\"",
            "\"\"\"Execute all54 inherited and15 additional complete stages on one current2360 image.\"\"\"",
            1
        ],
        [
            "profile=\"nestedlogical2345\", functions=2345",
            "profile=\"nestedint32_2360\", functions=2360",
            1
        ],
        [
            "heptatorch.nested-options-logical.same-image.v1",
            "heptatorch.nested-int32-qualification.same-image.v1",
            1
        ],
        [
            "tests/nested_options_logical_v1/",
            "tests/nested_int32_qualification_v1/",
            3
        ],
        [
            "PASS_NESTED_OPTIONS_LOGICAL_SAME_IMAGE_ALL_POPULATIONS",
            "PASS_NESTED_INT32_ALL69_SAME_IMAGE_POPULATIONS",
            1
        ],
        [
            "FAIL_NESTED_OPTIONS_LOGICAL_SAME_IMAGE_POPULATIONS",
            "FAIL_NESTED_INT32_SAME_IMAGE_POPULATIONS",
            1
        ],
        [
            "        report[\"logical_integration\"] = logical_result\n",
            "        report[\"logical_integration\"] = logical_result\n        int32_entry = ROOT / \"tests/rankn_int32_logical_v1/execute.py\"\n        inputs.read(int32_entry, {\"bytes\": 6560, \"sha256\": \"23b8587539a6060f0f549b4d30b8c8e0a7319eeece133756613c547df31cc005\"})\n        int32_logical = load(int32_entry, \"complete_seven_dtype_logical_populations\")\n        int32_result = int32_logical.execute(stage, inputs, application, prefix, wheel, binary,\n                                             baseline, references, native, output)\n        report[\"int32_logical_integration\"] = int32_result\n        factory_entry = ROOT / \"tests/nested_int32_factory_v1/execute.py\"\n        inputs.read(factory_entry, {\"bytes\": 15950, \"sha256\": \"de7008f3c673246d324e35f91c04493d9b0242e3176819272e102cc946207f9c\"})\n        int32_factory = load(factory_entry, \"complete_int32_factory_and_actual_OOM_populations\")\n        factory_result = int32_factory.execute(stage, inputs, application, prefix, wheel, binary,\n                                               baseline, references, native, output)\n        report[\"int32_factory_integration\"] = factory_result\n        inputs.read(HERE / \"focused.py\", {\"bytes\": 12873, \"sha256\": \"7c51ed9b19d21d52edde70076b135e8b43cf1fe4bf2b7769f016ee2c349e1169\"})\n        focused = load(HERE / \"focused.py\", \"complete_Int32_factory_alias_copy_fill_lifecycles\")\n        focused_result = focused.execute(stage, inputs, application, prefix, wheel, binary,\n                                         baseline, references, native, output)\n        report[\"int32_dataflow_integration\"] = focused_result\n        need(int32_result[\"native_logical_input_cases\"] == int32_result[\"fresh_logical_input_cases\"] == 908\n             and int32_result[\"original_axis_refusals\"] == 105\n             and factory_result[\"native_factory_input_cases\"] == 1404\n             and factory_result[\"fresh_factory_input_cases\"] == 1354\n             and factory_result[\"mathematical_factory_inputs\"] == 50\n             and factory_result[\"native_factory_resource_sessions\"] == 2\n             and focused_result[\"native_input_cases_excluding_controls\"] == 2224\n             and focused_result[\"fresh_reference_cases\"] == 1940\n             and focused_result[\"native_sessions\"] == 2226,\n             \"complete added populations with actual reference, mathematical boundaries and controls distinct\")\n        report.update(original54_native_case_total_excluding_controls=14456,\n                      original54_fresh_reference_cases=13777,\n                      additional_seven_dtype_native_inputs=908,\n                      additional_seven_dtype_fresh_inputs=908,\n                      additional_seven_dtype_fresh_axis_refusals=105,\n                      added_Int32_logical_inputs=124,\n                      additional_Int32_factory_native_inputs=1404,\n                      additional_Int32_factory_fresh_inputs=1354,\n                      additional_Int32_factory_mathematical_inputs=50,\n                      additional_Int32_factory_resource_sessions=2,\n                      additional_focused_native_inputs_excluding_controls=2224,\n                      additional_focused_fresh_reference_cases=1940,\n                      additional_focused_native_sessions=2226,\n                      actual_mutation_reference_cases_embedded_in_factory_rows=284)\n",
            1
        ],
        [
            "native_case_total_excluding_controls=14456,\n            fresh_reference_cases=13777, native_controls_executed=True)",
            "native_case_total_excluding_controls=18992,\n            fresh_reference_cases=18084, native_controls_executed=True)",
            1
        ],
        [
            "        required |= training.REQUIRED | integration.REQUIRED | logical.REQUIRED\n",
            "        required |= training.REQUIRED | integration.REQUIRED | logical.REQUIRED\n        required |= int32_logical.REQUIRED | int32_factory.REQUIRED | focused.REQUIRED\n",
            1
        ],
        [
            "        need(set(report[\"gates\"]) == required, \"entire required execution population without selection\")",
            "        need(len(required) == 69 and set(report[\"gates\"]) == required,\n             \"all54 inherited and all15 added required execution stages without selection\")",
            1
        ],
        [
            "\"logical.py\", \"adapters.py\", \"source-edits.json\", \"receiver-edits.json\", \"preflight.py\"):",
            "\"logical.py\", \"adapters.py\", \"source-edits.json\", \"receiver-edits.json\", \"preflight.py\", \"focused.py\"):",
            1
        ]
    ],
    "fresh44.py": [],
    "ad_regressions.py": [
        [
            "default=\"nestedlogical2345\"",
            "default=\"nestedint32_2360\"",
            1
        ]
    ],
    "roll4602.py": [],
    "training.py": [
        [
            "tests/nested_options_logical_v1/reference.py",
            "tests/nested_int32_qualification_v1/reference.py",
            1
        ],
        [
            "tests/nested_options_logical_v1/coupled.py",
            "tests/nested_int32_qualification_v1/coupled.py",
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
    need(ledger["schema"] == "heptatorch.nested-int32-qualification.receiving-producer-edits.v1"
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
    path = ROOT / "tests/nested_options_logical_v1/inherit.py"
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == PARENT_HELPER_SHA, "whole fixed receiving entry constructor")
    spec = importlib.util.spec_from_file_location("int32_complete_logical_entry_constructor", path)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, parent, parent_proof = previous.derive(name)
    need(identity(parent) == PARENT_DERIVED[name], "complete fixed receiving entry body")
    derived, inverse = previous.changed(parent, EDITS[name])
    need(identity(derived) == DERIVED[name] and path.read_bytes() == raw,
         "whole explicit derived entry and stable original constructor")
    proof = dict(schema="heptatorch.nested-int32-qualification.inherited-entry.v1",
        status="PASS_COMPLETE_ORIGINAL54_AND_INT32_SOURCE_INVERSES",
        original_path=parent_proof["original_path"], original=identity(original),
        parent=identity(parent), derived=identity(derived),
        parent_helper=dict(path=str(path), **identity(raw)),
        original_to_nested2330=parent_proof["original_to_nested2330"],
        original_to_logical2345=parent_proof, logical2345_to_int32_2360=inverse,
        complete_receiving_file_inverses=receiver_proof,
        complete_original_source_inverse=True,
        all_original_numerical_lifetime_owner_and_failure_predicates_preserved=True,
        complete_existing_nested_and_training_populations_preserved=True,
        original_six_dtype_logical_populations_preserved=True,
        additional_seven_dtype_logical_populations_independently_counted=True,
        complete_original_factory1404_and_two_real_OOM_sessions_required=True,
        complete_focused_factory1940_and_three_fill_lifecycle284_required=True,
        old_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return original, derived, proof


def module(name, location):
    location = Path(location).resolve(strict=True)
    _, derived, proof = derive(name)
    value = types.ModuleType("nestedint32_2360_inherited_" + name.replace(".", "_"))
    value.__file__ = str(location)
    value._INT32_SOURCE_PROOF = proof
    value._LOGICAL_SOURCE_PROOF = proof["original_to_logical2345"]
    value._NESTED_SOURCE_PROOF = proof["original_to_nested2330"]
    exec(compile(derived, proof["original_path"] + ":int32_2360-explicit-binding", "exec",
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
