"""Explicit shared2662 source proofs; never transfer an older runtime PASS."""
import json
import re
from pathlib import Path
from binding import SOURCE, IMAGE, require, sha
from constructor_transition import EDITS, HELPERS
from shared_image import reviewed_successor

CONTRACT = Path(__file__).with_name("source-contract.json")
CONTRACT_SHA = "e6ba0f34d8fdb5e0b70e6ab14af213a4ec94c454b463c234f07e5a61abae780b"


def reviewed(build, bodies):
    raw = CONTRACT.read_bytes()
    require(sha(raw) == CONTRACT_SHA, "whole reviewed shared2662 source contract")
    contract = json.loads(raw)
    require(build["source_sha256"] == contract["source_sha256"] == SOURCE
            and build["native_sha256"] == contract["native_sha256"] == IMAGE
            and build["functions"] == len(bodies) == contract["functions"] == 2662
            and build["units_planned"] == contract["units"] == 51
            and build["complete_build_custody_rechecked"] is True
            and build["complete_selected_twenty_stage_source_inverses_rechecked"] is True
            and build["complete_child_source_inverses_rechecked"] is True,
            "source proofs require the actual complete selected cold build")
    for root, expected in contract["readonly_closures"].items():
        todo, seen, records, opcodes = [root], set(), {}, set()
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            require(name in bodies, "read-only closure body present: " + name)
            seen.add(name)
            body = bodies[name]
            calls = sorted({c.decode() for c in re.findall(rb'"function":"([^"]+)"', body)})
            ops = {x.decode() for x in re.findall(
                rb"^\s+[A-Za-z_0-9]+:[A-Za-z_0-9]+ = ([A-Za-z_.0-9]+)\(", body, re.M)}
            require(all(op in expected["opcodes"] for op in ops)
                    and not any("store" in op or "alloc" in op for op in ops),
                    "read-only source operations")
            records[name] = dict(sha256=sha(body), calls=calls, opcodes=sorted(ops))
            opcodes.update(ops)
            todo.extend(calls)
        require(dict(functions=len(seen), opcodes=sorted(opcodes), records=records) == expected,
                "entire transitive read-only closure unchanged: " + root)
    require(bodies["graph_reset"] == contract["graph_reset_wrapper"].encode(),
            "exact reviewed audit wrapper, branch and original reset call")
    reviewed_successor(bodies, contract)
    return contract


def reset_inverse(bodies, expected, contract):
    name = contract["graph_reset_saved_declaration"]
    saved = bodies[name]
    before, after = ("fn " + name + "(").encode(), b"fn graph_reset("
    require(saved.startswith(before) and saved.count(before) == 1,
            "one exact saved reset declaration")
    inverse = saved.replace(before, after, 1)
    require(sha(inverse) == expected == contract["graph_reset_original_sha256"],
            "entire saved reset body equals the published original after declaration inverse")
    return dict(observed_sha256=sha(bodies["graph_reset"]), saved_body_sha256=sha(saved),
                inverse_sha256=sha(inverse), exact_whole_saved_body_inverse=True,
                added_readonly_audit_root="native_softmin_protocol_public_audit")


def checked_transition(build, bodies, published_pins, constructor_names):
    contract = reviewed(build, bodies)
    pins, changed = {}, {}
    for name in constructor_names:
        require(name in bodies, "original constructor exists: " + name)
        body, expected = bodies[name], published_pins[name]
        pins[name] = sha(body)
        if sha(body) == expected:
            continue
        if name == "graph_reset":
            changed[name] = reset_inverse(bodies, expected, contract)
            continue
        require(name in EDITS, "unreviewed original constructor change: " + name)
        inverse = body
        for before, after in reversed(EDITS[name]):
            require(inverse.count(after) == 1, "unique complete constructor reverse edit: " + name)
            inverse = inverse.replace(after, before, 1)
        require(sha(inverse) == expected, "entire original constructor inverse: " + name)
        changed[name] = dict(observed_sha256=sha(body), inverse_sha256=expected,
                             exact_whole_body_inverse=True)
    require(set(changed) == set(EDITS) | {"graph_reset"},
            "exact three reviewed constructor edits and reset wrapper")
    for name, expected in HELPERS.items():
        require(name in bodies and sha(bodies[name]) == expected,
                "entire unchanged constructor helper: " + name)
    return pins, dict(constructor_reverse_edits=changed,
                      observed_helper_pins=HELPERS.copy(),
                      source_contract_sha256=CONTRACT_SHA, current_readonly_successor=contract["private_base_successor"],
                      previously_qualified_runtime_result_transferred=False)


def checked_viewinfo(build, bodies, published_pins, names):
    contract = reviewed(build, bodies)
    pins, changed = {}, {}
    for name in names:
        body, expected = bodies[name], published_pins[name]
        pins[name] = sha(body)
        if sha(body) == expected:
            continue
        if name == "graph_reset":
            changed[name] = reset_inverse(bodies, expected, contract)
            continue
        require(name in contract["viewinfo_replaced_functions"], "unreviewed ViewInfo change")
        before = ('{"function":"' + contract["viewinfo_old_callee"] + '"}').encode()
        after = ('{"function":"' + contract["viewinfo_current_callee"] + '"}').encode()
        require(body.count(after) == 1, "unique explicit ViewInfo private resolver")
        inverse = body.replace(after, before, 1)
        require(sha(inverse) == expected, "entire original ViewInfo body inverse: " + name)
        changed[name] = dict(observed_sha256=sha(body), inverse_sha256=expected,
                            exact_whole_body_inverse=True, changed_calls=1)
    require(set(changed) == set(contract["viewinfo_replaced_functions"]) | {"graph_reset"},
            "exact complete reviewed ViewInfo transition")
    return pins, dict(reverse_edits=changed, source_contract_sha256=CONTRACT_SHA, current_readonly_successor=contract["private_base_successor"],
                      reference_mutations_in_resolver=False, runtime_PASS_transferred=False)
