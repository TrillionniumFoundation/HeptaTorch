"""Exact25 normal Bool/I64 commands; actual handles come only from public replies."""
import hashlib
import json
from pathlib import Path
import re
import struct

HERE = Path(__file__).resolve().parent
FIXTURE_IDENTITY = {"bytes":11240,"sha256":"75927814da40aafc663fb29afeb087e49c703fade89caed322ac4aa4de7dbfb0"}
SOURCE_CONTRACT = {"bytes":48607,"sha256":"1b557e57ce09305a859d35cc39aaf3a71507f860edcf5ecd111c1c0c5b0771a4"}
SOURCE = dict(bytes=11275915, sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")

def need(ok, reason):
    if not ok:
        raise AssertionError(reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load():
    raw = (HERE / "fixtures.json").read_bytes()
    need(identity(raw) == FIXTURE_IDENTITY, "entire fixed Bool25 fixture")
    result = json.loads(raw)
    need(result["schema"] == "heptatorch.bool-not25-native3435.fixtures.v1" and len(result["cases"]) == 1,
         "only one complete predeclared normal fixture")
    return result

def validate_source(raw, contract_raw):
    need(identity(raw) == SOURCE and identity(contract_raw) == SOURCE_CONTRACT,
         "whole exact3435 source and immutable complete contract")
    c = json.loads(contract_raw)
    lock = c["lock"]
    need(c["source"] == lock["source"] == SOURCE and lock["parent"] ==
         dict(bytes=11274792, sha256="28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"),
         "the new source has one exact current3434 parent")
    pattern = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    header = re.match(rb"hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z0-9_]*\n", raw)
    need(header is not None, "whole current aggregate header")
    cursor, definitions = header.end(), {}
    while cursor < len(raw):
        m = pattern.match(raw, cursor)
        need(m is not None and m[1].decode() not in definitions, "unique complete function and no unparsed top-level byte")
        definitions[m[1].decode()] = m[0]
        cursor = m.end()
    need(cursor == len(raw) and len(definitions) == 3435, "all3435 current definitions")
    wrapper = c["complete_wrapper"].encode("ascii")
    original = c["complete_original_target"].encode("ascii")
    target, alias = "rankn_i64_unary_tensor", "rankn_bool_bitwise_not_previous_unary_tensor"
    aliased = original.replace(("fn " + target + "(").encode(), ("fn " + alias + "(").encode(), 1)
    need(identity(wrapper) == lock["wrapper"] and identity(original) == lock["original_target"]
         and identity(aliased) == lock["alias"] and definitions[target] == wrapper and definitions[alias] == aliased
         and raw.endswith(aliased), "entire new wrapper and exact declaration-only I64 fallback")
    parent = raw[:-len(aliased)]
    need(parent.count(wrapper) == 1, "one complete wrapper")
    parent = parent.replace(wrapper, original, 1)
    need(identity(parent) == lock["parent"], "all original3434 bytes recovered, not an old image qualification")
    call = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')
    closure, pending = {}, [target, alias]
    while pending:
        name = pending.pop()
        if name in closure:
            continue
        need(name in definitions, "whole callable source provider")
        body = definitions[name]
        closure[name] = identity(body)
        pending += [x.decode("ascii") for x in call.findall(body)]
    need(dict(sorted(closure.items())) == lock["complete_dependency_closure"],
         "all exact typed Bool/I64 transitively reached functions")
    callers = sorted(name for name, body in definitions.items() if target.encode() in call.findall(body))
    need(callers == ["rankn_i64_unary_command"], "unchanged sole validated public157 caller")
    return dict(source=SOURCE, parent=lock["parent"], functions=3435,
                complete_dependency_closure=dict(sorted(closure.items())), complete_parent_inverse=True,
                original_I64_body_unchanged_except_declaration=True, native_executed=False, Torch_executed=False)

def planned_command(event, recipe, handles, wire):
    if event["kind"] == "create":
        row = recipe[event["role"]]
        values = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"], *row["shape"], *row["strides"]]
        geometry = struct.pack("<" + "Q" * len(values), *values)
        raw = bytes.fromhex(row["physical_hex"])
        command = [147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0]
    else:
        command = [handles[x] if isinstance(x, str) else x for x in event["words"]]
        command += [0] * (8 - len(command))
    need(len(command) == 8, "all eight public command words")
    return tuple(command), wire.packet([tuple(command)])

def execute(run, item):
    recipe, plan = item["recipe"], item["plan"]
    need(recipe["schema"] == "heptatorch.bool-not3435.public-fixture.v1"
         and recipe["initial_slots"] == 64 and recipe["initial_pool"] == 131072
         and recipe["planned_public_commands"] == 25 and plan["public_frames"] == 26
         and plan["owner_observations"] == 32 and run.memory.SOURCE == SOURCE,
         "exact normal25 recipe and original initial capacities")
    handles, live, phases, observations, refusals, releases = {}, set(), [], [], [], []
    current = run.owner("initialize:committed")
    need(set(current) == {"pointer", "length", "bytes", "live"} and current["live"] == 1
         and current["length"] == len(current["bytes"]) and current["pointer"] > 0,
         "whole actual original initialized Owner")
    initial = identity(current["bytes"])
    need(initial == run.memory.INITIAL, "original empty public initialization whole bytes")
    initial_memory = run.memory.Memory(current["bytes"])
    need(initial_memory.slots == 64 and initial_memory.pool == 131072, "unmodified original Owner capacity")
    initial_empty = initial_memory.empty()

    def call(label):
        nonlocal current
        event = plan["complete_noninitial_event_templates"][len(phases)]
        need(event["label"] == label and event["ordinal"] == len(phases), "complete25 original event order")
        command, request = planned_command(event, recipe, handles, run.wire)
        before = current
        replies = run.call([command], label, event["expected_status"])
        current = run.owner(label + ":committed")
        need(set(current) == {"pointer", "length", "bytes", "live"}
             and current["live"] == 1 and current["pointer"] > 0 and current["length"] == len(current["bytes"]),
             "entire committed Owner after each actual frame")
        if event["expected_status"]:
            need(before == current and replies == [], "entire refused native Owner/pointer/live and no partial reply")
            refusals.append(dict(label=label, status=event["expected_status"], complete_Owner_unchanged=True))
        else:
            need(len(replies) == 1 and replies[0]["opcode"] == command[0], "one entire ordered successful reply")
        if event["readonly"]:
            need(before["bytes"] == current["bytes"], "all Owner bytes unchanged by public147 observation")
        phases.append(dict(label=label, opcode=command[0], expected_status=event["expected_status"],
                           request=identity(request), request_hex=request.hex(),
                           before=identity(before["bytes"]), after=identity(current["bytes"]),
                           replies=[dict(opcode=r["opcode"], value=str(r["value"]), payload_hex=r["payload"].hex())
                                    for r in replies], complete_Owner_unchanged=before["bytes"] == current["bytes"]))
        return replies[0] if replies else None

    def make(role):
        response = call("create-" + role)
        token = response["value"]
        need(type(token) is int and 0 < token < 1 << 64 and token not in live,
             "fresh actual generation-bearing public token")
        handles[role] = token
        live.add(token)

    def inspect(role, label, expected):
        captured = run.memory.capture_bool_not(run.memory.Memory(current["bytes"]), handles[role])
        tensor = captured["complete"]
        need(tensor["dtype"] == expected["dtype"] and tensor["shape"] == expected["shape"]
             and tensor["strides"] == expected["strides"] and int(tensor["offset_bytes"]) == expected["offset"] * tensor["width"]
             and tensor["requires_grad"] == "0" and tensor["physical_hex"] == expected["physical_hex"]
             and tensor["logical_hex"] == expected["logical_hex"]
             and len(bytes.fromhex(tensor["physical_hex"])) == expected["storage_elements"] * tensor["width"],
             "all finite dtype/geometry/raw physical and logical expected bytes")
        before = current["bytes"]
        query, reading = call(label + ":query"), call(label + ":read")
        expected_query = struct.pack("<" + "Q" * len(tensor["complete_expected_public_query"]),
                                     *map(int, tensor["complete_expected_public_query"]))
        need(query["value"] == reading["value"] == handles[role]
             and query["payload"] == expected_query and reading["payload"].hex() == tensor["logical_hex"]
             and current["bytes"] == before, "whole public147 query/read and unchanged complete Owner")
        observations.append(dict(label=label, state=identity(before), tensor=tensor, comparison=captured["comparison"]))
        return tensor

    def release(role, label):
        token = handles[role]
        need(token in live and call(label)["value"] == 1, "one original147/action5 reference released")
        live.remove(token)
        releases.append(dict(role=role, handle=str(token), action=5, success=True))

    need(call("initial-complete-Owner-audit")["value"] == 1, "whole original public53 audit")
    make("bool_input")
    expected_input = dict(recipe["bool_input"], logical_hex=recipe["bool_input_logical_hex"])
    before = inspect("bool_input", "bool-input-before", expected_input)
    answer = call("Bool-bitwise-not")
    need(answer["value"] and answer["value"] not in live, "fresh owning Bool result")
    handles["bool_output"] = answer["value"]
    live.add(answer["value"])
    output = inspect("bool_output", "bool-output", recipe["bool_output"])
    need(before["complete_descriptor_words"][27] != output["complete_descriptor_words"][27]
         and before["complete_descriptor_words"][28] != output["complete_descriptor_words"][28],
         "independent entire output Storage and Version objects")
    after = inspect("bool_input", "bool-input-after", expected_input)
    need(before == after, "complete input Tensor/84descriptor/Storage/Version/geometry/data unchanged")
    call("reject-reserved-word4")
    call("reject-Bool-non-not-action")
    make("i64_input")
    answer = call("original-I64-bitwise-not")
    need(answer["value"] and answer["value"] not in live, "original independent I64 output")
    handles["i64_output"] = answer["value"]
    live.add(answer["value"])
    inspect("i64_output", "original-I64-output", recipe["i64_output"])
    make("f32_input")
    call("reject-F32-bitwise-not")
    release("f32_input", "release-F32-input")
    release("i64_input", "release-I64-input")
    release("i64_output", "release-I64-output")
    release("bool_input", "release-Bool-input")
    survivor = inspect("bool_output", "Bool-output-after-input-release", recipe["bool_output"])
    need(survivor == output, "all output data and metadata survive input and other tensor releases")
    release("bool_output", "release-Bool-output")
    need(call("final-complete-Owner-audit")["value"] == 1 and not live, "complete public53 after all five releases")
    final_empty = run.memory.Memory(current["bytes"]).empty()
    need(len(phases) == 25 and len(observations) == 5 and len(refusals) == 3 and len(releases) == 5
         and [r["status"] for r in refusals] == [7, 7, 7]
         and [r["label"] for r in observations] == plan["complete_tensor_observation_labels"]
         and not final_empty["seen"] and not final_empty["live_nodes"], "complete exact bounded trajectory and original final empty census")
    return dict(name=recipe["name"], public_frames=26, public_commands=25, rollback_frames=3,
                initial=initial, initial_empty=initial_empty, phases=phases, observations=observations,
                refusals=refusals, releases=releases, actual_created_handles={k: str(v) for k, v in handles.items()},
                final=identity(current["bytes"]), final_empty=final_empty,
                complete_public147_queries_and_reads=True, all_three_refusals_atomic=True,
                output_survived_input_release=True, source_VM_retries_used_as_native_frames=False)
