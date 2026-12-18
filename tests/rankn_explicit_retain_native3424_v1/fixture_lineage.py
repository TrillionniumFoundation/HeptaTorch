"""Complete original explicit-retain fixture and event lineage, without executing HIA/native/Torch."""
import copy
import hashlib
import json


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "whole immutable lineage bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def verify(fixture_raw, fixture, provenance, plan, source):
    need(fixture["schema"] == "heptatorch3424.explicit-retain-native-fixtures.v1"
         and fixture["source"] == provenance["source"] == source["source"]
         and fixture["qualification"] == "HOLD"
         and fixture["runnable_fixture_indices"] == source["runnable_fixture_indices"] == [0]
         and fixture["defined_original_fixture_indices"] == source["defined_fixture_indices"] == [0, 1],
         "whole exact original runnable versus blocked retained profile")
    need(fixture["original_input"] == provenance["original_retained_input"]
         and len(fixture["cases"]) == 1
         and fixture["excluded_original_fixture"]["index"] == 1
         and fixture["excluded_original_fixture"]["case"] == source["complete_fixtures"]["cases"][1]["case"],
         "all original inputs and blocked rank2 case remain explicit")
    item, original = fixture["cases"][0], source["complete_fixtures"]["cases"][0]
    need(item["recipe"] == original["case"] and item["reference"] == original["reference"]
         and item["expected_gradient_cycles"] == original["expected_gradient_cycles"]
         and item["original_fixture_identity"] == original["fixture_identity"] == identity(canonical(item["recipe"]))
         and item["original_reference_identity"] == original["reference_identity"] == identity(canonical(item["reference"])),
         "every actual original case/reference/three-cycle bit expectation unchanged")
    current = copy.deepcopy(original["complete_parent_case"])
    for edit in original["complete_field_derivation"]:
        need((edit["key"] in current) is edit["before_present"]
             and (current.get(edit["key"]) if edit["before_present"] else None) == edit["before"],
             "every original complete fixture field context")
        current[edit["key"]] = copy.deepcopy(edit["after"])
    need(current == item["recipe"], "complete original retained fixture forward construction")
    reverse = copy.deepcopy(current)
    for edit in reversed(original["complete_field_derivation"]):
        need(reverse[edit["key"]] == edit["after"], "whole original fixture inverse context")
        if edit["before_present"]:
            reverse[edit["key"]] = copy.deepcopy(edit["before"])
        else:
            del reverse[edit["key"]]
    need(reverse == original["complete_parent_case"], "complete independent original fixture inverse")
    for key in ("inputs", "operations", "seed", "wrong_seed"):
        need(item["recipe"][key] == original["complete_parent_case"][key],
             "all tensor literal data/geometry/operations/seed unchanged")
    planned = plan.plan_current(item["recipe"], 0)
    need(planned == item["plan"], "entire frozen349 event157 observation plan")
    events = planned["complete_noninitial_event_templates"]
    observations = planned["complete_tensor_observation_templates"]
    need([e["ordinal"] for e in events] == list(range(349))
         and [e["ordinal"] for e in observations] == list(range(157))
         and all(len(e["complete_words"]) == 8 for e in events)
         and sum(e["expected_status"] != 0 for e in events) == 28
         and sum(e["kind"] == "public" for e in observations) == 96
         and sum(e["kind"] == "direct" for e in observations) == 61,
         "all original physical word templates, refusals and both observation kinds")
    release = planned["complete_public_release_templates"]
    need(len(release) == 27 and len({e["role"] for e in release}) == 26
         and sum(e["remaining_references"] > 0 for e in release) == 1
         and planned["public_frames"] == 350 and planned["public_commands"] == 349
         and planned["owner_observations"] == 406 and planned["refusals"] == 28
         and planned["tensors"] == 157, "complete actual-reference lifetime plan, not execution")
    need(source["static_success_trace_expectation"]["public_frames"] == 349
         and source["static_success_trace_expectation"]["tensor_observations"] == 157
         and planned["native_growth_retry_count_not_assumed"] is True,
         "original source census and no transfer of VM internal retry counts")
    return dict(complete_static_plans=[planned],
                per_cold=dict(public_frames=350, public_commands=349, refusals=28, owner_observations=406, tensors=157),
                planned_semantic_reference_exceptions=2, planned_wire_reference_refusals=0,
                complete_fixture_identity=identity(fixture_raw),
                original_fixture_forward_and_inverse=True, all_original_literal_numeric_inputs_unchanged=True,
                current_python_source_only=True, native_executed=False, Torch_executed=False, qualification="HOLD")


SOURCE = {"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result




SOURCE_INPUT = {"bytes": 2426731, "sha256": "2073cd17666aded5ab9a981db0c2b46a5004d7734a07868bd455338d174a3b67"}


def source_input(raw):
    need(identity(raw) == SOURCE_INPUT, "entire fixed original retained execution input203392")
    value = json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))
    need(value["source"] == SOURCE and value["runnable_fixture_indices"] == [0]
         and value["defined_fixture_indices"] == [0, 1], "exact source and unchanged runnable/blocked domains")
    for name, pin in value["fixed_code_identities"].items():
        need(identity(value[name].encode("ascii")) == pin, "each complete original retained helper source")
    need(len(value["complete_public_count_original_functions"]) == 9,
         "all nine original canonical-public-count contract bodies")
    return value


def validate_retained_protocol_source(source, evidence_raw):
    import re
    need(identity(source) == SOURCE, "entire actual current a0eb native core")
    evidence = source_input(evidence_raw)
    result = {}
    for row in evidence["complete_public_count_original_functions"]:
        body = row["body"].encode("ascii")
        matches = list(re.finditer(rb"^fn " + re.escape(row["name"].encode("ascii")) + rb"\(.*?^end\n",
                                   source, re.M | re.S))
        need(len(matches) == 1 and matches[0].group() == body and matches[0].start() == row["offset"]
             and identity(body) == row["identity"], "whole actual original public-count body and physical source offset")
        result[row["name"]] = dict(offset=row["offset"], identity=row["identity"],
                                   complete_source=row["body"], complete_callees=row["callees"])
    need(len(result) == 9, "no duplicate original public-count source names")
    return result


def retained_codec_controls(memory_type):
    instance = memory_type.__new__(memory_type)
    accepted, unowned, rejected = [], [], []
    for word, expected in ((1, 1), (4294967298, 2), (4294967299, 3), (8589934591, 4294967295)):
        need(instance.retained_public_count(word) == expected, "exact original public-count positive")
        accepted.append(dict(word=str(word), decoded=str(expected)))
    for word in (0, 2, 3, 4294967296, 4294967297, 8589934592, 18446744073709551615):
        need(instance.retained_public_count(word) == 0, "invalid public ownership encoding is never selected")
        unowned.append(str(word))
    for word in (True, False, -1, 18446744073709551616, "1", 1.0):
        try:
            instance.retained_public_count(word)
        except (AssertionError, ValueError):
            rejected.append(dict(kind=type(word).__name__, value=repr(word)))
        else:
            raise AssertionError("invalid public-count type/range admitted")
    flags = []
    for flag in (True, False, -1, 2, "1", 1.0):
        try:
            instance.retained_capture(0, flag)
        except (AssertionError, ValueError) as error:
            need(str(error) == "one exact expected retained flag from actual public93 success",
                 "invalid retained flag rejected before any Owner access")
            flags.append(dict(kind=type(flag).__name__, value=repr(flag)))
        else:
            raise AssertionError("invalid retained flag admitted")
    return dict(accepted=accepted, unowned=unowned, rejected_types_or_ranges=rejected,
                rejected_retained_flags=flags, complete_Owner_controls_run=False,
                scope="Pure canonical-count and retained-flag input admission only; no synthetic Owner or native result.",
                native_executed=False, HIA_VM_executed=False)
