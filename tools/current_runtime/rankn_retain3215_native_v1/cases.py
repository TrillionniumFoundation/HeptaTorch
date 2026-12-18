"""Strict expected-data decoder for retained-gradient native recipes.

source_recipe(packet, initial, profile) receives complete JSON bytes and the
actual original initialized Owner bytes. It does not launch or write to a
native process. The caller admits physical inputs with its pinned, stable,
no-symlink reader. This module also verifies packet bytes against the profile.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import stat
import struct

U64_MAX = (1 << 64) - 1
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
HEX = re.compile(r"(?:[0-9a-f]{2})*\Z")
DECIMAL = re.compile(r"(?:0|[1-9][0-9]*)\Z")
NORMALIZATION = (
    "truncate or extend with zero bytes to result_length before applying "
    "every recorded difference"
)
REPORT_SCHEMA = "heptatorch.rankn-retain.actual-historical-public-source-case.v1"
REPORT_STATUS = "PASS_COMPLETE_FINITE_HISTORICAL_PUBLIC_SOURCE_MODEL"
HISTORICAL_SOURCE = {
    "bytes": 10471982,
    "sha256": "71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5",
}
HISTORICAL_PARENT = {
    "bytes": 10443083,
    "sha256": "95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188",
}
HISTORICAL_INITIAL = {
    "bytes": 305808,
    "sha256": "78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a",
}

class DecodeError(ValueError):
    pass

def need(condition, message):
    if not condition:
        raise DecodeError(message)

def record(value, keys, where, exact=True):
    need(type(value) is dict, where + ": object required")
    required = set(keys)
    correct = set(value) == required if exact else required <= set(value)
    need(correct, where + ": unexpected or missing fields")
    return value

def count(value, where):
    need(type(value) is int and value >= 0, where + ": nonnegative integer required")
    return value

def u64(value, where):
    need(type(value) is str and DECIMAL.fullmatch(value) is not None,
         where + ": canonical decimal string required")
    result = int(value)
    need(result <= U64_MAX, where + ": u64 overflow")
    return result

def checked_identity(value, where):
    record(value, ("bytes", "sha256"), where)
    count(value["bytes"], where + ".bytes")
    need(type(value["sha256"]) is str and SHA256.fullmatch(value["sha256"]) is not None,
         where + ": lowercase SHA256 required")
    return value

def identity(data):
    need(type(data) is bytes, "identity: immutable complete bytes required")
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def same_identity(actual, expected, where):
    checked_identity(actual, where + ".actual")
    checked_identity(expected, where + ".expected")
    need(actual == expected, where + ": complete identity mismatch")

def checked_hex(value, where):
    need(type(value) is str and HEX.fullmatch(value) is not None,
         where + ": canonical lowercase even hexadecimal required")
    return bytes.fromhex(value)

def pinned_hex(value, expected, where):
    result = checked_hex(value, where)
    same_identity(identity(result), expected, where)
    return result

def word(data, offset, where):
    need(type(offset) is int and 0 <= offset <= len(data) - 8,
         where + ": complete u64 outside bytes")
    return int.from_bytes(data[offset:offset + 8], "little")

def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "JSON duplicate object key: " + key)
        result[key] = value
    return result

def finite_float(text):
    value = float(text)
    need(math.isfinite(value), "JSON nonfinite number")
    return value

def forbidden_constant(text):
    raise DecodeError("JSON nonstandard constant: " + text)

def check_json_strings(value):
    if type(value) is str:
        need(not any(0xD800 <= ord(c) <= 0xDFFF for c in value),
             "JSON unpaired surrogate")
    elif type(value) is list:
        for item in value:
            check_json_strings(item)
    elif type(value) is dict:
        for key, item in value.items():
            check_json_strings(key)
            check_json_strings(item)

def parse_packet(packet):
    need(type(packet) is bytes, "packet must be complete raw JSON bytes")
    try:
        result = json.loads(
            packet.decode("utf-8", "strict"),
            object_pairs_hook=no_duplicate_keys,
            parse_int=int, parse_float=finite_float,
            parse_constant=forbidden_constant,
        )
    except (UnicodeError, json.JSONDecodeError) as error:
        raise DecodeError("strict UTF-8 JSON: " + str(error)) from error
    check_json_strings(result)
    need(type(result) is dict, "source packet must be a JSON object")
    return result

def decode_delta(initial, initial_identity, state_key, row):
    where = "complete_states." + state_key
    need(type(state_key) is str and SHA256.fullmatch(state_key) is not None,
         where + ": invalid state key")
    record(row, ("identity", "roles", "complete_delta_from_initial"), where)
    target = checked_identity(row["identity"], where + ".identity")
    need(state_key == target["sha256"], where + ": key is not the complete state SHA")
    need(type(row["roles"]) is list and
         all(type(x) is str and len(x) > 0 for x in row["roles"]),
         where + ": complete string role labels")
    d = record(
        row["complete_delta_from_initial"],
        ("base", "result", "result_length", "full_bytes_compared",
         "base_normalization", "truncated_base_tail_hex", "complete_byte_differences"),
        where + ".delta",
    )
    same_identity(d["base"], initial_identity, where + ": original initial base")
    same_identity(d["result"], target, where + ": delta result")
    size = count(d["result_length"], where + ".result_length")
    need(size == target["bytes"], where + ": result length differs from identity")
    need(count(d["full_bytes_compared"], where + ".full_bytes_compared") == size,
         where + ": not all result bytes compared")
    need(d["base_normalization"] == NORMALIZATION, where + ": normalization")
    tail = checked_hex(d["truncated_base_tail_hex"], where + ".truncated_base_tail_hex")
    expected_tail = initial[size:] if size < len(initial) else b""
    need(tail == expected_tail, where + ": entire truncated original tail differs")
    result = bytearray(initial[:size])
    if size > len(result):
        result.extend(b"\0" * (size - len(result)))
    diffs = d["complete_byte_differences"]
    need(type(diffs) is list, where + ": complete difference list required")
    previous_end = 0
    changed_bytes = 0
    for index, item in enumerate(diffs):
        path = where + ".difference[" + str(index) + "]"
        record(item, ("offset", "before_hex", "after_hex"), path)
        offset = count(item["offset"], path + ".offset")
        before = checked_hex(item["before_hex"], path + ".before_hex")
        after = checked_hex(item["after_hex"], path + ".after_hex")
        need(len(before) == len(after) and len(before) > 0,
             path + ": nonempty equal byte lengths required")
        end = offset + len(before)
        need(offset >= previous_end and end <= size, path + ": ordered disjoint in-bounds span")
        need(bytes(result[offset:end]) == before, path + ": complete before bytes")
        result[offset:end] = after
        previous_end = end
        changed_bytes += len(after)
    complete = bytes(result)
    same_identity(identity(complete), target, where + ": entire reconstructed result")
    return complete, {
        "state_key": state_key, "identity": copy.deepcopy(target),
        "roles": copy.deepcopy(row["roles"]),
        "base": copy.deepcopy(initial_identity), "full_bytes_compared": size,
        "difference_records": len(diffs), "recorded_difference_bytes": changed_bytes,
        "truncated_original_tail_bytes": len(tail),
        "all_original_before_bytes_checked": True,
        "entire_reconstructed_result_checked": True,
    }

def request_bytes(history, where):
    data = pinned_hex(history["request_hex"], history["request"], where + ".request")
    need(len(data) >= 32 and data[:8] == b"HTORCH03", where + ": request header")
    rows = history["request_words"]
    need(type(rows) is list and len(rows) > 0, where + ": command rows")
    n = word(data, 8, where)
    need(n == 1 and n == len(rows) and word(data, 16, where) == len(data) and
         word(data, 24, where) == 0 and 32 + 64 * n <= len(data),
         where + ": complete request header and command region")
    for row_index, row in enumerate(rows):
        need(type(row) is list and len(row) == 8, where + ": eight command words")
        for column, value in enumerate(row):
            need(u64(value, where + ".request_words") ==
                 word(data, 32 + 64 * row_index + 8 * column, where),
                 where + ": exact command u64 bytes")
    return data, n

def entry_response(data, number_of_commands, declared_status, expected_opcode, where):
    need(number_of_commands == 1 and len(data) >= 64 and data[:8] == b"HTORSP03",
         where + ": complete single-command internal response")
    need(word(data, 8, where) == 3 and word(data, 16, where) <= 1,
         where + ": internal response version/count")
    need(word(data, 24, where) == declared_status, where + ": internal response status")
    need(word(data, 32, where) == expected_opcode and
         word(data, 40, where) == declared_status,
         where + ": complete original item opcode/status")
    need(len(data) == 64 + word(data, 56, where),
         where + ": entire variable-length response payload consumed")
    if declared_status == 0:
        need(word(data, 16, where) == 1, where + ": command succeeded")

def reply_error(status):
    return b"HTORSP03" + struct.pack("<QQQ", 3, 0, status)

HISTORY_KEYS = (
    "label", "request_words", "request", "request_hex", "before", "after",
    "attempts", "status", "response", "response_hex", "value", "error", "family",
)
ATTEMPT_KEYS = (
    "ordinal", "slots", "pool", "cloned", "entry_returned", "entry_status",
    "entry_response", "entry_response_hex", "complete_trial_state",
    "hint_slots", "hint_pool", "semantic_error_commit", "entry_source_instructions",
)
ENTRY_KEYS = (
    "stage", "entry", "source", "request", "request_hex", "complete_cloned_state",
    "complete_trial_state", "entry_return", "complete_entry_response",
    "complete_entry_response_hex", "source_instructions",
)

def source_recipe(packet, initial, profile):
    """Return the original run_case recipe plus complete decoder evidence.

    packet must contain the complete raw JSON bytes. The caller admits its
    physical file with a pinned, stable, no-symlink read. profile binds the
    exact report, parent/candidate source, initialization and finite counts.
    """
    record(profile, (
        "name", "schema", "status", "mode", "source", "source_functions",
        "parent_source", "initial", "report_identity", "expected_counts",
    ), "profile", exact=False)
    need(type(profile["name"]) is str and profile["name"], "profile name")
    need(count(profile["source_functions"], "profile source functions") > 0,
         "profile source function count")
    checked_identity(profile["source"], "profile candidate source")
    checked_identity(profile["parent_source"], "profile parent source")
    checked_identity(profile["initial"], "profile original initial")
    same_identity(identity(packet), profile["report_identity"], "complete source report")
    same_identity(identity(initial), profile["initial"], "caller original initialized Owner")
    report = parse_packet(packet)
    record(report, (
        "schema", "status", "case", "mode", "source", "original_initial",
        "complete_original_initial_state_hex", "complete_states",
        "public_source_histories", "complete_original_entry_attempts",
        "phases", "complete_native_replay_frames", "complete_tensor_observations",
        "complete_final_empty_Owner", "final",
    ), "source report", exact=False)
    for key in ("schema", "status", "mode"):
        need(report[key] == profile[key], "fixed report " + key)
    same_identity(report["source"], profile["source"], "exact candidate source")
    same_identity(report["original_initial"], profile["initial"], "report initial pin")
    original = pinned_hex(report["complete_original_initial_state_hex"],
                          report["original_initial"], "entire original initial")
    need(original == initial, "entire report initial equals original initialization fixture")
    case = report["case"]
    need(type(case) is dict, "complete case object")
    slots = count(case["initial_slots"], "case initial slots")
    pool = count(case["initial_pool"], "case initial pool")
    expected = record(
        profile["expected_counts"],
        ("commands", "attempts", "states", "phases", "tensors"),
        "expected complete counts",
    )
    for key, value in expected.items():
        need(count(value, "expected " + key) > 0, "positive expected " + key)
    histories = report["public_source_histories"]
    originals = report["complete_original_entry_attempts"]
    phases = report["phases"]
    native_frames = report["complete_native_replay_frames"]
    observations = report["complete_tensor_observations"]
    for label, value, n in (
        ("histories", histories, expected["commands"]),
        ("original entry attempts", originals, expected["attempts"]),
        ("phases", phases, expected["phases"]),
        ("native frames", native_frames, expected["commands"]),
        ("tensor observations", observations, expected["tensors"]),
    ):
        need(type(value) is list and len(value) == n, "complete " + label + " census")
    need(expected["commands"] == expected["phases"], "one phase per public frame")
    state_rows = report["complete_states"]
    need(type(state_rows) is dict and len(state_rows) == expected["states"],
         "complete source state census")
    states = {}
    complete_state_report = []
    for state_key, row in state_rows.items():
        decoded, audit = decode_delta(initial, profile["initial"], state_key, row)
        states[state_key] = decoded
        complete_state_report.append(audit)
    used_states = set()
    def state_ref(ref, where):
        checked_identity(ref, where)
        if ref == profile["initial"]:
            result = initial
        else:
            need(ref["sha256"] in states, where + ": referenced complete state is missing")
            result = states[ref["sha256"]]
        need(len(result) == ref["bytes"], where + ": complete state byte length")
        used_states.add(ref["sha256"])
        return result

    before = initial
    before_id = profile["initial"]
    cursor = 0
    growth_retries = 0
    rejected_public_frames = 0
    recipe_frames = []
    frame_audit = []
    for frame_index, (history, phase, frame) in enumerate(zip(histories, phases, native_frames)):
        where = "history[" + str(frame_index) + "]"
        record(history, HISTORY_KEYS, where)
        label = history["label"]
        need(type(label) is str and label, where + ": label")
        record(phase, ("label", "before", "after", "history_index"), where + ".phase")
        record(frame, ("label", "request_hex", "expected_response_hex",
                       "expected_status", "expected_committed_state"), where + ".native")
        need(phase["label"] == label and frame["label"] == label, where + ": all labels")
        need(type(phase["history_index"]) is int and phase["history_index"] == frame_index,
             where + ": exact zero-based phase index")
        same_identity(history["before"], before_id, where + ": previous committed state")
        need(state_ref(history["before"], where + ".before") == before,
             where + ": complete before bytes")
        same_identity(phase["before"], history["before"], where + ": phase before")
        same_identity(phase["after"], history["after"], where + ": phase after")
        same_identity(frame["expected_committed_state"], history["after"],
                      where + ": native expected Owner")
        after = state_ref(history["after"], where + ".after")
        request, number_of_commands = request_bytes(history, where)
        need(frame["request_hex"] == history["request_hex"], where + ": native entire request")
        public_response = pinned_hex(history["response_hex"], history["response"],
                                     where + ".public_response")
        need(frame["expected_response_hex"] == history["response_hex"],
             where + ": native entire public response")
        status = u64(history["status"], where + ".status")
        need(frame["expected_status"] == history["status"], where + ": native public status")
        attempts = history["attempts"]
        need(type(attempts) is list and attempts, where + ": complete nonempty attempts")
        complete_attempt_bytes = []
        attempt_bindings = []
        for ordinal, attempt in enumerate(attempts):
            path = where + ".attempt[" + str(ordinal) + "]"
            record(attempt, ATTEMPT_KEYS, path, exact=False)
            need(type(attempt["ordinal"]) is int and attempt["ordinal"] == ordinal,
                 path + ": original ordinal")
            attempt_slots = u64(attempt["slots"], path + ".slots")
            attempt_pool = u64(attempt["pool"], path + ".pool")
            need((attempt_slots, attempt_pool) == (slots, pool),
                 path + ": exact session capacity sequence")
            cloned = state_ref(attempt["cloned"], path + ".cloned")
            trial = state_ref(attempt["complete_trial_state"], path + ".complete_trial_state")
            internal = pinned_hex(attempt["entry_response_hex"], attempt["entry_response"],
                                  path + ".internal_response")
            returned = u64(attempt["entry_returned"], path + ".entry_returned")
            need(returned == len(internal), path + ": complete returned response length")
            internal_status = u64(attempt["entry_status"], path + ".entry_status")
            entry_response(internal, number_of_commands, internal_status,
                           word(request, 32, path), path)
            hint_slots = u64(attempt["hint_slots"], path + ".hint_slots")
            hint_pool = u64(attempt["hint_pool"], path + ".hint_pool")
            need(u64(attempt["semantic_error_commit"], path + ".semantic_error_commit") == 0,
                 path + ": original zero semantic-error commit")
            instructions = count(attempt["entry_source_instructions"], path + ".instructions")
            need(instructions > 0, path + ": positive original source instruction count")
            need(cursor < len(originals), path + ": no omitted original entry attempt")
            entry = record(originals[cursor], ENTRY_KEYS, path + ".original_entry")
            need(entry["stage"] == label and entry["entry"] == "entry",
                 path + ": complete original entry stage")
            same_identity(entry["source"], report["source"], path + ": original entry source")
            same_identity(entry["request"], history["request"], path + ": original entry request")
            need(entry["request_hex"] == history["request_hex"], path + ": original request bytes")
            same_identity(entry["complete_cloned_state"], attempt["cloned"],
                          path + ": original complete clone")
            same_identity(entry["complete_trial_state"], attempt["complete_trial_state"],
                          path + ": original complete trial")
            need(entry["entry_return"] == attempt["entry_returned"],
                 path + ": original exact entry return")
            same_identity(entry["complete_entry_response"], attempt["entry_response"],
                          path + ": original response identity")
            need(entry["complete_entry_response_hex"] == attempt["entry_response_hex"],
                 path + ": original entire entry response")
            need(type(entry["source_instructions"]) is int and
                 entry["source_instructions"] == instructions,
                 path + ": original complete instruction count")
            is_growth = internal_status == 3 and (hint_slots > slots or hint_pool > pool)
            if is_growth:
                branch = "discarded_trial_retry_from_original_committed"
                need(ordinal + 1 < len(attempts), path + ": growth has next source attempt")
                slots, pool = max(slots, hint_slots), max(pool, hint_pool)
                growth_retries += 1
            else:
                need(ordinal + 1 == len(attempts), path + ": terminal non-growth attempt")
                need(internal_status == status, path + ": terminal public status")
                if internal_status == 0:
                    branch = "committed"
                    need(trial == after and public_response == internal,
                         path + ": entire successful trial/response commit")
                else:
                    branch = "discarded_trial"
                    need(after == before, path + ": rejected complete Owner unchanged")
                    need(public_response == reply_error(internal_status),
                         path + ": exact separate 32-byte public rejection")
            need(set(attempt) == set(ATTEMPT_KEYS) | {branch} and attempt[branch] is True,
                 path + ": exact original commit/discard/retry branch")
            complete_attempt_bytes.append({
                "metadata": copy.deepcopy(attempt),
                "complete_clone": cloned,
                "complete_trial": trial,
                "complete_entry_response": internal,
            })
            attempt_bindings.append({
                "original_entry_index": cursor, "ordinal": ordinal, "branch": branch,
                "source": copy.deepcopy(entry["source"]),
                "request": copy.deepcopy(entry["request"]),
                "complete_clone": copy.deepcopy(attempt["cloned"]),
                "complete_trial": copy.deepcopy(attempt["complete_trial_state"]),
                "complete_entry_response": copy.deepcopy(attempt["entry_response"]),
                "entry_return": attempt["entry_returned"],
                "entry_status": attempt["entry_status"],
                "entry_source_instructions": instructions,
                "all_original_entry_fields_bound": True,
            })
            cursor += 1
        expected_value = (
            str(word(public_response, 48, where))
            if status == 0 and len(public_response) >= 64 else None
        )
        need(history["value"] == expected_value, where + ": public value or null")
        need(u64(history["error"], where + ".error") == word(after, 0, where),
             where + ": committed Owner error word")
        need(u64(history["family"], where + ".family") == word(after, 4088, where),
             where + ": committed Owner family word")
        if status != 0:
            rejected_public_frames += 1
            need(after == before, where + ": whole public rejection atomicity")
        recipe_frames.append({
            "label": label, "request": request, "response": public_response,
            "before": copy.deepcopy(history["before"]), "owner": after,
            "source_attempts": complete_attempt_bytes,
        })
        frame_audit.append({
            "index": frame_index, "label": label,
            "request": copy.deepcopy(history["request"]),
            "response": copy.deepcopy(history["response"]),
            "before": copy.deepcopy(history["before"]),
            "after": copy.deepcopy(history["after"]),
            "status": history["status"], "value": history["value"],
            "committed_error": history["error"], "committed_family": history["family"],
            "phase_history_index": phase["history_index"],
            "complete_source_attempt_bindings": attempt_bindings,
            "public_request_count": 1,
        })
        before, before_id = after, history["after"]
    need(cursor == len(originals) == expected["attempts"], "all original attempts consumed exactly")
    same_identity(report["final"], before_id, "final complete committed identity")
    need(state_ref(report["final"], "final complete state") == before, "entire final Owner")

    descriptor_words_checked = 0
    observation_bindings = []
    for index, observation in enumerate(observations):
        path = "tensor_observation[" + str(index) + "]"
        record(observation, ("label", "state", "tensor"), path)
        state = state_ref(observation["state"], path + ".state")
        tensor = observation["tensor"]
        record(tensor, ("descriptor_offset", "complete_descriptor_words"),
               path + ".tensor", exact=False)
        offset = count(tensor["descriptor_offset"], path + ".descriptor_offset")
        words = tensor["complete_descriptor_words"]
        need(type(words) is list and len(words) == 84, path + ": all 84 descriptor words")
        for j, value in enumerate(words):
            need(u64(value, path + ".descriptor") == word(state, offset + 8 * j, path),
                 path + ": descriptor bytes in entire Owner")
        descriptor_words_checked += 84
        observation_bindings.append({
            "index": index, "label": observation["label"],
            "state": copy.deepcopy(observation["state"]),
            "descriptor_offset": offset, "complete_descriptor_words_checked": 84,
        })

    empty = record(
        report["complete_final_empty_Owner"],
        ("seen", "slots", "pool", "start", "complete_eight_tables",
         "complete_page_pairs", "live_nodes"), "complete final empty observer",
    )
    need(type(empty["seen"]) is dict and empty["seen"] == {} and
         type(empty["live_nodes"]) is list and empty["live_nodes"] == [],
         "reported final live Owner objects are empty")
    need(count(empty["slots"], "final observer slots") == slots and
         count(empty["pool"], "final observer pool") == pool,
         "final observer/session capacity binding")
    need(count(empty["start"], "final observer start") + pool == len(before),
         "final observer complete Owner extent")
    tables = record(empty["complete_eight_tables"], tuple(str(x) for x in range(1, 9)),
                    "all eight final Owner tables")
    for kind, table in tables.items():
        need(type(table) is dict, "complete final table " + kind)
        for token, row in table.items():
            u64(token, "final table token")
            need(type(row) is list and len(row) == 8, "full final table row")
            for value in row:
                u64(value, "final table word")
    need(type(empty["complete_page_pairs"]) is list, "complete retained allocator page pairs")
    for page in empty["complete_page_pairs"]:
        record(page, ("page", "pointer", "hold", "hold_row", "storage", "storage_row"),
               "final retained allocator page")
        count(page["page"], "final allocator page number")
        for key in ("pointer", "hold", "storage"):
            u64(page[key], "final allocator " + key)
        need(page["hold"] in tables["6"] and page["hold_row"] == tables["6"][page["hold"]],
             "complete retained page Hold table binding")
        need(page["storage"] in tables["2"] and page["storage_row"] == tables["2"][page["storage"]],
             "complete retained page Storage table binding")

    decoder_report = {
        "schema": "heptatorch.rankn-retain.native-source-recipe-decoder-report.v1",
        "status": "PASS_COMPLETE_PINNED_SOURCE_REPORT_DECODING_ONLY",
        "profile": copy.deepcopy(profile),
        "source_report": identity(packet), "original_initial": identity(initial),
        "candidate_source": copy.deepcopy(report["source"]),
        "parent_source": copy.deepcopy(profile["parent_source"]),
        "complete_counts": {
            "public_frames": len(recipe_frames), "source_entry_attempts": cursor,
            "source_owner_phases": len(phases), "decoded_states": len(states),
            "tensor_observations": len(observations),
            "descriptor_words_bound_to_complete_Owner": descriptor_words_checked,
            "source_growth_retries": growth_retries,
            "nonzero_status_public_frames": rejected_public_frames,
        },
        "complete_reconstructed_state_identities": complete_state_report,
        "complete_frame_bindings": frame_audit,
        "complete_original_entry_attempt_metadata": copy.deepcopy(originals),
        "complete_tensor_observation_state_bindings": observation_bindings,
        "complete_final_empty_Owner": copy.deepcopy(empty),
        "final": copy.deepcopy(report["final"]),
        "all_declared_state_rows_reconstructed": True,
        "unused_declared_state_keys_also_checked": sorted(set(states) - used_states),
        "all_original_attempts_consumed_in_order": True,
        "growth_trials_added_as_native_frames": False,
        "all_nonzero_public_statuses_preserve_entire_committed_Owner": True,
        "allocator_pages_required_to_be_zero": False,
        "native_process_started_or_written": False,
        "expected_source_Owner_injected_into_native": False,
        "tensor_or_Owner_observer_reexecuted": False,
        "native_qualification": "HOLD_UNTIL_INDEPENDENT_ACTUAL_NATIVE_REPLAY",
        "physical_input_admission": "caller must use pinned stable no-symlink complete read",
    }
    return {
        "source_case": copy.deepcopy(case),
        "source_attempts": len(originals),
        "source_owner_phases": len(phases),
        "initial": initial,
        "frames": recipe_frames,
        "decoder_report": decoder_report,
    }

HISTORICAL_INPUTS = {
    "case-0": {
        "path": "reports/rankn_retain3204_v1/public-source-model-v1/case-0.json",
        "identity": {
            "bytes": 4094844,
            "sha256": "b26c7bdb2e53a8d205440f4fbc7b5431a2565aa05795042f004c450c0f60848c"
        },
        "expected_counts": {
            "commands": 97,
            "attempts": 98,
            "states": 43,
            "phases": 97,
            "tensors": 20
        }
    },
    "case-1": {
        "path": "reports/rankn_retain3204_v1/public-source-model-v1/case-1.json",
        "identity": {
            "bytes": 3538528,
            "sha256": "2026ca830f5962228e5d6822a17fa8018bae3a294d13192ffa2add7c61ee1852"
        },
        "expected_counts": {
            "commands": 86,
            "attempts": 87,
            "states": 39,
            "phases": 86,
            "tensors": 17
        }
    },
    "case-2": {
        "path": "reports/rankn_retain3204_v1/public-source-model-v1/case-2.json",
        "identity": {
            "bytes": 1712184,
            "sha256": "7ce21af711f79e0c83cc2b967d69241056f44cd01b32bce87ad181483f7bd363"
        },
        "expected_counts": {
            "commands": 74,
            "attempts": 75,
            "states": 31,
            "phases": 74,
            "tensors": 16
        }
    },
    "case-3": {
        "path": "reports/rankn_retain3204_v1/public-source-model-v1/case-3.json",
        "identity": {
            "bytes": 1991632,
            "sha256": "d068321587100403ec61e8f27be3c380c73e56835a373922e582886506da846c"
        },
        "expected_counts": {
            "commands": 86,
            "attempts": 87,
            "states": 39,
            "phases": 86,
            "tensors": 17
        }
    },
    "implicit-f32": {
        "path": "reports/rankn_retain3204_v1/public-source-model-v1/implicit-seed/case-f32.json",
        "identity": {
            "bytes": 2126599,
            "sha256": "323e8fd185e1f0b9c69219eaf2b92c080066932dd6c0dc4ba7dafb1d7f151940"
        },
        "expected_counts": {
            "commands": 92,
            "attempts": 93,
            "states": 39,
            "phases": 92,
            "tensors": 20
        }
    },
    "implicit-f64": {
        "path": "reports/rankn_retain3204_v1/public-source-model-v1/implicit-seed/case-f64.json",
        "identity": {
            "bytes": 3411504,
            "sha256": "5789f87d5982f2c95c6efeb7ffd262d77113fff975ce62a8d2c15e60f2962849"
        },
        "expected_counts": {
            "commands": 86,
            "attempts": 87,
            "states": 39,
            "phases": 86,
            "tensors": 17
        }
    }
}

def historical_profile(case_id):
    need(case_id in HISTORICAL_INPUTS, "unknown fixed historical case")
    spec = HISTORICAL_INPUTS[case_id]
    return {
        "name": "historical3215:" + case_id,
        "schema": REPORT_SCHEMA, "status": REPORT_STATUS, "mode": "candidate",
        "source": copy.deepcopy(HISTORICAL_SOURCE), "source_functions": 3215,
        "parent_source": copy.deepcopy(HISTORICAL_PARENT),
        "initial": copy.deepcopy(HISTORICAL_INITIAL),
        "report_identity": copy.deepcopy(spec["identity"]),
        "expected_counts": copy.deepcopy(spec["expected_counts"]),
        "report_path": spec["path"],
        "fixed_repository_commit": "0af6ce0e01b8837e397ca56be99c27fa6e7eaf8c",
        "source_scope": "historical3215 only; current3390 has no inherited qualification",
    }

def _stat_identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)

def _directory_identity(info):
    return (info.st_dev, info.st_ino, info.st_mode)

def read_stable_pinned(root, relative_path, expected):
    """CLI-only physical reader; source_recipe itself performs no file I/O."""
    checked_identity(expected, "physical input identity")
    root_text = os.fspath(root)
    need(type(root_text) is str and root_text.startswith("/"), "absolute input root required")
    need(type(relative_path) is str and not relative_path.startswith("/"),
         "relative pinned input path required")
    root_parts = root_text.split("/")[1:]
    if root_parts and root_parts[-1] == "":
        root_parts.pop()
    path_parts = relative_path.split("/")
    need(all(p not in ("", ".", "..") and "\0" not in p for p in root_parts + path_parts),
         "canonical complete physical input components")
    need(path_parts, "nonempty input path")
    need(hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"),
         "strict POSIX no-follow admission is required")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    file_flags = os.O_RDONLY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        directory_flags |= os.O_CLOEXEC
        file_flags |= os.O_CLOEXEC
    opened = []
    directory_links = []
    file_fd = None
    try:
        directory = os.open("/", directory_flags)
        opened.append(directory)
        for component in root_parts + path_parts[:-1]:
            child = os.open(component, directory_flags, dir_fd=directory)
            opened.append(child)
            observed = os.fstat(child)
            need(stat.S_ISDIR(observed.st_mode), "input parent is not a directory")
            link = os.stat(component, dir_fd=directory, follow_symlinks=False)
            need(_directory_identity(link) == _directory_identity(observed),
                 "input parent path changed during open")
            directory_links.append((directory, component, child, _directory_identity(observed)))
            directory = child
        name = path_parts[-1]
        file_fd = os.open(name, file_flags, dir_fd=directory)
        observed = os.fstat(file_fd)
        need(stat.S_ISREG(observed.st_mode), "pinned input must be a regular file")
        need(observed.st_size == expected["bytes"], "physical complete input length")
        link_before = os.stat(name, dir_fd=directory, follow_symlinks=False)
        need(_stat_identity(link_before) == _stat_identity(observed),
             "physical input path/open identity")
        def whole_read():
            pieces = []
            remaining = expected["bytes"]
            while remaining:
                block = os.read(file_fd, min(65536, remaining))
                need(block, "physical input ended early")
                pieces.append(block)
                remaining -= len(block)
            need(os.read(file_fd, 1) == b"", "physical input has trailing bytes")
            return b"".join(pieces)
        first = whole_read()
        os.lseek(file_fd, 0, os.SEEK_SET)
        second = whole_read()
        need(first == second, "entire physical input changed between complete reads")
        after = os.fstat(file_fd)
        link_after = os.stat(name, dir_fd=directory, follow_symlinks=False)
        need(_stat_identity(observed) == _stat_identity(after) == _stat_identity(link_after),
             "physical file metadata or directory entry changed")
        for parent_fd, component, child_fd, original in directory_links:
            current_link = os.stat(component, dir_fd=parent_fd, follow_symlinks=False)
            need(_directory_identity(current_link) == original ==
                 _directory_identity(os.fstat(child_fd)),
                 "an input directory entry changed or became a symlink")
        same_identity(identity(first), expected, "entire stable physical input SHA256")
        return first, {
            "relative_path": relative_path, "identity": identity(first),
            "two_complete_reads_identical": True,
            "regular_file_and_all_parents_no_follow": True,
            "complete_path_chain_stable": True,
            "file_stat_before_and_after_equal": True,
        }
    finally:
        if file_fd is not None:
            os.close(file_fd)
        for descriptor in reversed(opened):
            os.close(descriptor)

def main(argv=None):
    import argparse
    import sys
    parser = argparse.ArgumentParser(
        description="Decode one fixed source case into expected-data audit evidence; no native execution."
    )
    parser.add_argument("--root", required=True, help="absolute checkout root without symlink components")
    parser.add_argument("--case", required=True, choices=tuple(HISTORICAL_INPUTS))
    parser.add_argument("--initial-path", required=True,
                        help="relative physical file containing the original initialized Owner bytes")
    args = parser.parse_args(argv)
    profile = historical_profile(args.case)
    try:
        packet, packet_gate = read_stable_pinned(
            args.root, profile["report_path"], profile["report_identity"]
        )
        initial, initial_gate = read_stable_pinned(
            args.root, args.initial_path, profile["initial"]
        )
        recipe = source_recipe(packet, initial, profile)
        audit = recipe["decoder_report"]
        audit["complete_physical_input_admissions"] = [packet_gate, initial_gate]
        json.dump(audit, sys.stdout, ensure_ascii=True, allow_nan=False, sort_keys=True, indent=2)
        sys.stdout.write("\n")
    except (DecodeError, OSError) as error:
        print("source case decoder rejected: " + str(error), file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
