"""The original active122 rank2 lifecycle on each existing exact3434 image.

All122 requests,16 original57/147 refusals and29 tensor observations remain.
The driver reads actual native Owner snapshots; it does not evaluate HIA or
inject the source model's expected Owner.202-specific refusals and repeated
public acquisition of one object are outside this preserved case.
"""
import hashlib
import json
import struct
import os
from pathlib import Path
import stat

FIXTURE = {"bytes":105240,"sha256":"46559693966af427e61e4b9ff4b4df799de58ea1d53d5cd0155a0df62a6c6fcc"}
CASE_COUNT = 1
LEGACY_CASE_NAME = "f32-three-matmul-all-rank2-legacy-inline-freed10-contract"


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
    need(identity(raw) == FIXTURE, "entire fixed original122 fixture and independent reference")
    value = json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))
    need(value["schema"] == "heptatorch.legacy202-active122.native-fixtures.v1"
         and value["qualification"] == "HOLD" and len(value["cases"]) == CASE_COUNT,
         "one exact original122 case")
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


def recognize_legacy_inline_work(raw, capture):
    """Read the exact original inline F32 matmul work family; never mutate Owner."""
    d = list(map(int, capture["complete_descriptor_words"]))
    if (capture["dtype"] != 0 or capture["rank"] < 0 or capture["rank"] > 4
            or capture["requires_grad"] != "1" or d[5] != 25 or d[20] == 0 or d[32] == 0):
        return None

    def require(ok, message):
        need(ok, "legacy inline F32 matmul protocol: " + message)

    def q(at):
        require(type(raw) is bytes and type(at) is int and 0 <= at <= len(raw) - 8,
                "whole u64 extent")
        return struct.unpack_from("<Q", raw, at)[0]

    tag, owner_base = 1 << 63, 139264
    require(len(d) == 84 and capture["rank"] == d[0] and d[4] == 1 and d[72] == 0
            and str(d[24]) == capture["handle"], "complete captured descriptor family")
    slots, pool = q(owner_base + 16), q(owner_base + 24)
    base = owner_base + 144 + 552 * slots
    require(4 <= slots <= 65536 and base + pool == len(raw), "whole original Owner layout")
    node = int(capture["node"])
    require(0 < node < q(8), "whole original live descriptor index")
    page = q(4096 + 8 * (node >> 8))
    require(page & tag != 0, "whole original tagged descriptor page")
    descriptor_offset = base + (page & (tag - 1)) + 672 * (node & 255)
    for index in range(84):
        require(q(descriptor_offset + 8 * index) == d[index], "captured descriptor equals actual memory")

    def row(kind, token):
        slot = token & 0xffffff
        require((token >> 24 & 255) == kind and 1 <= slot <= slots, "exact typed private token")
        at = owner_base + 128 + ((kind - 1) * slots + slot - 1) * 64
        words = [q(at + 8 * index) for index in range(8)]
        require(words[0] == token >> 32 and words[1] == 1, "whole live generation")
        return words

    hold = row(6, d[32])
    storage = row(2, hold[2])
    work_bytes = d[1] * 4
    require(hold[3] == 1 and storage[3] == work_bytes,
            "original private_hold unique count and exact length")
    require(storage[3] <= storage[4] and storage[2] % 4 == 0
            and base + storage[2] + storage[4] <= len(raw) and storage[5] > 0 and storage[7] == 0,
            "whole work Storage allocation")
    require(d[20] == tag + storage[2] and hold[2] != d[27],
            "exact separately owned F32 gradient-work pointer")
    return dict(family="legacy-inline-F32-matmul-private-work",
                handle=capture["handle"], node=capture["node"], rank=capture["rank"],
                work_pointer=str(d[20]), work_hold=str(d[32]),
                complete_work_Hold_row=list(map(str, hold)), work_storage=str(hold[2]),
                complete_work_Storage_row=list(map(str, storage)), work_bytes=str(work_bytes),
                query_opcode=147, read_opcode=147, release_opcode=147, release_action=5)


def execute(run, item):
    recipe, reference = item["recipe"], item["reference"]
    need(recipe["initial_slots"] == 64 and recipe["initial_pool"] == 131072
         and recipe["active_nonleaf_retains_grad_without_enable_expected"] == 0
         and recipe["backward_opcode"] == 57 and recipe["dtype"] in (0, 4),
         "entire original finite no-retain profile")
    need(run.memory.SOURCE == {"bytes": 11274792, "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},
         "this new application targets exact3434 only")
    wire = run.wire
    tokens, live, phases, observations, forward_refusals = {}, [], [], [], []
    handles_by_role = {}
    legacy_enabled = True
    need(item["plan"]["index"] == 0 and recipe["name"] == LEGACY_CASE_NAME
         and identity(json.dumps(recipe, separators=(",", ":"), ensure_ascii=True).encode("ascii"))
         == {"bytes":1480,"sha256":"f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f"},
         "only the entire original147-born rank2 recipe is admitted")
    legacy_routes = {}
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
        event = item["plan"]["complete_noninitial_event_templates"][len(phases)]
        expected_label = event["label"]
        for role, token in handles_by_role.items():
            expected_label = expected_label.replace("$" + "{" + role + "}", str(token))
        command, planned_request = planned_command(event, recipe, handles_by_role, wire)
        need(label == expected_label and expected == event["expected_status"]
             and request == planned_request and command[0] == words[0],
             "entire original122 request and expected status in exact order")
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
        row = dict(label=label, opcode=int(words[0]), expected_status=expected, request=identity(request), request_hex=request.hex(),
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
        create_words = [147, 1, 1, wire.Payload(geometry), len(geometry),
                        wire.Payload(physical), len(physical), 0]
        response = one(call(create_words, "create:" + name))
        token = response["value"]
        need(type(token) is int and 0 < token < 1 << 64, "actual created public token")
        tokens[name] = token
        handles_by_role[name] = token
        live.append(token)
        if row["requires"]:
            enable_words = [202, 1, 1, token]
            enabled = one(call(enable_words, "enable-required:" + name))
            need(enabled["value"] == token, "actual requires-grad enabling preserves public token")
        return token

    def audit(label):
        need(one(call([53], label))["value"] == 1, "complete original public53 Owner audit")

    def tensor(token, label, expected=None):
        memory = run.memory.Memory(current["bytes"])
        captured = memory.capture(token)
        value = captured["complete"]
        private = int(value["complete_descriptor_words"][50])
        legacy = None
        if legacy_enabled:
            legacy = legacy_routes.get(str(token))
            if legacy is not None:
                need(legacy["handle"] == str(token) == value["handle"] and legacy["node"] == value["node"],
                     "previously observed full-generation original work family remains identical")
            else:
                legacy = recognize_legacy_inline_work(current["bytes"], value)
        opcode = 147 if legacy else (202 if value["requires_grad"] == "1" or private > 1 or (value["dtype"] == 4 and private != 0) else 147)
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
        if legacy is not None:
            legacy_routes[str(token)] = legacy
        observation = dict(label=label, state=identity(current["bytes"]),
                           tensor=value, comparison=captured["comparison"])
        if legacy_enabled:
            observation.update(public_protocol_opcode=opcode, legacy_inline_work=legacy)
        observations.append(observation)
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
                if row["requires"]:
                    active = tensor(tokens[name], "first-active-binding:" + name)
                    need(projection(active) == projection(inputs[name]), "first active leaf preserves full input values/geometry/Version")
                    binding = active["complete_descriptor_words"]
                    need(binding[45] == "1" and int(binding[48]) > 0 and int(binding[49]) > 0,
                         "first active leaf carries its actual private gradient binding")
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
                if row["requires"]:
                    active = tensor(tokens[name], "second-active-binding:" + name)
                    need(projection(active) == projection(inputs[name]), "second active leaf preserves full input values/geometry/Version")
                    binding = active["complete_descriptor_words"]
                    need(binding[45] == "1" and int(binding[48]) > 0 and int(binding[49]) > 0,
                         "second active leaf carries its actual private gradient binding")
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

    if legacy_enabled:
        operation_tokens = {str(tokens[row["name"]]) for row in recipe["operations"] if row["name"] in tokens}
        need(set(legacy_routes) <= operation_tokens, "only fully observed original op25 outputs use147 release")
    for token in list(reversed(live)):
        legacy = legacy_routes.get(str(token)) if legacy_enabled else None
        words = [147, 1, 5, token] if legacy is not None else [202, 1, 4, token]
        call(words, "release-public:" + str(token))
        if legacy_enabled:
            phases[-1]["legacy_inline_release"] = dict(
                complete_request_words=list(map(str, words)), recognized_work=legacy)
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
         "complete frozen original122 path census, including initializer and every original refusal")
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
        need(type(opcode) is int and actual["opcode"] == opcode,
             "every original122 public opcode exactly, no alternate protocol substitution")
    result = dict(schema="heptatorch.legacy202-active122.native-trajectory.v1",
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
    result["original_active122_protocol_executed"] = True
    result["202_specific_refusal_coverage"] = False
    result["same_object_multiple_public_acquire_coverage"] = False
    return result


SOURCE = {"bytes":11274792,"sha256":"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}
SOURCE_CONTRACT = {"bytes":60379,"sha256":"91c8220e28b3120fe8629c7f152889b0078d711f28f5688c897f8bd3ac5978ab"}


def planned_command(event, recipe, handles, wire):
    def resolve(value):
        if type(value) is str and value.startswith("$" + "{") and value.endswith("}"):
            role = value[2:-1]
            need(role in handles, "actual full-generation role already exists")
            return handles[role]
        need(type(value) is str and value.isascii() and value.isdecimal(), "literal original unsigned wire word")
        number = int(value)
        need(0 <= number < 1 << 64, "original u64 command extent")
        return number

    if "constructor_role" in event:
        name = event["constructor_role"]
        row = recipe["inputs"][name] if name in recipe["inputs"] else recipe["seed"] if name == "seed" else recipe["wrong_seed"]
        words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"], *row["shape"], *row["strides"]]
        geometry = struct.pack("<" + "Q" * len(words), *words)
        physical = bytes.fromhex(row["physical_hex"])
        command = (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(physical), len(physical), 0)
    else:
        need(len(event["complete_words"]) == 8, "all eight original command words")
        command = tuple(resolve(value) for value in event["complete_words"])
    return command, wire.packet([command])


def validate_source(raw, contract_raw):
    need(identity(raw) == SOURCE and identity(contract_raw) == SOURCE_CONTRACT,
         "whole exact3434 source and complete14 gateway/protocol contracts")
    value = json.loads(contract_raw.decode("ascii"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))
    need(value["schema"] == "heptatorch.legacy202-active122.complete-source-contracts.v1"
         and value["source"] == SOURCE and value["functions"] == 3434
         and len(value["complete_function_order"]) == 14
         and len(set(value["complete_function_order"])) == 14
         and set(value["complete_function_order"]) == set(value["complete_functions"]),
         "all ten new guards, outer gateway and original command/drop/finish")
    checked = {}
    for name in value["complete_function_order"]:
        row = value["complete_functions"][name]
        body = row["body"].encode("ascii")
        needle = b"fn " + name.encode("ascii") + b"("
        at = raw.find(body)
        need(identity(body) == {key: row[key] for key in ("bytes", "sha256")}
             and body.startswith(needle) and body.endswith(b"end\n")
             and raw.count(b"\n" + needle) + int(raw.startswith(needle)) == 1
             and at >= 0 and (at == 0 or raw[at - 1:at] == b"\n") and raw.count(body) == 1,
             "complete current original gateway/protocol function: " + name)
        checked[name] = dict(offset=at, identity=identity(body))
    return dict(schema="heptatorch.legacy202-active122.actual-source-contracts.v1",
                status="PASS_ALL14_CURRENT_GATEWAY_PROTOCOL_BODIES", source=SOURCE,
                complete_source_contract=SOURCE_CONTRACT, complete_functions=checked,
                HIA_executed=False, native_executed=False, Torch_executed=False)


def source_wire_conformance(wire, source_events, item):
    need(source_events["schema"] == "heptatorch.legacy202-active122.complete-original-public-events.v1"
         and source_events["source"] == SOURCE,
         "entire fixed original122 source event witness")
    original = source_events["complete122_public_source_histories"]
    events = item["plan"]["complete_noninitial_event_templates"]
    need(len(original) == len(events) == 122, "all122 original public frames")
    handles, checked = {}, []
    for event, history in zip(events, original):
        command, encoded = planned_command(event, item["recipe"], handles, wire)
        status, replies = wire.parse(bytes.fromhex(history["response_hex"]))
        need(encoded.hex() == history["request_hex"] and identity(encoded) == history["request"]
             and status == event["expected_status"] == int(history["status"]),
             "complete original native protocol encoder and source request/response status")
        label = event["label"]
        for role, token in handles.items():
            label = label.replace("$" + "{" + role + "}", str(token))
        need(label == history["label"] and command[0] == event["opcode"], "whole ordered original label/opcode")
        if status:
            need(not replies and history["before"] == history["after"],
                 "original complete refused source Owner remains unchanged")
        else:
            need(len(replies) == 1 and replies[0]["opcode"] == command[0]
                 and str(replies[0]["value"]) == history["value"], "entire source successful response")
            if "bind_result" in event:
                role, token = event["bind_result"], replies[0]["value"]
                need(role not in handles and token not in handles.values(), "distinct original role assignment")
                handles[role] = token
        checked.append(dict(ordinal=event["ordinal"], label=history["label"],
                            request=identity(encoded), response=identity(bytes.fromhex(history["response_hex"])),
                            status=status))
    need({key: str(value) for key, value in handles.items()} == source_events["complete_actual_role_handles"],
         "every original full-generation source role consumed exactly")
    return dict(schema="heptatorch.legacy202-active122.source-wire-conformance.v1",
                status="PASS_ALL122_ORIGINAL_REQUEST_BYTES_AND_RESPONSES",
                complete_frames=checked, original_refusals=sum(row["status"] != 0 for row in checked),
                original_role_handles=source_events["complete_actual_role_handles"],
                HIA_executed=False, native_executed=False, Torch_executed=False)
