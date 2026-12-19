"""Locate the one complete retained unary call; this grants no route qualification."""
import collections
import hashlib
import re

SOURCE_BYTES = 11423800
SOURCE_SHA = "8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 combined_scalar67_leafview_ad3836_v1\n"
HOOK = rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
OWNER = "softmin_protocol_previous_command"
TARGET = "native_parameterized_elu_unary"
EXTERNALS = frozenset(("rng_seed", "rng_next", "rng_unit32", "rng_restore", "rng_next64",
                      "rng_unit64", "cg_putw", "round_f16", "round_bf16"))


def need(value, message):
    if not value:
        raise ValueError("complete retained hook discovery: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def discover(source, bodies):
    need(pin(source) == dict(bytes=SOURCE_BYTES, sha256=SOURCE_SHA), "one entire actual compiled source")
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", source, re.M | re.S))
    actual = {m[1].decode():m[0] for m in matches}
    need(len(actual) == len(matches) == 3632 and list(actual) == list(bodies)
         and actual == bodies and HEADER + b"".join(actual.values()) == source,
         "every complete parsed function and its source order remain actual")
    found = [(name, target.decode()) for name, body in actual.items()
             for target in re.findall(HOOK, body)]
    need(found == [(OWNER, TARGET)] and TARGET in actual,
         "exactly one whole-source retained unary hook and its actual target")
    graph = {name:re.findall(rb'\bcall\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', body)
             for name, body in actual.items()}
    graph = {name:[v.decode() for v in targets] for name, targets in graph.items()}
    external = {target for targets in graph.values() for target in targets if target not in actual}
    need(external == EXTERNALS,
         "exact separately linked support-symbol inventory; complete cold admission remains mandatory")
    pending = collections.deque(["command"])
    previous = {"command":None}
    while pending and OWNER not in previous:
        name = pending.popleft()
        for target in graph[name]:
            if target in actual and target not in previous:
                previous[target] = name
                pending.append(target)
    need(OWNER in previous, "the retained hook owner is connected to the actual public command call graph")
    path = []
    name = OWNER
    while name is not None:
        path.append(name)
        name = previous[name]
    path.reverse()
    need(path[0] == "command" and path[-1] == OWNER and len(set(path)) == len(path)
         and all(b in graph[a] for a, b in zip(path, path[1:])), "complete explicit call-graph discovery path")
    return dict(schema="heptatorch.original35.complete-retained-hook-discovery.v1",
        status="PASS_COMPLETE_CURRENT_HOOK_TARGET_DISCOVERY_ONLY",
        source=pin(source), functions=len(actual), owner=OWNER, target=TARGET,
        owner_body=pin(actual[OWNER]), target_body=pin(actual[TARGET]),
        actual_command_body=pin(actual["command"]),
        call_graph_path=[dict(function=name, body=pin(actual[name]),
                             next=path[i+1] if i+1<len(path) else None)
                         for i, name in enumerate(path)],
        unique_hook_count=1, source_order_and_all_function_bytes_unchanged=True,
        separately_linked_support_symbols=sorted(external),
        separately_linked_support_bodies_admitted_by_complete_cold_gate_only=True,
        path_is_call_graph_discovery_not_opcode_semantics=True,
        original_command_guard_assertions_must_still_execute=True,
        original_request_domain_qualification_granted=False,
        actual_compiled_source_or_native_image_changed=False,
        native_or_Torch_executed=False, numerical_qualification_transferred=False)


def controls(source, bodies):
    good = discover(source, bodies)
    attempts = [("truncated-source", source[:-1], bodies),
                ("appended-source", source+b"\n", bodies),
                ("changed-source-byte", bytes([source[0]^1])+source[1:], bodies)]
    missing = dict(bodies); missing.pop(OWNER)
    changed = dict(bodies); changed[OWNER] = changed[OWNER]+b"\n"
    reverse = dict(reversed(list(bodies.items())))
    attempts += [("missing-hook-owner", source, missing),
                 ("changed-hook-owner", source, changed),
                 ("changed-function-order", source, reverse)]
    results = []
    for label, raw, mapping in attempts:
        try:
            discover(raw, mapping)
        except (ValueError, AssertionError):
            results.append(dict(control=label, refused=True))
        else:
            raise ValueError("complete retained hook discovery: corrupt input accepted: "+label)
    return dict(discovery=good, controls=results,
                status="PASS_COMPLETE_HOOK_DISCOVERY_AND_SIX_SOURCE_REFUSALS_ONLY")
