"""Exact a0eb explicit-retained public trajectory on each admitted native image.

The supplied run object transports requests and returns complete actual Owner
snapshots. This module never evaluates HIA or injects an expected Owner.
"""
import hashlib
import json
import struct
import os
from pathlib import Path
import stat

FIXTURE = {"bytes":253274,"sha256":"2025d1fea889dc08ada30f25c8a6d3427c4690a451def800f7ce562a956f28b5"}
CASE_COUNT = 1
SOURCE = {"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    need(type(raw) is bytes, "whole immutable bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load_bytes(raw):
    need(identity(raw) == FIXTURE, "entire fixed retained literal fixture and independent three-cycle references")
    value = json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))
    need(value["schema"] == "heptatorch3424.explicit-retain-native-fixtures.v1"
         and value["qualification"] == "HOLD" and len(value["cases"]) == CASE_COUNT,
         "one exact runnable original retained case")
    need(len({item["recipe"]["name"] for item in value["cases"]}) == CASE_COUNT, "one original retained case name")
    return value


def load():
    path = Path(__file__).resolve().with_name("fixtures.json")
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    stamp = lambda value: tuple(getattr(value, key) for key in fields)
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path, "canonical ordinary fixture")
    with path.open("rb") as stream:
        need(stamp(os.fstat(stream.fileno())) == stamp(before), "same opened fixture file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(stamp(before) == stamp(after) == stamp(path.lstat()) and len(raw) == before.st_size,
         "every fixture byte read from one stable physical file")
    return load_bytes(raw)


def projection(capture):
    return {key: capture[key] for key in ("dtype", "shape", "strides", "offset_bytes", "physical_hex", "logical_hex")} | {
        "storage": capture["complete_descriptor_words"][27],
        "version_handle": capture["complete_descriptor_words"][28],
        "version": capture["complete_Version_row"][2]}



def execute(run, item):
    recipe, reference, planned = item["recipe"], item["reference"], item["plan"]
    expected_cycles = item["expected_gradient_cycles"]
    need(recipe["dtype"] == 0 and recipe["initial_slots"] == 64 and recipe["initial_pool"] == 131072
         and recipe["active_nonleaf_retains_grad_without_enable_expected"] == 0
         and recipe["explicit_nonleaf_retain"] is True
         and recipe["expected_backward_retention"] == [1, 1, 0]
         and recipe["clear_leaf_bindings_after_first"] is True
         and recipe["clear_all_bindings_after_second"] is True
         and recipe["retained_second_cycle"] is True and recipe["freeing_third_cycle"] is True
         and not any(recipe.get(key) for key in ("forward_refusal", "pre_backward_mutation", "backward_expected_error")),
         "entire original runnable explicit-retain fixture profile")
    need(run.memory.SOURCE == SOURCE and planned["index"] == 0
         and recipe["name"] == planned["name"] and len(expected_cycles) == 3,
         "exact a0eb source and immutable runnable retained case0")
    wire = run.wire
    tokens, live, phases, observations = {}, [], [], []
    handles_by_role, retention_flags, growth = {}, {}, []
    current = run.owner("initialize:committed")
    need(set(current) == {"pointer", "length", "bytes", "live"} and current["live"] == 1
         and current["length"] == len(current["bytes"]) and current["pointer"] > 0,
         "complete original actual initialized Owner record")
    initial = identity(current["bytes"])
    need(initial == run.memory.INITIAL, "full actual original public empty initialization")
    initial_layout = run.memory.Memory(current["bytes"])
    need(initial_layout.slots == 64 and initial_layout.pool == 131072, "original native capacities")
    initial_empty = initial_layout.empty()

    def resolve_label(label):
        for role, token in handles_by_role.items():
            label = label.replace("$" + "{" + role + "}", str(token))
        need(("$" + "{") not in label, "all dynamic label roles are actually published handles")
        return label

    def captured(token):
        return run.memory.Memory(current["bytes"]).retained_capture(
            token, retention_flags.get(str(token), 0))

    def resolve_word(word):
        if type(word) is int:
            need(0 <= word < 1 << 64, "entire planned u64 word")
            return word
        need(type(word) is dict and len(word) == 1, "one exact symbolic public word")
        if "handle" in word:
            need(word["handle"] in handles_by_role, "previously actually created public token")
            return handles_by_role[word["handle"]]
        if "payload_hex" in word:
            return wire.Payload(bytes.fromhex(word["payload_hex"]))
        need("query" in word and word["query"] in handles_by_role, "original retained query selector")
        value = captured(handles_by_role[word["query"]])["complete"]
        need(value["dtype"] == 0 and 0 <= value["rank"] <= 64
             and len(value["complete_descriptor_words"]) == 84,
             "entire fixed original retained query domain")
        return 202 if value["requires_grad"] == "1" or int(value["complete_descriptor_words"][50]) > 1 else 147

    def call(words, label, expected=0, readonly=False):
        nonlocal current
        need(1 <= len(words) <= 8 and len(phases) < len(planned["complete_noninitial_event_templates"]),
             "one complete planned original public frame")
        event = planned["complete_noninitial_event_templates"][len(phases)]
        need(event["ordinal"] == len(phases) and resolve_label(event["label"]) == label
             and event["expected_status"] == expected and event["readonly"] is readonly,
             "entire exact ordered original event/status/read-only contract")
        request = wire.packet([tuple(words)])
        expected_request = wire.packet([tuple(resolve_word(word) for word in event["complete_words"])])
        need(request == expected_request, "entire physical request equals all eight original planned words and payload")
        before = current
        before_layout = run.memory.Memory(before["bytes"])
        replies = run.call([tuple(words)], label, expected)
        current = run.owner(label + ":committed")
        need(set(current) == {"pointer", "length", "bytes", "live"}
             and current["live"] == 1 and current["pointer"] > 0
             and current["length"] == len(current["bytes"]), "complete actual committed Owner after every public frame")
        if expected:
            need(current == before and not replies, "whole native refused Owner/pointer/live unchanged and no partial reply")
        if readonly:
            need(current["bytes"] == before["bytes"], "entire Owner bytes unchanged by original read-only operation")
        after_layout = run.memory.Memory(current["bytes"])
        transition = dict(before_slots=before_layout.slots, before_pool=before_layout.pool,
                          after_slots=after_layout.slots, after_pool=after_layout.pool,
                          before_length=before["length"], after_length=current["length"])
        if (before_layout.slots, before_layout.pool) != (after_layout.slots, after_layout.pool):
            growth.append(dict(label=label, frame=len(phases) + 1, **transition))
        phases.append(dict(label=label, opcode=int(words[0]), expected_status=expected,
                   request=identity(request), complete_request_hex=request.hex(),
                   before=identity(before["bytes"]), after=identity(current["bytes"]),
                   replies=[dict(opcode=r["opcode"], value=str(r["value"]), payload_hex=r["payload"].hex())
                            for r in replies], complete_Owner_unchanged=current["bytes"] == before["bytes"],
                   actual_Owner_transition=transition))
        return replies

    def one(replies):
        need(len(replies) == 1, "one full original successful public response")
        return replies[0]

    def create(name, row):
        geometry_words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
                          *row["shape"], *row["strides"]]
        geometry = struct.pack("<" + "Q" * len(geometry_words), *geometry_words)
        physical = bytes.fromhex(row["physical_hex"])
        reply = one(call([147, 1, 1, wire.Payload(geometry), len(geometry),
                          wire.Payload(physical), len(physical), 0], "create:" + name))
        token = reply["value"]
        need(type(token) is int and 0 < token < 1 << 64 and name not in tokens,
             "actual unique created-role public token")
        tokens[name] = token
        handles_by_role[name] = token
        live.append(token)
        if row["requires"]:
            need(one(call([202, 1, 1, token], "enable-required:" + name))["value"] == token,
                 "actual requires-grad enable preserves actual created handle")
        return token

    def audit(label):
        need(one(call([53], label))["value"] == 1, "complete original public53 Owner audit")

    def add_observation(token, label, kind, result):
        index = len(observations)
        need(index < len(planned["complete_tensor_observation_templates"]), "all original observation slots")
        plan = planned["complete_tensor_observation_templates"][index]
        value = result["complete"]
        need(plan["ordinal"] == index and resolve_label(plan["label"]) == label
             and plan["kind"] == kind and handles_by_role[plan["role"]] == token
             and value["retained_enabled"] == plan["expected_retained"],
             "whole exact original observation order, role and retained flag")
        observations.append(dict(label=label, template_label=plan["label"], state=identity(current["bytes"]), tensor=value,
                                 comparison=result["comparison"], source_observation_kind=kind,
                                 actual_retained_enabled=value["retained_enabled"]))
        return value

    def tensor(token, label, expected=None):
        before = identity(current["bytes"])
        result = captured(token)
        value = result["complete"]
        opcode = 202 if value["requires_grad"] == "1" or int(value["complete_descriptor_words"][50]) > 1 else 147
        query = one(call([opcode, 1, 2, token], label + ":query", readonly=True))
        reading = one(call([opcode, 1, 3, token], label + ":read", readonly=True))
        expected_query = struct.pack("<" + "Q" * len(value["complete_expected_public_query"]),
                                     *map(int, value["complete_expected_public_query"]))
        need(query["payload"] == expected_query and reading["payload"].hex() == value["logical_hex"]
             and identity(current["bytes"]) == before,
             "complete actual public query/read equals every decoded field and strided byte without Owner writes")
        if expected is not None:
            need(value["dtype"] == recipe["dtype"] and value["shape"] == expected["shape"]
                 and value["logical_hex"] == expected["logical_hex"], "all independent exact finite bits: " + label)
        return add_observation(token, label, "public", result)

    def direct(token, label):
        before = identity(current["bytes"])
        result = captured(token)
        need(identity(current["bytes"]) == before, "complete retained memory capture is read-only")
        return add_observation(token, label, "direct", result)

    audit("initial-complete-Owner-audit")
    original_inputs = {}
    for name, row in recipe["inputs"].items():
        token = create(name, row)
        got = tensor(token, "input:" + name)
        need(got["requires_grad"] == str(row["requires"]) and got["shape"] == row["shape"]
             and got["strides"] == row["strides"] and got["offset_bytes"] == str(row["offset"] * got["width"])
             and got["physical_hex"] == row["physical_hex"], "whole literal input geometry and physical bytes")
        original_inputs[name] = got
    seed = create("seed", recipe["seed"])
    seed_before = tensor(seed, "seed-before", reference["seed"])
    for operation in recipe["operations"]:
        token = one(call([32, tokens[operation["a"]], tokens[operation["b"]]],
                         "forward:" + operation["name"]))["value"]
        need(type(token) is int and 0 < token < 1 << 64, "actual original public matmul handle")
        tokens[operation["name"]] = token
        handles_by_role[operation["name"]] = token
        live.append(token)
        got = tensor(token, "forward-result:" + operation["name"], reference["forward"][operation["name"]])
        need(got["requires_grad"] == "1", "entire retained graph result requires grad")
        audit("Owner-after-forward:" + operation["name"])
    nonleaves = recipe["retain_nonleaf_names"]
    leaves = [name for name, row in recipe["inputs"].items() if row["requires"]]
    targets = leaves + nonleaves
    need(nonleaves == [op["name"] for op in recipe["operations"]]
         and len(targets) == len(set(targets))
         and all(list(cycle) == targets for cycle in expected_cycles), "all six exact retained targets and three cycle references")
    root = tokens[recipe["operations"][-1]["name"]]
    cycles, held, duplicate_holds, held_checks = [], [], [], []
    saved_snapshots, storage_version_checks, binding_checks, binding_clears = [], [], [], []
    retention_default, retention_enabled = [], []

    def saved_boundary(phase):
        need(phase in ("first.before", "first.after", "second.after", "third.after"), "fixed Saved lifecycle boundary")
        rows = []
        for name in nonleaves:
            value = direct(tokens[name], "Saved-" + phase + ":" + name)
            words = value["complete_descriptor_words"]
            need(value["retained_enabled"] == 1, "retained flag survives every backward boundary")
            if phase == "third.after":
                need(words[35] == words[36] == "0" and words[41] == "1",
                     "freeing third backward releases both original Saved tokens and marks freed")
            else:
                need(int(words[35]) > 0 and int(words[36]) > 0 and words[41] == "0",
                     "both actual Saved identities live through retained backwards")
                if phase != "first.before":
                    first = next(row for row in saved_snapshots[0]["complete_targets"] if row["name"] == name)
                    need(words[35:37] == first["tensor"]["complete_descriptor_words"][35:37],
                         "both original Saved identities retained exactly")
            rows.append(dict(name=name, handle=str(tokens[name]), observation_index=len(observations) - 1, tensor=value))
        saved_snapshots.append(dict(phase=phase, state=identity(current["bytes"]), complete_targets=rows))

    def binding(name, gradient, label):
        value = direct(tokens[name], label + ":target:" + name)
        words = value["complete_descriptor_words"]
        if gradient is None:
            need(words[45] == words[48] == words[49] == "0", "all empty binding words: " + name)
        else:
            need(words[45] == "1" and words[48] == gradient["node"]
                 and words[49] == gradient["complete_descriptor_words"][40]
                 and int(gradient["complete_descriptor_words"][50]) >= 1,
                 "full target binding node/incarnation/private-owner relation")
        binding_checks.append(dict(label=label, name=name, state=identity(current["bytes"]),
            target_handle=str(tokens[name]), target_observation_index=len(observations) - 1,
            gradient_handle=None if gradient is None else gradient["handle"],
            gradient_node=None if gradient is None else gradient["node"],
            gradient_uid=None if gradient is None else gradient["complete_descriptor_words"][40]))

    def public_count(value):
        return run.memory.Memory(current["bytes"]).retained_public_count(int(value["complete_descriptor_words"][25]))

    def publish(cycle):
        result = {}
        for name in targets:
            token = one(call([91, tokens[name]], "cycle" + str(cycle) + "-get-gradient:" + name))["value"]
            need(type(token) is int and 0 < token < 1 << 64 and all(old["handle"] != token for old in held),
                 "new binding cannot recycle any actually held gradient")
            live.append(token)
            role = "cycle" + str(cycle) + "-gradient:" + name
            handles_by_role[role] = token
            value = tensor(token, role, expected_cycles[cycle - 1][name])
            need(value["requires_grad"] == "0" and value["retained_enabled"] == 0,
                 "published gradient has no history or retained flag")
            for previous in (old for old in held if old["name"] == name):
                need(value["complete_descriptor_words"][27] != previous["tensor"]["complete_descriptor_words"][27]
                     and value["complete_descriptor_words"][28] != previous["tensor"]["complete_descriptor_words"][28],
                     "new gradient has different Storage and Version from every held prior round")
                storage_version_checks.append(dict(name=name, previous_cycle=previous["cycle"], cycle=cycle,
                    previous_observation_index=previous["observation_index"], current_observation_index=len(observations) - 1,
                    previous_storage=previous["tensor"]["complete_descriptor_words"][27],
                    current_storage=value["complete_descriptor_words"][27],
                    previous_version=previous["tensor"]["complete_descriptor_words"][28],
                    current_version=value["complete_descriptor_words"][28], both_distinct=True))
            row = dict(cycle=cycle, name=name, handle=token, observation_index=len(observations) - 1, tensor=value)
            held.append(row)
            result[name] = value
            binding(name, value, "cycle" + str(cycle) + "-binding")
            if cycle == 1 and name == recipe["duplicate_public_gradient_target"]:
                before_count = public_count(value)
                duplicate = one(call([91, tokens[name]], "cycle1-duplicate-public-gradient:" + name))["value"]
                need(duplicate == token, "duplicate getter acquires the same actual public gradient")
                live.append(duplicate)
                after = direct(token, "cycle1-duplicate-public-owner:" + name)
                need(before_count > 0 and public_count(after) == before_count + 1
                     and projection(value) == projection(after),
                     "one canonical public reference acquired without changing any values/Storage/Version")
                duplicate_holds.append(dict(cycle=cycle, name=name, handle=str(token),
                    first_observation_index=row["observation_index"], after_observation_index=len(observations) - 1,
                    public_references_added=1))
        return result

    def check_held(label):
        for old in held:
            value = tensor(old["handle"], label + ":cycle" + str(old["cycle"]) + ":" + old["name"],
                           expected_cycles[old["cycle"] - 1][old["name"]])
            need(projection(old["tensor"]) == projection(value), "every held byte/geometry/Storage/Version remains unchanged")
            held_checks.append(dict(label=label, cycle=old["cycle"], name=old["name"], handle=str(old["handle"]),
                original_observation_index=old["observation_index"], current_observation_index=len(observations) - 1,
                all_value_geometry_and_version_fields_equal=True))

    def clear(names, label):
        for name in names:
            need(one(call([92, tokens[name], 0], label + ":clear:" + name))["value"] == 1, "clear returns1")
            need(one(call([91, tokens[name]], label + ":query-empty:" + name))["value"] == 0, "cleared binding is empty")
            binding(name, None, label)
            if name in nonleaves:
                need(one(call([94, tokens[name]], label + ":retain-still-enabled:" + name, readonly=True))["value"] == 1,
                     "clearing a binding preserves the explicit retained flag")
            binding_clears.append(dict(label=label, name=name,
                clear_history_index=next(i for i, row in enumerate(phases) if row["label"] == label + ":clear:" + name),
                state=identity(current["bytes"])))
        audit(label + ":complete-Owner-audit")

    for name in nonleaves:
        token = tokens[name]
        need(one(call([94, token], "retain-default:" + name, readonly=True))["value"] == 0, "original default retained flag0")
        retention_default.append(dict(name=name, history_index=len(phases) - 1, status="0", value="0",
                                      before=phases[-1]["before"], after=phases[-1]["after"]))
        need(one(call([91, token], "retain-initial-gradient-empty:" + name))["value"] == 0, "initial nonleaf binding empty")
        binding(name, None, "retain-before-enable")
        need(one(call([93, token], "retain-enable:" + name))["value"] == 1, "explicit nonleaf retained setter succeeds")
        retention_flags[str(token)] = 1
        value = direct(token, "retain-enabled-descriptor:" + name)
        need(value["retained_enabled"] == 1
             and one(call([94, token], "retain-enabled-query:" + name, readonly=True))["value"] == 1,
             "complete actual Tensor row and public query both enabled")
        need(one(call([93, token], "retain-enable-again:" + name, readonly=True))["value"] == 1,
             "repeat explicit retained setter preserves whole Owner")
        retention_enabled.append(dict(name=name, handle=str(token), first_status="0", first_value="1",
                                      repeated_status="0", repeated_value="1", repeat_whole_Owner_unchanged=True))
    audit("retention-enabled-complete-Owner-audit")
    need(recipe["wrong_seed_expected_error"] == 2, "fixed original wrong seed error")
    wrong = create("wrong-seed", recipe["wrong_seed"])
    call([57, root, wrong, 1], "wrong-seed-atomic-refusal", 2)
    wrong_seed = dict(status="2", whole_rollback=phases[-1]["complete_Owner_unchanged"])
    for name in targets:
        need(one(call([91, tokens[name]], "wrong-seed-empty-gradient:" + name))["value"] == 0, "wrong seed commits no gradient")
        binding(name, None, "wrong-seed-empty")
    saved_boundary("first.before")
    need(one(call([57, root, seed, 1], "backward-first-retained"))["value"] == 1, "first retained backward succeeds")
    saved_boundary("first.after")
    first = publish(1)
    cycles.append(dict(cycle=1, retain_graph=1, backward_status="0", gradients=first))
    audit("cycle1-complete-Owner-audit")
    clear(leaves, "after-cycle1-leaves-only")
    check_held("held-after-cycle1-leaf-clear")
    for name in nonleaves:
        binding(name, first[name], "after-cycle1-nonleaf-binding-retained")
    need(one(call([57, root, seed, 1], "backward-second-retained"))["value"] == 1, "second retained backward succeeds")
    saved_boundary("second.after")
    second = publish(2)
    cycles.append(dict(cycle=2, retain_graph=1, backward_status="0", gradients=second, leaf_scale=1, nonleaf_scale=2))
    audit("cycle2-complete-Owner-audit")
    check_held("held-after-cycle2")
    clear(targets, "after-cycle2-all-bindings")
    check_held("held-after-cycle2-all-clear")
    need(one(call([57, root, seed, 0], "backward-third-freeing"))["value"] == 1, "third freeing backward succeeds")
    saved_boundary("third.after")
    third = publish(3)
    cycles.append(dict(cycle=3, retain_graph=0, backward_status="0", gradients=third, leaf_scale=1, nonleaf_scale=1))
    audit("cycle3-complete-Owner-audit")
    check_held("held-after-cycle3")
    call([57, root, seed, 0], "after-freed-ordinary57", 7)
    freed = dict(status="7", whole_rollback=phases[-1]["complete_Owner_unchanged"])
    cycles[2].update(freed_graph_status="7", freed_graph_complete_Owner_unchanged=True)
    clear(targets, "after-cycle3-final-bindings")
    check_held("held-after-final-clear")
    need(projection(tensor(seed, "seed-after-all-graph-actions", reference["seed"])) == projection(seed_before),
         "seed entire values/geometry/Version preserved")
    for name, before in original_inputs.items():
        need(projection(tensor(tokens[name], "input-final-before-release:" + name)) == projection(before),
             "all actual original input values/geometry/Storage/Version preserved")

    releases = []
    for token in list(reversed(live)):
        before_count = live.count(token)
        need(before_count > 0 and public_count(captured(token)["complete"]) == before_count,
             "canonical public count equals all actually acquired unreleased references")
        call([202, 1, 4, token], "release-public:" + str(token) + ":reference:" + str(before_count))
        live.pop(len(live) - 1 - live[::-1].index(token))
        remaining = live.count(token)
        if remaining:
            original = next(old for old in held if old["handle"] == token)
            value = tensor(token, "remaining-held-public-reference:" + str(token) + ":" + str(remaining),
                           expected_cycles[original["cycle"] - 1][original["name"]])
            need(projection(value) == projection(original["tensor"]) and public_count(value) == remaining,
                 "duplicate actual held reference survives and exact decoded public count remains")
        else:
            call([147, 1, 2, token], "released-public-handle-refusal:" + str(token), 1)
        releases.append(dict(handle=str(token), before_references=before_count, remaining_references=remaining,
                             release_status="0", stale_public_query_expected=remaining == 0))
    need(not live, "every acquired public reference released")
    audit("final-complete-Owner-audit")
    final_empty = run.memory.Memory(current["bytes"]).empty()
    refusals = sum(row["expected_status"] != 0 for row in phases)
    need(len(phases) == planned["public_commands"] == 349 and len(observations) == planned["tensors"] == 157
         and refusals == planned["refusals"] == 28 and len(releases) == 27
         and len({row["handle"] for row in releases}) == 26, "complete original finite schedule, no dropped frames or observations")
    return dict(schema="heptatorch3424.explicit-retain-native-trajectory.v1",
        name=recipe["name"], recipe=recipe, reference=reference, source=run.memory.SOURCE,
        original_initial=initial, complete_initial_empty_Owner=initial_empty,
        complete_frames=phases, observations=observations, public_frames=1 + len(phases),
        nonempty_public_frames=len(phases), owner_observations=1 + len(phases) + 2 * refusals,
        rollback_frames=refusals, forward_completed=True, actual_forward_refusals=[],
        nonleaf_retention_default_queries=retention_default, nonleaf_retention_enable_records=retention_enabled,
        complete_graph_Saved_lifecycle=saved_snapshots, complete_gradient_storage_version_checks=storage_version_checks,
        complete_binding_checks=binding_checks, complete_binding_clears=binding_clears,
        complete_held_gradient_checks=held_checks, complete_held_gradients=held,
        complete_duplicate_public_holds=duplicate_holds, expected_gradient_cycles=expected_cycles,
        public_reference_release_records=releases, wrong_seed_refusal=wrong_seed, freed_graph_refusal=freed,
        actual_Version_mutation=None, cycles=cycles, complete_final_empty_Owner=final_empty,
        final=identity(current["bytes"]), complete_actual_capacity_transitions=growth,
        actual_committed_capacity_transition_count=len(growth), internal_native_growth_attempt_count=None,
        source_VM_growth_count_not_used_as_native_gate=True,
        whole_actual_Owner_bytes_retained_by_original_CAS=True, expected_Owner_bytes_injected=False,
        source_growth_trials_sent_as_native_requests=False, actual_Torch_executed=False,
        runtime_qualified=False, qualification="HOLD")
