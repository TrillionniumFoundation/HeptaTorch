"""Decode every full source witness without treating it as an actual native observation."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "56fa893ae88835a6adbebb3d5be32a05245c5b7a96b31a8ceebb97ac31f48f13":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import re


def bytes_hex(value, expected=None):
    need(isinstance(value, str) and len(value) % 2 == 0
         and re.fullmatch(r"[0-9a-f]*", value) is not None, "complete lowercase byte hex")
    raw = bytes.fromhex(value)
    if expected is not None:
        need(identity(raw) == expected, "whole decoded hex identity")
    return raw


def zero_runs(document):
    need(document["schema"] == "heptatorch.complete-zero-run-bytes.v1"
         and document["unlisted_bytes_are_exactly_zero"] is True
         and document["whole_byte_inverse_verified"] is True
         and type(document["complete_length"]) is int
         and 0 <= document["complete_length"] <= 64 << 20,
         "complete bounded zero-run document")
    raw = bytearray(document["complete_length"])
    end = -1
    for row in document["ordered_maximal_nonzero_runs"]:
        need(set(row) == {"offset", "hex"} and type(row["offset"]) is int,
             "exact sparse run fields")
        part = bytes_hex(row["hex"])
        start = row["offset"]
        need(part and all(part) and start > end and start + len(part) <= len(raw),
             "ordered disjoint maximal nonzero runs")
        raw[start:start + len(part)] = part
        end = start + len(part)
    raw = bytes(raw)
    need(identity(raw) == document["identity"], "complete reconstructed initial bytes")
    return raw


def delta(base, document):
    need(document["base"] == identity(base)
         and document["base_normalization"] == "truncate or extend with zero bytes to result_length before applying every recorded difference"
         and type(document["result_length"]) is int and 0 <= document["result_length"] <= 64 << 20,
         "entire delta base and exact normalization")
    size = document["result_length"]
    need(document["full_bytes_compared"] == size
         and bytes_hex(document["truncated_base_tail_hex"]) == base[size:],
         "complete comparison extent and any truncated tail")
    raw = bytearray(base[:size])
    raw.extend(bytes(max(0, size - len(raw))))
    previous_end = -1
    for row in document["complete_byte_differences"]:
        need(set(row) == {"offset", "before_hex", "after_hex"} and type(row["offset"]) is int,
             "exact complete delta run")
        before, after = bytes_hex(row["before_hex"]), bytes_hex(row["after_hex"])
        start = row["offset"]
        need(before and len(before) == len(after) and start > previous_end
             and start + len(before) <= size and bytes(raw[start:start + len(before)]) == before
             and all(left != right for left, right in zip(before, after)),
             "every exact maximal differing byte run")
        raw[start:start + len(after)] = after
        previous_end = start + len(after)
    raw = bytes(raw)
    need(identity(raw) == document["result"], "whole reconstructed state identity")
    return raw


def source_recipe(packet, expected_initial, packet_format):
    report = packet["report"]
    if packet_format == "public13-default-owner":
        need(set(packet) == {"schema", "population", "reexecuted_after_runtime_reset", "case_index",
                             "sources", "empty_public_initialization_capsule", "initial_document", "report"}
             and packet["schema"] == "heptatorch.public32-fresh-persisted-case.v1"
             and packet["reexecuted_after_runtime_reset"] is True,
             "entire original public13 case envelope")
        sources = packet["sources"]
    elif packet_format == "target-partial-allocation":
        need(set(packet) == {"schema", "source_binding", "recipe", "initial_document", "report"}
             and packet["schema"] == "heptatorch.public32-target-allocation-retry-complete-case.v1"
             and packet["recipe"] == dict(blob="aee2466035d5bfdaec8cf1731e76ee1a715edec8",
                 bytes=723691, sha256="98340409c6a3179dfb68b12cba9b89ca96e7a030ef2841b4c80b4d876c84404e"),
             "entire additional partial-allocation source case envelope")
        sources = packet["source_binding"]
    else:
        raise ValueError("unknown exact source fixture packet format")
    need(sources["aggregate"] == common.SOURCE
         and report["schema"] == "heptatorch.scoped-main3204-typed2877.portable-public32-case.v1"
         and report["status"] == "PASS_COMPLETE_FINITE_SOURCE_MODEL_ONLY"
         and report["qualification"] == dict(source_model=True, native=False, Torch=False, production="HOLD"),
         "complete fixed-source fixture remains source-model evidence only")
    initial = zero_runs(packet["initial_document"])
    need(initial == expected_initial and identity(initial) == common.INITIAL
         and report["initial"] == common.INITIAL and report["case"]["initial_pool"] == 131072,
         "fixture uses the original owners default capacity")
    history, attempts = report["complete_public_histories"], report["complete_original_entry_attempts"]
    need(isinstance(history, list) and history and isinstance(attempts, list),
         "whole ordered public history and original source attempt population")
    committed, results, at = initial, [], 0
    states = {identity(initial)["sha256"]: initial}
    for row in history:
        need(row["before"] == identity(committed) and row["attempts"], "committed source history continuity")
        request = bytes_hex(row["request_hex"], row["request"])
        response = bytes_hex(row["response_hex"], row["response"])
        source_attempts = []
        for local in row["attempts"]:
            need(at < len(attempts), "complete original entry attempt present")
            original = attempts[at]
            at += 1
            need(original["function"] == "entry" and original["request"] == row["request"]
                 and original["request_hex"] == row["request_hex"]
                 and original["response_hex"] == local["entry_response_hex"]
                 and original["response"] == local["entry_response"]
                 and original["returned"] == local["entry_returned"],
                 "whole original entry attempt paired to its public frame")
            cloned = delta(initial, original["cloned_state"])
            trial = delta(initial, original["actual_trial_state"])
            need(identity(cloned) == local["cloned"] and identity(trial) == local["complete_trial_state"]
                 and local["semantic_error_commit"] == "0",
                 "complete source clone/trial and ordinary Owner commit policy")
            entry_response = bytes_hex(local["entry_response_hex"], local["entry_response"])
            need(int(local["entry_returned"]) == len(entry_response)
                 and local["ordinal"] == len(source_attempts), "exact source attempt extent and order")
            if local is not row["attempts"][-1]:
                need(local["entry_status"] == "3"
                     and local["discarded_trial_retry_from_original_committed"] is True
                     and (int(local["hint_slots"]) > int(local["slots"])
                          or int(local["hint_pool"]) > int(local["pool"])),
                     "every original capacity retry discards the trial and restarts from committed state")
            source_attempts.append(dict(metadata=local, complete_clone=cloned,
                                        complete_trial=trial, complete_entry_response=entry_response))
        last = row["attempts"][-1]
        need(last["entry_status"] == row["status"], "final source public status")
        if row["status"] == "0":
            need(last["committed"] is True and response == source_attempts[-1]["complete_entry_response"],
                 "successful complete source trial commits")
            committed = source_attempts[-1]["complete_trial"]
        else:
            need(last["discarded_trial"] is True and len(response) == 32,
                 "original public failure keeps the previously committed Owner")
        need(identity(committed) == row["after"], "whole predicted committed Owner")
        states[identity(committed)["sha256"]] = committed
        results.append(dict(label=row["label"], request=request, response=response, before=row["before"],
                            owner=committed, source_attempts=source_attempts, source_record=row))
    need(at == len(attempts), "no original source attempts skipped")
    for row in report["complete_owner_phases"]:
        phase = delta(initial, row["state"])
        need(states.get(identity(phase)["sha256"]) == phase, "complete source Owner phase is a committed state")
    need(report["final"] == identity(committed), "complete final source Owner")
    return dict(initial=initial, frames=results, source_case=report["case"], source_attempts=at,
                source_owner_phases=len(report["complete_owner_phases"]))


def initialization(packet):
    report = packet["report"]
    need(packet["sources"]["aggregate"] == dict(bytes=9474069,
         sha256="2b7bf0b3a55a8d3354d5b4203f6a363452405ad2c2daaec7aeb563c1f107ab48")
         and report["schema"] == "heptatorch.original-public-empty-frame-source-proof.v1"
         and report["status"] == "PASS_COMPLETE_ORIGINAL_SOURCE_FRAME_ONLY"
         and report["initial_slots"] == 64 and report["initial_pool"] == 131072
         and report["native"] is False and report["Torch"] is False,
         "fixed original initialization prediction; current native bytes are checked per process")
    initial = zero_runs(report["complete_initial"])
    request = bytes_hex(report["request_hex"], report["request"])
    response = bytes_hex(report["response_hex"], report["response"])
    need(identity(initial) == common.INITIAL
         and request == bytes.fromhex("48544f5243483033000000000000000020000000000000000000000000000000")
         and response == bytes.fromhex("48544f5253503033030000000000000000000000000000000000000000000000")
         and report["returned"] == "32"
         and delta(initial, report["cloned_state"]) == initial
         and delta(initial, report["complete_trial_state"]) == initial
         and report["whole_initial_and_committed_bytes_equal"] is True,
         "all complete initial source bytes and public request/response")
    return dict(initial=initial, request=request, response=response)
