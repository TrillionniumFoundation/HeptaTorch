#!/usr/bin/env python3
"""Execute exact HIA readonly-block SOURCE controls; no native compilation or Tensor execution."""
import copy
import re

SCHEMA = "heptatorch.truth-owner.readonly.source-controls.v1"
STATUS = "PASS_EXACT_READONLY_HIA_BLOCKS_AND_OWNER_BOUNDARIES_SOURCE_ONLY"
MIGRATED = (60, 83, 84, 85, 86, 87, 113, 114, 115, 116, 117)
OWNER = "tools/current_runtime/source/units/owners.hepta"
AUTHORITY = dict(HIA_compiler_executed=False, native_Owner_observed=False,
                 native79_executed=False, Torch_executed=False,
                 runtime_qualification=False, full_pytorch_rewrite=False)


def complete_blocks(raw):
    text = raw.decode("ascii")
    starts = list(re.finditer(r"^block ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\)$", text, re.M))
    return {m[1]: text[m.start():starts[i + 1].start() if i + 1 < len(starts)
                      else text.rfind("\nend\n") + 1].encode()
            for i, m in enumerate(starts)}


def run(A, I, repository, custody, original_source, candidate_source, builder):
    def read(pin):
        return custody.read(A.relative(repository, pin["path"]), pin, 1 << 20)
    model_pin = I["readonly_ancestor"]["source_model"]
    model_raw = read(model_pin)
    model = A.load_module(model_raw, A.relative(repository, model_pin["path"]),
                          "unchanged_original_readonly_source_model")
    ancestor_raw = read(I["readonly_ancestor"]["owner"])
    ancestor_plan = A.decode(read(I["readonly_ancestor"]["cases"]))
    current_plan = A.decode(read(I["classifier_cases"]))
    A.need(ancestor_plan["schema"] ==
           "heptatorch.float32-metadata-owner-preservation.source-classifier-cases.v1"
           and len(ancestor_plan["cases"]) == 138
           and ancestor_plan["positive_count"] == 27
           and ancestor_plan["fallback_count"] == 111, "complete original138 fixture domain")
    A.need(current_plan["schema"] == "heptatorch.truth-owner.readonly.source-classifier-cases.v1"
           and len(current_plan["cases"]) == 254
           and current_plan["positive_count"] == 80 and current_plan["fallback_count"] == 174
           and current_plan["additional_case_count"] == 116
           and current_plan["actual_native"] is False, "exact254 current SOURCE fixtures")
    A.need(A.same(current_plan["predecessor_plan"], I["readonly_ancestor"]["cases"]),
           "exact predecessor fixture identity")
    for name in ("integer_width", "returned_output_bytes", "default_original_length",
                 "default_owner_pattern", "default_handles", "node_limit"):
        A.need(A.same(current_plan[name], ancestor_plan[name]), "unchanged complete model fixture: " + name)
    versions = current_plan["versioned_predecessor_cases"]
    A.need([row["index"] for row in versions] == list(MIGRATED)
           and current_plan["unchanged_predecessor_cases"] == 127, "exact eleven decision migrations")
    for index, old in enumerate(ancestor_plan["cases"]):
        current = current_plan["cases"][index]
        if index in MIGRATED:
            row = versions[list(MIGRATED).index(index)]
            A.need(A.same(row["before"], old) and A.same(row["after"], current),
                   "whole before/after migrated fixture")
            expected = copy.deepcopy(old)
            expected.update(name="preserve-truth-" + old["name"][len("fallback-"):],
                            expected="preserve")
            A.need(A.same(expected, current) and old["expected"] == "commit",
                   "only explicit name and expected decision change")
        else:
            A.need(A.same(old, current), "complete unchanged predecessor fixture")
    names = [row["name"] for row in current_plan["cases"]]
    A.need(len(set(names)) == 254 and sum(row["expected"] == "preserve"
           for row in current_plan["cases"]) == 80, "unique current fixture names and expected decisions")
    original_owner = builder.parse_source(original_source[OWNER], unit=True)
    current_owner = builder.parse_source(candidate_source[OWNER], unit=True)
    ancestor_owner = builder.parse_source(ancestor_raw, unit=True)
    A.need(list(original_owner["definitions"]) == list(current_owner["definitions"])
           and len(original_owner["definitions"]) == 10, "same ten complete support definitions")
    complete_functions = []
    for name, old in original_owner["definitions"].items():
        new = current_owner["definitions"][name]
        A.need((old != new) == (name == "step_impl"), "only the successful entry selection changes")
        A.need(original_owner["signatures"][name] == current_owner["signatures"][name],
               "every original support ABI unchanged")
        complete_functions.append(dict(name=name, before=A.identity(old), after=A.identity(new),
                                       whole_equal=old == new))
    old_blocks = complete_blocks(original_owner["definitions"]["step_impl"])
    new_blocks = complete_blocks(current_owner["definitions"]["step_impl"])
    for name, raw in old_blocks.items():
        if name != "ordinary_status":
            A.need(new_blocks[name] == raw, "complete original failure/rollback/retry/commit block: " + name)
    A.need(set(new_blocks) - set(old_blocks) ==
           {name for name in new_blocks if name.startswith("readonly_query_")}
           and len(new_blocks) == len(old_blocks) + 13, "exact13 added blocks")
    A.need(b"scalar_error_candidate(" in old_blocks["ordinary_status"]
           and old_blocks["ordinary_status"].replace(
               b"branch ok commit(old,next,n,rw_ordinary)",
               b"branch ok readonly_query_header(os,old,next,n,rw_ordinary)")
           == new_blocks["ordinary_status"], "original false branch and complete argument order retained")

    ancestor_blocks = model.classifier_blocks(ancestor_owner)
    current_blocks = model.classifier_blocks(current_owner)
    ancestor_results = [model.classifier_case(ancestor_blocks, ancestor_plan, case)
                        for case in ancestor_plan["cases"]]
    current_results = [model.classifier_case(current_blocks, current_plan, case)
                       for case in current_plan["cases"]]
    A.need(len(ancestor_results) == 138 and len(current_results) == 254,
           "complete original and current source executions")

    mutations = (
        ("unsupported-dtype", b"branch oq_truth_accepted readonly_query_loop(",
         b"branch oq_readonly_query_descriptor_no_history readonly_query_loop(",
         "truth-fallback-unsupported-dtype3"),
        ("complex-requires-grad", b"bool.and(oq_truth_grad_one,oq_truth_float)",
         b"bool.and(oq_truth_grad_one,oq_truth_numeric)",
         "truth-fallback-nonfloating-grad-dtype7"),
        ("nonleaf-history", b"bool.and(oq_truth_domain,oq_readonly_query_descriptor_no_history)",
         b"bool.or(oq_truth_domain,oq_readonly_query_descriptor_no_history)",
         "truth-fallback-dtype4-history"),
        ("whole-owner-byte", b"compare.eq(oq_byte_old_value,oq_byte_trial_value)",
         b"compare.eq(oq_byte_old_value,oq_byte_old_value)",
         "truth-fallback-dtype4-changed-first-byte"),
        ("drop-original", b"_ = owner.drop(oq_preserve_trial)",
         b"_ = owner.drop(oq_preserve_old)", "truth-preserve-dtype4-values"),
        ("return-trial", b"ret(oq_preserve_old,oq_preserve_returned)",
         b"ret(oq_preserve_trial,oq_preserve_returned)", "truth-preserve-dtype8-values"),
        ("query-mode", b"compare.eq(oq_readonly_query_record_mode_args,oq_readonly_query_record_zero)",
         b"compare.eq(oq_readonly_query_record_mode_args,oq_readonly_query_record_mode_args)",
         "truth-fallback-dtype0-view-refresh-op13"),
        ("record-tail", b"compare.eq(oq_readonly_query_record_tail,oq_readonly_query_record_zero)",
         b"compare.eq(oq_readonly_query_record_tail,oq_readonly_query_record_tail)",
         "truth-fallback-dtype8-getter-tail"),
    )
    negatives = []
    for name, before, after, case_name in mutations:
        raw = candidate_source[OWNER]
        A.need(raw.count(before) == 1 and before != after, "unique exact mutant site")
        mutated = raw.replace(before, after)
        A.need(mutated.count(after) == 1 and mutated.replace(after, before) == raw,
               "complete mutant inverse")
        parsed = builder.parse_source(mutated, unit=True)
        blocks = model.classifier_blocks(parsed)
        case = current_plan["cases"][names.index(case_name)]
        try:
            model.classifier_case(blocks, current_plan, case)
        except ValueError as error:
            message = str(error)
            A.need(message in (
                "actual source classifier selects the expected original return path and output byte count",
                "exact source-model ownership result"), "refusal from exact final SOURCE result/Owner predicate")
            negatives.append(dict(name=name, status="PASS_EXPECTED_SOURCE_REFUSAL",
                                  input_case=case, complete_mutant=A.identity(mutated),
                                  before=before.decode(), after=after.decode(),
                                  error_type=type(error).__name__, error=message,
                                  final_original_classifier_called=True))
        else:
            raise ValueError("actual source mutant incorrectly accepted: " + name)
    providers = []
    seen = set()
    for packet_pin in I["current_provider_packets"]:
        packet = A.decode(read(packet_pin))
        A.need(packet["source_commit"] == "fbacd3681ba12533e41ee1aba2cfc664490a526b"
               and packet["actual_HIA"] is False, "fixed current source packet provenance")
        for row in packet["functions"]:
            A.need(row["name"] not in seen and len(row["complete_exact_unit_definitions"]) == 1,
                   "unique current complete provider")
            seen.add(row["name"])
            whole = row["body"].encode("ascii")
            A.need(A.same(A.identity(whole), row["identity"]), "complete provider body identity")
            location = row["complete_exact_unit_definitions"][0]
            source_name = "tools/current_runtime/source/units/" + location["pin"]["path"].rsplit("/", 1)[1]
            raw = original_source[source_name]
            A.need(A.same(A.identity(raw),
                         {k: location["pin"][k] for k in ("blob_sha", "bytes", "sha256")}),
                   "complete original provider unit")
            at = location["offset_bytes"]
            A.need(type(at) is int and raw[at:at + len(whole)] == whole
                   and raw.count(whole) == 1, "complete provider byte location")
            parsed = builder.parse_source(raw, unit=True)
            A.need(parsed["definitions"][row["name"]] == whole
                   and candidate_source[source_name] == raw, "actual complete original provider retained")
            providers.append(dict(name=row["name"], body=row["identity"],
                                  complete_unit=location["pin"], offset_bytes=at,
                                  whole_source_preserved=True))
    A.need(len(providers) == 19, "complete nineteen current provider definitions")
    custody.stable()
    return dict(schema=SCHEMA, status=STATUS, authority=AUTHORITY,
                actual_CPython_source_execution=True,
                source_model=model_pin, source_model_functions_unchanged=False,
                original_138=ancestor_results, current_254=current_results,
                explicit_eleven_migrations=versions, final_predicate_refusals=negatives,
                source_control_total=400, complete_support_functions=complete_functions,
                complete_current_provider_functions=providers,
                complete_native_ENTRY_still_executes_before_classifier=True,
                metadata_path_not_claimed_globally_write_free=True,
                all_bytes_equal_required_before_preserving_original_owner=True,
                original_scalar_error_and_all_failure_blocks_unchanged=True,
                fixture_helpers_are_not_real_native_state=True)


OWNER147_FIXED = {
    "parent_input": {
        "blob_sha": "b677e1a5e58168aa85a9dae9cd704e8b53d22e69",
        "bytes": 10741,
        "path": "continuation/truth_owner_readonly_successor_v1/input.json",
        "sha256": "6ac834948767e1a52d55dbaa224e162650781693432326fcc027984bfa3c710d"
    },
    "parent_controls": {
        "path": "continuation/truth_owner_readonly_successor_v1/source_controls.py",
        "blob_sha": "1b00e90f840575e2703e15f99825df134bf32519",
        "bytes": 12074,
        "sha256": "b008ba090d82d522be231e55b173a8f60191fd919f91d9bd50b2c198421479d7"
    },
    "original_model": {
        "path": "continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source_controls.py",
        "blob_sha": "6d1121705a767680ba8a705d87459af992685256",
        "bytes": 52841,
        "sha256": "e0c066e793ce3329c78f945260ec7b7b92202d3f05848c45be9ec79bab149b4d"
    },
    "lazy_model": {
        "path": "continuation/joint_classifier_lazy_parse_v1/candidate/source_controls.py",
        "blob_sha": "c912273f4068917740359b9ba0f07ed8548e2eba",
        "bytes": 53721,
        "sha256": "55e2f12e13862ff82260b8340304e07c68cad43e79ce6d574587565fed8c6357"
    },
    "lazy_derivation": {
        "path": "continuation/joint_classifier_lazy_parse_v1/complete-derivation.json",
        "blob_sha": "9bfb5518dcb774bf6835c418b81601cced48315c",
        "bytes": 23932,
        "sha256": "08f5aed6db363917b8b9cfe19880c66ef994a5a6f1ad9ef290793bf3fea0d599"
    },
    "model": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/classifier_model.py",
        "blob_sha": "68829eda5ae7453806c2ebe8b0a967fde641b8de",
        "bytes": 53914,
        "sha256": "c4bb7cc733a29a4ad647ddf4532d52f898ffc7bb75cebdcf38c6754d2ceff244"
    },
    "before": {
        "path": "continuation/truth_owner_readonly_successor_v1/after/owners.hepta",
        "blob_sha": "902f09f0d6c68ba0fc4f56ea73c41a0f0889f270",
        "bytes": 44630,
        "sha256": "dec049d4240ab6e0619bec1af2413d65fcf04e9617ca6504bea750208563b3a8"
    },
    "after": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/owners.hepta",
        "blob_sha": "d25fde68d8d5c01fb1019b4b9042060949205eb0",
        "bytes": 46466,
        "sha256": "0b28eabfd3b52b4c7f02ef443168cabaadf10fa69c6605ccbc634f17dfad0f02"
    },
    "before_builder": {
        "path": "continuation/truth_owner_readonly_successor_v1/after/build.py",
        "blob_sha": "62620df28461a2d6afafd3ded07aff902cde1475",
        "bytes": 18797,
        "sha256": "56530f3d19f2fde3c39ec3e7ad3de0878c461e4abecbd377a137f01afe68589b"
    },
    "after_builder": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/build.py",
        "blob_sha": "57194361a6e4bdcf9c4c812d097b9f90e5559041",
        "bytes": 18797,
        "sha256": "94a4608e8711828249980f4605305dbf8ee4e10bd3cad9185ecff39c58184bfb"
    },
    "derivation": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/complete-derivation.json",
        "blob_sha": "1cc442150d0831e6f5e4a7978df6d8bb3bff1e22",
        "bytes": 342309,
        "sha256": "4d26edf37e7f6745a8c1ed284ad44328a57ad50b98b17a7f78179e9585a485f5"
    },
    "cases": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/source-cases.json",
        "blob_sha": "b3b00ac5bd5716d8d3cc4c441579ea6a2dcd8da2",
        "bytes": 39409,
        "sha256": "3f8bae19686d939f130c59978fdf05e52cb548a687548b57837be33c66e9826e"
    }
}


def replay_literals(A, before, after, edits, *, old_key="before", new_key="after"):
    result = before
    for edit in edits:
        A.need(set(edit) == {old_key, new_key, "count"} or
               set(edit) == {"label", old_key, new_key, "count"}, "complete fixed literal shape")
        left, right = edit[old_key], edit[new_key]
        A.need(type(left) is str and type(right) is str and left and right and left != right
               and type(edit["count"]) is int and edit["count"] > 0,
               "complete distinct literal with positive declared count")
        left, right = left.encode("ascii"), right.encode("ascii")
        A.need(result.count(left) == edit["count"], "declared complete literal count before")
        result = result.replace(left, right)
    A.need(result == after, "whole complete literal forward")
    result = after
    for edit in reversed(edits):
        left, right = edit[old_key].encode("ascii"), edit[new_key].encode("ascii")
        A.need(result.count(right) == edit["count"], "declared complete literal count after")
        result = result.replace(right, left)
    A.need(result == before, "whole complete literal inverse")


def verify_owner147(A, original_input, repository, custody, original_source, candidate_source, builder):
    def read(pin):
        return custody.read(A.relative(repository, pin["path"]), pin, 1 << 20)
    original_input_raw = read(OWNER147_FIXED["parent_input"])
    A.need(A.same(A.decode(original_input_raw), original_input),
           "whole original Owner input unchanged")
    contract = A.decode(read(OWNER147_FIXED["derivation"]))
    before, after = read(OWNER147_FIXED["before"]), read(OWNER147_FIXED["after"])
    A.need(after == candidate_source[OWNER], "complete actual final Owner matches the fixed successor")
    replay_literals(A, before, after, contract["owner"]["edits"])
    old_builder, new_builder = read(OWNER147_FIXED["before_builder"]), read(OWNER147_FIXED["after_builder"])
    replay_literals(A, old_builder, new_builder, contract["builder"]["edits"])
    A.need(candidate_source["tools/current_runtime/build.py"] == new_builder,
           "actual builder retains the exact final Owner identity")
    original_model = read(OWNER147_FIXED["original_model"])
    lazy_model = read(OWNER147_FIXED["lazy_model"])
    extended_model = read(OWNER147_FIXED["model"])
    lazy_derivation = A.decode(read(OWNER147_FIXED["lazy_derivation"]))
    replay_literals(A, original_model, lazy_model, lazy_derivation["edits"], old_key="old", new_key="new")
    replay_literals(A, lazy_model, extended_model, contract["model"]["edits"])
    A.need(b"steps <= 20000000" in extended_model,
           "original twenty-million executed instruction budget retained")
    control_before = read(OWNER147_FIXED["parent_controls"])
    A.need(b"source_model=model_pin, source_model_functions_unchanged=True," in control_before,
           "complete original400 SOURCE control producer retained")
    original_owner = builder.parse_source(before, unit=True)
    final_owner = builder.parse_source(after, unit=True)
    A.need(list(original_owner["definitions"]) == list(final_owner["definitions"])
           and len(final_owner["definitions"]) == 10
           and original_owner["imports"] == final_owner["imports"]
           and original_owner["exports"] == final_owner["exports"]
           and original_owner["signatures"] == final_owner["signatures"]
           and original_owner["calls"] == final_owner["calls"]
           and final_owner["blocks"] == original_owner["blocks"] == 82
           and final_owner["instructions"] == original_owner["instructions"] + 22 == 427,
           "all ten support definitions, ABI, imports, exports and calls; only22 scalar instructions")
    A.need(all(final_owner["definitions"][name] == body
               for name, body in original_owner["definitions"].items() if name != "step_impl"),
           "all nine other complete support functions unchanged")
    parent_blocks = complete_blocks(original_owner["definitions"]["step_impl"])
    final_blocks = complete_blocks(final_owner["definitions"]["step_impl"])
    changed_blocks = ["readonly_query_record", "readonly_query_descriptor"]
    A.need(list(parent_blocks) == list(final_blocks)
           and [name for name in parent_blocks if parent_blocks[name] != final_blocks[name]]
           == changed_blocks, "only the exact two successful classification blocks change")
    A.need(all(parent_blocks[name] == final_blocks[name]
               for name in parent_blocks if name not in changed_blocks),
           "all whole original execution/error/rollback/retry/commit/byte-comparison blocks unchanged")

    runtime_name = "tools/current_runtime/source/runtime.hepta"
    current = builder.parse_source(candidate_source[runtime_name])
    providers = contract["complete_provider_closure"]
    rows = providers["functions"]
    A.need(len(rows) == providers["function_count"] == 246
           and len({row["name"] for row in rows}) == 246,
           "complete246 actual provider definitions")
    names = {row["name"] for row in rows}
    actual_stores, direct_writers, opcodes = [], [], {}
    facts = []
    for row in rows:
        name = row["name"]
        body = current["definitions"][name]
        A.need(A.same(A.identity(body), row["identity"]), "whole current provider: " + name)
        calls = re.findall(rb'\{"function":"([^"]+)"\}', body)
        calls = [value.decode("ascii") for value in calls]
        A.need(calls == row["ordered_calls"] and all(value in names for value in calls),
               "complete ordered recursive provider closure")
        if b"buffer.store(" in body:
            actual_stores.append(name)
        if b'{"function":"putw"}' in body or b'{"function":"rankn_copy_buffer_bytes"}' in body:
            direct_writers.append(name)
        for operation in re.findall(rb" = ([A-Za-z0-9_.]+)\(", body):
            value = operation.decode("ascii")
            opcodes[value] = opcodes.get(value, 0) + 1
        facts.append(dict(name=name, identity=A.identity(body), ordered_calls=calls))
    A.need(sorted(actual_stores) == sorted(providers["direct_store_functions"])
           and sorted(direct_writers) == sorted(providers["direct_write_callers"])
           and A.same(opcodes, providers["opcode_counts"]),
           "exact all-provider store/operation census; no allocation or hidden side-effect primitive")
    for row in providers["critical_complete_functions"]:
        actual = current["definitions"][row["name"]]
        A.need(actual == row["body"].encode("ascii")
               and A.same(A.identity(actual), row["identity"]), "whole147 dispatcher/provider body")

    selected_input = copy.deepcopy(original_input)
    selected_input["readonly_ancestor"]["source_model"] = copy.deepcopy(OWNER147_FIXED["model"])
    legacy = run(A, selected_input, repository, custody, original_source, candidate_source, builder)
    A.need(legacy["source_control_total"] == 400 and len(legacy["original_138"]) == 138
           and len(legacy["current_254"]) == 254 and len(legacy["final_predicate_refusals"]) == 8,
           "all original400 populations and every original final-result mutation retained")
    legacy["complete_model_lineage"] = dict(original=OWNER147_FIXED["original_model"],
        lazy=OWNER147_FIXED["lazy_model"], selected=OWNER147_FIXED["model"],
        lazy_derivation=OWNER147_FIXED["lazy_derivation"],
        additional_select_derivation=OWNER147_FIXED["derivation"])
    model = A.load_module(extended_model, A.relative(repository, OWNER147_FIXED["model"]["path"]),
                          "fixed_complete_owner147_classifier_model")
    plan = A.decode(read(OWNER147_FIXED["cases"]))
    A.need(plan["case_count"] == len(plan["cases"]) == 153
           and plan["positive_count"] == 19 and plan["fallback_count"] == 134
           and len({case["name"] for case in plan["cases"]}) == 153,
           "all fixed153 additional exact147 classifier fixtures")
    old_blocks = model.classifier_blocks(original_owner)
    new_blocks = model.classifier_blocks(final_owner)
    before_results, final_results = [], []
    for case in plan["cases"]:
        old_case = copy.deepcopy(case)
        old_case["expected"] = "commit"
        before_results.append(model.classifier_case(old_blocks, plan, old_case))
        final_results.append(model.classifier_case(new_blocks, plan, case))
    A.need(sum(row["selected"] == "preserve" for row in final_results) == 19
           and sum(row["selected"] == "commit" for row in final_results) == 134
           and all(row["selected"] == "commit" for row in before_results),
           "exact nineteen intended decision changes; every other added fixture retains commit")
    mutations = (
        ("version", b"compare.eq(oq_readonly_query_record_word8,oq_readonly_query_record_one)",
         b"compare.eq(oq_readonly_query_record_word8,oq_readonly_query_record_word8)", "fallback-2-version-0"),
        ("action", b"bool.or(oq_rankn_is_query,oq_rankn_is_read)",
         b"compare.eq(oq_readonly_query_record_word16,oq_readonly_query_record_word16)", "fallback-2-action-1"),
        ("tail", b"bool.and(oq_rankn_action,oq_readonly_query_record_tail_zero)",
         b"bool.or(oq_rankn_action,oq_readonly_query_record_tail_zero)", "fallback-2-tail-4-1"),
        ("handle-position", b"select(oq_rankn_is147,oq_readonly_query_record_word24,oq_readonly_query_record_word8)",
         b"select(oq_rankn_is147,oq_readonly_query_record_word8,oq_readonly_query_record_word24)", "preserve-2-bytes-128"),
        ("dtype", b"bool.and(oq_readonly_query_descriptor_is_i64,oq_rankn_descriptor_leaf)",
         b"bool.and(oq_truth_previous_accepted,oq_rankn_descriptor_leaf)", "fallback-2-dtype-4"),
        ("grad-history", b"bool.and(oq_readonly_query_descriptor_no_grad,oq_readonly_query_descriptor_no_history)",
         b"bool.or(oq_readonly_query_descriptor_no_grad,oq_readonly_query_descriptor_no_history)", "fallback-2-requires_grad-1"),
        ("descriptor-selection", b"select(oq_rankn_descriptor_selected,oq_rankn_descriptor_i64,oq_truth_previous_accepted)",
         b"select(oq_rankn_descriptor_selected,oq_truth_previous_accepted,oq_rankn_descriptor_i64)", "fallback-3-dtype-4"),
        ("whole-byte", b"compare.eq(oq_byte_old_value,oq_byte_trial_value)",
         b"compare.eq(oq_byte_old_value,oq_byte_old_value)", "fallback-2-first-byte"),
        ("drop-original", b"_ = owner.drop(oq_preserve_trial)",
         b"_ = owner.drop(oq_preserve_old)", "preserve-2-3-bytes-128"),
        ("return-trial", b"ret(oq_preserve_old,oq_preserve_returned)",
         b"ret(oq_preserve_trial,oq_preserve_returned)", "preserve-2-3-bytes-128"),
        ("typed-select", b"oq_rankn_is147:bool = compare.eq(oq_readonly_query_record_opcode,oq_rankn_opcode)",
         b'oq_rankn_is147:u64 = const() {"value":1}', "preserve-2-bytes-128"),
    )
    by_name = {case["name"]: case for case in plan["cases"]}
    negatives = []
    for name, left, right, case_name in mutations:
        A.need(left != right and after.count(left) == 1, "one exact additional mutant site")
        mutated = after.replace(left, right)
        A.need(mutated.count(right) == 1 and mutated.replace(right, left) == after,
               "whole additional mutation inverse")
        blocks = model.classifier_blocks(builder.parse_source(mutated, unit=True))
        try:
            model.classifier_case(blocks, plan, by_name[case_name])
        except ValueError as error:
            message = str(error)
            allowed = (
                "actual source classifier selects the expected original return path and output byte count",
                "exact source-model ownership result",
                "exact typed HIA select condition",
            )
            A.need(message in allowed and
                   ((name == "typed-select") == (message == "exact typed HIA select condition")),
                   "rejection at the exact final semantic/ownership/select-type predicate")
            negatives.append(dict(name=name, status="PASS_EXPECTED_SOURCE_REFUSAL",
                case=by_name[case_name], before=left.decode("ascii"), after=right.decode("ascii"),
                complete_mutant=A.identity(mutated), error_type=type(error).__name__, error=message))
        else:
            raise ValueError("additional actual classifier mutation accepted: " + name)
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.owner147.source-controls.v1",
        status="PASS_COMPLETE_OWNER147_I64_QUERY_READ_SOURCE_ONLY",
        complete_original400=legacy, complete_original400_identity=A.identity(A.encode(legacy)),
        original400_populations_unchanged=True,
        source_model_functions_unchanged=False,
        selected_model_differs_from_fixed_lazy_only_by_typed_select=True,
        complete_model=OWNER147_FIXED["model"], complete_derivation=OWNER147_FIXED["derivation"],
        complete_before153=before_results, complete_after153=final_results,
        positive_count=19, refusal_count=134, additional_case_count=153,
        complete_mutation_refusals=negatives, mutation_count=11,
        complete_provider_closure=facts, provider_count=246,
        original_protocol147_provider_bodies_unchanged=True,
        all_nonselected147_and_original_failures_unchanged=True,
        whole_native_entry_executes_before_classification=True,
        original_20million_instruction_limit_unchanged=True,
        original183_and_new52_native_populations_unchanged=True,
        actual_CPython_source_execution=True, actual_HIA=False, actual_Torch=False,
        native_qualification=False, fixtures_are_not_native_Owner_observations=True)
