"""Original17 nonretaining matmul public trajectories on the admitted native image.

The supplied run object transports requests and returns complete actual Owner
snapshots. This module never evaluates HIA or injects an expected Owner.
"""
import hashlib
import json
import struct
import os
from pathlib import Path
import stat

FIXTURE = {"bytes":376083,"sha256":"f655e3f7b2f61e874ad32330e0b712fe392d9de202938c886ca0e8a6b7ae8f50"}
CASE_COUNT = 17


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
    need(identity(raw) == FIXTURE, "entire fixed17 literal fixtures and independent references")
    value = json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))
    need(value["schema"] == "heptatorch.rankn-double-matmul17.native-fixtures.v1"
         and value["qualification"] == "HOLD" and len(value["cases"]) == CASE_COUNT,
         "all seventeen exact original cases")
    need(len({item["recipe"]["name"] for item in value["cases"]}) == CASE_COUNT, "all unique original case names")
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
    recipe, reference = item["recipe"], item["reference"]
    need(recipe["initial_slots"] == 64 and recipe["initial_pool"] == 131072
         and recipe["active_nonleaf_retains_grad_without_enable_expected"] == 0
         and recipe["backward_opcode"] == 57 and recipe["dtype"] in (0, 4),
         "entire original finite no-retain profile")
    need(run.memory.SOURCE == {"bytes": 11128797, "sha256": "01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},
         "this new application targets exact3394 only")
    wire = run.wire
    tokens, live, phases, observations, forward_refusals = {}, [], [], [], []
    handles_by_role = {}
    current = run.owner("initialize:committed")
    need(set(current) == {"pointer", "length", "bytes", "live"} and current["live"] == 1
         and current["length"] == len(current["bytes"]) and current["pointer"] > 0,
         "complete initial actual Owner record")
    initial = identity(current["bytes"])
    need(initial == run.memory.INITIAL, "actual original empty public initialization whole bytes")
    initial_layout = run.memory.Memory(current["bytes"])
    need(initial_layout.slots == 64 and initial_layout.pool == 131072, "original initial native capacities")
    initial_empty = initial_layout.empty()

    def call(words, label, expected=0, readonly=False):
        nonlocal current
        need(1 <= len(words) <= 8, "complete bounded original command width")
        before = current
        request = wire.packet([tuple(words)])
        replies = run.call([tuple(words)], label, expected)
        current = run.owner(label + ":committed")
        need(set(current) == {"pointer", "length", "bytes", "live"}
             and current["live"] == 1 and current["pointer"] > 0
             and current["length"] == len(current["bytes"]),
             "whole actual committed Owner after every public frame")
        if expected:
            need(current == before and not replies, "entire native refusal preserves Owner/pointer/live")
        if readonly:
            need(current["bytes"] == before["bytes"], "all committed Owner bytes unchanged by read-only public operation")
        row = dict(label=label, opcode=int(words[0]), expected_status=expected, request=identity(request),
                   before=identity(before["bytes"]), after=identity(current["bytes"]),
                   replies=[dict(opcode=r["opcode"], value=str(r["value"]), payload_hex=r["payload"].hex())
                            for r in replies], complete_Owner_unchanged=current["bytes"] == before["bytes"])
        phases.append(row)
        return replies

    def one(replies):
        need(len(replies) == 1, "one complete original successful public response")
        return replies[0]

    def create(name, row):
        rank = len(row["shape"])
        words = [row["dtype"], rank, row["offset"], row["storage_elements"], *row["shape"], *row["strides"]]
        geometry = struct.pack("<" + "Q" * len(words), *words)
        physical = bytes.fromhex(row["physical_hex"])
        response = one(call([147, 1, 1, wire.Payload(geometry), len(geometry),
                             wire.Payload(physical), len(physical), 0], "create:" + name))
        token = response["value"]
        need(type(token) is int and 0 < token < 1 << 64, "actual created public token")
        tokens[name] = token
        handles_by_role[name] = token
        live.append(token)
        if row["requires"]:
            need(one(call([202, 1, 1, token], "enable-required:" + name))["value"] == token,
                 "actual requires-grad enabling preserves public token")
        return token

    def audit(label):
        need(one(call([53], label))["value"] == 1, "complete original public53 Owner audit")

    def tensor(token, label, expected=None):
        memory = run.memory.Memory(current["bytes"])
        captured = memory.capture(token)
        value = captured["complete"]
        private = int(value["complete_descriptor_words"][50])
        opcode = 202 if value["requires_grad"] == "1" or private > 1 or (value["dtype"] == 4 and private != 0) else 147
        query = one(call([opcode, 1, 2, token], label + ":query", readonly=True))
        reading = one(call([opcode, 1, 3, token], label + ":read", readonly=True))
        expected_query = struct.pack("<" + "Q" * len(value["complete_expected_public_query"]),
                                     *map(int, value["complete_expected_public_query"]))
        need(query["payload"] == expected_query, "all public query words equal entire independent metadata decode")
        need(reading["payload"].hex() == value["logical_hex"], "entire public logical payload equals independent full gather")
        if expected is not None:
            need(value["dtype"] == recipe["dtype"] and value["shape"] == expected["shape"]
                 and value["logical_hex"] == expected["logical_hex"],
                 "all literal independent finite dtype/shape/value bits: " + label)
        observations.append(dict(label=label, state=identity(current["bytes"]),
                                 tensor=value, comparison=captured["comparison"]))
        return value

    audit("initial-complete-Owner-audit")
    inputs = {}
    for name, row in recipe["inputs"].items():
        token = create(name, row)
        got = tensor(token, "input:" + name)
        need(got["requires_grad"] == str(row["requires"]) and got["shape"] == row["shape"]
             and got["strides"] == row["strides"] and got["offset_bytes"] == str(row["offset"] * got["width"])
             and got["physical_hex"] == row["physical_hex"], "all original literal input storage and geometry")
        inputs[name] = got
    seed = create("seed", recipe["seed"])
    seed_before = tensor(seed, "seed-before", reference["seed"])
    completed = True
    root = None
    for operation in recipe["operations"]:
        expected = recipe.get("forward_refusal", {}).get("error", 0) if recipe.get("forward_refusal", {}).get("name") == operation["name"] else 0
        answer = call([32, tokens[operation["a"]], tokens[operation["b"]]], "forward:" + operation["name"], expected)
        if expected:
            completed = False
            forward_refusals.append(dict(operation=operation["name"], status=str(expected),
                                         whole_committed_state_unchanged=phases[-1]["complete_Owner_unchanged"]))
            break
        root = one(answer)["value"]
        need(root != 0, "actual complete public matmul result")
        tokens[operation["name"]] = root
        handles_by_role[operation["name"]] = root
        live.append(root)
        got = tensor(root, "forward-result:" + operation["name"], reference["forward"][operation["name"]])
        need(got["requires_grad"] == "1", "all admitted original graph results require grad")
        audit("Owner-after-forward:" + operation["name"])

    cycles, mutated, wrong_seed, retention_default = [], None, None, None
    if completed:
        root = tokens[recipe["operations"][-1]["name"]]
        result = one(call([94, root], "current-nonleaf-retention-remains-disabled", readonly=True))
        need(result["value"] == 0, "original public94 no-retain result; no setter93")
        retention_default = dict(status="0", value="0", whole_Owner_unchanged=True, enabled=False, setter93_called=False)
        if "wrong_seed" in recipe:
            wrong = create("wrong-seed", recipe["wrong_seed"])
            call([57, root, wrong, 1], "wrong-seed-atomic-refusal", recipe["wrong_seed_expected_error"])
            wrong_seed = dict(status=str(recipe["wrong_seed_expected_error"]), whole_rollback=phases[-1]["complete_Owner_unchanged"])
        if "pre_backward_mutation" in recipe:
            mutation = recipe["pre_backward_mutation"]
            token = tokens[mutation["input"]]
            before = tensor(token, "before-Saved-Version-mutation")
            packed = struct.pack("<f" if recipe["dtype"] == 0 else "<d", mutation["value"])
            word = int.from_bytes(packed, "little")
            call([201, 1, 1, token, word, mutation["no_grad"], 0, 0], "public-inplace-no-grad-fill")
            after = tensor(token, "after-Saved-Version-mutation")
            need(int(after["complete_Version_row"][2]) == int(before["complete_Version_row"][2]) + 1,
                 "actual public in-place Version increment exactly once")
            need(after["complete_descriptor_words"][27:29] == before["complete_descriptor_words"][27:29],
                 "actual in-place Storage and Version object identities preserved")
            mutated = dict(input=mutation["input"], before=before, after=after, fill_status="0")

        expected = recipe.get("backward_expected_error", 0)
        first = call([57, root, seed, 1], "backward-first-retained", expected)
        if expected == 0:
            need(one(first)["value"] == 1, "original ordinary57 first success")
            held, first_grads = {}, {}
            for name, row in recipe["inputs"].items():
                if not row["requires"]:
                    continue
                token = one(call([91, tokens[name]], "first-get-gradient:" + name))["value"]
                need(token != 0, "actual required leaf gradient published")
                live.append(token)
                held[name] = token
                handles_by_role["first-gradient:" + name] = token
                first_grads[name] = tensor(token, "first-gradient:" + name, reference["leaf_gradients"][name])
                need(first_grads[name]["requires_grad"] == "0", "gradient has no autograd history")
            audit("Owner-first-backward-all-gradients")
            for name, row in recipe["inputs"].items():
                if row["requires"]:
                    need(one(call([92, tokens[name], 0], "clear-first-binding:" + name))["value"] == 1,
                         "original first binding cleared")
            audit("Owner-first-clear-with-held-public-gradients")
            held_after_clear = {}
            for name, token in held.items():
                got = tensor(token, "held-first-after-clear:" + name, reference["leaf_gradients"][name])
                need(projection(got) == projection(first_grads[name]), "every held first-gradient value/geometry/Version preserved")
                held_after_clear[name] = got
            cycles.append(dict(retain_graph=1, backward_status="0", leaf_gradients=first_grads,
                               held_after_clear=held_after_clear))

            need(one(call([57, root, seed, 0], "backward-second-freeing"))["value"] == 1,
                 "original second freeing backward succeeds")
            second_grads = {}
            for name, row in recipe["inputs"].items():
                if not row["requires"]:
                    continue
                token = one(call([91, tokens[name]], "second-get-gradient:" + name))["value"]
                need(token != 0 and token != held[name], "held first gradient object never recycled")
                live.append(token)
                handles_by_role["second-gradient:" + name] = token
                second_grads[name] = tensor(token, "second-gradient:" + name, reference["leaf_gradients"][name])
            held_after_second = {}
            for name, token in held.items():
                got = tensor(token, "held-first-after-second:" + name, reference["leaf_gradients"][name])
                need(projection(got) == projection(first_grads[name]), "second cycle preserves whole held first gradient")
                held_after_second[name] = got
            for name, row in recipe["inputs"].items():
                if row["requires"]:
                    need(one(call([92, tokens[name], 0], "clear-second-binding:" + name))["value"] == 1,
                         "original second binding cleared")
            audit("Owner-second-clear")
            call([57, root, seed, 0], "after-freed-ordinary57", recipe["freed_backward_expected_error"])
            cycles.append(dict(retain_graph=0, backward_status="0", leaf_gradients=second_grads,
                               first_held_after_second=held_after_second,
                               freed_graph_status=str(recipe["freed_backward_expected_error"]),
                               freed_graph_complete_Owner_unchanged=phases[-1]["complete_Owner_unchanged"]))
        else:
            for name, row in recipe["inputs"].items():
                if row["requires"]:
                    need(one(call([91, tokens[name]], "refused-backward-zero-gradient:" + name))["value"] == 0,
                         "failed backward commits no leaf gradient")
            cycles.append(dict(expected_error=expected, observed_status=str(expected), whole_Owner_atomic_refusal=True))
    else:
        for name, row in recipe["inputs"].items():
            if row["requires"]:
                need(one(call([91, tokens[name]], "refused-forward-zero-gradient:" + name))["value"] == 0,
                     "refused forward commits no gradient")

    seed_after = tensor(seed, "seed-after-all-graph-actions", reference["seed"])
    need(projection(seed_before) == projection(seed_after), "entire seed values, geometry and Version unchanged")
    for name, before in inputs.items():
        after = tensor(tokens[name], "input-final-before-release:" + name)
        if recipe.get("pre_backward_mutation", {}).get("input") != name:
            need(projection(before) == projection(after), "every original input value/geometry/Version preserved")

    for token in list(reversed(live)):
        call([202, 1, 4, token], "release-public:" + str(token))
        live.pop(len(live) - 1 - live[::-1].index(token))
        call([147, 1, 2, token], "released-public-handle-refusal:" + str(token), 1)
    need(not live, "all actual public references released exactly")
    audit("final-complete-Owner-audit")
    final_empty = run.memory.Memory(current["bytes"]).empty()
    refusals = sum(row["expected_status"] != 0 for row in phases)
    plan = item["plan"]
    need(plan["name"] == recipe["name"] and len(phases) == plan["public_commands"]
         and 1 + len(phases) == plan["public_frames"] and refusals == plan["refusals"]
         and 1 + len(phases) + 2 * refusals == plan["owner_observations"],
         "complete frozen original17 path census, including initializer and every refusal")
    need([row["label"] for row in observations] == plan["complete_tensor_observation_labels"],
         "all original tensor observations, with no omitted read or derivative")
    expected_events = plan["complete_noninitial_event_templates"]
    need(len(expected_events) == len(phases), "all exact planned public events")
    for expected_event, actual in zip(expected_events, phases):
        label = expected_event["label"]
        for role, token in handles_by_role.items():
            label = label.replace("${" + role + "}", str(token))
        need("${" not in label and actual["label"] == label
             and actual["expected_status"] == expected_event["expected_status"],
             "every full ordered original event and native error status")
        opcode = expected_event["opcode"]
        need(actual["opcode"] in (147, 202) if type(opcode) is str else actual["opcode"] == opcode,
             "every exact public opcode or original fully checked query selector")
    return dict(schema="heptatorch.rankn-double-matmul17.native-trajectory.v1",
                name=recipe["name"], recipe=recipe, reference=reference, source=run.memory.SOURCE,
                original_initial=initial, complete_initial_empty_Owner=initial_empty,
                complete_frames=phases, observations=observations,
                public_frames=1 + len(phases), nonempty_public_frames=len(phases),
                owner_observations=1 + len(phases) + 2 * refusals, rollback_frames=refusals,
                forward_completed=completed, actual_forward_refusals=forward_refusals,
                nonleaf_retention_default_query=retention_default, wrong_seed_refusal=wrong_seed,
                actual_Version_mutation=mutated, cycles=cycles,
                complete_final_empty_Owner=final_empty, final=identity(current["bytes"]),
                whole_actual_Owner_bytes_retained_by_original_CAS=True,
                expected_Owner_bytes_injected=False, source_growth_trials_sent_as_native_requests=False,
                numerical_target="all original finite independent logical bytes plus original14 actual Torch fields",
                actual_Torch_executed=False, runtime_qualified=False, qualification="HOLD")
