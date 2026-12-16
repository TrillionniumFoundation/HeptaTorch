"""Pure per-call conversion of the frozen lifecycle backward schedule to opcode60012."""
import collections

OPCODE = 60012
INTERFACE = "60012-v1-action1"
MODE_KEYS = {"deterministic_algorithms", "fill_uninitialized_memory", "warn_only"}
WIRE_RECORD = dict(words=8, bytes=64, opcode=60012, version=1, action=1,
    fields=["opcode", "version", "action", "public_handle", "optional_seed_handle",
            "retain_graph", "deterministic_algorithms", "fill_uninitialized_memory"],
    boolean_words=[5, 6, 7], actual_response_opcode=60012)


def need(ok, reason):
    if not ok:
        raise ValueError("explicit F32 wire adapter: " + reason)


def validate_mode(mode):
    need(type(mode) is dict and set(mode) == MODE_KEYS
         and all(type(value) is bool for value in mode.values()) and mode["warn_only"] is False,
         "exact independently selected boolean factory mode")
    return dict(mode)


def mode_from_values(deterministic, fill):
    need(type(deterministic) is type(fill) is int
         and deterministic in (0, 1) and fill in (0, 1), "literal two-bit public mode selection")
    return dict(deterministic_algorithms=bool(deterministic),
                fill_uninitialized_memory=bool(fill), warn_only=False)


def add_mode_arguments(parser):
    parser.add_argument("--deterministic-algorithms", type=int, choices=(0, 1), required=True)
    parser.add_argument("--fill-uninitialized-memory", type=int, choices=(0, 1), required=True)


def mode_arguments(mode):
    mode = validate_mode(mode)
    return ["--deterministic-algorithms", str(int(mode["deterministic_algorithms"])),
            "--fill-uninitialized-memory", str(int(mode["fill_uninitialized_memory"]))]


def prepare(commands, mode):
    mode = validate_mode(mode)
    original, actual, entries = list(commands), [], []
    for index, command in enumerate(original):
        need(isinstance(command, (list, tuple)) and command, "complete original command sequence")
        need(command[0] != OPCODE, "caller supplies the unchanged original lifecycle recipe entry")
        values = tuple(command)
        backward = None
        if len(values) == 4 and values[0] == 57 and all(type(word) is int for word in values):
            backward = values[1:]
        elif (len(values) == 8 and values[0] in (217, 221)
              and values[1:3] == (2, 1) and values[6:] == (0, 0)
              and all(type(word) is int for word in values)):
            backward = values[3:6]
        if backward is not None and backward[0] > 0 and backward[1] >= 0 and backward[2] in (0, 1):
            target, seed, keep = backward
            values = (OPCODE, 1, 1, target, seed, keep,
                      int(mode["deterministic_algorithms"]), int(mode["fill_uninitialized_memory"]))
            entries.append(dict(request_index=index, recipe_entry=command[0],
                                complete_recipe_backward_request=list(command),
                                complete_actual_wire_backward_request=list(values)))
        actual.append(values)
    return original, actual, entries


def call(base_call, commands, label, status, mode, records, packet, sha, frame_before):
    mode = validate_mode(mode)
    original, actual, entries = prepare(commands, mode)
    need(type(frame_before) is int and frame_before >= 0 and type(records) is list,
         "actual original frame counter and retained request ledger")
    if entries:
        need(status in (0, 7), "only the original committed or late-refused case backward frame")
    replies = base_call(actual, label, status=status)
    if entries:
        need((status == 0 and len(entries) == len(actual) == len(replies) == 1)
             or (status == 7 and len(entries) == 3 and replies == []),
             "six single committed frames or the original three-backward late rollback")
        recipe_packet, actual_packet = packet(original), packet(actual)
        recipe_identity = dict(bytes=len(recipe_packet), sha256=sha(recipe_packet))
        actual_identity = dict(bytes=len(actual_packet), sha256=sha(actual_packet))
        need(recipe_packet != actual_packet, "actual wire bytes differ from the original recipe entry")
        for entry in entries:
            response_opcode = None if status else replies[entry["request_index"]]["opcode"]
            need(status or (response_opcode == OPCODE
                            and replies[entry["request_index"]]["value"] == 1
                            and replies[entry["request_index"]]["payload"] == b""),
                 "actual committed response retains opcode60012 and literal original completion")
            records.append(dict(frame=frame_before + 1, label=label, expected_status=status,
                factory_mode=mode, actual_response_opcode=response_opcode,
                complete_recipe_frame=recipe_identity, complete_actual_frame=actual_identity,
                raw_response_opcode_relabelled=False, **entry))
    return replies


def case_result(original, recipe, records, mode):
    mode = validate_mode(mode)
    need(original["id"] == recipe["id"] and original["status"] == "PASS"
         and original["entry_order"] == list(recipe["entry_order"])
         and original["rollback_entries"] == list(recipe["entry_order"])
         and original["successful_backwards"] == 6 and original["rolled_back_backward_requests"] == 3
         and original["full_late_rollback"] is True and len(records) == 9,
         "whole unchanged original lifecycle result and all nine translated requests")
    expected = []
    for index in range(3):
        expected.append((recipe["entry_order"][index % 3], int(recipe["keeps"][index]), 0,
                         recipe["id"] + f":commit-backward-{index}", 0))
    for index, entry in enumerate(recipe["entry_order"]):
        expected.append((entry, 1, 7,
            recipe["id"] + ":three-backwards-clear-get-view-late-rollback", index))
    for index in range(3, 6):
        expected.append((recipe["entry_order"][index % 3], int(recipe["keeps"][index]), 0,
                         recipe["id"] + f":commit-backward-{index}", 0))
    targets = set()
    for record, (entry, keep, status, label, request_index) in zip(records, expected):
        wire = record["complete_actual_wire_backward_request"]
        need(len(wire) == 8 and wire[:3] == [OPCODE, 1, 1]
             and wire[5:] == [keep, int(mode["deterministic_algorithms"]),
                             int(mode["fill_uninitialized_memory"])]
             and type(wire[3]) is type(wire[4]) is int and wire[3] > 0 and wire[4] > 0,
             "complete per-call wire words carry the actual target, seed and explicit flags")
        expected_recipe = [57, wire[3], wire[4], keep] if entry == 57 else \
                          [entry, 2, 1, wire[3], wire[4], keep, 0, 0]
        need(record["recipe_entry"] == entry
             and record["complete_recipe_backward_request"] == expected_recipe
             and record["request_index"] == request_index and record["expected_status"] == status
             and record["label"] == label and record["factory_mode"] == mode
             and record["actual_response_opcode"] == (None if status else OPCODE)
             and record["raw_response_opcode_relabelled"] is False,
             "every original recipe schedule and actual wire response remain explicitly distinguished")
        targets.add(tuple(wire[3:5]))
    frames = [record["frame"] for record in records]
    need(len(targets) == 1
         and frames[0] < frames[1] < frames[2] < frames[3] == frames[4] == frames[5]
         < frames[6] < frames[7] < frames[8],
         "one real target/seed and exact seven original case backward frame boundaries")
    return dict(schema="heptatorch.f32-explicit-wire-modes.lifecycle-case.v1",
        id=original["id"], factory_mode=mode, actual_backward_interface=INTERFACE,
        complete_original_lifecycle_result=original,
        original_entry_fields_describe_recipe_schedule_only=True,
        actual_legacy_backward_forms_qualified=False,
        complete_wire_backward_receipts=records,
        actual_wire_backward_requests=9, actual_wire_backward_commits=6,
        actual_wire_backward_requests_in_rolled_back_frames=3,
        raw_response_opcode_relabelled=False)


def coverage(records, count, mode):
    mode = validate_mode(mode)
    need(type(count) is int and count > 0 and len(records) == 9 * count,
         "entire explicit-wire request denominator")
    committed = [row for row in records if row["expected_status"] == 0]
    rolled_back = [row for row in records if row["expected_status"] == 7]
    need(len(committed) == 6 * count and len(rolled_back) == 3 * count
         and len(committed) + len(rolled_back) == len(records)
         and all(row["factory_mode"] == mode and row["raw_response_opcode_relabelled"] is False
                 and row["complete_actual_wire_backward_request"][:3] == [OPCODE, 1, 1]
                 and row["complete_actual_wire_backward_request"][6:] ==
                     [int(mode["deterministic_algorithms"]), int(mode["fill_uninitialized_memory"])]
                 for row in records)
         and all(row["actual_response_opcode"] == OPCODE for row in committed)
         and all(row["actual_response_opcode"] is None for row in rolled_back),
         "all explicit requests, successful opcode60012 responses and no partial rollback responses")
    commit_schedule = collections.Counter(row["recipe_entry"] for row in committed)
    rollback_schedule = collections.Counter(row["recipe_entry"] for row in rolled_back)
    need(commit_schedule == {entry: 2 * count for entry in (57, 217, 221)}
         and rollback_schedule == {entry: count for entry in (57, 217, 221)},
         "the complete original three-entry recipe schedule is retained")
    return dict(cases=count, factory_mode=mode, actual_backward_interface=INTERFACE,
        wire_record=WIRE_RECORD,
        actual_wire_backward_requests=9 * count, actual_wire_backward_commits=6 * count,
        actual_wire_backward_requests_in_rolled_back_frames=3 * count,
        actual_successful_response_opcodes={str(OPCODE): 6 * count},
        complete_original_recipe_commit_schedule={str(key): value for key, value in sorted(commit_schedule.items())},
        complete_original_recipe_rollback_schedule={str(key): value for key, value in sorted(rollback_schedule.items())},
        original_entry_schedule_is_actual_legacy_backward_coverage=False,
        actual_legacy_backward_forms_qualified=False, raw_response_opcode_relabelled=False)
