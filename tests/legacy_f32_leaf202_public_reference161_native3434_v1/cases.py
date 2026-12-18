"""Original122 lifecycle plus39 normal canonical91/owned141 commands.

The original literals, mathematics,16 refusals and29 observations remain.
The new sequence observes five closed202 refusals, two owned141 payload
references, and canonical root republication using complete actual Owner
bytes. Only real protocol requests reach the native image; no expected
Owner or source execution is substituted. Independent fixture161 only.
"""
import hashlib
import json
import struct
import os
from pathlib import Path
import stat

FIXTURE = {"bytes":147926,"sha256":"bcec1d04195b0d60917eea9d8de27040af1a5aeba971f0504a16c5c7559f5bd6"}
CASE_COUNT = 1
PUBLIC_REFERENCE_CONSTRUCTOR = {"dtype":0,"shape":[3,2],"strides":[2,1],"offset":0,"storage_elements":6,"physical_hex":"000000000000000000000000000000000000000000000000","logical_values":[0,0,0,0,0,0],"requires":0}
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
    need(value["schema"] == "heptatorch.legacy202-public-reference161.native-fixtures.v1"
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
    publication_lifecycle = dict(status="NOT_ENTERED_NORMAL_EXTENSION", steps=[], qualification="HOLD")
    run.publication_lifecycle = publication_lifecycle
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
            def replace_held_root(old, new, capture):
                need(held["b"] == old and live.count(old) == 1, "one original held canonical b.grad root")
                live[live.index(old)] = new
                held["b"] = new
                first_grads["b"] = capture
                handles_by_role["first-gradient:b"] = new

            def register_extra_root(token):
                need(token not in live, "one distinct actual normal Softmax root")
                live.append(token)

            def forget_extra_root(token):
                need(live.count(token) == 1, "one actual extra root closes exactly once")
                live.remove(token)

            execute_public_reference_extension(dict(
                leaf=tokens["b"], gradient=held["b"], memory=run.memory,
                owner=lambda: current["bytes"], capture_bound=lambda raw, token, leaf, allow:
                    run.memory.capture_bound_public_reference(run.memory.Memory(raw), token, leaf, allow),
                call=call, create=create, phases=phases, observations=observations,
                publish_roles=lambda roles: handles_by_role.update(roles),
                replace_held_root=replace_held_root, register_extra_root=register_extra_root,
                forget_extra_root=forget_extra_root), item["publication_plan"], publication_lifecycle)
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
    result = dict(schema="heptatorch.legacy202-public-reference161.native-trajectory.v1",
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
    result["202_specific_refusal_coverage"] = dict(closed_public_tokens=5, all_committed_Owner_bytes_equal=True)
    result["same_object_multiple_public_acquire_coverage"] = dict(explicit_owned141_payload_references=2, canonical91_acquires_reference=False)
    result["publication_lifecycle"] = publication_lifecycle
    return result


def execute_public_reference_extension(api, plan, report):
    """Observe the ordinary39 sequence on actual native Owner bytes only."""
    need(plan["schema"] == "heptatorch.current3434.canonical91-owned141.normal-public-extension-plan.v1"
         and len(plan["events"]) == 39, "whole fixed canonical91/owned141 normal extension")
    roles = dict(leaf=api["leaf"], gradient=api["gradient"], original=api["gradient"])
    owned = set()
    report.update(status="EXECUTING_NORMAL_NATIVE_REQUESTS", steps=[], captures=[], republications=[],
                  roles={key: str(value) for key, value in roles.items()},
                  original_HIA_functions_changed=False, expected_Owner_bytes_injected=False)
    api["publish_roles"](roles)
    first_phase = len(api["phases"])
    first = api["capture_bound"](api["owner"](), roles["gradient"], roles["leaf"], True)["complete"]
    original_node, original_incarnation = first["node"], first["complete_descriptor_words"][40]
    need(first["dtype"] == 0 and first["rank"] == 2 and first["shape"] == [3, 2]
         and first["requires_grad"] == "0" and first["logical_hex"] == plan["expected_gradient"]["logical_hex"],
         "actual original ordinary b.grad with full independent mathematical bits")

    def count(raw):
        return 1 if raw == 1 else raw & 0xffffffff if raw >> 32 == 1 and raw & 0xffffffff >= 2 else 0

    def encoded(number):
        need(type(number) is int and 0 <= number <= 0xffffffff, "normal original public count domain")
        return 0 if number == 0 else 1 if number == 1 else (1 << 32) | number

    def q(raw, at):
        need(type(raw) is bytes and type(at) is int and 0 <= at <= len(raw) - 8,
             "complete immutable original Owner word")
        return struct.unpack_from("<Q", raw, at)[0]

    def descriptor_offset(raw, capture):
        layout = api["memory"].Memory(raw)
        node = int(capture["node"])
        page = layout.q(4096 + 8 * (node >> 8))
        need(page & api["memory"].TAG, "actual descriptor page tag")
        at = layout.start + (page & (api["memory"].TAG - 1)) + 672 * (node & 255)
        need(layout.words(at, 84) == list(map(int, capture["complete_descriptor_words"])),
             "all84 captured words equal actual complete native Owner")
        return at

    def full_expected_delta(before, after, edits, label):
        need(type(before) is bytes and type(after) is bytes and len(before) == len(after),
             "normal transition preserves whole actual Owner length: " + label)
        expected = bytearray(before)
        for at, word in edits:
            need(type(at) is int and 0 <= at <= len(before) - 8
                 and type(word) is int and 0 <= word < 1 << 64, "complete original-writer delta extent")
            struct.pack_into("<Q", expected, at, word)
        need(bytes(expected) == after, "every actual Owner byte equals the exact original-writer delta: " + label)
        return dict(before=identity(before), after=identity(after),
                    complete_u64_edits=[dict(offset=at, value=str(word)) for at, word in edits],
                    all_other_Owner_bytes_equal=True, expected_bytes_used_only_for_comparison=True)

    def gradient(raw, token, expected_count=None, allow_private=True):
        result = api["capture_bound"](raw, token, roles["leaf"], allow_private)
        capture = result["complete"]
        words = list(map(int, capture["complete_descriptor_words"]))
        need(capture["node"] == original_node and words[40] == int(original_incarnation)
             and capture["dtype"] == 0 and capture["rank"] == 2
             and capture["requires_grad"] == "0" and words[5] == 0,
             "same no-history gradient Tensor and incarnation")
        need(capture["logical_hex"] == plan["expected_gradient"]["logical_hex"]
             and capture["shape"] == [3, 2] and capture["strides"] == [2, 1],
             "all unchanged ordinary gradient values and geometry")
        need(words[26] == words[50] == words[30] == words[38] == 1 and words[11] == 0,
             "one real private gradient binding retains the complete live object")
        need(words[25] == encoded(count(words[25])), "full original packed public-count encoding")
        if expected_count is not None:
            need(words[25] == encoded(expected_count), "exact original public count at this transition")
        need(capture["complete_storage_row"] == first["complete_storage_row"]
             and capture["complete_Version_row"] == first["complete_Version_row"]
             and capture["physical_hex"] == first["physical_hex"],
             "all Storage/Version row words and every physical gradient byte stay unchanged")
        need(all(capture["complete_descriptor_words"][index] == first["complete_descriptor_words"][index]
                 for index in range(84) if index not in (24, 25)),
             "all remaining82 complete gradient descriptor fields stay unchanged")
        return result

    def resolve(word):
        if type(word) is str and word.startswith("$" + "{") and word.endswith("}"):
            name = word[2:-1]
            need(name in roles, "already returned actual full-generation role")
            return roles[name]
        need(type(word) is str and word.isascii() and word.isdecimal()
             and (word == "0" or not word.startswith("0")), "literal unsigned original command word")
        number = int(word)
        need(0 <= number < 1 << 64, "original u64 command domain")
        return number

    def capture_observation(captured, event, after):
        value = captured["complete"]
        observation = dict(label=event["label"], state=identity(after), tensor=value,
                           comparison=captured["comparison"], public_protocol_opcode=event.get("complete_words", [147])[0]
                           if event.get("complete_words") else "147",
                           actual_bound_public_reference_observation=True)
        api["observations"].append(observation)
        report["captures"].append(observation)
        return value

    def republish_prediction(before, capture):
        owner_base = api["memory"].BASE
        slots = q(before, owner_base + 16)
        old = int(capture["handle"])
        old_slot = old & 0xffffff
        old_at = owner_base + 128 + (old_slot - 1) * 64
        need(4 <= slots <= 65536 and 1 <= old_slot <= slots
             and q(before, old_at) == old >> 32 and q(before, old_at + 8) == 1,
             "entire normal live Tensor row before canonical republication")
        old_words = [q(before, old_at + 8 * index) for index in range(8)]
        at = descriptor_offset(before, capture)
        need(old_words[0] < 0xffffffff and old_words[7] == 0 and q(before, at + 200) == 0,
             "original nonexhausted private-only owning gradient")
        selected = None
        for slot in range(1, slots + 1):
            row_at = owner_base + 128 + (slot - 1) * 64
            live = 0 if slot == old_slot else q(before, row_at + 8)
            generation = q(before, row_at)
            if live == 0 and generation < 0xffffffff:
                selected = (slot, row_at, generation + 1)
                break
        need(selected is not None, "original first-free allocation after retiring one normal Tensor row")
        slot, row_at, generation = selected
        token = (generation << 32) | (1 << 24) | slot
        edits = [(old_at + 8 * index, 0) for index in range(1, 8)]
        new_words = [generation, 1, *old_words[2:6], int(capture["node"]), old_words[7]]
        edits.extend((row_at + 8 * index, value) for index, value in enumerate(new_words))
        edits.extend(((at + 192, token), (at + 200, 1)))
        return dict(handle=token, old_handle=old, old_slot=old_slot, new_slot=slot,
                    previous_selected_slot_generation=generation - 1, new_generation=generation, edits=edits)

    gradient(api["owner"](), roles["gradient"], 1)
    for event in plan["events"]:
        need(event["ordinal"] == len(report["steps"]), "all39 normal operations exactly once and in order")
        before = api["owner"]()
        before_gradient = gradient(before, roles["gradient"])["complete"]
        words = None if event["complete_words"] is None else [resolve(word) for word in event["complete_words"]]
        if event["kind"] == "constructor":
            api["create"](event["constructor_role"], plan["constructor"])
        else:
            api["call"](words, event["label"], event["expected_status"], event.get("readonly", False))
        after = api["owner"]()
        phase = api["phases"][-1]
        need(len(api["phases"]) == first_phase + event["ordinal"] + 1
             and phase["label"] == event["label"] and phase["expected_status"] == event["expected_status"],
             "exactly one complete actual public frame per declared extra command")
        replies = phase["replies"]
        if event["expected_status"]:
            need(not replies and before == after, "full canonical refusal and entire committed Owner rollback")
            value, payload = None, b""
        else:
            opcode = 147 if words is None else words[0]
            need(len(replies) == 1 and replies[0]["opcode"] == opcode, "one complete original successful response")
            value = int(replies[0]["value"])
            payload = bytes.fromhex(replies[0]["payload_hex"])
        if event.get("readonly"):
            need(before == after, "entire Owner unchanged by this actual readonly operation")
        kind, witness = event["kind"], None
        if kind == "canonical_duplicate":
            need(value == roles["gradient"] and payload == b""
                 and count(int(before_gradient["complete_descriptor_words"][25])) == 1,
                 "duplicate91 returns the same canonical root without acquiring another reference")
            gradient(after, roles["gradient"], 1)
            roles[event["bind_result"]] = value
            witness = dict(same_public_token=True, new_public_reference_acquired=False,
                           raw200="1", whole_Owner_unchanged=True)
        elif kind == "drop_bound":
            need(value == 1 and payload == b""
                 and int(before_gradient["complete_descriptor_words"][25]) == encoded(event["before_count"]),
                 "original202 public decrement has its exact count and complete response")
            witness = full_expected_delta(before, after,
                       [(descriptor_offset(before, before_gradient) + 200, encoded(event["after_count"]))], event["label"])
            gradient(after, roles["gradient"], event["after_count"])
            if "consume_owned_reference" in event:
                role = event["consume_owned_reference"]
                need(role in owned, "each actual141 payload reference is released exactly once")
                owned.remove(role)
        elif kind == "closed_refusal":
            need(value is None and payload == b"" and before == after, "closed canonical token is refused atomically")
            witness = dict(expected_status=1, whole_committed_Owner_unchanged=True, closed_handle=str(words[3]))
        elif kind == "republish":
            predicted = republish_prediction(before, before_gradient)
            need(value == predicted["handle"] and value != roles["gradient"] and payload == b"",
                 "exact original first-free slot and generation republication")
            witness = full_expected_delta(before, after, predicted["edits"], event["label"])
            old = roles["gradient"]
            roles["gradient"] = value
            renewed = gradient(after, value, 1)["complete"]
            api["replace_held_root"](old, value, renewed)
            report["republications"].append(
                {key: str(number) for key, number in predicted.items() if key != "edits"} |
                dict(complete_u64_edits=witness["complete_u64_edits"], whole_Owner_delta=witness))
        elif kind == "constructor":
            need(value not in roles.values() and value != 0 and payload == b"", "distinct normal original constructor token")
            roles[event["bind_result"]] = value
            captured = api["memory"].Memory(after).capture(value)
            current = captured["complete"]
            need(current["dtype"] == 0 and current["shape"] == [3, 2] and current["strides"] == [2, 1]
                 and current["logical_hex"] == "00000000" * 6 and current["requires_grad"] == "0",
                 "complete normal zero constructor tensor")
            witness = dict(complete_capture=capture_observation(captured, event, after))
        elif kind == "enable":
            need(value == roles[event["expected_value_role"]] and payload == b"", "original202 enable preserves token")
            captured = api["memory"].Memory(after).capture(value)
            current = captured["complete"]
            need(current["requires_grad"] == "1" and current["complete_descriptor_words"][5] == "0"
                 and current["logical_hex"] == "00000000" * 6, "ordinary zero input becomes a tracked leaf")
            witness = dict(complete_capture=capture_observation(captured, event, after))
        elif kind == "softmax":
            need(value not in roles.values() and value != 0 and payload == b"", "distinct actual public21 Softmax result")
            roles[event["bind_result"]] = value
            api["register_extra_root"](value)
            captured = api["memory"].Memory(after).capture(value)
            current = captured["complete"]
            need(current["dtype"] == 0 and current["shape"] == [3, 2] and current["strides"] == [2, 1]
                 and current["logical_hex"] == plan["expected_softmax"]["logical_hex"]
                 and current["requires_grad"] == "1" and current["complete_descriptor_words"][5] == "20",
                 "actual original Softmax operation and every independent value bit")
            witness = dict(complete_capture=capture_observation(captured, event, after))
        elif kind in ("query", "read"):
            token = roles[event["tensor_role"]]
            need(value == token, "whole query/read returns the same full-generation token")
            captured = (gradient(after, token, allow_private=False) if event["capture_kind"] == "gradient"
                        else api["memory"].Memory(after).capture(token))
            current = captured["complete"]
            if event["capture_kind"] == "softmax":
                need(current["logical_hex"] == plan["expected_softmax"]["logical_hex"]
                     and current["complete_descriptor_words"][5] == "20", "unchanged actual Softmax output")
            expected = (struct.pack("<" + "Q" * len(current["complete_expected_public_query"]),
                                    *map(int, current["complete_expected_public_query"]))
                        if kind == "query" else bytes.fromhex(current["logical_hex"]))
            need(payload == expected, "entire actual public payload equals complete independent Owner capture")
            witness = dict(complete_capture=capture_observation(captured, event, after), whole_Owner_unchanged=True)
        elif kind == "owned_acquire":
            need(value == roles["gradient"] and payload == struct.pack("<Q", roles["gradient"])
                 and int(before_gradient["complete_descriptor_words"][25]) == encoded(event["before_count"]),
                 "exactly one owned141 payload reference; duplicate reply header owns no second reference")
            witness = full_expected_delta(before, after,
                       [(descriptor_offset(before, before_gradient) + 200, encoded(event["after_count"]))], event["label"])
            need(event["bind_result"] not in owned, "one separately accounted owned141 payload occurrence")
            roles[event["bind_result"]] = value
            owned.add(event["bind_result"])
            gradient(after, roles["gradient"], event["after_count"])
        elif kind == "cleanup_extra":
            need(value == 1 and payload == b"", "original147/action5 closes this extra normal root")
            api["forget_extra_root"](roles[event["tensor_role"]])
            witness = dict(released_extra_handle=str(roles[event["tensor_role"]]),
                           final_reclamation_requires_original_complete_empty_Owner=True)
        elif kind == "audit":
            need(value == 1 and payload == b"" and before == after, "actual original complete public53 audit")
            witness = dict(whole_Owner_unchanged=True, public53_value="1")
        else:
            raise AssertionError("undeclared normal publication transition")
        api["publish_roles"](roles)
        last_gradient = gradient(after, roles["gradient"])["complete"]
        report["steps"].append(dict(
            ordinal=event["ordinal"], label=event["label"], kind=kind, expected_status=event["expected_status"],
            request=phase["request"], request_hex=phase["request_hex"], complete_actual_replies=replies,
            before=identity(before), after=identity(after),
            complete_actual_public_raw200=last_gradient["complete_descriptor_words"][25], witness=witness))
        report["roles"] = {key: str(number) for key, number in roles.items()}
    need(len(report["steps"]) == 39 and len(report["captures"]) == 21 and not owned
         and len(report["republications"]) == 2, "entire39 operations,21 Tensor captures and two owned-reference pairs")
    gradient(api["owner"](), roles["gradient"], 1)
    report.update(status="PASS_COMPLETE_NORMAL_CANONICAL91_OWNED141_NATIVE_EXTENSION",
                  additional_public_commands=39, owned_payload_references_acquired=2, owned_payload_references_released=2,
                  remaining_original_public_root=str(roles["gradient"]), final_original_lifecycle_still_required=True,
                  source_or_native_qualification_defined_by_outer_executor=True)
    return report

SOURCE = {"bytes":11274792,"sha256":"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}
SOURCE_CONTRACT = {"bytes":320993,"sha256":"c890eaa1c93a869e11d0ffc899e06913d0452961bbd06517389a50973d187c49"}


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
        row = PUBLIC_REFERENCE_CONSTRUCTOR if name == "owned141-edge-input" else recipe["inputs"][name] if name in recipe["inputs"] else recipe["seed"] if name == "seed" else recipe["wrong_seed"]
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
    need(value["schema"] == "heptatorch.legacy202-public-reference161.complete-source-contracts.v1"
         and value["source"] == SOURCE and value["functions"] == 3434
         and len(value["complete_function_order"]) == 92
         and len(set(value["complete_function_order"])) == 92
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
    return dict(schema="heptatorch.legacy202-public-reference161.actual-source-contracts.v1",
                status="PASS_ALL92_CURRENT_GATEWAY_PUBLICATION_PROTOCOL_BODIES", source=SOURCE,
                complete_source_contract=SOURCE_CONTRACT, complete_functions=checked,
                HIA_executed=False, native_executed=False, Torch_executed=False)


def source_wire_conformance(wire, source_events, item):
    need(source_events["schema"] == "heptatorch.legacy202-public-reference161.complete-original-public-events.v1"
         and source_events["source"] == SOURCE,
         "entire fixed actual161 source event witness")
    original = source_events["complete161_public_source_histories"]
    events = item["plan"]["complete_noninitial_event_templates"]
    need(len(original) == len(events) == 161, "all161 complete actual source public frames")
    handles, checked = {}, []
    for event, history in zip(events, original):
        if event["ordinal"] == 47:
            need("leaf" not in handles and "gradient" not in handles and "original" not in handles,
                 "extension roles have not been prepopulated")
            handles.update(leaf=handles["b"], gradient=handles["first-gradient:b"],
                           original=handles["first-gradient:b"])
        command, encoded = planned_command(event, item["recipe"], handles, wire)
        status, replies = wire.parse(bytes.fromhex(history["response_hex"]))
        need(encoded.hex() == history["request_hex"] and identity(encoded) == history["request"]
             and status == event["expected_status"] == int(history["status"]),
             "every complete original encoder request and actual source response status")
        label = event["label"]
        for role, token in handles.items():
            label = label.replace("$" + "{" + role + "}", str(token))
        need(label == history["label"] and command[0] == event["opcode"], "entire ordered original label/opcode")
        if status:
            need(not replies and history["before"] == history["after"],
                 "complete actual refused source Owner remains unchanged")
        else:
            need(len(replies) == 1 and replies[0]["opcode"] == command[0]
                 and str(replies[0]["value"]) == history["value"], "entire actual source successful response")
            if "bind_result" in event:
                role, token = event["bind_result"], replies[0]["value"]
                kind = event.get("kind")
                if kind == "republish":
                    need(role == "gradient" and token != handles["gradient"]
                         and token not in handles.values() and replies[0]["payload"] == b"",
                         "actual new-generation canonical republication")
                    handles["first-gradient:b"] = token
                elif kind in ("canonical_duplicate", "owned_acquire"):
                    need(role not in handles and token == handles["gradient"],
                         "only declared canonical or explicitly owned alias returns the same token")
                    need(replies[0]["payload"] == (struct.pack("<Q", token) if kind == "owned_acquire" else b""),
                         "exact owned payload occurrence or empty canonical reply")
                else:
                    need(role not in handles and token not in handles.values(),
                         "distinct original constructor/gradient role assignment")
                handles[role] = token
                if kind == "constructor":
                    need(event["constructor_role"] == "owned141-edge-input"
                         and event["constructor_role"] not in handles, "the sole additional normal constructor alias")
                    handles[event["constructor_role"]] = token
        checked.append(dict(ordinal=event["ordinal"], label=history["label"],
                            request=identity(encoded), response=identity(bytes.fromhex(history["response_hex"])),
                            status=status))
    need({key: str(value) for key, value in handles.items()} == source_events["complete_actual_role_handles"],
         "every actual full-generation role consumed with precisely the two recorded republications")
    return dict(schema="heptatorch.legacy202-public-reference161.source-wire-conformance.v1",
                status="PASS_ALL161_ORIGINAL_REQUEST_BYTES_AND_RESPONSES",
                complete_frames=checked, original_refusals=16,
                closed202_refusals=5, total_refusals=sum(row["status"] != 0 for row in checked),
                original_role_handles=source_events["complete_actual_role_handles"],
                HIA_executed=False, native_executed=False, Torch_executed=False)
