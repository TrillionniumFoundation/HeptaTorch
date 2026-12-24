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
                          "versioned_equivalent_readonly_source_model")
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
