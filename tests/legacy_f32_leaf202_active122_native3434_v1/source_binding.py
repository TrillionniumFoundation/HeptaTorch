"""Exact3434 source ancestry and complete application-contract binding.

This module decodes immutable source bytes only. The reconstructed a0eb parent
is used solely by unchanged historical source validators; it is never executed
or passed to a native process.
"""
import hashlib
import json
import re

SOURCE = {"bytes": 11274792, "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}
PARENT = {"bytes": 11231517, "sha256": "a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}
BINDING = {"bytes": 206024, "sha256": "e924da0978e621f5979b294e16da301751663bb87390470c9f048168c3860dfa"}
GATEWAY = "ranknmmad3128_query_lookup"
GATEWAY_AT = 10346960
APPEND_AT = 11231521


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete immutable source bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate complete source binding JSON key")
        result[key] = value
    return result


def reject_number(token):
    raise ValueError("noninteger source binding JSON number: " + token)


def parse(raw):
    need(type(raw) is bytes and raw.decode("ascii").encode("ascii") == raw,
         "complete canonical ASCII source binding")
    return json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                      parse_float=reject_number, parse_constant=reject_number)


def function_body(raw, name):
    need(type(name) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None,
         "whole fixed source function name")
    matches = list(re.finditer(rb"^fn " + re.escape(name.encode("ascii")) + rb"\(.*?^end\n", raw, re.M | re.S))
    need(len(matches) == 1, "one complete source function: " + name)
    return matches[0].start(), matches[0].group()


def bind(raw, binding_raw):
    need(identity(raw) == SOURCE, "entire actual3434 source, no source whitelist override")
    need(identity(binding_raw) == BINDING, "entire fixed3434 application binding map")
    binding = parse(binding_raw)
    need(binding["schema"] == "heptatorch3434.affinity.application-current-source-binding-plan.v1"
         and binding["parent"] == PARENT and binding["current"] == SOURCE
         and binding["native_gate_publication"] == "7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"
         and binding["whole_source_publication"] == "71963650891872f738492a149e3b308c5bba743d"
         and binding["source_gate_publication"] == "38873e02d8946ca7d86bca45a1a6521cf4136a7c",
         "fixed complete source and native publication ancestry")
    before = binding["complete_original_gateway"].encode("ascii")
    after = binding["complete_current_gateway"].encode("ascii")
    need(identity(before) == {"bytes": 874, "sha256": "3e9fdbe56e7633086a72fc8e093899297df520466572b5a67d5abfa5de5251e1"}
         and identity(after) == {"bytes": 878, "sha256": "1450d30c56227bc617d1435aa998631acafbea7c5f8392da487e22c7dced9c8d"},
         "entire fixed old/new gateway bodies")
    edit = binding["complete_gateway_edit"]
    old_token, new_token, at = edit["before"].encode("ascii"), edit["after"].encode("ascii"), edit["at"]
    need(type(at) is int and at == 767 and before.count(old_token) == 1
         and before[at:at + len(old_token)] == old_token
         and before.replace(old_token, new_token, 1) == after
         and after.count(new_token) == 1 and after.replace(new_token, old_token, 1) == before
         and after[:at] + old_token + after[at + len(new_token):] == before,
         "the complete gateway changes only its one exact fallback callee token")

    order = binding["added_function_order"]
    bodies = binding["complete_added_functions"]
    rows = binding["added_function_offsets"]
    need(len(order) == len(set(order)) == len(bodies) == len(rows) == 10
         and set(order) == set(bodies), "all10 exact complete appended functions")
    append, added = b"", []
    for name, row in zip(order, rows):
        body = bodies[name].encode("ascii")
        need(row["name"] == name and row["offset"] == APPEND_AT + len(append)
             and identity(body) == row["identity"]
             and body.startswith(("fn " + name + "(").encode("ascii")) and body.endswith(b"\nend\n"),
             "entire ordered appended body: " + name)
        observed_at, observed = function_body(raw, name)
        need(observed_at == row["offset"] and observed == body,
             "whole actual appended function: " + name)
        append += body
        added.append(dict(name=name, offset=observed_at, identity=identity(body)))
    need(identity(append) == {"bytes": 43271, "sha256": "65b9cf34425cacda9066724a2348547ca94a7e20a9391483223e4022cc751ed0"}
         and APPEND_AT + len(append) == len(raw) and raw[APPEND_AT:] == append,
         "complete current-source appended suffix and physical EOF")
    prefix = raw[:APPEND_AT]
    need(prefix.count(after) == 1 and prefix[GATEWAY_AT:GATEWAY_AT + len(after)] == after,
         "one entire current gateway at its fixed physical coordinate")
    global_parent = prefix.replace(after, before, 1)
    coordinate_parent = prefix[:GATEWAY_AT] + before + prefix[GATEWAY_AT + len(after):]
    need(global_parent == coordinate_parent and identity(global_parent) == PARENT,
         "both complete source inverses recover the immutable a0eb parent")
    parent = global_parent
    need(parent.count(before) == 1
         and parent[GATEWAY_AT:GATEWAY_AT + len(before)] == before
         and parent.replace(before, after, 1) + append == raw
         and parent[:GATEWAY_AT] + after + parent[GATEWAY_AT + len(before):] + append == raw,
         "both complete forward constructions reproduce every3434 source byte")
    need(len(re.findall(rb"^fn ", parent, re.M)) == 3424
         and len(re.findall(rb"^fn ", raw, re.M)) == 3434,
         "all original3424 and complete current3434 function headers")
    groups = {}
    populations = (
        ("complete_created_leaf_current_bindings", 127, 1),
        ("complete_inline_current_bindings", 35, 1),
        ("complete_error_current_bindings", 48, 0),
        ("complete_retained_count_current_bindings", 9, 0),
    )
    for key, count, changed_expected in populations:
        records = binding[key]
        need(len(records) == count and len({row["name"] for row in records}) == count,
             "entire distinct original application contract population: " + key)
        checked, changed = [], 0
        for row in records:
            name, parent_at, current_at = row["name"], row["parent_offset"], row["current_offset"]
            original_fact, current_fact = row["original_identity"], row["current_identity"]
            need(type(parent_at) is int and type(current_at) is int
                 and 0 <= parent_at < len(parent) and 0 <= current_at < APPEND_AT,
                 "entire bounded contract source coordinates")
            old_at, old_body = function_body(parent, name)
            new_at, new_body = function_body(raw, name)
            need(old_at == parent_at and new_at == current_at
                 and identity(old_body) == original_fact and identity(new_body) == current_fact,
                 "whole original/current contract body: " + name)
            if row["disposition"] == "UNCHANGED_COMPLETE_BODY":
                need(old_body == new_body and name != GATEWAY
                     and current_at == parent_at + (4 if parent_at > GATEWAY_AT else 0),
                     "unchanged complete original body and exact coordinate bridge: " + name)
            else:
                need(row["disposition"] == "EXPLICIT_CHANGED_GATEWAY_WITH_WHOLE_INVERSE"
                     and name == GATEWAY and parent_at == current_at == GATEWAY_AT
                     and old_body == before and new_body == after,
                     "only the registered complete changed gateway")
                changed += 1
            checked.append(dict(name=name, original_identity=original_fact, current_identity=current_fact,
                                parent_offset=parent_at, current_offset=current_at,
                                disposition=row["disposition"], whole_original_and_current_bytes_checked=True))
        need(changed == changed_expected, "exact changed/unchanged body count: " + key)
        groups[key] = dict(count=count, changed=changed, unchanged=count - changed, complete_functions=checked)

    names = binding["original69_ABI_unchanged_names"]
    need(len(names) == len(set(names)) == 69 and GATEWAY not in names,
         "all original69 observer ABI names with no replacement gateway")
    abi = {}
    for name in names:
        parent_at, old_body = function_body(parent, name)
        current_at, new_body = function_body(raw, name)
        need(old_body == new_body and current_at == parent_at + (4 if parent_at > GATEWAY_AT else 0),
             "entire original observer ABI body remains unchanged: " + name)
        abi[name] = dict(parent_offset=parent_at, current_offset=current_at, identity=identity(new_body))
    return parent, dict(
        schema="heptatorch3434.affinity.actual-current-application-source-binding.v1",
        status="PASS_WHOLE_CURRENT_SOURCE_AND_EXACT_HISTORICAL_PARENT_BINDING",
        source=SOURCE, historical_parent=PARENT, binding_input=BINDING,
        whole_source_global_inverse_equal=True, whole_source_coordinate_inverse_equal=True,
        whole_source_global_forward_equal=True, whole_source_coordinate_forward_equal=True,
        entire_original3424_parent_restored=True, complete_added_functions=added,
        complete_contract_groups=groups, complete_original69_ABI=abi,
        original_fixture_source_identity_preserved=True,
        reconstructed_parent_executed=False, source_decode_only=True,
        compiler_executed=False, native_executed=False, Torch_executed=False, qualification="HOLD")
