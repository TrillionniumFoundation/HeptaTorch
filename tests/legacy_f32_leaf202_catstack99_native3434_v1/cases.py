"""One fixed ordinary99 public cat/stack lifecycle on an actual cold3434 image.

Requests use only original constructors and returned full-generation public
handles. Every committed Owner is read from the native process by the original
Runner; no source-model state is installed or injected.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct

SOURCE = dict(bytes=11274792, sha256="28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718")
FIXTURE = dict(bytes=1401, sha256="7725c1ce2e6caea8347474c2ea79202ddb725f7fdc6de8ada7ba67133dc3bf52")
PLAN = dict(bytes=68235, sha256="b117ea6021fa661ed4287af2b5a6e2425241c9360bc1bcab57126ede12798417")
SOURCE_CONTRACT = dict(bytes=250721, sha256="5bea725287dfbc27de6cffb268b50046ff0e61d6e634cc0ef34160129cd264a7")
CASE_COUNT = 1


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


def parse(raw):
    return json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                      parse_float=lambda token: (_ for _ in ()).throw(ValueError("unexpected noninteger JSON number")),
                      parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))


def read_fixed(name, expected):
    path = Path(__file__).resolve().with_name(name)
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    stamp = lambda value: tuple(getattr(value, key) for key in fields)
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path, "canonical ordinary fixed input")
    with path.open("rb") as stream:
        need(stamp(os.fstat(stream.fileno())) == stamp(before), "same opened fixed input")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(stamp(before) == stamp(after) == stamp(path.lstat()) and len(raw) == before.st_size
         and identity(raw) == expected, "every fixed input byte from one unchanged physical file")
    return raw


def load_bytes(fixture_raw, plan_raw):
    need(identity(fixture_raw) == FIXTURE and identity(plan_raw) == PLAN,
         "entire original v2 fixture and complete99 public plan")
    fixture, full = parse(fixture_raw), parse(plan_raw)
    need(fixture["schema"] == "heptatorch.legacy202-variable-parent3434.normal-public-fixture.v1"
         and full["schema"] == "heptatorch.legacy202-variable-parent3434.complete-normal-public-plan.v1"
         and fixture["source"] == full["source"] == SOURCE
         and fixture["initialization"] == dict(slots=64, pool_bytes=131072, original_growth_policy=True),
         "only the fixed normal original64/131072 constructor profile")
    events = full["events"]
    need(len(events) == 99 and [row["index"] for row in events] == list(range(99))
         and len({row["label"] for row in events}) == 99
         and all(row["expected_status"] == "0" and len(row["words"]) == 8 for row in events),
         "all ordered99 original successful commands without omitted events")
    labels = [row["label"][:-6] for row in events if row["label"].endswith(":query")]
    need(len(labels) == 32 and len(full["capture_boundaries"]) == 9
         and full["counts"] == dict(public_commands=99, public_reference_acquisitions=10,
                                    public_reference_releases=10, created_tensor_factories=4,
                                    original_join_outputs=2, gradient_publications=4, ordinary57_calls=2,
                                    variable_parent_tables=2, parent_table_entries=6,
                                    parent_occurrences=dict(a=4, b=2), query_read_pairs=32, owner53_calls=9),
         "entire normal public, parent-occurrence and observation population")
    item = dict(recipe=fixture, reference=full["reference"], complete_public_plan=full,
                plan=dict(index=0, name=fixture["name"], public_frames=100, public_commands=99,
                          refusals=0, owner_observations=100, tensors=32, boundaries=9,
                          complete_tensor_observation_labels=labels,
                          complete_noninitial_event_templates=[
                              dict(label=row["label"], opcode=int(row["words"][0]), expected_status=0)
                              for row in events]))
    return dict(schema="heptatorch.legacy202-catstack99.native-fixtures.v1",
                qualification="HOLD", cases=[item], original_plan_execution_status=full["status"],
                expected_Owner_bytes_supplied=False)


def load():
    return load_bytes(read_fixed("fixture.json", FIXTURE), read_fixed("public-plan.json", PLAN))


def validate_source(raw, source_contract_raw):
    need(identity(raw) == SOURCE and identity(source_contract_raw) == SOURCE_CONTRACT,
         "whole current3434 core and fixed original cat/stack cleanup contracts")
    value = parse(source_contract_raw)
    need(value["schema"] == "heptatorch.legacy202-catstack99.complete-source-contracts.v1"
         and value["source"] == SOURCE and value["source_functions"] == 3434
         and len(re.findall(rb"^fn ", raw, re.M)) == 3434,
         "entire current3434 source binding")
    functions = value["original49_complete_functions"]
    need(type(functions) is dict and len(functions) == 49, "all49 full original source witnesses")
    checked = {}
    for name, record in functions.items():
        body = record["body"].encode("ascii")
        need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None
             and body.startswith(("fn " + name + "(").encode("ascii")) and body.endswith(b"\nend\n")
             and identity(body) == record["identity"]
             and len(re.findall(rb"^fn " + re.escape(name.encode("ascii")) + rb"\(", raw, re.M)) == 1
             and raw.count(body) == 1, "unique complete original cat/stack source body: " + name)
        checked[name] = dict(identity=identity(body), actual_source_offset=raw.index(body))
    load()
    return dict(schema="heptatorch.legacy202-catstack99.current-source-admission.v1",
                source=SOURCE, source_functions=3434, complete49_original_bodies=checked,
                original_fixture=FIXTURE, original_complete99_plan=PLAN,
                source_contract=SOURCE_CONTRACT, native_executed=False, Torch_executed=False)


def resolve(word, handles):
    need(type(word) is str, "complete original plan word")
    match = re.fullmatch(r"\$\{([^}]+)\}", word)
    value = int(handles[match[1]]) if match else int(word)
    need(0 <= value < 1 << 64, "entire unsigned wire word")
    if match:
        need(value >> 32 > 0 and (value >> 24 & 255) == 1
             and 1 <= value & 0xffffff <= 65536, "actual full-generation public Tensor handle")
    return value


def encode(event, handles, wire):
    words = [resolve(word, handles) for word in event["words"]]
    kind, payload = event["payload"]["kind"], b""
    command = list(words)
    if kind == "literal-f32":
        need(words[0] == 1 and words[7] == 96, "original public1 literal payload position")
        payload = bytes.fromhex(event["payload"]["hex"])
        command[7] = wire.Payload(payload, 4)
    elif kind == "public-handle-list":
        row = event["payload"]
        need(words[0] in (34, 35) and words[2] == 96
             and row["count"] == len(row["roles"]) == 3, "original public34/35 whole parent table request")
        values = [row["count"]] + [resolve("$" + "{" + name + "}", handles) for name in row["roles"]]
        payload = struct.pack("<" + "Q" * len(values), *values)
        command[2] = wire.Payload(payload, 8)
    else:
        need(kind == "none", "one of the three complete original payload forms")
    raw = b"HTORCH03" + struct.pack("<3Q", 1, 96 + len(payload), 0) + struct.pack("<8Q", *words) + payload
    need(len(raw) <= 1 << 20 and wire.packet([tuple(command)]) == raw,
         "every complete original request byte equals independent literal99 encoding")
    return tuple(command), raw, words


def tensor_expected(value, expected, label):
    need(value["dtype"] == expected["dtype"] == 0 and value["shape"] == expected["shape"]
         and value["requires_grad"] == str(expected["requires_grad"])
         and value["logical_hex"] == expected["logical_hex"],
         "all fixed independent F32 shape, autograd role and logical bits: " + label)


def execute(run, item):
    recipe, full = item["recipe"], item["complete_public_plan"]
    need(run.memory.SOURCE == SOURCE and recipe["source"] == SOURCE,
         "only the same exact3434 core as the completed shared cold build")
    wire, boundary = run.wire, run.boundary
    handles, live, baselines, table_baselines, gradient_baselines, work_baselines = {}, [], {}, {}, {}, {}
    phases, observations, boundaries, pending = [], [], [], {}
    current = run.owner("initialize:committed")
    need(set(current) == {"pointer", "length", "bytes", "live"} and current["live"] == 1
         and current["pointer"] > 0 and current["length"] == len(current["bytes"]),
         "whole original native Owner record")
    initial = identity(current["bytes"])
    need(initial == run.memory.INITIAL, "exact original empty public initialization, not injected state")
    memory = run.memory.Memory(current["bytes"])
    need(memory.slots == 64 and memory.pool == 131072, "original initial capacity, unchanged growth policy")
    initial_empty = memory.empty()
    final_empty = None

    for event in full["events"]:
        label = event["label"]
        before = current
        command, request, words = encode(event, handles, wire)
        replies = run.call([command], label, 0)
        current = run.owner(label + ":committed")
        need(set(current) == {"pointer", "length", "bytes", "live"} and current["live"] == 1
             and current["pointer"] > 0 and current["length"] == len(current["bytes"]),
             "entire original committed Owner after each actual command")
        need(len(replies) == 1 and replies[0]["opcode"] == words[0], "one complete original successful response")
        answer = replies[0]
        if event.get("whole_owner_unchanged"):
            need(current["bytes"] == before["bytes"], "whole Owner unchanged by each separate query/read/audit")
        phases.append(dict(label=label, event_index=event["index"], opcode=words[0], expected_status=0,
                           request=identity(request), request_hex=request.hex(),
                           before=identity(before["bytes"]), after=identity(current["bytes"]),
                           replies=[dict(opcode=answer["opcode"], value=str(answer["value"]),
                                         payload_hex=answer["payload"].hex())],
                           complete_Owner_unchanged=current["bytes"] == before["bytes"]))
        memory = run.memory.Memory(current["bytes"])
        if event.get("bind_result"):
            role, token = event["bind_result"], answer["value"]
            need(type(token) is int and token > 0 and token >> 32 > 0
                 and (token >> 24 & 255) == 1 and token not in handles.values(),
                 "distinct actual full-generation public Tensor result")
            handles[role] = token
            live.append(role)
            first = memory.capture(token)["complete"]
            baselines[role] = first
            if event.get("expected_tensor"):
                tensor_expected(first, event["expected_tensor"], label)
            if event.get("private_binding_owner"):
                owner = memory.capture(handles[event["private_binding_owner"]])["complete"]
                od, gd = owner["complete_descriptor_words"], first["complete_descriptor_words"]
                need(od[45] == "1" and od[48] == first["node"] and od[49] == gd[40]
                     and gd[50] == gd[26] == "1", "public91 publishes the actual already-bound private gradient")
                gradient_baselines[role] = first
                if role.startswith("stack_"):
                    old = gradient_baselines["cat_grad_" + event["private_binding_owner"]]
                    need(old["handle"] != first["handle"] and old["node"] != first["node"]
                         and old["complete_descriptor_words"][27] != gd[27]
                         and old["complete_descriptor_words"][28] != gd[28],
                         "after clear, new root obtains distinct gradient node/Storage/Version while old public reference lives")
        else:
            need(answer["value"] == resolve(event["expected_value"], handles),
                 "complete original success value: " + label)

        if words[0] in (147, 202) and words[2] in (2, 3):
            got = memory.capture(words[3])
            value = got["complete"]
            tensor_expected(value, event["expected_tensor"], label)
            key = label.rsplit(":", 1)[0]
            if words[2] == 2:
                need(key not in pending, "one original pending query per observation")
                expected = struct.pack("<" + "Q" * len(value["complete_expected_public_query"]),
                                       *map(int, value["complete_expected_public_query"]))
                need(answer["payload"] == expected, "all public query fields equal independent actual Owner decode")
                pending[key] = dict(event=event["index"], capture=got, state=identity(current["bytes"]),
                                    query_payload_hex=answer["payload"].hex())
            else:
                first = pending.pop(key)
                need(first["event"] == event["index"] - 1 and first["capture"] == got
                     and first["state"] == identity(current["bytes"])
                     and answer["payload"].hex() == value["logical_hex"],
                     "entire unchanged query/read pair, complete metadata and all gathered logical bytes")
                observations.append(dict(label=key, state=identity(current["bytes"]),
                                         tensor=value, comparison=got["comparison"],
                                         public_protocol_opcode=words[0],
                                         query_event=first["event"], read_event=event["index"],
                                         complete_query_payload_hex=first["query_payload_hex"],
                                         complete_read_payload_hex=answer["payload"].hex()))

        if event.get("gradient_binding_after") == "absent":
            role = label.rsplit(":", 1)[1]
            owner = memory.capture(handles[role])["complete"]["complete_descriptor_words"]
            phase = label.split(":")[1]
            gradient = memory.capture(handles[phase + "_grad_" + role])["complete"]["complete_descriptor_words"]
            need(owner[45] == owner[48] == owner[49] == "0"
                 and gradient[26] == gradient[50] == "0",
                 "original92 clears all binding fields and private reference while held public gradient stays live")
        if event.get("released_role"):
            role = event["released_role"]
            need(role in live, "every acquired public reference released exactly once")
            live.remove(role)
        selected = [row for row in full["capture_boundaries"] if row["after_event"] == event["index"]]
        need(len(selected) <= 1, "at most one complete fixed boundary per event")
        if selected:
            observed = boundary.observe(current["bytes"], selected[0], handles, live, baselines,
                                        table_baselines, gradient_baselines, work_baselines, full, run.memory.Memory)
            for role, table in observed["table_records"].items():
                table_baselines.setdefault(role, table)
            for role, work in observed["complete_original_work_lifecycle"].items():
                work_baselines.setdefault(role, work["original_baseline"])
            if observed["complete_original_empty_Owner"] is not None:
                final_empty = observed["complete_original_empty_Owner"]
            boundaries.append(observed)
    need(len(phases) == 99 and len(observations) == 32 and len(boundaries) == 9
         and len(handles) == 10 and not live and not pending and final_empty is not None,
         "all99 normal events,32 complete tensors,nine whole boundaries and final cleanup")
    need([row["label"] for row in observations] == item["plan"]["complete_tensor_observation_labels"],
         "all complete observation positions match the fixed plan")
    return dict(schema="heptatorch.legacy202-catstack99.native-trajectory.v1",
                name=recipe["name"], recipe=recipe, reference=item["reference"], source=SOURCE,
                original_initial=initial, complete_initial_empty_Owner=initial_empty,
                complete_frames=phases, observations=observations, complete_boundary_observations=boundaries,
                all_returned_public_handles={k: str(v) for k, v in handles.items()},
                complete_original_table_baselines=table_baselines,
                complete_original_gradient_publication_baselines=gradient_baselines,
                complete_original_work_baselines=work_baselines,
                public_frames=100, nonempty_public_frames=99, owner_observations=100, rollback_frames=0,
                complete_final_empty_Owner=final_empty, final=identity(current["bytes"]),
                whole_actual_Owner_bytes_retained_by_original_CAS=True,
                expected_Owner_bytes_injected=False, source_growth_trials_sent_as_native_requests=False,
                original_hia_table_call_coverage_claimed_for_native=False,
                actual_Torch_executed=False, runtime_qualified=False, qualification="HOLD")
