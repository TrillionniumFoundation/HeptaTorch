"""Finite controls for cases.py. No native or HIA process is executed.
Control mutations rebind only their own complete report identity, to reach
inner gates; immutable production profiles are not modified.
"""
from __future__ import annotations
import copy
import json

def replay_decoder_controls(decoder, packet, initial, profile):
    passed, refused = [], []
    def positive(name, action):
        result = action()
        passed.append({"name": name, "passed": True})
        return result
    def negative(name, action, gate=None):
        try:
            action()
        except decoder.DecodeError as error:
            message = str(error)
            decoder.need(gate is None or gate in message, name + ": unexpected gate " + message)
            refused.append({"name": name, "rejected": True, "message": message})
        else:
            raise AssertionError("decoder accepted " + name)
    base = bytes([1, 2, 3, 4])
    def row_for(result, differences, original=base):
        pin = decoder.identity(result)
        return pin["sha256"], {
            "identity": pin, "roles": ["decoder-only synthetic control"],
            "complete_delta_from_initial": {
                "base": decoder.identity(original), "result": pin,
                "result_length": len(result), "full_bytes_compared": len(result),
                "base_normalization": decoder.NORMALIZATION,
                "truncated_base_tail_hex": original[len(result):].hex(),
                "complete_byte_differences": differences,
            },
        }
    target = bytes([1, 9, 3, 4, 0, 8])
    key, extended = row_for(target, [
        {"offset": 1, "before_hex": "02", "after_hex": "09"},
        {"offset": 5, "before_hex": "00", "after_hex": "08"},
    ])
    short_key, short = row_for(bytes([1, 7, 3]), [
        {"offset": 1, "before_hex": "02", "after_hex": "07"},
    ])
    def decode(k, row, expected):
        actual, audit = decoder.decode_delta(base, decoder.identity(base), k, row)
        decoder.need(actual == expected and audit["entire_reconstructed_result_checked"], "exact synthetic bytes")
    positive("extension with zero-fill and whole before spans", lambda: decode(key, extended, target))
    positive("truncation with complete tail", lambda: decode(short_key, short, bytes([1, 7, 3])))
    positive("maximum u64 stays exact", lambda: decoder.need(
        decoder.u64("18446744073709551615", "maximum") == (1 << 64) - 1, "maximum u64"))
    positive("JSON integer never float", lambda: decoder.need(
        type(decoder.parse_packet(b'{"n":18446744073709551615}')["n"]) is int and
        decoder.parse_packet(b'{"n":18446744073709551615}')["n"] == (1 << 64) - 1, "exact JSON integer"))
    for name, value in (("odd hex", "0"), ("uppercase hex", "aA"), ("spaced hex", "00 ")):
        negative(name, lambda value=value: decoder.checked_hex(value, "control"))
    for name, value in (
        ("leading zero u64", "01"), ("negative u64", "-1"), ("numeric u64", 3),
        ("float u64", 3.0), ("overflow u64", "18446744073709551616"),
    ):
        negative(name, lambda value=value: decoder.u64(value, "control"))
    for name, value in (
        ("duplicate key", b'{"a":1,"a":2}'), ("escaped duplicate", b'{"a":1,"\\u0061":2}'),
        ("trailing JSON", b'{}{}'), ("nonfinite JSON", b'{"a":NaN}'),
        ("overflow float", b'{"a":1e999}'), ("invalid UTF8", b'{"a":"\xff"}'),
        ("unpaired surrogate", b'{"a":"\\ud800"}'),
    ):
        negative(name, lambda value=value: decoder.parse_packet(value))
    def bad_row(name, edit, source=extended, state_key=key):
        row = copy.deepcopy(source)
        edit(row["complete_delta_from_initial"])
        negative(name, lambda: decoder.decode_delta(base, decoder.identity(base), state_key, row))
    bad_row("wrong initial base", lambda d: d["base"].update(sha256="0" * 64))
    bad_row("wrong before bytes", lambda d: d["complete_byte_differences"][0].update(before_hex="03"))
    bad_row("overlapping spans", lambda d: d["complete_byte_differences"].insert(
        1, copy.deepcopy(d["complete_byte_differences"][0])))
    bad_row("out of order", lambda d: d["complete_byte_differences"].reverse())
    bad_row("out of bounds", lambda d: d["complete_byte_differences"][1].update(offset=6))
    bad_row("unequal span lengths", lambda d: d["complete_byte_differences"][0].update(after_hex="0909"))
    bad_row("wrong complete tail", lambda d: d.update(truncated_base_tail_hex=""), short, short_key)
    bad_row("wrong compared count", lambda d: d.update(full_bytes_compared=5))
    bad_row("changed normalization", lambda d: d.update(base_normalization="previous state"))
    bad_row("wrong final byte", lambda d: d["complete_byte_differences"][0].update(after_hex="0a"))
    bad_row("boolean offset", lambda d: d["complete_byte_differences"][0].update(offset=True))
    baseline = positive("complete pinned source case", lambda: decoder.source_recipe(packet, initial, profile))
    original = decoder.parse_packet(packet)
    def rebound(edit):
        changed, p = copy.deepcopy(original), copy.deepcopy(profile)
        edit(changed, p)
        raw = (json.dumps(changed, ensure_ascii=True, allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")
        p["report_identity"] = decoder.identity(raw)
        return decoder.source_recipe(raw, initial, p)
    negative("whole input pin", lambda: decoder.source_recipe(packet + b" ", initial, profile),
             "complete source report")
    wrong_initial = bytearray(initial)
    wrong_initial[-1] ^= 1
    negative("wrong original initial", lambda: decoder.source_recipe(packet, bytes(wrong_initial), profile),
             "caller original initialized Owner")
    wrong_profile = copy.deepcopy(profile)
    wrong_profile["source"]["sha256"] = "0" * 64
    negative("source qualification transfer", lambda: decoder.source_recipe(packet, initial, wrong_profile),
             "exact candidate source")
    negative("phase index", lambda: rebound(lambda r, p: r["phases"][0].update(history_index=1)),
             "exact zero-based phase index")
    negative("original entry mismatch", lambda: rebound(lambda r, p:
             r["complete_original_entry_attempts"][0].update(
                 request_hex=r["complete_original_entry_attempts"][0]["request_hex"][:-2] + "01")),
             "original request bytes")
    negative("semantic error commit", lambda: rebound(lambda r, p:
             r["public_source_histories"][0]["attempts"][0].update(semantic_error_commit="1")),
             "zero semantic-error commit")
    negative("u64 number in request", lambda: rebound(lambda r, p:
             r["public_source_histories"][0]["request_words"][0].__setitem__(0, 53)),
             "canonical decimal string")
    def unused_bad_state(r, p):
        changed = bytearray(initial)
        changed[-1] ^= 1
        extra_key, extra = row_for(bytes(changed), [], initial)
        decoder.need(extra_key not in r["complete_states"], "fresh unused control state")
        r["complete_states"][extra_key] = extra
        p["expected_counts"]["states"] += 1
    negative("corrupt unused state", lambda: rebound(unused_bad_state), "entire reconstructed result")
    def extra_attempt(r, p):
        r["complete_original_entry_attempts"].append(copy.deepcopy(r["complete_original_entry_attempts"][-1]))
        p["expected_counts"]["attempts"] += 1
    negative("unconsumed entry", lambda: rebound(extra_attempt), "all original attempts consumed exactly")
    def growth_capacity(r, p):
        h = next(x for x in r["public_source_histories"] if len(x["attempts"]) > 1)
        h["attempts"][1]["pool"] = h["attempts"][0]["pool"]
    negative("growth capacity", lambda: rebound(growth_capacity), "exact session capacity sequence")
    def trial_response(r, p):
        i = next(i for i, h in enumerate(r["public_source_histories"]) if h["status"] != "0")
        h = r["public_source_histories"][i]
        a = h["attempts"][-1]
        h["response"], h["response_hex"] = copy.deepcopy(a["entry_response"]), a["entry_response_hex"]
        r["complete_native_replay_frames"][i]["expected_response_hex"] = a["entry_response_hex"]
    negative("internal reply substituted for public rejection", lambda: rebound(trial_response),
             "exact separate 32-byte public rejection")
    def trial_owner(r, p):
        i = next(i for i, h in enumerate(r["public_source_histories"])
                 if h["status"] != "0" and h["attempts"][-1]["complete_trial_state"] != h["before"])
        h = r["public_source_histories"][i]
        h["after"] = copy.deepcopy(h["attempts"][-1]["complete_trial_state"])
        r["phases"][i]["after"] = copy.deepcopy(h["after"])
        r["complete_native_replay_frames"][i]["expected_committed_state"] = copy.deepcopy(h["after"])
    negative("trial substituted for rejected Owner", lambda: rebound(trial_owner),
             "rejected complete Owner unchanged")
    def bad_payload(r, p):
        i = next(i for i, h in enumerate(r["public_source_histories"])
                 if h["status"] == "0" and h["response"]["bytes"] > 64)
        h = r["public_source_histories"][i]
        a = h["attempts"][-1]
        data = bytearray.fromhex(a["entry_response_hex"])
        data[56] ^= 1
        value, pin = bytes(data).hex(), decoder.identity(bytes(data))
        a["entry_response_hex"], a["entry_response"] = value, pin
        h["response_hex"], h["response"] = value, copy.deepcopy(pin)
        r["complete_native_replay_frames"][i]["expected_response_hex"] = value
        j = sum(len(x["attempts"]) for x in r["public_source_histories"][:i]) + len(h["attempts"]) - 1
        r["complete_original_entry_attempts"][j]["complete_entry_response_hex"] = value
        r["complete_original_entry_attempts"][j]["complete_entry_response"] = copy.deepcopy(pin)
    negative("all pins rebound but payload length false", lambda: rebound(bad_payload),
             "entire variable-length response payload consumed")
    negative("descriptor word", lambda: rebound(lambda r, p:
             r["complete_tensor_observations"][0]["tensor"]["complete_descriptor_words"].__setitem__(
                 0, str(int(r["complete_tensor_observations"][0]["tensor"]["complete_descriptor_words"][0]) ^ 1))),
             "descriptor bytes in entire Owner")
    negative("final live node", lambda: rebound(lambda r, p:
             r["complete_final_empty_Owner"]["live_nodes"].append({"control": "live"})),
             "reported final live Owner objects are empty")
    return {
        "schema": "heptatorch.native-retain3215.python-decoder-controls.v1",
        "status": "PASS_FINITE_DECODER_CONTROLS_ONLY",
        "source_report": decoder.identity(packet), "profile": copy.deepcopy(profile),
        "positive_controls": passed, "refusal_controls": refused,
        "complete_baseline_decoder_report": baseline["decoder_report"],
        "control_rebinding_changes_production_profiles": False,
        "original_HIA_reexecuted": False, "native_executed": False,
        "physical_CLI_controls_executed_by_this_function": False,
        "expected_Owner_injected_into_native": False,
    }
