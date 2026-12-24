#!/usr/bin/env python3
"""Finite exact HIA-source controls for the successful metadata Owner classifier."""
import copy
from collections import Counter

SCHEMA = "heptatorch.dtype-metadata-readonly-owner.source-controls.v1"
STATUS = "PASS_COMPLETE_DTYPE_METADATA_OWNER_SOURCE_ONLY"
OWNER = "tools/current_runtime/source/units/owners.hepta"
BUILDER = "tools/current_runtime/build.py"
MANIFEST = "tools/current_runtime/source/manifest.json"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MIGRATED = ("fallback-2-dtype-0", "fallback-2-dtype-1", "fallback-2-dtype-4")
FIXED = {
    "parent_program": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/source_controls.py",
        "blob_sha": "75e48f5890c1aaef305bcc7066ee110908b02023",
        "bytes": 29342,
        "sha256": "66b1a7eac501b8d52baada5ae1b60be72782bd0bf941f1044263d90833f78f41"
    },
    "parent_input": {
        "blob_sha": "b677e1a5e58168aa85a9dae9cd704e8b53d22e69",
        "bytes": 10741,
        "path": "continuation/truth_owner_readonly_successor_v1/input.json",
        "sha256": "6ac834948767e1a52d55dbaa224e162650781693432326fcc027984bfa3c710d"
    },
    "parent_model": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/classifier_model.py",
        "blob_sha": "68829eda5ae7453806c2ebe8b0a967fde641b8de",
        "bytes": 53914,
        "sha256": "c4bb7cc733a29a4ad647ddf4532d52f898ffc7bb75cebdcf38c6754d2ceff244"
    },
    "parent_derivation": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/complete-derivation.json",
        "blob_sha": "1cc442150d0831e6f5e4a7978df6d8bb3bff1e22",
        "bytes": 342309,
        "sha256": "4d26edf37e7f6745a8c1ed284ad44328a57ad50b98b17a7f78179e9585a485f5"
    },
    "parent_cases": {
        "blob_sha": "b3b00ac5bd5716d8d3cc4c441579ea6a2dcd8da2",
        "bytes": 39409,
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/source-cases.json",
        "sha256": "3f8bae19686d939f130c59978fdf05e52cb548a687548b57837be33c66e9826e"
    },
    "before_owner": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/owners.hepta",
        "blob_sha": "d25fde68d8d5c01fb1019b4b9042060949205eb0",
        "bytes": 46466,
        "sha256": "0b28eabfd3b52b4c7f02ef443168cabaadf10fa69c6605ccbc634f17dfad0f02"
    },
    "before_builder": {
        "blob_sha": "57194361a6e4bdcf9c4c812d097b9f90e5559041",
        "bytes": 18797,
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/build.py",
        "sha256": "94a4608e8711828249980f4605305dbf8ee4e10bd3cad9185ecff39c58184bfb"
    },
    "before_manifest": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/before-owner147/manifest.json",
        "blob_sha": "7a7a31f5a369fa04b3416b0f25ee1981c9071087",
        "bytes": 10052,
        "sha256": "f39afcefa61d29447fadd7fab626ad8e4ef9ac9850b98367d1033baf5edee4d6"
    },
    "after_owner": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/after/owners.hepta",
        "blob_sha": "4d470df15d2276783455ff8dea48e2d51d3073fd",
        "bytes": 49807,
        "sha256": "292ffed9d814c28608c994e2be456cc9b883014fc21b18f2055f23c35dfd6c81"
    },
    "after_builder": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/after/build.py",
        "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
        "bytes": 18797,
        "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
    },
    "after_manifest": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/after/manifest.json",
        "blob_sha": "729e91f977339abbe51072a77d8e5cb2be2747ba",
        "bytes": 10052,
        "sha256": "712a11212ebb981cd0221d19cbe21128badcaf7e4ef6baffa7bdae2143f3d28a"
    },
    "canonical_program": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/canonical/apply_repair.py",
        "blob_sha": "cbfaf1736fa5884496ecd040afa715ce31842faa",
        "bytes": 31493,
        "sha256": "12b5ea34e48d79c54d3bfae795af43ba5db0512f43457865aca63e2b18cf6fbc"
    },
    "canonical_input": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/canonical/input.json",
        "blob_sha": "91a38a2afc5c217c5ae3c6c74000a6ea0f905638",
        "bytes": 40834,
        "sha256": "d94b4660c8972bb8f74cdb4404c6f95b4c2530cce0d27e60e4a6de25a8688236"
    },
    "derivation": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/complete-derivation.json",
        "blob_sha": "e04d05c8517105d54a030d4cda9cc73b915b9fd6",
        "bytes": 798704,
        "sha256": "b3bab05705fb509430d8ad9c33a97b64612d195008c0febf0b85000b0acd99e9"
    },
    "cases": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/source-cases.json",
        "blob_sha": "f730b99eb1537a511fc6a4d6365ecc2f3366f9b0",
        "bytes": 118463,
        "sha256": "50a4534fc624496d5d8b597fd0da2a40ef308f31a13144085cf393041100998f"
    }
}


def verify_owner_metadata(A, I, repository, custody, original_source,
                          canonical_source, candidate_source, builder):
    def read(pin):
        return custody.read(A.relative(repository, pin["path"]), pin, 1 << 20)
    A.need(A.same(I["fixed"], FIXED), "exact metadata Owner input")
    proof = A.decode(read(FIXED["derivation"]))
    parent = A.load_module(read(FIXED["parent_program"]),
        A.relative(repository, FIXED["parent_program"]["path"]), "unchanged_owner147_controls")
    original_input = A.decode(read(FIXED["parent_input"]))
    before, after = read(FIXED["before_owner"]), read(FIXED["after_owner"])
    parent.replay_literals(A, before, after, proof["owner"]["edits"])
    old_builder, new_builder = read(FIXED["before_builder"]), read(FIXED["after_builder"])
    parent.replay_literals(A, old_builder, new_builder, proof["builder"]["edits"])
    A.need(candidate_source[OWNER] == after and candidate_source[BUILDER] == new_builder
           and candidate_source[MANIFEST] == read(FIXED["after_manifest"]),
           "complete emitted successor payloads")
    before_source = dict(canonical_source)
    before_source[OWNER], before_source[BUILDER] = before, old_builder
    before_source[MANIFEST] = read(FIXED["before_manifest"])
    A.need(len(original_source) == len(canonical_source) == len(before_source) ==
           len(candidate_source) == 70 and set(original_source) == set(canonical_source)
           == set(before_source) == set(candidate_source), "all four complete source70 rosters")
    changed = sorted(name for name in canonical_source if canonical_source[name] != candidate_source[name])
    A.need(changed == sorted((OWNER, BUILDER, MANIFEST)), "only three support binding files change")
    A.need(candidate_source[RUNTIME] == canonical_source[RUNTIME] == before_source[RUNTIME]
           and A.same(A.identity(candidate_source[RUNTIME]),
               {key: proof["manifest"]["runtime_before_and_after"][key]
                for key in ("blob_sha", "bytes", "sha256")}),
           "entire canonical91b7 runtime and Bool correction retained")

    # This is the strict original d25 entry, including its original after identity.
    historical = parent.verify_owner147(A, original_input, repository, custody,
        original_source, before_source, builder)
    A.need(historical["status"] == "PASS_COMPLETE_OWNER147_I64_QUERY_READ_SOURCE_ONLY"
           and historical["complete_original400"]["source_control_total"] == 400
           and len(historical["complete_before153"]) == len(historical["complete_after153"]) == 153
           and historical["mutation_count"] == 11
           and historical["positive_count"] == 19 and historical["refusal_count"] == 134,
           "complete strict historical400 and before153/after153/11 retained")
    parsed_before = builder.parse_source(before, unit=True)
    parsed_after = builder.parse_source(after, unit=True)
    A.need(list(parsed_before["definitions"]) == list(parsed_after["definitions"])
           and len(parsed_after["definitions"]) == 10
           and parsed_before["signatures"] == parsed_after["signatures"]
           and parsed_before["imports"] == parsed_after["imports"]
           and parsed_before["exports"] == parsed_after["exports"]
           and parsed_before["calls"] == parsed_after["calls"]
           and parsed_before["blocks"] == parsed_after["blocks"] == 82
           and parsed_before["instructions"] == 427 and parsed_after["instructions"] == 461,
           "ten unchanged ABIs and callees; exactly34 additional scalar instructions")
    old_blocks = parent.complete_blocks(parsed_before["definitions"]["step_impl"])
    new_blocks = parent.complete_blocks(parsed_after["definitions"]["step_impl"])
    selected_blocks = ["readonly_query_fields", "readonly_query_record", "readonly_query_descriptor"]
    A.need(list(old_blocks) == list(new_blocks)
           and [name for name in old_blocks if old_blocks[name] != new_blocks[name]] == selected_blocks,
           "only the exact three successful classification blocks")
    A.need(all(parsed_before["definitions"][name] == body
               for name, body in parsed_after["definitions"].items() if name != "step_impl")
           and all(old_blocks[name] == new_blocks[name]
                   for name in old_blocks if name not in selected_blocks),
           "whole ENTRY, errors, commit, loans and byte comparison retained")
    old_calls = Counter(value.decode("ascii") for value in builder.CALL.findall(before))
    new_calls = Counter(value.decode("ascii") for value in builder.CALL.findall(after))
    expected_calls = old_calls.copy()
    expected_calls["getr"] += 2
    A.need(old_calls.total() == 66 and new_calls.total() == 68 and new_calls == expected_calls,
           "only two additional calls to existing getr")

    model_raw = read(FIXED["parent_model"])
    A.need(b"steps <= 20000000" in model_raw, "original twenty-million instruction limit")
    model = A.load_module(model_raw, A.relative(repository, FIXED["parent_model"]["path"]),
                          "unchanged_owner147_classifier_model")
    blocks = model.classifier_blocks(parsed_after)
    old_plan = A.decode(read(original_input["classifier_cases"]))
    A.need(len(old_plan["cases"]) == 254 and old_plan["positive_count"] == 80
           and old_plan["fallback_count"] == 174, "all original254 fixtures and expected decisions")
    current254 = [model.classifier_case(blocks, old_plan, case) for case in old_plan["cases"]]
    A.need(len(current254) == 254 and sum(row["selected"] == "preserve" for row in current254) == 80,
           "every original254 decision also passes on the new source")
    previous = A.decode(read(FIXED["parent_cases"]))
    A.need(previous["case_count"] == len(previous["cases"]) == 153, "all original153 fixtures")
    migrations = proof["successor_controls"]["explicit_migrations"]
    A.need(tuple(row["before"]["name"] for row in migrations) == MIGRATED,
           "only three explicit rankn query dtype migrations")
    migrated = {row["before"]["name"]: row for row in migrations}
    selected153 = []
    for old in previous["cases"]:
        current = copy.deepcopy(old)
        if old["name"] in migrated:
            A.need(old["expected"] == "commit" and A.same(old, migrated[old["name"]]["before"]),
                   "complete original fallback case")
            current["expected"] = "preserve"
            A.need(A.same(current, migrated[old["name"]]["after"]), "only the declared decision changes")
        selected153.append(model.classifier_case(blocks, previous, current))
    A.need(len(selected153) == 153 and sum(row["selected"] == "preserve" for row in selected153) == 22,
           "exact three query migrations; read3 and other decisions unchanged")

    plan = A.decode(read(FIXED["cases"]))
    A.need(plan["schema"] == "heptatorch.dtype-metadata-owner.source-cases.v1"
           and plan["case_count"] == len(plan["cases"]) == 293
           and plan["positive_count"] == 60 and plan["fallback_count"] == 233
           and plan["actual_native"] is False
           and len({case["name"] for case in plan["cases"]}) == 293, "all fixed293 new fixtures")
    for field in ("integer_width", "default_original_length", "default_owner_pattern",
                  "default_handles", "node_limit", "returned_output_bytes"):
        A.need(A.same(plan[field], previous[field]), "unchanged model fixture: " + field)
    for case in plan["cases"]:
        for changes in case.get("handle_overrides", {}).values():
            A.need(all(type(value) is int and 0 <= value < 1 << 64 for value in changes.values()),
                   "exact full-width integer descriptors; no string coercion")
    added = [model.classifier_case(blocks, plan, case) for case in plan["cases"]]
    A.need(sum(row["selected"] == "preserve" for row in added) == 60
           and sum(row["selected"] == "commit" for row in added) == 233,
           "all60 positive and233 fallback decisions")
    negatives = []
    by_name = {case["name"]: case for case in plan["cases"]}
    mutants = proof["successor_controls"]["mutations"]
    A.need(len(mutants) == 21 and len({row["name"] for row in mutants}) == 21, "all21 new mutations")
    for mutation in mutants:
        left, right = mutation["before"].encode("ascii"), mutation["after"].encode("ascii")
        A.need(left != right and after.count(left) == 1, "one unique actual mutation site")
        mutated = after.replace(left, right)
        A.need(mutated.count(right) == 1 and mutated.replace(right, left) == after,
               "whole mutation inverse recovers the complete candidate")
        case = by_name[mutation["case_name"]]
        try:
            selected = model.classifier_blocks(builder.parse_source(mutated, unit=True))
            model.classifier_case(selected, plan, case)
        except ValueError as error:
            message = str(error)
            A.need(message in (
                "actual source classifier selects the expected original return path and output byte count",
                "exact source-model ownership result",
                "exact typed HIA select condition")
                and ((mutation["name"] == "typed-protocol-selection") ==
                     (message == "exact typed HIA select condition")),
                "refusal at exact final selection, ownership or select-type predicate")
            negatives.append(dict(name=mutation["name"], status="PASS_EXPECTED_SOURCE_REFUSAL",
                before=mutation["before"], after=mutation["after"], case=case,
                complete_mutant=A.identity(mutated), error_type=type(error).__name__, error=message))
        else:
            raise ValueError("actual successor mutation incorrectly accepted: " + mutation["name"])

    runtime = builder.parse_source(candidate_source[RUNTIME])
    provider_contract = proof["whole_q6_entry_and_provider_functions"]
    A.need(len(provider_contract["functions"]) == provider_contract["function_count"] == 31,
           "complete31 fixed ENTRY, metadata and finalization functions")
    functions = []
    for row in provider_contract["functions"]:
        body, at = row["body"].encode("ascii"), row["offset_bytes"]
        A.need(type(at) is int and at >= 0 and runtime["definitions"][row["name"]] == body
               and candidate_source[RUNTIME][at:at + len(body)] == body
               and candidate_source[RUNTIME].count(body) == 1
               and A.same(A.identity(body), row["identity"]),
               "unique complete current canonical provider: " + row["name"])
        A.need([value.decode("ascii") for value in builder.CALL.findall(body)] == row["ordered_calls"],
               "all calls in the complete retained provider")
        functions.append(dict(name=row["name"], identity=row["identity"],
                              offset_bytes=at, ordered_calls=row["ordered_calls"]))
    A.need({"entry", "finish_command", "graph_collect_since", "publicinspect_typed_body_v1"}
           <= {row["name"] for row in functions}, "whole entry and finalization retained")
    custody.stable()
    populations = dict(historical_original400=400, historical_before153=153,
        historical_after153=153, historical_mutations=11, successor_original254=254,
        successor_original153=153, additional293=293, additional_mutations=21)
    A.need(sum(populations.values()) == 1438, "all1438 fixed classifier executions")
    return dict(schema=SCHEMA, status=STATUS, actual_CPython_source_execution=True,
        complete_historical_owner147=historical, complete_current254=current254,
        complete_successor153=selected153, complete_explicit_migrations=migrations,
        complete_new293=added, complete_new_mutation_refusals=negatives,
        complete_provider_functions=functions, complete_provider_derivation=FIXED["derivation"],
        complete_fixed_model=FIXED["parent_model"], original_model_program_unchanged=True,
        exact_population=populations, classifier_execution_total=1438,
        original400_and_original153_11_preserved=True, current254_decisions_unchanged=True,
        new_finite_case_count=293, new_positive_count=60, new_fallback_count=233,
        exact_three_rankn_query_migrations=True, rankn_read3_remains_I64_only=True,
        entire_ENTRY_and_finish_execute_before_selection=True,
        complete_old_trial_bytes_must_match=True,
        metadata_paths_not_claimed_globally_write_free=True,
        original_20million_instruction_limit_unchanged=True,
        runtime91b7_and_canonical_Bool_source_unchanged=True,
        source_fixtures_are_not_native_Owner_observations=True,
        actual_HIA=False, actual_Torch=False, native_qualification=False,
        full_PyTorch_qualification=False)
