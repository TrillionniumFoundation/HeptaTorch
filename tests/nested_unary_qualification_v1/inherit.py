"""Derive every complete69-stage entry for the explicit2371 image and all17 added stages."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT_HELPER_SHA = "9b5f8406cc08b220938b0b375268fd18f31d1ab1163838a86cce71642689462e"
SOURCE_INVERSES_SHA = "712d3aad63ce60a75753cc56af4438e1d02d5785ceba0773045b8ac27e23d4e3"
PARENT_DERIVED = {
    "fresh44.py": {
        "bytes": 4129,
        "sha256": "cea5c62ac87f787b013c132c97e9b2387bdad5ef9a8d3c51e582041f721e79f8"
    },
    "roll4602.py": {
        "bytes": 3873,
        "sha256": "249413708c44cda3b4b760906fd92417217ffaadbd893c38d892a99c4a7fd071"
    },
    "ad_regressions.py": {
        "bytes": 4071,
        "sha256": "d7bd768d5eeb327f66e9b745a3212f756453ec9cc04582f3644808f4c5cef3d2"
    },
    "training.py": {
        "bytes": 12745,
        "sha256": "735f34ec0a7077290c8ce342c4629733776a94c3d5c74c7437a120cdc2081b3e"
    },
    "run.py": {
        "bytes": 36996,
        "sha256": "1e9442d44b7e7bb1ca21f706fe68261aeb11559e8f3b5f060a83cafc071ec85d"
    }
}
DERIVED = {
    "fresh44.py": {
        "bytes": 4129,
        "sha256": "cea5c62ac87f787b013c132c97e9b2387bdad5ef9a8d3c51e582041f721e79f8"
    },
    "roll4602.py": {
        "bytes": 3873,
        "sha256": "249413708c44cda3b4b760906fd92417217ffaadbd893c38d892a99c4a7fd071"
    },
    "ad_regressions.py": {
        "bytes": 4076,
        "sha256": "3f60e9d92140ef67b6bcffa1bc61d70ba191bdd4e59b1690b442733ab73d8a6d"
    },
    "training.py": {
        "bytes": 12745,
        "sha256": "e5bdab71a794b93decf93e003a5da84e5bbea81d97a0de35a83711c40f200238"
    },
    "run.py": {
        "bytes": 41584,
        "sha256": "781e91a69370a87221f0547ec2c8bee1e483c5dd0e313bd510ac658601fdcd02"
    }
}
EDITS = {
    "fresh44.py": [],
    "roll4602.py": [],
    "ad_regressions.py": [
        [
            "nestedint32_2360",
            "nestedint32unary_2371",
            1
        ]
    ],
    "training.py": [
        [
            "tests/nested_int32_qualification_v1/",
            "tests/nested_unary_qualification_v1/",
            2
        ]
    ],
    "run.py": [
        [
            "\"\"\"Execute all54 inherited and15 additional complete stages on one current2360 image.\"\"\"",
            "\"\"\"Execute all69 inherited and17 additional complete stages on one current2371 image.\"\"\"",
            1
        ],
        [
            "schema=\"heptatorch.nested-int32-qualification.same-image.v1\"",
            "schema=\"heptatorch.nested-unary-qualification.same-image.v1\"",
            1
        ],
        [
            "profile=\"nestedint32_2360\", functions=2360",
            "profile=\"nestedint32unary_2371\", functions=2371",
            1
        ],
        [
            "\"source-edits.json\", \"receiver-edits.json\", \"preflight.py\", \"focused.py\"):",
            "\"source-edits.json\", \"source-inverses.json\", \"preflight.py\", \"focused.py\", \"triangle.py\"):",
            1
        ],
        [
            "tests/nested_int32_qualification_v1/",
            "tests/nested_unary_qualification_v1/",
            3
        ],
        [
            "ROOT / \"tests/rankn_int32_logical_v1/execute.py\"",
            "ROOT / \"tests/nested_unary_logical_v1/execute.py\"",
            1
        ],
        [
            "{\"bytes\": 6560, \"sha256\": \"23b8587539a6060f0f549b4d30b8c8e0a7319eeece133756613c547df31cc005\"}",
            "{\"bytes\": 6854, \"sha256\": \"4cbee0111dd9792af339ac1985fb22d466b14a4df62e8031598a6d25da13e5e5\"}",
            1
        ],
        [
            "ROOT / \"tests/nested_int32_factory_v1/execute.py\"",
            "ROOT / \"tests/nested_unary_factory_v1/execute.py\"",
            1
        ],
        [
            "de7008f3c673246d324e35f91c04493d9b0242e3176819272e102cc946207f9c",
            "c97b7fa5bc0656231a948eaf6d868aec968386a6a6ed68da37a2919de2044356",
            1
        ],
        [
            "{\"bytes\": 12873, \"sha256\": \"7c51ed9b19d21d52edde70076b135e8b43cf1fe4bf2b7769f016ee2c349e1169\"}",
            "{\"bytes\": 12876, \"sha256\": \"40c55969b16a0fce0c32dc3dc8831c4706fa46bc31d4c17eb73c69510fb98742\"}",
            1
        ],
        [
            "        report[\"int32_dataflow_integration\"] = focused_result\n",
            "        report[\"int32_dataflow_integration\"] = focused_result\n        inputs.read(HERE / \"triangle.py\", {\"bytes\": 15402, \"sha256\": \"7a766ac189332241eb658a1c9ca05f10443b749d57c02a5835d74919d5cca651\"})\n        triangle = load(HERE / \"triangle.py\", \"complete_original_triangle_forward_and_resources\")\n        triangle_result = triangle.execute(stage, inputs, application, prefix, wheel, binary,\n                                           baseline, references, native, output, manifest)\n        report[\"triangle_forward_integration\"] = triangle_result\n        unary_entry = ROOT / \"tests/rankn_int32_unary_v1/execute.py\"\n        inputs.read(unary_entry, {\"bytes\": 16292, \"sha256\": \"7c708530c7dca0a09e115b321dc61e94f2ea9a9a766808714cf2597e237e101e\"})\n        unary = load(unary_entry, \"complete_Int32_and_original_I64_unary_populations\")\n        unary_result = unary.execute(stage, inputs, application, prefix, wheel, binary,\n                                     baseline, references, native, output)\n        report[\"unary_integration\"] = unary_result\n        need(triangle_result[\"functions\"] == unary_result[\"functions\"] == baseline[\"functions\"] == 2371\n             and triangle_result[\"native\"] == unary_result[\"native\"] == baseline[\"artifacts\"][\"heptatorch\"]\n             and triangle_result[\"source_sha256\"] == unary_result[\"source_sha256\"] == baseline[\"source_sha256\"]\n             and triangle_result[\"fresh_reference_cases\"] == triangle_result[\"native_input_cases\"] == 4944\n             and triangle_result[\"original_resource_sessions\"] == 12\n             and triangle_result[\"actual_native_sessions\"] == 168\n             and triangle_result[\"original_numerical_sessions\"] == 156\n             and triangle_result[\"outer_composite_native_stage_count\"] == 1\n             and triangle_result[\"original_native_child_gate_stages\"] == 2\n             and triangle_result[\"original_child_gate_stages\"] == 5\n             and triangle_result[\"whole_original_numeric_Owner_resource_and_reader_predicates\"]\n             and unary_result[\"status\"] == \"PASS_COMPLETE_INT32_AND_ORIGINAL_I64_UNARY_ON_2371\"\n             and unary_result[\"native_unary_input_cases\"] == unary_result[\"fresh_unary_input_cases\"] == 2590\n             and unary_result[\"native_unary_matrix_calls\"] == 10360\n             and unary_result[\"native_processes\"] == 86\n             and unary_result[\"actual_allocation_failures\"] == unary_result[\"same_process_recovery_results\"] == 8\n             and unary_result[\"semantic_reader_controls\"] == 22\n             and unary_result[\"both_pure_readers_report_native_executed_false\"]\n             and unary_result[\"all_original_I64_predicates_and_populations_preserved\"]\n             and unary_result[\"actual_same_image_native_and_full_raw_replay_passed\"],\n             \"all original triangle4944/resource12 and both1295-input unary populations on the same full image\")\n        report.update(original69_native_case_total_excluding_controls=18992,\n                      original69_fresh_reference_cases=18084,\n                      additional_triangle_native_inputs=4944,\n                      additional_triangle_fresh_reference_cases=4944,\n                      additional_triangle_numerical_sessions=156,\n                      additional_triangle_resource_sessions=12,\n                      additional_triangle_native_sessions=168,\n                      triangle_original_child_gate_stages=5,\n                      triangle_actual_native_child_gates=2,\n                      triangle_compound_native_outer_stages=1,\n                      additional_unary_native_inputs=2590,\n                      additional_unary_fresh_reference_cases=2590,\n                      additional_unary_matrix_calls=10360,\n                      additional_unary_native_processes=86,\n                      additional_unary_actual_allocation_failures=8,\n                      native_input_case_counts_are_not_session_counts=True)\n",
            1
        ],
        [
            "        need(len(required) == 69 and set(report[\"gates\"]) == required,\n             \"all54 inherited and all15 added required execution stages without selection\")\n",
            "        required |= triangle.REQUIRED | unary.REQUIRED\n        need(len(required) == 86 and set(report[\"gates\"]) == required,\n             \"all69 inherited and all17 added required outer stages without selection\")\n        need(len(report[\"native_gates_admitted\"]) == len(set(report[\"native_gates_admitted\"])) == 34\n             and len(report[\"native_gate_processes_started\"]) == 34\n             and \"triangle-original-five-gates\" in report[\"native_gates_admitted\"],\n             \"exact34 admitted outer native gate processes including one complete compound triangle gate\")\n        report.update(required_outer_stages=86, expected_final_outer_records_with_private_after=87,\n                      actual_native_outer_stages=34, actual_native_leaf_gates=35,\n                      compound_triangle_native_children=2,\n                      pure_readers_are_not_native_execution=True)\n",
            1
        ],
        [
            "fresh_AD_reference_cases=94, native_case_total_excluding_controls=18992,\n            fresh_reference_cases=18084, native_controls_executed=True)",
            "fresh_AD_reference_cases=94, native_case_total_excluding_controls=26526,\n            fresh_reference_cases=25618, native_controls_executed=True)",
            1
        ],
        [
            "PASS_NESTED_INT32_ALL69_SAME_IMAGE_POPULATIONS",
            "PASS_NESTED_UNARY_ALL86_SAME_IMAGE_POPULATIONS",
            1
        ],
        [
            "FAIL_NESTED_INT32_SAME_IMAGE_POPULATIONS",
            "FAIL_NESTED_UNARY_SAME_IMAGE_POPULATIONS",
            1
        ]
    ]
}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def changed(raw, edits):
    derived, positions = raw, []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(a and a != b and type(count) is int and count > 0 and derived.count(a) == count,
             "every complete declared source-edit context and positive count")
        cursor = 0
        for _ in range(count):
            at = derived.index(a, cursor)
            derived = derived[:at] + b + derived[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    inverse = derived
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "each exact complete inverse offset")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == raw, "whole previous source recovered byte for byte")
    return derived, dict(original=identity(raw), derived=identity(derived),
        whole_original_source_inverse=True,
        edits=[dict(offset=at, before=a.decode(), after=b.decode()) for at, a, b in positions])


def source_inverses():
    path = HERE / "source-inverses.json"
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == SOURCE_INVERSES_SHA, "entire exact receiving source inverse ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.nested-unary-qualification.receiving-sources.v1"
         and ledger["functions"] == 2371
         and len(ledger["files"]) == ledger["complete_file_count"]
         and set(ledger["files"]) == set(ledger["required_current_paths"]),
         "every explicitly enumerated current source and its complete parent")
    facts, proofs = {}, {}
    for current_name, row in ledger["files"].items():
        original_path = (ROOT / row["original_path"]).resolve(strict=True)
        current_path = (ROOT / current_name).resolve(strict=True)
        need(original_path.is_relative_to(ROOT) and current_path.is_relative_to(ROOT)
             and current_path != original_path, "separate complete original/current repository sources")
        original, current = original_path.read_bytes(), current_path.read_bytes()
        need(identity(original) == row["original"] and identity(current) == row["derived"],
             "whole exact original and current source: " + current_name)
        edits = [(item["before"], item["after"], item["count"]) for item in row["edits"]]
        body, proof = changed(original, edits)
        need(body == current and original_path.read_bytes() == original
             and current_path.read_bytes() == current,
             "entire original source inverse and source custody: " + current_name)
        facts[str(original_path)], facts[str(current_path)] = identity(original), identity(current)
        proofs[current_name] = dict(original_path=str(original_path), current_path=str(current_path), **proof)
    for relative, fact in ledger["new_source_inputs"].items():
        source = (ROOT / relative).resolve(strict=True)
        need(source.is_relative_to(ROOT) and identity(source.read_bytes()) == fact,
             "complete fixed new integration source")
        facts[str(source)] = fact
    external = ledger["complete_external_derivation"]
    need(external["path"] == "tests/nested_unary_logical_v1/receiver.py"
         and external["required_entries"] ==
             ["seven-adapters", "seven-check", "seven-execute", "seven-native230",
              "six-adapters", "six-execute", "six-ledger"],
         "one exact complete external logical receiving inverse authority")
    receiver_path = (ROOT / external["path"]).resolve(strict=True)
    receiver_raw = receiver_path.read_bytes()
    need(identity(receiver_raw) == external["source"],
         "entire exact external logical source inverse implementation")
    spec = importlib.util.spec_from_file_location("unary2371_full_logical_receiving_inverse", receiver_path)
    receiver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(receiver)
    _, external_proof = receiver.derive()
    need(external_proof["functions"] == 2371
         and external_proof["profile"] == "nestedint32unary_2371"
         and external_proof["original_complete_stages"] == 14
         and external_proof["complete_original_source_inverses"]
         and set(external_proof["files"]) == set(external["required_entries"])
         and external_proof["original_six_dtype_and_extended_seven_dtype_populations_unchanged"]
         and external_proof["original_options320_final_gate_predicates_unchanged"],
         "all seven complete physical or virtual receiving logical sources independently inverted")
    for name, fact in external_proof["complete_inputs"].items():
        need(facts.setdefault(name, fact) == fact and identity(Path(name).read_bytes()) == fact,
             "exact full external original and receiving source identity")
    need(receiver_path.read_bytes() == receiver_raw and path.read_bytes() == raw
         and all(identity(Path(name).read_bytes()) == fact for name, fact in facts.items()),
         "every complete original and receiving input remains unchanged")
    return dict(ledger=identity(raw), complete_inputs=facts, files=proofs,
        complete_logical_receiving_inverses=external_proof,
        complete_original_source_inverses=True, numerical_qualification_transferred=False)


def derive(name):
    need(__debug__ and name in EDITS, "one full explicitly retained69-stage entry")
    receiving = source_inverses()
    path = ROOT / "tests/nested_int32_qualification_v1/inherit.py"
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == PARENT_HELPER_SHA, "whole exact parent69-stage entry constructor")
    spec = importlib.util.spec_from_file_location("unary2371_complete_parent69_constructor", path)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, parent, parent_proof = previous.derive(name)
    need(identity(parent) == PARENT_DERIVED[name], "whole unshortened parent69-stage source")
    derived, inverse = changed(parent, EDITS[name])
    need(identity(derived) == DERIVED[name] and path.read_bytes() == raw,
         "whole explicit2371 entry and unchanged parent constructor")
    proof = dict(schema="heptatorch.nested-unary-qualification.inherited-entry.v1",
        status="PASS_COMPLETE_PARENT69_AND_ALL17_ADDITIONAL_SOURCE_INVERSES",
        original_path=parent_proof["original_path"], original=identity(original),
        parent=identity(parent), derived=identity(derived),
        parent_helper=dict(path=str(path), **identity(raw)),
        original_to_int32_2360=parent_proof,
        original_to_nested2330=parent_proof["original_to_nested2330"],
        original_to_logical2345=parent_proof["original_to_logical2345"],
        int32_2360_to_unary2371=inverse, complete_receiving_source_inverses=receiving,
        complete_original_source_inverse=True,
        all_original_numerical_lifetime_owner_and_failure_predicates_preserved=True,
        complete_existing_nested_and_training_populations_preserved=True,
        original_six_dtype_logical_populations_preserved=True,
        complete_original69_required_stages_preserved=True,
        original4944_triangle_and12_resource_sessions_required=True,
        complete_Int32_and_original_I64_unary_populations_required=True,
        old_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return original, derived, proof


def module(name, location):
    location = Path(location).resolve(strict=True)
    _, body, proof = derive(name)
    value = types.ModuleType("nestedunary2371_complete_" + name.replace(".", "_"))
    value.__file__ = str(location)
    value._UNARY_SOURCE_PROOF = proof
    value._INT32_SOURCE_PROOF = proof["original_to_int32_2360"]
    value._LOGICAL_SOURCE_PROOF = proof["original_to_logical2345"]
    value._NESTED_SOURCE_PROOF = proof["original_to_nested2330"]
    sys.modules[value.__name__] = value
    exec(compile(body, proof["original_path"] + ":whole2371-image-and-all86-stages",
                 "exec", dont_inherit=True, optimize=0), value.__dict__)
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
         and derive(name)[2] == proof, "every complete entry and original source inverse unchanged")
    proof.update(producer=dict(path=str(location), **identity(own)),
                 helper=dict(path=str(Path(__file__).resolve()), **identity(helper)))
    with (args.output / "inherited-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
