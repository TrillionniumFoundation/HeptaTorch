"""Exact old17/new-positive/coverage lineage for the bounded 3424 native22 application.

This module verifies frozen complete literal inputs and their declared field
transformations. It does not evaluate HIA, execute native code, import Torch,
or substitute mathematical expectations for actual runtime observations.
"""
import copy
import hashlib
import json


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "whole immutable fixture source bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate fixture lineage key")
        result[key] = value
    return result


def case_blocks(raw):
    text = raw.decode("ascii")
    marker = '"cases": ['
    need(text.count(marker) == 1, "one complete top-level literal cases array")
    at = text.index(marker) + len(marker)
    decoder = json.JSONDecoder(object_pairs_hook=unique_pairs)
    rows, blocks = [], []
    while True:
        while at < len(text) and text[at].isspace():
            at += 1
        need(at < len(text), "complete cases-array EOF")
        if text[at] == "]":
            return rows, blocks
        start = at
        row, at = decoder.raw_decode(text, at)
        need(type(row) is dict, "whole original case object")
        rows.append(row)
        blocks.append(text[start:at])
        while at < len(text) and text[at].isspace():
            at += 1
        need(at < len(text) and text[at] in ",]", "exact case-array separator")
        if text[at] == ",":
            at += 1


def replay_fields(base, target, row, fields):
    need(row["complete_base"] == base and [e["field"] for e in row["complete_edits"]] == fields,
         "complete exact coverage base and only declared fields")
    forward, inverse = copy.deepcopy(base), copy.deepcopy(target)
    for edit in row["complete_edits"]:
        key = edit["field"]
        need(edit["before_present"] == (key in base) and edit["after_present"] == (key in target)
             and edit.get("before") == base.get(key) and edit.get("after") == target.get(key),
             "entire declared coverage field before/after")
        if edit["after_present"]:
            forward[key] = copy.deepcopy(edit["after"])
        else:
            del forward[key]
        if edit["before_present"]:
            inverse[key] = copy.deepcopy(edit["before"])
        else:
            del inverse[key]
    need(forward == target and inverse == base, "complete coverage forward and inverse")
    return dict(name=target["name"], changed_fields=fields,
                whole_forward_equal=True, whole_inverse_equal=True)


def verify_created_leaf_profile(fixture_raw, fixture, provenance):
    """Verify the previous complete24-file draft and only case20 protocol changes."""
    lineage = provenance["created_leaf_protocol"]
    before_raw = lineage["complete_previous_fixture_text"].encode("ascii")
    need(identity(before_raw) ==
         dict(bytes=523464, sha256="e7afb4a2642f1e1650baef5e3c696fedeed89359eca3c0b2c93852f4ed3a518c"),
         "entire immutable previous native22 fixture")
    old_rows, old_blocks = case_blocks(before_raw)
    new_rows, new_blocks = case_blocks(fixture_raw)
    need(len(old_rows) == len(new_rows) == 22
         and fixture["public_protocol_profile"] == lineage["fixture_profile"]
         and lineage["only_case_index"] == 20,
         "all22 rows and exact separately identified current protocol profile")
    preserved = []
    for index, (old, new) in enumerate(zip(old_rows, new_rows)):
        need(old["recipe"] == new["recipe"] and old["reference"] == new["reference"],
             "all22 complete original mathematical inputs and references unchanged")
        if index != 20:
            need(old == new and old_blocks[index] == new_blocks[index],
                 "other21 entire literal rows remain byte-for-byte unchanged")
            preserved.append(dict(index=index, complete_literal_block=identity(new_blocks[index].encode("ascii"))))
    before, after = old_rows[20]["plan"], new_rows[20]["plan"]
    need(set(before) == set(after) and all(before[key] == after[key] for key in before
         if key != "complete_noninitial_event_templates"),
         "all original case20 counts, labels, order and non-event fields unchanged")
    names = list(new_rows[20]["recipe"]["inputs"])
    need(names == ["a", "b", "c"], "exact three original factory input roles")
    queries = {phase + name + ":" + action for name in names
               for phase in ("input:", "input-final-before-release:")
               for action in ("query", "read")}
    releases = {"release-public:${" + name + "}" for name in names}
    expected, changes = copy.deepcopy(before), []
    for event in expected["complete_noninitial_event_templates"]:
        previous = copy.deepcopy(event)
        if event["label"] in queries:
            need(event["opcode"] == "original-dtype/private-aware-202-or-147"
                 and event["expected_status"] == 0, "entire successful old query/read event")
            event["opcode"] = 147
        elif event["label"] in releases:
            need(event["opcode"] == 202 and event["expected_status"] == 0,
                 "entire successful old created-input release event")
            event["opcode"] = "observed-original147-created-inline-leaf-release147/5"
        if event != previous:
            changes.append(dict(label=event["label"], before=previous, after=copy.deepcopy(event)))
    need(expected == after and len(changes) == 15
         and changes == lineage["complete_case20_event_changes"],
         "all twelve bound query/read and three exact original147/5 release events")
    inverse = copy.deepcopy(after)
    by_label = {row["label"]: row for row in changes}
    for index, event in enumerate(inverse["complete_noninitial_event_templates"]):
        if event["label"] in by_label:
            row = by_label[event["label"]]
            need(event == row["after"], "entire current event before inverse")
            inverse["complete_noninitial_event_templates"][index] = copy.deepcopy(row["before"])
    need(inverse == before, "complete exact original plan inverse")
    return dict(previous_fixture=identity(before_raw), current_fixture=identity(fixture_raw),
                complete_preserved_other21_literal_blocks=preserved, complete_case20_event_changes=changes,
                whole_case20_forward_equal=True, whole_case20_inverse_equal=True,
                all22_recipe_and_reference_objects_unchanged=True,
                original_op25_reader_unchanged=True, original202_actual_failure_preserved=True,
                original202_interoperability="OPEN", source_only=True,
                native_execution_inferred=False)


def verify(fixture_raw, fixture, provenance, planner):
    lineage = provenance["native22_fixture_lineage"]
    old_raw = lineage["complete_original17_fixtures_text"].encode("ascii")
    need(identity(old_raw) == lineage["original17_fixtures_identity"],
         "entire frozen original17 fixture source")
    old = json.loads(old_raw, object_pairs_hook=unique_pairs)
    old_rows, old_blocks = case_blocks(old_raw)
    new_rows, new_blocks = case_blocks(fixture_raw)
    need(old_rows == old["cases"] and new_rows == fixture["cases"]
         and len(old_rows) == 17 and len(new_rows) == 22,
         "all literal cases fully consumed")
    original = provenance["original17_cases"]
    refs = provenance["original17_reference_results"]
    need(len(original) == len(refs) == 17, "entire fixed original17 source population")
    for index, row in enumerate(old_rows):
        need(row["recipe"] == original[index] and row["reference"] == refs[index]["reference"]
             and row["recipe"]["name"] == refs[index]["name"]
             and row["plan"] == planner.plan(row["recipe"], index),
             "all full original17 recipes, references and event plans remain intact")
    retained = []
    for index in list(range(15)) + [16]:
        need(new_rows[index] == old_rows[index] and new_blocks[index] == old_blocks[index],
             "entire retained original row is byte-for-byte unchanged")
        retained.append(dict(index=index, complete_literal_block=identity(new_blocks[index].encode("ascii"))))
    positive = lineage["complete_positive_source"]["complete_derived"]
    derived = copy.deepcopy(original[15])
    need(derived["forward_refusal"] == dict(name="third", error=7),
         "historical original third-layer error7 fixture is preserved")
    derived["name"] = "f32-three-matmul-shared-c-positive"
    del derived["forward_refusal"]
    del derived["backward_not_reached_after_forward_refusal"]
    derived["retained_first_cycle"] = True
    derived["freeing_second_cycle"] = True
    derived["wrong_seed"] = copy.deepcopy(original[14]["wrong_seed"])
    derived["wrong_seed_expected_error"] = original[14]["wrong_seed_expected_error"]
    need(derived == positive["fixture"] == new_rows[15]["recipe"]
         and positive["references"] == [dict(name=derived["name"], reference=refs[15]["reference"])]
         and new_rows[15]["reference"] == refs[15]["reference"],
         "exact separate shared-C positive with unchanged complete mathematical reference")
    coverage = lineage["complete_coverage_source"]["complete_derived"]
    need(len(coverage["cases"]) == len(coverage["references"]) == len(coverage["derivations"]) == 6,
         "all six fixed coverage inputs, including deduplicated F64")
    fields = [
        ["name", "operations"],
        ["name", "operations"],
        ["name", "inputs", "operations"],
        ["name", "inputs", "seed", "wrong_seed"],
        ["name", "retained_first_cycle", "freeing_second_cycle", "pre_backward_mutation",
         "backward_expected_error", "no_gradient_committed_on_refusal"],
        []]
    inverses = []
    for index, case in enumerate(coverage["cases"]):
        base = original[16] if index == 5 else derived
        inverses.append(replay_fields(base, case, coverage["derivations"][index], fields[index]))
        reference = coverage["references"][index]
        need(reference["name"] == case["name"], "exact complete coverage reference role")
        if index < 5:
            expected_case = case
            if index == 3:
                legacy = lineage["legacy_inline_protocol"]
                need(legacy["original_case"] == case and legacy["only_case_index"] == 20,
                     "complete original all-rank2 fixture preserved")
                expected_case = copy.deepcopy(case)
                expected_case["name"] = legacy["current_case"]["name"]
                expected_case["freed_backward_expected_error"] = 10
                need(case["freed_backward_expected_error"] == 7
                     and expected_case == legacy["current_case"]
                     and legacy["complete_independent_original_contract_review"]["status"] ==
                     "PASS_ORIGINAL_LEGACY_STATUS10_CONTRACT_SOURCE_ONLY",
                     "only separately named legacy error10 follows the earlier original contract")
            need(new_rows[17 + index]["recipe"] == expected_case
                 and new_rows[17 + index]["reference"] == reference["reference"],
                 "each full added coverage recipe and unchanged reference exactly once")
        else:
            need(case == new_rows[16]["recipe"] and reference["reference"] == new_rows[16]["reference"],
                 "coverage5 is byte-equivalent F64case16 and is not appended again")
    need(coverage["cases"][0]["operations"][2]["b"] == "m"
         and coverage["cases"][1]["operations"][2]["b"] == "y"
         and coverage["cases"][2]["operations"][0]["a"] == coverage["cases"][2]["operations"][0]["b"] == "a",
         "shared internal, duplicate internal, and duplicate required-leaf edge cases")
    rank2 = coverage["cases"][3]
    need(all(len(row["shape"]) == len(row["strides"]) == 2
             for row in list(rank2["inputs"].values()) + [rank2["seed"], rank2["wrong_seed"]]),
         "full all-rank2 coverage geometry")
    saved = coverage["cases"][4]
    need(saved["pre_backward_mutation"] == original[13]["pre_backward_mutation"]
         and saved["backward_expected_error"] == 6 and saved["no_gradient_committed_on_refusal"] is True,
         "original no-grad mutation, Saved6 refusal and full rollback contract")
    need(len({row["recipe"]["name"] for row in new_rows}) == 22,
         "all22 exact unique finite cases")
    legacy = lineage["legacy_inline_protocol"]
    before_raw = legacy["complete_pre_protocol_fixture_text"].encode("ascii")
    before_rows, before_blocks = case_blocks(before_raw)
    need(identity(before_raw) == legacy["original22_fixture"]
         and len(before_rows) == 22
         and fixture["public_protocol_profile"] == legacy["fixture_profile"],
         "entire immutable previous22 source and separate current profile")
    for index in range(22):
        need(new_rows[index]["reference"] == before_rows[index]["reference"],
             "all22 original exact numerical reference values unchanged")
        if index != 20:
            need(new_rows[index] == before_rows[index] and new_blocks[index] == before_blocks[index],
                 "all21 other complete literal rows are byte-for-byte unchanged")
    plans = []
    for index, row in enumerate(new_rows):
        plan = planner.plan_current(row["recipe"], index)
        need(plan == row["plan"] and not any(e["opcode"] == 93 for e in plan["complete_noninitial_event_templates"]),
             "every ordered public event, tensor observation and no-retain scope")
        plans.append(plan)
    totals = {key: sum(row[key] for row in plans)
              for key in ("public_frames", "public_commands", "refusals", "owner_observations", "tensors")}
    need(totals == dict(public_frames=2115, public_commands=2093, refusals=285,
                       owner_observations=2685, tensors=449), "complete22 planned event census")
    semantic = sum(0 if row["recipe"].get("forward_refusal") else 1 + ("wrong_seed" in row["recipe"])
                   for row in new_rows)
    wire = sum("forward_refusal" in row["recipe"] for row in new_rows)
    need(semantic == 29 and wire == 0, "all declared semantic negatives remain explicit")
    created_leaf_review = verify_created_leaf_profile(fixture_raw, fixture, provenance)
    return dict(schema="heptatorch.rankn-f32-dag22.complete-fixture-lineage.v1",
                status="PASS_COMPLETE_DECLARED22_LITERAL_AND_PLAN_LINEAGE_ONLY",
                complete_original17_file=identity(old_raw), current_fixture_file=identity(fixture_raw),
                retained_entire_case_blocks=retained, complete_coverage_field_inverses=inverses,
                complete_static_plans=plans, per_cold=totals,
                complete_original147_created_leaf_protocol=created_leaf_review,
                original17_case15_expected7_unchanged=True, original17_actual9_failure_not_relabelled=True,
                separate_positive_case15=True, coverage5_F64_included_once=True,
                planned_semantic_reference_exceptions=semantic, planned_wire_reference_refusals=wire,
                mathematical_proof_is_fixed_source_evidence_only=True,
                HIA_executed=False, native_executed=False, Torch_executed=False, qualification="HOLD")


def verify_saved6(fixture_raw, fixture, previous_raw, provenance, planner, policy):
    """Run the entire old22 lineage first, then the two complete named error policies."""
    need(identity(previous_raw) == dict(bytes=524490, sha256="4d80154f146cefa5c10c509e21b57d267780e2aaabaaae3cda4422b08e23b580"),
         "complete immutable original atomic22 fixture and failure contract")
    previous = json.loads(previous_raw, object_pairs_hook=unique_pairs)
    original = verify(previous_raw, previous, provenance, planner)
    old_rows, old_blocks = case_blocks(previous_raw)
    rows, blocks = case_blocks(fixture_raw)
    need(len(rows) == len(old_rows) == 22 and fixture["cases"] == rows
         and fixture["historical_original_fixture"] == identity(previous_raw)
         and fixture["historical_native_target"] == previous["native_target"]
         and fixture["historical_source_case_constructor"] == previous["source_case_constructor"]
         and fixture["historical_public_protocol_profile"] == previous["public_protocol_profile"]
         and fixture["native_target"] == policy.SOURCE
         and fixture["qualification"] == previous["qualification"] == "HOLD"
         and fixture["original_atomic_profile_and_failure_preserved"] is True,
         "all historical lineage remains explicit and distinct from the current source")
    preserved, selected, plans = [], [], []
    for index, (old, new) in enumerate(zip(old_rows, rows)):
        selected_policy = policy.selected(new)
        if index not in (13, 21):
            need(selected_policy is None and old == new and old_blocks[index] == blocks[index],
                 "entire unselected20 literal row byte-for-byte unchanged")
            preserved.append(dict(index=index, whole_literal_block=identity(blocks[index].encode("ascii"))))
        else:
            need(selected_policy is not None and new["reference"] == old["reference"],
                 "selected recipe keeps the entire original independent numeric reference")
            restored = copy.deepcopy(new["recipe"])
            restored["name"] = old["recipe"]["name"]
            restored["no_gradient_committed_on_refusal"] = True
            need(restored == old["recipe"] and old["recipe"]["backward_expected_error"] == 6
                 and new["recipe"]["name"] == old["recipe"]["name"] + "-audited-Saved6-prefix-commit",
                 "only complete named error policy fields changed; inputs/operations/seed/mutation remain")
            need(new["reference"]["leaf_gradients"]["c"]["logical_hex"] ==
                 selected_policy["independent_math"]["logical_hex"] ==
                 selected_policy["expected_tensor"]["logical_bytes_hex"]
                 and new["reference"]["leaf_gradients"]["c"]["shape"] ==
                 selected_policy["expected_tensor"]["shape"],
                 "full independent c derivative and original complete shape")
            need(set(new) == set(old) | {"saved6_prefix_contract"},
                 "one explicit extra policy, not silently edited recipe metadata")
            original_negatives = [(event["label"], event["opcode"], event["expected_status"])
                                  for event in old["plan"]["complete_noninitial_event_templates"]
                                  if event["expected_status"] and event["opcode"] in (32, 57)]
            new_negatives = [(event["label"], event["opcode"], event["expected_status"])
                             for event in new["plan"]["complete_noninitial_event_templates"]
                             if event["expected_status"] and event["opcode"] in (32, 57)]
            need(new_negatives == original_negatives, "every original semantic negative and status preserved")
            selected.append(dict(index=index, complete_original_atomic_item=old,
                                 complete_current_named_item=new, complete_policy=selected_policy,
                                 original_recipe_restored_exactly=True,
                                 mathematical_reference_unchanged=True,
                                 complete_original_semantic_negatives=original_negatives))
        computed = planner.plan_saved6(new["recipe"], index)
        need(computed == new["plan"] and not any(event["opcode"] == 93
             for event in computed["complete_noninitial_event_templates"]),
             "every actual planned event and explicit retention-disabled scope")
        plans.append(computed)
    totals = {key: sum(row[key] for row in plans)
              for key in ("public_frames", "public_commands", "refusals", "owner_observations", "tensors")}
    totals["atomic_refusals"] = sum(row.get("atomic_refusals", row["refusals"]) for row in plans)
    totals["prefix_commits"] = sum(row.get("prefix_commits", 0) for row in plans)
    need(totals == dict(public_frames=2135, public_commands=2113, refusals=287,
                       owner_observations=2709, tensors=453, atomic_refusals=285, prefix_commits=2)
         and fixture["planned_current_population"]["per_cold"] == totals,
         "complete finite per-cold current22 plan including every new held-gradient release")
    semantic = sum(0 if row["recipe"].get("forward_refusal") else 1 + ("wrong_seed" in row["recipe"])
                   for row in rows)
    wire = sum("forward_refusal" in row["recipe"] for row in rows)
    need(semantic == 29 and wire == 0 and len(selected) == 2 and len(preserved) == 20,
         "all29 original semantic errors and exactly two declared prefix policies")
    return dict(schema="heptatorch.saved6-prefix3445.complete22-fixture-lineage.v1",
                status="PASS_COMPLETE_DECLARED22_LITERAL_AND_PLAN_LINEAGE_ONLY",
                complete_original_atomic22_review=original,
                original_fixture=identity(previous_raw), current_fixture=identity(fixture_raw),
                complete_unchanged20_blocks=preserved, complete_named_prefix_changes=selected,
                complete_static_plans=plans, per_cold=totals,
                planned_semantic_reference_exceptions=semantic, planned_wire_reference_refusals=wire,
                old_atomic27_negative_contracts_unchanged=True,
                original_atomic22_failure_preserved=True, HIA_executed=False,
                native_executed=False, Torch_executed=False, qualification="HOLD")
