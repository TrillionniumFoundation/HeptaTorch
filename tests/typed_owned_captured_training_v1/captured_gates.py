"""Bind frozen actual captured96, same-image transport, and every retained Owner."""
import hashlib
import importlib.util
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "tests/typed_owned_sgd_captured_v1/"
POPULATION_SHA = "cbffdc485f7550144b767974e33e8179b4f45470d913704e88dfc0485f1832b2"
NATIVE = dict(bytes=8781824, sha256="89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f")
SOURCE = dict(bytes=7169806, sha256="ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3")
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
PINS = {
    PACKAGE + "cases.py": (5154, "f88c05f691ed6135d72304f8c3437bbe68867009cd47f6812c9aa08d87859d70"),
    PACKAGE + "custody.py": (3079, "9648e86f93d7bce352e560d5111bf01c520a60105cc928f82da24836c65bd575"),
    PACKAGE + "reference.py": (12657, "1b5fcfcd3520b3971612f4d592fe4330c9063770d8d6b38cb870c9c34879a082"),
    PACKAGE + "run.py": (33446, "21d34283924777fde54f7a56c2e2b988b26a1b73ad01a29aa648f7377327d7d0"),
    PACKAGE + "owner_replay.py": (5999, "f73bc0cfcc5726419776203e7c89d4ac77dddc0abf4775772cfbced0d9a55566"),
    "tests/typed_sgd_v1/run.py": (26702, "7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42"),
    "tests/typed_backward_branching_v1/run.py": (21140, "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"),
    "tests/typed_backward_branching_v1/scenarios.py": (6741, "0350ff3a08fdcff70af093e5c5391523df548b0625cd77282b104bdc8cad6db1"),
    "tests/rankn_views/owner_cas.py": (3583, "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"),
    "tests/typed_owned_sgd_weight_decay_v1/reference.py": (23033, "e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4"),
    "tests/unified_owned_sgd_v1/gate_support.py": (10093, "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"),
    "tests/unified_owned_sgd_v1/stream_store.py": (8550, "b8480f442020e00f0a8ac00119b42a685f8182b30daf3bfc5b79e7f85f28a5d9"),
    "tests/rankn_expand_v1/reference.py": (19646, "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"),
    "compatibility/pytorch-official-wheel-members.json": (2227036, "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"),
    "tools/current_runtime/typed_owned_sgd_captured_v1/client.py": (3155, "7b240b56deae3e04accb0777ce531fbeb19377c30fad7f10acf020cbd2ce13e9"),
    "tools/current_runtime/typed_owned_sgd_captured_v1/protocol.json": (2781, "7f07e9aac0b08a0d3000d37b54f8e7af80d27645150f76d26e444b6997a93a11"),
    "tests/typed_view_vjp_common_v1/original/arena.py": (7010, "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45"),
    "tests/typed_view_vjp_common_v1/original/observer.py": (6156, "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"),
    "tests/typed_view_vjp_common_v1/original/wire/owner_client.py": (9780, "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
    "tests/typed_view_vjp_common_v1/original/wire/protocol.py": (4215, "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"),
}
ACTUAL_PRODUCERS = (
    PACKAGE + "reference.py", PACKAGE + "cases.py", PACKAGE + "custody.py",
    "tests/typed_owned_sgd_weight_decay_v1/reference.py",
)
NATIVE_PRODUCERS = tuple(PACKAGE + name for name in ("cases.py", "custody.py", "reference.py", "run.py")) + (
    "tests/typed_sgd_v1/run.py", "tests/typed_backward_branching_v1/run.py",
    "tests/rankn_views/owner_cas.py", "tools/current_runtime/typed_owned_sgd_captured_v1/client.py",
    "tools/current_runtime/typed_owned_sgd_captured_v1/protocol.json",
    "tests/typed_backward_branching_v1/scenarios.py",
    "tests/typed_owned_sgd_weight_decay_v1/reference.py",
)
DEPENDENCIES = ("arena.py", "observer.py", "wire/owner_client.py", "wire/protocol.py")
TOTALS = dict(parameter_updates=76, none_gradient_steps=296, caught_exceptions=72,
              exact_owner_refusals=1512, actual_torch_events_compared=960,
              actual_step_effects_compared=384, reference_mismatches=0,
              owner_observations=23596, frames=13206)


def pin(relative):
    size, digest = PINS[relative]
    return dict(bytes=size, sha256=digest)


def frozen_module(relative, name, matches, need):
    path = ROOT / relative
    matches(path, pin(relative))
    raw = path.read_bytes()
    need(len(raw) == PINS[relative][0] and hashlib.sha256(raw).hexdigest() == PINS[relative][1],
         "whole frozen module before execution: " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def framed(stream, magic, need):
    head = stream.read(16)
    need(len(head) == 16, "complete retained outer frame")
    found, size = struct.unpack("<8sQ", head)
    need(found == magic and 32 <= size <= 1 << 20, "bounded original transport frame")
    body = stream.read(size)
    need(len(body) == size, "complete retained frame body")
    return body


def transport(folder, case, observed, owners, load, need):
    """Bind actual recorded bytes to the original runner's calls and Owner pairs."""
    label = case["id"]
    record = load(label + "-transport", folder / "transport/transport.json")
    calls = load(label + "-calls", folder / "calls.json")
    count = case["frames"]
    need(record["executable_sha256"] == NATIVE["sha256"] and record["exit_code"] == 0
         and record["responses_before_stdin_eof"] and record["frames"] == len(record["rows"]) == len(calls) == count,
         "complete same-image process and frame census")
    need([row["frame"] for row in calls] == [row["frame"] for row in record["rows"]] == list(range(1, count + 1))
         and all(row["pid"] == record["pid"] and row["stdin_open"] for row in record["rows"])
         and all(row["pid"] == record["pid"] for row in owners), "one continuous native child per captured case")
    positions = {}
    for owner in owners:
        positions.setdefault((owner["label"], owner["frame"]), []).append(owner)
    steps = {row["label"]: row for row in observed["steps"]}
    seen_steps, refusals = set(), 0
    with (folder / "transport/requests.frames.bin").open("rb") as requests, \
            (folder / "transport/responses.frames.bin").open("rb") as responses:
        for call, row in zip(calls, record["rows"]):
            request = framed(requests, b"HTOWNR01", need)
            response = framed(responses, b"HTOWNS01", need)
            need(hashlib.sha256(request).hexdigest() == call["request_sha256"]
                 and hashlib.sha256(response).hexdigest() == call["response_sha256"]
                 and len(response) == row["response_bytes"], "whole recorded request and response hashes")
            magic, commands, size, reserved = struct.unpack_from("<8s3Q", request)
            need(magic == b"HTORCH03" and commands == call["commands"] and size == len(request)
                 and reserved == 0 and 32 + 64 * commands <= size, "original request envelope")
            requested = [struct.unpack_from("<8Q", request, 32 + 64 * at) for at in range(commands)]
            magic, version, entries, status = struct.unpack_from("<8s3Q", response)
            need(magic == b"HTORSP03" and version == 3
                 and status == call["actual_status"] == call["expected_status"], "exact original response status")
            parsed, at = [], 32
            for _ in range(entries):
                need(at + 32 <= len(response), "complete response record")
                opcode, error, value, length = struct.unpack_from("<4Q", response, at)
                at += 32
                need(error == 0 and at + length <= len(response), "complete response payload")
                parsed.append((opcode, value, response[at:at + length]))
                at += length
            need(at == len(response), "no unaccounted trailing response bytes")
            if status:
                need(entries == 0 and len(response) == 32, "refusal publishes no partial records")
                refusals += 1
            else:
                need([item[0] for item in parsed] == [item[0] for item in requested],
                     "all ordered command responses retained")
            if status or "whole_owner_unchanged" in call:
                need(call["whole_owner_unchanged"], "original whole-Owner equality predicate")
                before = positions.get((call["label"] + "-before", call["frame"] - 1), [])
                after = positions.get((call["label"] + "-after", call["frame"]), [])
                need(before and after, "both exact Owner observations retained")
                for first in before:
                    for last in after:
                        need(first["sha256"] == last["sha256"] and first["length"] == last["length"]
                             and first["pointer"] == call["pointer_before"]
                             and last["pointer"] == call["pointer_after"], "read-only whole Owner identity")
                        if status:
                            need(first["pointer"] == last["pointer"], "complete refusal preserves Owner pointer")
            if call["label"] in steps:
                need(len(requested) == len(parsed) == 1 and requested[0][0] == 72
                     and requested[0][2:] == (1, 0, 0, 0, 0, 0) and status == 0,
                     "captured outcome uses the original mode1 request")
                expected = observed["declared_captured_wire_outcome"] if call["label"] == "attempt-result" else \
                    dict(value=1, words=[1, 0, 0, 0, 0, 0, 0, 0])
                need(parsed[0][1] == expected["value"]
                     and parsed[0][2] == struct.pack("<8Q", *expected["words"]),
                     "original captured outcome and exact exception location")
                seen_steps.add(call["label"])
        need(not requests.read(1) and not responses.read(1), "exact whole transport stream census")
    need(seen_steps == set(steps) and refusals == case["exact_owner_refusals"],
         "all four captured outcomes and complete rollback denominator")


def verify(directory, evidence, native, load, matches, identity, need, private, private_prefix, owned_gates):
    """Only the declared captured96 scope is added to the unchanged ancestor gate."""
    need(native == NATIVE, "exact captured2299 native image")
    directory = Path(directory)
    reference_dir, raw_dir = directory / "captured-reference96", directory / "captured-native96"
    for relative in PINS:
        matches(ROOT / relative, pin(relative))
    fixtures = frozen_module(PACKAGE + "cases.py", "captured_integration_frozen_cases", matches, need)
    reader = frozen_module(PACKAGE + "run.py", "captured_integration_frozen_reader", matches, need)
    samples, observations, reference_binding = reader.read_reference(reference_dir, fixtures)
    ids = [sample["id"] for sample in samples]
    need(len(ids) == len(set(ids)) == 96 and fixtures.digest(samples) == fixtures.FROZEN_SHA256 == POPULATION_SHA,
         "exact complete ordered frozen captured96 population")
    result = load("captured96-native", raw_dir / "report.json")
    reference = load("captured96-reference", reference_dir / "report.json")
    need(result["schema"] == "heptatorch.typed-owned-sgd-captured.native.v1"
         and result["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_CAPTURED_SGD"
         and result["complete96"] and result["cases_executed"] == 96
         and result["selected_case_ids"] == ids and not result["unexecuted_case_ids"]
         and [row["id"] for row in result["cases"]] == ids
         and {key: result["binary"][key] for key in NATIVE} == native
         and all(result[key] for key in ("all_inputs_unchanged", "all_selected_cases_executed",
                     "all_selected_cases_reclaimed", "actual_reference_compared"))
         and not result["actual_torch_executed_this_run"] and not result["full_pytorch_rewrite_complete"],
         "whole same-image captured gate with its original bounded claim")
    need(result["state_view_operation"] ==
         "159 identity permutation compared with frozen actual identity_as_strided geometry",
         "actual retained momentum view contract")
    matches(result["binary"]["path"], native)
    binary_dir = Path(result["binary"]["path"]).parent
    source_paths = [ROOT / item for item in NATIVE_PRODUCERS]
    source_paths += [binary_dir / name for name in ("runtime.hepta", "build.json")]
    need(set(result["producer_files"]) == {str(path) for path in source_paths},
         "complete original native producer census")
    for path, expected in result["producer_files"].items():
        need(expected["path"] == path, "literal declared producer path")
        matches(path, expected)
    matches(binary_dir / "runtime.hepta", SOURCE)
    need(set(result["dependencies"]) == set(DEPENDENCIES), "complete original borrowed reader census")
    for name in DEPENDENCIES:
        expected = result["dependencies"][name]
        path = ROOT / "tests/typed_view_vjp_common_v1/original" / name
        need(expected["path"] == str(path), "exact borrowed reader path")
        matches(path, expected)
    producer_paths = []
    for index, relative in enumerate(NATIVE_PRODUCERS):
        path = raw_dir / "producer" / (str(index).zfill(2) + "-" + Path(relative).name)
        matches(path, pin(relative)); producer_paths.append(path.name)
    need({path.name for path in (raw_dir / "producer").iterdir()} == set(producer_paths),
         "whole preserved native producer copies")
    need(reference["coverage"] == fixtures.coverage(samples)
         and reference["population_sha256"] == result["actual_reference"]["population_sha256"] ==
         reference_binding["population_sha256"] == POPULATION_SHA
         and reference["actual_caught_exceptions"] == 72 and reference["complete_none_controls"] == 24,
         "unchanged complete actual96 coverage")
    for name in ("report", "observations"):
        path = reference_dir / ("report.json" if name == "report" else "observations.jsonl.gz")
        matches(path, result["actual_reference"][name])
        matches(path, reference_binding[name])
    matches(reference_dir / "observations.jsonl.gz", reference["observations"])
    need(reference["source_files"] == {relative: PINS[relative][1] for relative in ACTUAL_PRODUCERS},
         "all original actual-reference producers fixed")
    custody = reference["custody_derivation"]
    need(custody["modified_expressions"] == 1 and custody["complete_original_function_inverse_equal"]
         and custody["all_seven_input_metadata_fields_and_complete_sha_bytes_checked"]
         and custody["entire_installed_member_reader_unchanged"] and custody["torch_algorithm_unchanged"]
         and custody["original_support_sha256"] == PINS["tests/unified_owned_sgd_v1/gate_support.py"][1]
         and custody["original_stream_store_sha256"] == PINS["tests/unified_owned_sgd_v1/stream_store.py"][1]
         and reference["all_inputs_rechecked"] == dict(files=9, complete_bytes=211839738, wheel_bytes=WHEEL["bytes"]),
         "whole original official-custody derivation and all input bytes")
    argv = reference["process"]["argv"]
    need(argv.count("--wheel") == 1 and argv.index("--wheel") + 1 < len(argv), "declared complete official wheel input")
    matches(argv[argv.index("--wheel") + 1], WHEEL)
    before = load("captured96-installed-before", reference_dir / "installed-before.json")
    after = load("captured96-installed-after", reference_dir / "installed-after.json")
    anchor = load("captured96-official-members", ROOT / "compatibility/pytorch-official-wheel-members.json")
    expected_members = {name: {key: value[key] for key in ("bytes", "sha256")}
                        for name, value in anchor["members"].items()
                        if value["kind"] == "file" and not name.endswith(".dist-info/RECORD")}
    need(before == after and before["count"] == len(before["members"]) == 12567
         and before["members"] == expected_members
         and reference["wheel"] == {key: anchor["wheel"][key] for key in WHEEL} == WHEEL,
         "all 12567 original official installed members before and after")
    if private:
        need(reference["process"]["prefix"] == private_prefix,
             "captured96 actual Torch ran in the qualified private environment")
    totals = dict.fromkeys(TOTALS, 0)
    summaries = []
    for sample, observed, case in zip(samples, observations, result["cases"]):
        folder = raw_dir / sample["id"]
        need(observed["id"] == case["id"] == sample["id"] and observed["input"] == sample
             and observed["input_sha256"] == fixtures.digest(sample), "exact per-case actual input identity")
        expected_steps = [dict(step, error=None if step["error"] is None else
                              {key: step["error"][key] for key in ("type", "message")}) for step in observed["steps"]]
        steps = load(sample["id"] + "-steps", folder / "steps.json")
        events = load(sample["id"] + "-events", folder / "events.json")
        owners = load(sample["id"] + "-owners", folder / "owners.json")
        inventory = load(sample["id"] + "-state-inventory", folder / "state-inventory.json")
        need(steps == expected_steps and len(steps) == 4
             and all(step["original_gradients_unchanged"] for step in steps),
             "complete actual step effects, exact RuntimeError text and unchanged gradients")
        need([event["label"] for event in events] == fixtures.LABELS
             and len(events) == 10 and all(all(event[key] for key in (
                 "actual_state_mapping_equal", "actual_torch_images_equal", "actual_visible_key_order_equal",
                 "all_public_metadata_equal", "complete_owner_census")) for event in events)
             and all(event["live_tensors"] == len(actual["images"])
                     and event["optimizer_alive"] == actual["optimizer_alive"]
                     for event, actual in zip(events, observed["events"])),
             "all ten actual tensor, state, key-order and lifetime events")
        need(inventory and all(row["parameter"] in {item["name"] for item in sample["parameters"]}
             and len(row["words"]) == 4 and row["words"][1] in (0, 1)
             and (not row["words"][2] or row["words"][1])
             and (not row["words"][3] or row["words"][2]) for row in inventory),
             "retained absent, empty and momentum state inventories")
        updates = sum(sum(step["parameter_version_deltas"].values()) for step in steps)
        none_steps = 2 + int(not sample["bootstrap_active"]) + int(not sample["attempt_active"])
        errors = sum(step["status"] == "raised" for step in steps)
        need(case["status"] == "PASS_NATIVE_AND_ACTUAL_CAPTURED_SGD_CASE"
             and case["complete_reclamation"] and case["all_eight_tables_accounted"]
             and case["reference_mismatches"] == 0 and case["actual_torch_events_compared"] == 10
             and case["actual_step_effects_compared"] == 4 and case["parameter_updates"] == updates
             and case["none_gradient_steps"] == none_steps and case["caught_exceptions"] == errors
             and case["exact_owner_refusals"] == 15 + int(bool(sample["attempt_active"]))
             and len(owners) == case["owner_observations"] > 0 and case["frames"] > 0,
             "complete per-case update, skip, failure, reclamation and variable Owner counts")
        transport(folder, case, observed, owners, load, need)
        for key in totals:
            totals[key] += case[key]
        attempt = next(step for step in observed["steps"] if step["label"] == "attempt-result")
        summaries.append(dict(id=sample["id"], status=attempt["status"],
            parameter_updates_before_caught_exception=sum(attempt["parameter_version_deltas"].values()),
            existing_buffer_version_increments=sum(attempt["existing_buffer_version_deltas"].values()),
            newly_visible_buffers_after_attempt=len(attempt["newly_visible_buffers"]),
            empty_state_entries_after_attempt=sum(value["present"] and value["fields"] == []
                                                   for value in attempt["states_after"].values())))
    need(totals == TOTALS and reference["actual_cases"] == summaries,
         "whole frozen captured population denominators and actual side-effect summaries")
    need(all(result[key] == value for key, value in totals.items() if key != "owner_observations"),
         "whole native summary equals every executed case")
    replay = load("captured96-owner-replay", directory / "captured-owner-replay96.json")
    storage = result["owner_storage"]
    need(replay["schema"] == "heptatorch.typed-owned-sgd-captured.owner-replay.v1"
         and replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK" and replay["cases"] == 96
         and replay["native_report"] == identity(raw_dir / "report.json")
         and replay["owner_observations"] == storage["actual_observations"] == TOTALS["owner_observations"]
         and replay["all_selected_case_snapshots_read"] and replay["exact_manifest_and_block_census"]
         and storage["full_raw_owner_bytes_retained"] and not replay["actual_native_executed"]
         and not replay["actual_torch_executed"], "complete retained whole-Owner replay binding")
    matches(ROOT / (PACKAGE + "owner_replay.py"), replay["producer"])
    matches(ROOT / "tests/rankn_views/owner_cas.py", replay["cas_reader"])
    for key in ("cumulative_raw_bytes", "unique_owners", "unique_blocks"):
        need(replay[key] == storage[key], "whole captured Owner replay denominator: " + key)
    raw_check = owned_gates.bind_raw(raw_dir, result, matches, identity, need, count_per_case=None)
    for path in sorted(reference_dir.rglob("*")):
        need(not path.is_symlink(), "ordinary retained actual-reference file")
        if path.is_file():
            matches(path, identity(path))
    return dict(cases=96, population_sha256=POPULATION_SHA, **TOTALS,
                same_native_image=native, official_installed_members_before_after=12567,
                private_reference_verified=bool(private), actual_reference_run_retained=True,
                native_gate_reran_torch=False, all_reported_original_inputs_bound=True,
                all_native_transport_bytes_checked=True, complete_physical_cas_rechecked=raw_check,
                variable_per_case_owner_counts=True, mode=1, kind=3, opcode=72,
                state_kinds=["absent", "empty", "momentum"],
                exact_runtime_error_messages=True, partial_optimizer_side_effects_compared=True,
                transport_failures_keep_complete_owner_rollback=True,
                full_pytorch_rewrite_complete=False, repository_default_promoted=False)
