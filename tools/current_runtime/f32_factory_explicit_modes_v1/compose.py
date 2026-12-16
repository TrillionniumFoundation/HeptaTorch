#!/usr/bin/env python3
"""Derive explicit per-backward factory flags from the complete fixed2440 source.

No native execution, global mode mutation, or Owner storage is used here.
The old backward_command ABI passes the explicit documented default pair.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

HEADER = "hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
ORIGINAL = {"bytes":7567571,"sha256":"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"}
CURRENT = {"bytes":7653654,"sha256":"8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd"}
CLOSURE = ["backward_command","view_previous_backward_command","backward_execute","dtype_original_backward_execute","history_atomic_execute","gradient_apply","gradient_finish","incoming_merge_edge","incoming_construct","tanhshrink_previous_incoming_merge_edge","dview_previous_incoming_construct","to_zero_factory_incoming"]
EXPECTED = {"backward_command":{"original":{"bytes":754,"sha256":"1bc1514c6f27d4f26573bd439be8f668fb034a593f6d8e6f03923d7640e74738"},"derived":{"bytes":1150,"sha256":"6f8bc41d14dc8a643008150e42a92c44c92f51548fc89b8789b69909b6ea06ad"},"counts":{"blocks":5,"edges":4,"threaded_calls":1,"scope_gate":0}},"view_previous_backward_command":{"original":{"bytes":854,"sha256":"46dc8a03627fde958147091ea917c77e2143b730fbb7785f94cc3f4906a37626"},"derived":{"bytes":1250,"sha256":"9bb75a6b7eee35aca53bc69503b5f79f60a34430730e25a59dba3f0d2fa51fc3"},"counts":{"blocks":5,"edges":4,"threaded_calls":1,"scope_gate":0}},"backward_execute":{"original":{"bytes":2510,"sha256":"45172329db00132bc2722a14e9776bdd86e8de8ce69c89c4fa6506b45fb41787"},"derived":{"bytes":3686,"sha256":"a3a0145f42faf6420e493f6a40326ddefe1c74786f12c0ed42b8006c2cbbbd2a"},"counts":{"blocks":15,"edges":16,"threaded_calls":2,"scope_gate":0}},"dtype_original_backward_execute":{"original":{"bytes":16206,"sha256":"c2949ca2e54ccab1720580e1117bdc01dc032be5ec95af1da41901a59d27dfad"},"derived":{"bytes":21358,"sha256":"98d0411f65d699ee084d97fa7cc828e75221c2cc51410ecddee5a8288ee2bd72"},"counts":{"blocks":67,"edges":79,"threaded_calls":2,"scope_gate":0}},"history_atomic_execute":{"original":{"bytes":17733,"sha256":"c2243108e066b60562943023f93a2ea0c84ff10e48921f50f6ac328902d31898"},"derived":{"bytes":22589,"sha256":"3038a66bfa8594da5ab241d2f877f71809a53e67a4b1d919150eee275de336ae"},"counts":{"blocks":63,"edges":76,"threaded_calls":1,"scope_gate":0}},"gradient_apply":{"original":{"bytes":2265,"sha256":"ff4dd35512b6f547d55a7bb65ec3f0870210f12f5332aaf6c3be9415d88b79c4"},"derived":{"bytes":3109,"sha256":"378d3da175ca6f9195bdb7d624f46ef2d14fc1335e6b369a4b24cc494cac5f81"},"counts":{"blocks":10,"edges":13,"threaded_calls":1,"scope_gate":0}},"gradient_finish":{"original":{"bytes":2541,"sha256":"10ad1e2990606f45470d3b955b9e20bf6fffb564d9214b0f7ebb89c7594213b2"},"derived":{"bytes":3289,"sha256":"3b83ae78a7420eaf670f3b62acc06b85bf8f1394aa07a5737b124010e9a10e2a"},"counts":{"blocks":9,"edges":11,"threaded_calls":1,"scope_gate":0}},"incoming_merge_edge":{"original":{"bytes":7513,"sha256":"24a7398f6b6016584d4d944b03fe5fd1d7d45acb1351ce802dd70042504eb808"},"derived":{"bytes":10191,"sha256":"61a7819cfc8363b80f128d6b0244c9685595a3c036061dd34d4c0591e4098661"},"counts":{"blocks":29,"edges":37,"threaded_calls":3,"scope_gate":0}},"incoming_construct":{"original":{"bytes":1863,"sha256":"19b55e38af135935913fc7dbfa19207832c8b277bd0e3a2bede878a304031392"},"derived":{"bytes":2677,"sha256":"a8eb8cc3d61641e08ac222a824b885cd465c8b9c4d4b7f0ca39680f780f82d42"},"counts":{"blocks":10,"edges":12,"threaded_calls":1,"scope_gate":0}},"tanhshrink_previous_incoming_merge_edge":{"original":{"bytes":7029,"sha256":"5acd0818488373688d79ff282e9d20e723a91d5b373c3edc33995c3103b23dfc"},"derived":{"bytes":9289,"sha256":"8d2b00341e55b18ced57774728aa199043c950e435e4413387f8921504e36bb7"},"counts":{"blocks":26,"edges":33,"threaded_calls":2,"scope_gate":0}},"dview_previous_incoming_construct":{"original":{"bytes":1106,"sha256":"264773bb9dbc2d16efec34c4a4540083f8bfaf1a4997b7d5b18bcd48572c2812"},"derived":{"bytes":1690,"sha256":"95cefa1cb8521a6c352a9f8b6b9a582f49d50557f4a40ace85bf26268bcad3dd"},"counts":{"blocks":7,"edges":8,"threaded_calls":1,"scope_gate":0}},"to_zero_factory_incoming":{"original":{"bytes":4308,"sha256":"3772036d10c16598521b7252d4a9f212cfd62d9c37a993793c00c546160f245a"},"derived":{"bytes":6037,"sha256":"2066daa676629a41773e445f81a53188b37d774620686484c387ed80f7965d5e"},"counts":{"blocks":21,"edges":25,"threaded_calls":0,"scope_gate":1}}}
SUPPORT = {"rng03":{"bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"owners":{"bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"}}
LIMITS = {"parameters": 16, "results": 3, "blocks_per_function": 256}
SUFFIX = "_factory_modes"
DEFAULT_WRAPPER = "fn backward_command(v0:mutbuf,v1:u64,v2:u64,v3:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64,v2:u64,v3:u64)\n  fm_default_zero:u64 = const() {\"value\":0}\n  fm_default_one:u64 = const() {\"value\":1}\n  fm_default_algorithms:bool = compare.eq(fm_default_zero,fm_default_one)\n  fm_default_fill:bool = compare.eq(fm_default_one,fm_default_one)\n  fm_default_result:u64 = call(v0,v1,v2,v3,fm_default_algorithms,fm_default_fill) {\"function\":\"backward_command_factory_modes\"}\n  ret(fm_default_result)\nend\n"
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
SIGNATURE = re.compile(r"^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) entry\(([A-Za-z_]\w*)\)\n")
BLOCK = re.compile(r"^block ([A-Za-z_]\w*)\(([^)]*)\)$")
CALLEE = re.compile(r'"function":"([A-Za-z_]\w*)"')
INSTRUCTION = re.compile(r"^  ([A-Za-z_]\w*):([A-Za-z_]\w*) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^)]*)\)(?: (.*))?$")
CALL_LINE = re.compile(r'^  ([A-Za-z_]\w*:[A-Za-z_]\w* = call)\(([^)]*)\) \{"function":"([A-Za-z_]\w*)"\}\n$')
JUMP = re.compile(r"^  jump ([A-Za-z_]\w*)\(([^)]*)\)$")
BRANCH = re.compile(r"^  branch ([A-Za-z_]\w*) ([A-Za-z_]\w*)\(([^)]*)\) ([A-Za-z_]\w*)\(([^)]*)\)$")
RETURN = re.compile(r"^  ret\(([^)]*)\)$")


def need(ok, description):
    if not ok:
        raise ValueError(description)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode("ascii")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def parameters(text):
    result = []
    for item in text.split(",") if text else []:
        match = re.fullmatch(r"([A-Za-z_]\w*):([A-Za-z_]\w*)", item)
        need(match is not None, "complete typed parameter")
        result.append(dict(name=match[1], type=match[2]))
    return result


def signature(body):
    match = SIGNATURE.match(body)
    need(match is not None, "complete original or derived function signature")
    return dict(name=match[1], args=parameters(match[2]),
                returns=match[3].split(",") if match[3] else [], entry=match[4])


def split_source(raw):
    text = raw.decode("ascii")
    need(text.startswith(HEADER), "entire exact HIA header")
    functions, order, cursor = {}, [], len(HEADER)
    for match in FUNCTION.finditer(text):
        need(match.start() == cursor and match[1] not in functions,
             "all function bytes consumed without gaps or duplicate names")
        functions[match[1]] = match[0]
        order.append(match[1])
        cursor = match.end()
    need(cursor == len(text) and len(order) == len(re.findall(r"^fn ", text, re.M)),
         "complete source consumed through EOF")
    return text, functions, order


def call_graph(functions, external=()):
    calls = {}
    for name, body in functions.items():
        rows = [line for line in body.splitlines() if " = call(" in line]
        need(all(CALLEE.search(line) is not None for line in rows),
             "every ordinary call has its named callee")
        calls[name] = sorted(set(CALLEE.findall(body)))
        need(all(callee in functions or callee in external for callee in calls[name]),
             "every complete callee exists locally or is an exact declared support export")
    return calls


def canonical_signature(header):
    match = re.match(r"^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)", header)
    need(match is not None, "complete unit definition or import signature")
    return dict(args=[item["type"] for item in parameters(match[2])],
                returns=match[3].split(",") if match[3] else [],
                effects=match[4].split(",") if match[4] else [])


def support_unit(raw, label):
    need(identity(raw) == SUPPORT[label], "entire exact unchanged support source: " + label)
    text = raw.decode("ascii")
    header = re.match(r"^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_]\w*)\nexports\(([^)]*)\)\n", text)
    need(header is not None, "complete support unit header and exports")
    exports = header[2].split(",")
    need(len(exports) == len(set(exports)), "unique named support exports")
    definitions, imports, signatures = {}, {}, {}
    cursor = header.end()
    while cursor < len(text):
        match = re.match(r"fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(([A-Za-z_]\w*)\))\n", text[cursor:])
        need(match is not None and match[1] not in signatures,
             "every support byte consumed once with unique unit-local names")
        name = match[1]
        signatures[name] = canonical_signature(match[0])
        if match[5] == "external()":
            imports[name] = signatures[name]
            cursor += match.end()
        else:
            end = text.find("\nend\n", cursor + match.end())
            need(end >= 0, "entire support function body")
            definitions[name] = text[cursor:end + 5]
            cursor = end + 5
    need(cursor == len(text) and set(exports) <= definitions.keys(),
         "all support exports resolve to whole local definitions through EOF")
    calls = call_graph(definitions, imports)
    return dict(module=header[1], exports=exports, definitions=definitions,
                imports=imports, signatures=signatures, calls=calls,
                identity=identity(raw))


def linked_source_closure(functions, rng, owners):
    need(not rng["imports"] and len(rng["definitions"]) == 18
         and len(owners["definitions"]) == 10 and len(owners["imports"]) == 19,
         "complete original support unit populations")
    need(not (set(functions) & set(rng["exports"]))
         and not (set(owners["exports"]) & (set(functions) | set(rng["exports"]))),
         "complete named exports have no collisions; repeated private names remain unit-local")
    public = {name: canonical_signature(body) for name, body in functions.items()}
    public.update({name: rng["signatures"][name] for name in rng["exports"]})
    need(all(name in public and public[name] == declared
             for name, declared in owners["imports"].items()),
         "all nineteen original owner imports match full parameter/result/effect signatures")
    graph, bodies = {}, {}
    for name, targets in call_graph(functions, rng["exports"]).items():
        qualified = "runtime:" + name
        bodies[qualified] = functions[name]
        graph[qualified] = ["rng03:" + target if target in rng["exports"] else "runtime:" + target
                            for target in targets]
    for name, targets in rng["calls"].items():
        qualified = "rng03:" + name
        bodies[qualified] = rng["definitions"][name]
        graph[qualified] = ["rng03:" + target for target in targets]
    for name, targets in owners["calls"].items():
        qualified = "owners:" + name
        bodies[qualified] = owners["definitions"][name]
        graph[qualified] = [
            "owners:" + target if target in owners["definitions"] else
            "rng03:" + target if target in rng["exports"] else "runtime:" + target
            for target in targets]
    need(all(target in graph for targets in graph.values() for target in targets),
         "the entire aggregate and both complete support units have no unresolved named callee")
    return graph, bodies


def reachable(calls, roots):
    found, pending = set(roots), list(roots)
    while pending:
        for target in calls.get(pending.pop(), []):
            if target not in found:
                found.add(target)
                pending.append(target)
    return found


def affected_closure(calls):
    reverse = {name: [] for name in calls}
    for name, callees in calls.items():
        for target in callees:
            reverse.setdefault(target, []).append(name)
    ancestors = reachable(reverse, ["to_zero_factory_incoming"])
    descendants = reachable(calls, ["backward_command"])
    need(ancestors & descendants == set(CLOSURE) and len(CLOSURE) == 12,
         "the complete backward-to-factory subgraph is exactly twelve functions")
    need(sorted(reverse["backward_command"]) ==
         ["dtype_original_object_command", "f32_public_ad_v2_command"],
         "both original callers retain the exact four-argument backward ABI")
    return reverse, descendants


def complete_inverse(original, edits, expected):
    current, positions = original, []
    for edit in edits:
        before, after = edit["before"], edit["after"]
        need(edit["count"] == 1 and before and before != after and current.count(before) == 1,
             "each entire literal edit has one exact original selector")
        position = current.index(before)
        positions.append((position, before, after))
        current = current[:position] + after + current[position + len(before):]
    need(current == expected, "complete forward source reproduction")
    inverse = current
    for position, before, after in reversed(positions):
        need(inverse[position:position + len(after)] == after,
             "entire positional inverse range")
        inverse = inverse[:position] + before + inverse[position + len(after):]
    global_inverse = current
    for edit in reversed(edits):
        need(edit["after"] and global_inverse.count(edit["after"]) == 1,
             "complete positive literal global inverse selector")
        global_inverse = global_inverse.replace(edit["after"], edit["before"])
    need(inverse == global_inverse == original,
         "whole original restored by positional and global inverses")
    return dict(complete_forward=True, complete_position_inverse=True,
                complete_global_inverse=True, edit_count=len(edits),
                original=identity(original), current=identity(current))


def mode_pair(block):
    return ["fm_algorithms_" + block, "fm_fill_" + block]


def mode_parameters(block):
    return ",".join(name + ":bool" for name in mode_pair(block))


def derive_function(name, original):
    head = re.match(r"^fn ([A-Za-z_]\w*)\(([^)]*)\)( -> \([^)]*\) effects\([^)]*\) entry\(([A-Za-z_]\w*)\))\n", original)
    need(head is not None and head[1] == name, "complete original function header")
    labels = re.findall(r"^block ([A-Za-z_]\w*)\(", original, re.M)
    need(len(labels) == len(set(labels)) and head[4] in labels,
         "all complete original block names")
    need(re.search(r"\bfm_(?:algorithms|fill|active)_", original) is None,
         "new immutable mode values have fresh names")
    counts = dict(blocks=0, edges=0, threaded_calls=0, scope_gate=0)
    edits, result, block = [], [], None
    for line in original.splitlines(keepends=True):
        after = line
        if line == head[0]:
            after = ("fn " + name + SUFFIX + "(" + head[2] + "," +
                     mode_parameters(head[4]) + ")" + head[3] + "\n")
        elif line.startswith("block "):
            match = BLOCK.fullmatch(line[:-1])
            need(match is not None, "complete block declaration")
            block = match[1]
            after = "block " + block + "(" + match[2] + "," + mode_parameters(block) + ")\n"
            counts["blocks"] += 1
        elif line.startswith(("  jump ", "  branch ")):
            def edge(match):
                need(block is not None and match[1] in labels, "complete original edge target")
                counts["edges"] += 1
                return match[1] + "(" + match[2] + "," + ",".join(mode_pair(block)) + ")"
            after = re.sub(r"([A-Za-z_]\w*)\(([^)]*)\)", edge, line)
        elif " = call(" in line:
            match = CALL_LINE.fullmatch(line)
            need(match is not None, "complete named ordinary call")
            if match[3] in CLOSURE:
                after = ("  " + match[1] + "(" + match[2] + "," +
                         ",".join(mode_pair(block)) + ') {"function":"' +
                         match[3] + SUFFIX + '"}\n')
                counts["threaded_calls"] += 1
        if after != line:
            edits.append(dict(before=line, after=after, count=1))
        result.append(after)
    current = "".join(result)
    if name == "to_zero_factory_incoming":
        before = "  jump b13(v98,v101,v107,v110,v111,fm_algorithms_b12,fm_fill_b12)\n"
        after = ("  fm_active_b12:bool = bool.and(fm_algorithms_b12,fm_fill_b12)\n"
                 "  branch fm_active_b12 b13(v98,v101,v107,v110,v111,fm_algorithms_b12,fm_fill_b12) "
                 "b17(v98,v101,v107,v110,fm_algorithms_b12,fm_fill_b12)\n")
        need(current.count(before) == 1, "exact original NaN-fill entry edge")
        current = current.replace(before, after)
        edits.append(dict(before=before, after=after, count=1))
        counts["scope_gate"] = 1
    proof = complete_inverse(original, edits, current)
    need(identity(original) == EXPECTED[name]["original"]
         and identity(current) == EXPECTED[name]["derived"]
         and counts == EXPECTED[name]["counts"],
         "complete frozen original/current function identities and exact edit census")
    return current, dict(name=name, derived_name=name + SUFFIX,
                         original=identity(original), derived=identity(current),
                         original_body=original, edits=edits, counts=counts,
                         complete_inverse=proof)


def validate_ssa(body, signatures):
    sig = signature(body)
    need(len(sig["args"]) <= LIMITS["parameters"] and len(sig["returns"]) <= LIMITS["results"],
         "unchanged native function parameter/result limits")
    blocks, order, block = {}, [], None
    for line in body.rstrip("\n").split("\n")[1:]:
        match = BLOCK.fullmatch(line)
        if match is not None:
            need(match[1] not in blocks, "unique actual block")
            block = dict(name=match[1], params=parameters(match[2]), lines=[])
            blocks[match[1]] = block
            order.append(match[1])
        elif line != "end":
            need(block is not None, "all instructions inside a complete block")
            block["lines"].append(line)
    need(0 < len(blocks) <= LIMITS["blocks_per_function"]
         and all(len(block["params"]) <= LIMITS["parameters"] for block in blocks.values()),
         "unchanged native block and block-parameter limits")
    need(sig["entry"] in blocks and blocks[sig["entry"]]["params"] == sig["args"],
         "actual function and entry block have identical complete parameters")
    targets, instructions, calls, edges = {}, 0, 0, 0
    for label in order:
        current = blocks[label]
        scope = {}
        for parameter in current["params"]:
            need(parameter["name"] not in scope, "unique local block parameter")
            scope[parameter["name"]] = parameter["type"]
        targets[label], terminated = [], False
        def value(name):
            need(name in scope, "actual value is defined in the current block: " + sig["name"] + "." + label + "." + name)
            return scope[name]
        def compatible(actual, expected):
            return actual == expected or (actual == "mutbuf" and expected == "readbuf")
        def edge(target, arguments):
            nonlocal edges
            need(target in blocks, "actual complete target block")
            args = arguments.split(",") if arguments else []
            expected = blocks[target]["params"]
            need(len(args) == len(expected) and
                 all(compatible(value(name), expected[index]["type"])
                     for index, name in enumerate(args)), "all actual edge argument types")
            edges += 1
            targets[label].append(target)
        for line in current["lines"]:
            need(not terminated, "no instruction after a terminator")
            match = INSTRUCTION.fullmatch(line)
            if match is not None:
                name, kind, operation, arguments, metadata = match.groups()
                args = arguments.split(",") if arguments else []
                need(name not in scope, "unique actual local definition")
                actual = [value(item) for item in args]
                if operation == "call":
                    named = CALLEE.search(metadata or "")
                    target = named[1] if named is not None else None
                    need(target in signatures, "actual named callee signature")
                    callee = signatures[target]
                    need(len(args) == len(callee["args"]) and callee["returns"] == [kind]
                         and all(compatible(item, callee["args"][index]["type"])
                                 for index, item in enumerate(actual)),
                         "all complete actual call arguments and return types")
                    calls += 1
                if operation.startswith("bool."):
                    need(kind == "bool" and all(item == "bool" for item in actual),
                         "new mode operations consume and return only boolean values")
                scope[name] = kind
                instructions += 1
                continue
            match = JUMP.fullmatch(line)
            if match is not None:
                edge(match[1], match[2])
                terminated = True
                continue
            match = BRANCH.fullmatch(line)
            if match is not None:
                need(value(match[1]) == "bool", "actual branch condition is boolean")
                edge(match[2], match[3])
                edge(match[4], match[5])
                terminated = True
                continue
            match = RETURN.fullmatch(line)
            if match is not None:
                args = match[1].split(",") if match[1] else []
                need([value(name) for name in args] == sig["returns"], "entire return signature")
                terminated = True
                continue
            raise ValueError("unparsed actual instruction: " + line)
        need(terminated, "every actual block has its final terminator")
    seen = reachable(targets, [sig["entry"]])
    need(seen == set(order), "every complete current block is reachable")
    return dict(functions=1, blocks=len(order), edges=edges, instructions=instructions,
                calls=calls, unreachable=[], function_parameters=len(sig["args"]),
                maximum_block_parameters=max(len(block["params"]) for block in blocks.values()),
                unchanged_native_limits=LIMITS)


def compose(parent_raw, rng_raw, owners_raw):
    need(identity(parent_raw) == ORIGINAL, "complete exact original2440 source identity")
    original, functions, order = split_source(parent_raw)
    need(len(functions) == 2440, "complete original2440 function population")
    rng, owners = support_unit(rng_raw, "rng03"), support_unit(owners_raw, "owners")
    original_link_graph, original_link_bodies = linked_source_closure(functions, rng, owners)
    calls = call_graph(functions, rng["exports"])
    callers, descendants = affected_closure(calls)
    derived_functions, function_proofs = {}, []
    for name in CLOSURE:
        derived, proof = derive_function(name, functions[name])
        need(name + SUFFIX not in functions, "new explicit mode entry does not collide")
        derived_functions[name + SUFFIX] = derived
        function_proofs.append(proof)
    appended = "".join(derived_functions[name + SUFFIX] for name in CLOSURE)
    need(original.count(functions["backward_command"]) == 1, "one whole old backward entry")
    current = original.replace(functions["backward_command"], DEFAULT_WRAPPER) + appended
    need(identity(current) == CURRENT, "whole current2452 source byte identity")
    current_text, current_functions, current_order = split_source(current.encode("ascii"))
    need(current_text == current and len(current_functions) == 2452
         and current_order == order + [name + SUFFIX for name in CLOSURE],
         "entire original order retained with exactly twelve appended functions")
    unchanged = {name: identity(body) for name, body in functions.items()
                 if name != "backward_command"}
    need(len(unchanged) == 2439 and all(current_functions[name] == functions[name] for name in unchanged),
         "all2439 other complete original bodies remain byte-identical")
    need(signature(current_functions["backward_command"]) == signature(functions["backward_command"]),
         "complete original backward caller ABI unchanged")
    all_calls = call_graph(current_functions, rng["exports"])
    current_link_graph, current_link_bodies = linked_source_closure(current_functions, rng, owners)
    for name in CLOSURE:
        expected = sorted(target + SUFFIX if target in CLOSURE else target for target in calls[name])
        need(all_calls[name + SUFFIX] == expected, "complete changed call edges remain inside the exact mode closure")
    need(all_calls["backward_command"] == ["backward_command" + SUFFIX],
         "legacy wrapper directly uses the explicit mode entry")
    signatures = {name: signature(body) for name, body in current_functions.items()}
    actual_ssa = {"backward_command": validate_ssa(DEFAULT_WRAPPER, signatures)}
    for name, body in derived_functions.items():
        actual_ssa[name] = validate_ssa(body, signatures)
    boundary = sorted({target for name in CLOSURE for target in calls[name] if target not in CLOSURE})
    need(len(boundary) == 51 and all(current_functions[name] == functions[name] for name in boundary),
         "all51 complete direct boundary callees are unchanged")
    last = functions[order[-1]]
    whole_edits = [
        dict(before=functions["backward_command"], after=DEFAULT_WRAPPER, count=1),
        dict(before=last, after=last + appended, count=1),
    ]
    whole_inverse = complete_inverse(original, whole_edits, current)
    complete_dependency_names = sorted(reachable(calls, CLOSURE))
    need(all(name in functions and name in current_functions for name in complete_dependency_names),
         "every complete transitive original dependency remains available")
    qualified_dependencies = sorted(reachable(original_link_graph, ["runtime:" + name for name in CLOSURE]))
    need(len(qualified_dependencies) == 676 and all(name in current_link_bodies for name in qualified_dependencies),
         "all676 complete namespaced transitive backward dependencies remain available")
    proof = dict(
        schema="heptatorch.f32-factory-explicit-modes.source-admission.v1",
        status="PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_SOURCE_AND_INVERSES",
        original_source=ORIGINAL, source=CURRENT,
        parent_functions=2440, functions=2452, changed_original_functions=["backward_command"],
        unchanged_original_functions=2439, added_functions=[name + SUFFIX for name in CLOSURE],
        explicit_mode_entry=signature(derived_functions["backward_command" + SUFFIX]),
        default_flags=dict(deterministic_algorithms=False, fill_uninitialized_memory=True),
        original_backward_callers=sorted(callers["backward_command"]),
        complete_original_call_graph=calls,
        complete_original_link_graph=original_link_graph,
        complete_current_link_graph=current_link_graph,
        complete_linked_support={label: dict(identity=unit["identity"], module=unit["module"],
            exports=unit["exports"], imports=unit["imports"],
            complete_function_identities={name: identity(body) for name, body in unit["definitions"].items()})
            for label, unit in (("rng03", rng), ("owners", owners))},
        complete_qualified_backward_dependencies={name: identity(original_link_bodies[name]) for name in qualified_dependencies},
        repeated_support_private_names_are_unit_local=True,
        complete_named_link_closure=True, original_Owner_import_signatures_preserved=True,
        complete_original_backward_dependency_names=sorted(descendants),
        complete_transitive_dependency_identities={name: identity(functions[name]) for name in complete_dependency_names},
        complete_unchanged_original_function_identities=unchanged,
        complete_direct_boundary={name: identity(functions[name]) for name in boundary},
        complete_function_inverses=function_proofs, whole_source_edits=whole_edits,
        complete_whole_source_inverse=whole_inverse, complete_actual_SSA=actual_ssa,
        original_Owner_layout_and_all_allocator_bodies_unchanged=True,
        modes_are_only_immutable_function_and_block_arguments=True,
        no_new_mode_state_or_Owner_memory_access=True,
        unchanged_original_mathematical_instructions_retained_by_complete_inverse=True,
        sole_new_semantic_branch="both explicit flags select the original NaN-fill and its normal Version bump; the original zero-fill and its normal bump always follow",
        original_getter_publication_and_reference_count_bodies_unchanged=True,
        no_Version_reset_or_shape_dependent_mode_inference=True,
        existing_outer_wire_protocol_unchanged=True,
        explicit_four_mode_wire_caller_not_added=True,
        original_720_FAILURE_preserved=True,
        public_qualification="HOLD", source_only=True,
        native_built=False, native_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return current.encode("ascii"), proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--rng", type=Path, required=True)
    parser.add_argument("--owners", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = args.parent.resolve(strict=True)
    rng_path, owners_path = args.rng.resolve(strict=True), args.owners.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists(), "fresh complete source output")
    source_before = Path(__file__).read_bytes()
    parent_raw = parent.read_bytes()
    rng_raw, owners_raw = rng_path.read_bytes(), owners_path.read_bytes()
    aggregate, proof = compose(parent_raw, rng_raw, owners_raw)
    need(parent.read_bytes() == parent_raw and Path(__file__).read_bytes() == source_before
         and rng_path.read_bytes() == rng_raw and owners_path.read_bytes() == owners_raw,
         "entire parent, support units, and constructor source unchanged after all source checks")
    proof["constructor"] = identity(source_before)
    proof["parent_path"] = str(parent)
    proof["support_paths"] = dict(rng03=str(rng_path), owners=str(owners_path))
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(aggregate)
    (output / "source-admission.json").write_text(json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n")
    need((output / "aggregate.hepta").read_bytes() == aggregate, "complete written aggregate readback")
    print(json.dumps({key: proof[key] for key in (
        "status", "parent_functions", "functions", "changed_original_functions",
        "unchanged_original_functions", "added_functions", "default_flags",
        "public_qualification", "source_only", "native_executed", "runtime_qualified")},
        sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
