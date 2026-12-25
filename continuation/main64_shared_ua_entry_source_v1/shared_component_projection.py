"""Exact whole-unit shared-UA projection; original u32 ABI and all edge effects.

This is a source verifier. It executes no linked image and grants no native
qualification. The fixed JS component's full audit and mode specialization are
translated here; the historical F32-only u64 typed verifier is not modified.
"""
import copy
import re

NAME = r"[A-Za-z_][A-Za-z0-9_]*"


def need(ok, message):
    if not ok:
        raise ValueError("shared-UA component: " + message)


def parameters(text):
    result = []
    for field in text.split(",") if text else []:
        m = re.fullmatch("(" + NAME + r"):([A-Za-z0-9_]+)", field)
        need(m is not None, "complete parameter")
        result.append({"name": m[1], "type": m[2]})
    return result


def parse_function(body):
    head = re.match(r"^fn (" + NAME
                    + r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(("
                    + NAME + r")\)\n", body)
    need(head is not None, "complete function header")
    at, blocks = head.end(), []
    while body[at:] != "end\n":
        m = re.match(r"^block (" + NAME + r")\(([^\n]*)\)\n", body[at:])
        need(m is not None, "complete block")
        nxt = body.find("\nblock ", at + m.end())
        end = body.find("\nend\n", at + m.end())
        need(end >= 0, "complete function end")
        stop = nxt if nxt >= 0 and nxt < end else end
        lines = body[at + m.end():stop + 1].split("\n")
        need(lines.pop() == "" and len(lines) >= 1, "closed block newline")
        term = lines.pop()
        need(re.match(r"^  (ret\(|jump |branch |trap)", term), "closed terminator")
        blocks.append({"name": m[1], "params": parameters(m[2]),
                       "ops": lines, "term": term})
        at = stop + 1
    return {"name": head[1], "params": parameters(head[2]),
            "returns": head[3].split(",") if head[3] else [],
            "effects": head[4].split(",") if head[4] else [],
            "entry": head[5], "header": head[0], "blocks": blocks}


def parse_unit(raw):
    need(type(raw) is str and raw.endswith("\n"), "whole unit")
    head = re.match(r"^(hia-asm\.v1 hepta\.hia\.program\.v8 " + NAME
                    + r"\n)(exports\(([^\n]*)\)\n)", raw)
    need(head is not None, "complete unit envelope")
    signatures, definitions, imports, order = {}, {}, {}, []
    at = head.end()
    while at < len(raw):
        m = re.match(r"^fn (" + NAME
                     + r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) "
                     + r"(external\(\)|entry\((" + NAME + r")\))\n", raw[at:])
        need(m is not None and m[1] not in signatures, "unique complete signature")
        name = m[1]
        signatures[name] = {
            "params": parameters(m[2]),
            "results": m[3].split(",") if m[3] else [],
            "effects": m[4].split(",") if m[4] else [],
            "entry": None if m[5] == "external()" else m[6], "header": m[0]}
        order.append(name)
        if m[5] == "external()":
            imports[name] = m[0]
            at += m.end()
        else:
            end = raw.find("\nend\n", at + m.end())
            need(end >= 0, "complete function body")
            definitions[name] = raw[at:end + 5]
            at = end + 5
    exports = head[3].split(",") if head[3] else []
    need(len(exports) == len(set(exports))
         and all(n in definitions for n in exports), "all export definitions")
    return {"raw": raw, "header": head[1], "exportLine": head[2],
            "exports": exports, "signatures": signatures,
            "definitions": definitions, "imports": imports, "order": order}


def edges(term):
    if term.startswith("  ret(") or term.startswith("  trap"):
        return []
    result = [{"target": m[1], "args": m[2].split(",") if m[2] else []}
              for m in re.finditer("(" + NAME + r")\(([^()]*)\)", term)]
    need(len(result) == (2 if term.startswith("  branch ") else 1), "edge count")
    return result


def substitute(text, mapping):
    return re.sub(r"\b" + NAME + r"\b",
                  lambda m: mapping.get(m[0], m[0]), text)


def render_block(block):
    p = ",".join(v["name"] + ":" + v["type"] for v in block["params"])
    return ("block " + block["name"] + "(" + p + ")\n"
            + "\n".join(block["ops"]) + ("\n" if block["ops"] else "")
            + block["term"] + "\n")


def specialize(helper, base, mode, modes, decode):
    need(type(mode) is int and 0 <= mode < 6, "closed wrapper mode")
    f, original = parse_function(helper), parse_function(base)
    table = {b["name"]: b for b in f["blocks"]}
    old_names = {b["name"] for b in original["blocks"]}
    out = []
    for old in original["blocks"]:
        need(old["name"] in table, "all original blocks retained")
        b, mapping, known, ops, steps = table[old["name"]], {}, {}, [], 0
        known["shared_mode_" + old["name"]] = mode

        def alias(name):
            return mapping.get(name, name)

        while True:
            steps += 1
            need(steps <= 16, "finite component-private dispatch")
            for op in b["ops"]:
                m = re.fullmatch(r"  (" + NAME
                                 + r"):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)"
                                 + r"\(([^()]*)\)(?: (.*))?", op)
                if m and re.match(r"^shared_(frame|typed|optimizer)_(value|eq)_", m[1]):
                    args = [alias(n) for n in m[4].split(",")] if m[4] else []
                    attrs = decode(m[5].encode()) if m[5] else None
                    if m[3] == "const":
                        known[m[1]] = attrs["value"]
                    else:
                        need(m[3] == "compare.eq" and len(args) == 2
                             and all(n in known for n in args), "known selector operands")
                        known[m[1]] = known[args[0]] == known[args[1]]
                    continue
                if m and re.match(r"^shared_(frame|typed|optimizer)_result_", m[1]):
                    mapping[m[1]] = ("v20" if m[1].startswith("shared_frame_")
                                     else "v322" if m[1].startswith("shared_typed_")
                                     else "v392")
                ops.append(substitute(op, mapping))
                if m and m[3] == "const" and m[5]:
                    known[alias(m[1])] = decode(m[5].encode())["value"]
            es = edges(b["term"])
            internal = any(e["target"] not in old_names for e in es)
            if not internal:
                term = substitute(b["term"], mapping)

                def erase_mode(match):
                    args = match[2].split(",") if match[2] else []
                    need(args and known[args[-1]] == mode, "mode threaded to old edge")
                    return match[1] + "(" + ",".join(args[:-1]) + ")"

                if es:
                    term = re.sub("(" + NAME + r")\(([^()]*)\)", erase_mode, term)
                out.append({"name": old["name"], "params": copy.deepcopy(old["params"]),
                            "ops": ops, "term": term})
                break
            need(all(e["target"] not in old_names for e in es),
                 "component-private dispatch edge domain")
            if len(es) == 1:
                chosen = es[0]
            else:
                condition = re.match(r"^  branch (" + NAME + ") ", b["term"])[1]
                value = known[alias(condition)]
                need(type(value) is bool, "only the proven mode predicate is specialized")
                chosen = es[0 if value else 1]
            dest = table[chosen["target"]]
            need(len(dest["params"]) == len(chosen["args"]), "private edge arity")
            fresh = dict(mapping)
            for param, argument in zip(dest["params"], chosen["args"]):
                fresh[param["name"]] = alias(argument)
            mapping, b = fresh, dest
    header = original["header"].replace(
        "fn adam_scalar64_ua_entry(", "fn " + modes[mode]["name"] + "(")
    return header + "".join(render_block(b) for b in out) + "end\n"


def audit_function(body, signatures, decode):
    f = parse_function(body)
    blocks = {b["name"]: b for b in f["blocks"]}
    global_names = set()
    edge_count = edge_words = op_count = max_params = calls = 0

    def typed(args, types, scope, message):
        need(len(args) == len(types), message + " arity")
        for argument, kind in zip(args, types):
            need(argument in scope and scope[argument] == kind, message + " type")

    for b in f["blocks"]:
        max_params = max(max_params, len(b["params"]))
        need(len(b["params"]) <= 16, "unchanged block parameter limit")
        scope = {}
        for p in b["params"]:
            need(p["name"] not in global_names, "unique global SSA parameter")
            global_names.add(p["name"])
            scope[p["name"]] = p["type"]
        for op in b["ops"]:
            m = re.fullmatch(r"  (.+) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (.*))?", op)
            need(m is not None, "entire operation")
            args = m[3].split(",") if m[3] else []
            attrs = decode(m[4].encode()) if m[4] else None
            need(all(a in scope for a in args), "every local operand is defined")
            results = [] if m[1] == "_" else parameters(m[1])
            if m[2] == "call":
                sig = signatures[attrs["function"]]
                typed(args, [p["type"] for p in sig["params"]], scope, "call")
                need([p["type"] for p in results] == sig["results"]
                     and all(e in f["effects"] for e in sig["effects"]),
                     "full result ABI and all declared callee effects")
                calls += 1
            if results and re.match(r"^shared_.*_(value|eq)_", results[0]["name"]):
                need(m[2] in ("const", "compare.eq"), "new selector operation closure")
                if m[2] == "const":
                    need(results[0]["type"] == "u64" and type(attrs["value"]) is int
                         and 0 <= attrs["value"] <= 5, "closed mode constant")
                else:
                    typed(args, ["u64", "u64"], scope, "mode comparison")
                    need(results[0]["type"] == "bool", "mode predicate")
            for result in results:
                need(result["name"] not in global_names, "unique SSA result")
                global_names.add(result["name"])
                scope[result["name"]] = result["type"]
            op_count += 1
        if b["term"].startswith("  branch "):
            c = re.match(r"^  branch (" + NAME + ") ", b["term"])[1]
            need(scope[c] == "bool", "branch predicate")
        for e in edges(b["term"]):
            need(e["target"] in blocks and e["target"] != f["entry"],
                 "real destination and no branch to entry")
            typed(e["args"], [p["type"] for p in blocks[e["target"]]["params"]],
                  scope, "edge")
            edge_words += sum(2 if scope[a] in ("readbuf", "mutbuf", "buffer", "chain")
                              else 1 for a in e["args"])
            edge_count += 1
        if b["term"].startswith("  ret("):
            m = re.fullmatch(r"  ret\(([^()]*)\)", b["term"])
            need(m is not None, "complete return")
            typed(m[1].split(",") if m[1] else [], f["returns"], scope, "return")
    need(len(f["blocks"]) <= 256 and len(global_names) <= 2048
         and blocks[f["entry"]]["params"] == f["params"], "original block/SSA and entry ABI")
    return {"blocks": len(f["blocks"]), "instructions": op_count, "edges": edge_count,
            "edge_words": edge_words, "max_block_parameters": max_params,
            "ssa_names": len(global_names), "calls": calls, "returns": f["returns"],
            "parameter_types": [p["type"] for p in f["params"]]}


def apply_complete(before_raw, owner_raw, D, decode, identity):
    before_text, owner_text = before_raw.decode("ascii"), owner_raw.decode("ascii")
    before, owner = parse_unit(before_text), parse_unit(owner_text)
    helper_name, removed = "shared_ua_entry_dispatch_v1", "so_saved_live"
    modes, edits = D["entry_modes"], D["complete_literal_edits"]
    names = [row["name"] for row in modes]
    need([row["mode"] for row in modes] == list(range(6))
         and len(set(names)) == 6 and helper_name not in before["signatures"],
         "all six exact modes and locally new helper")
    need(len(before["definitions"]) == 94 and len(before["imports"]) == 162
         and set(before["exports"]) == set(before["definitions"]),
         "all original94 definitions and162 imports")
    need(removed in before["imports"] and before_text.count(removed) == 1
         and removed not in before["exports"] and removed in owner["exports"],
         "one zero-use external only; original owner remains exported")

    def abi(sig):
        return ([p["type"] for p in sig["params"]], sig["results"], sig["effects"])

    need(abi(before["signatures"][removed]) == abi(owner["signatures"][removed]),
         "removed declaration exact original ABI")
    for name in ("native_softmin_protocol_public_count",
                 "rankn_as_strided_vjp_nonoverlap", "ranknmmad3128_gradient"):
        need(name in before["imports"] and name in owner["exports"]
             and name in owner["definitions"]
             and abi(before["signatures"][name]) == abi(owner["signatures"][name]),
             "all three retained original owner dependencies")

    def once(raw, old, new):
        need(type(old) is str and old and type(new) is str and new and old != new
             and raw.count(old) == 1, "complete unique literal preimage")
        out = raw.replace(old, new, 1)
        need(out.count(new) == 1 and out.replace(new, old, 1) == raw,
             "complete unique inverse")
        return out

    after = before_text
    for role in ("export", "import"):
        after = once(after, edits[role]["before"], edits[role]["after"])
    need([row["name"] for row in edits["function_routes"]] == names,
         "all complete original function routes in mode order")
    for row in edits["function_routes"]:
        need(before["definitions"][row["name"]] == row["before"],
             "actual whole original function")
        after = once(after, row["before"], row["after"])
    helper = edits["appended_helper"]
    need(after.endswith("end\n") and helper.startswith("fn " + helper_name + "(")
         and helper not in after, "full helper append boundary")
    after += helper
    parsed = parse_unit(after)
    need(len(parsed["definitions"]) == 95 and len(parsed["imports"]) == 161
         and len(parsed["signatures"]) == 256
         and parsed["exports"] == before["exports"] + [helper_name]
         and list(parsed["imports"]) == [n for n in before["imports"] if n != removed],
         "one declared helper and original256 signature cap")
    for name, body in before["definitions"].items():
        need(parsed["signatures"][name]["header"] == before["signatures"][name]["header"],
             "all94 complete public ABI headers")
        if name not in names:
            need(parsed["definitions"][name] == body, "all88 other full bodies")
    projections = []
    for row in modes:
        projected = specialize(helper, before["definitions"][names[0]],
                               row["mode"], modes, decode)
        need(projected == before["definitions"][row["name"]],
             "whole original block/instruction/edge/return projection")
        projections.append({"mode": row["mode"], "name": row["name"],
                            "identity": identity(projected.encode("ascii")),
                            "complete_body_equal": True})
    old_audit = {name: audit_function(before["definitions"][name],
                                      before["signatures"], decode) for name in names}
    new_audit = {name: audit_function(parsed["definitions"][name],
                                      parsed["signatures"], decode)
                 for name in [helper_name] + names}
    need(projections == D["full_mode_projections"]
         and old_audit == D["complete_old_and_new_audits"]["before"]
         and new_audit == D["complete_old_and_new_audits"]["after"],
         "entire original and new audit and six mode projection values")
    need(all(row["returns"] == ["u32"] for row in new_audit.values()),
         "real original u32 ABI, never substituted by historical u64-only gate")
    inverse = after[:-len(helper)]
    for row in reversed(edits["function_routes"]):
        inverse = once(inverse, row["after"], row["before"])
    for role in ("import", "export"):
        inverse = once(inverse, edits[role]["after"], edits[role]["before"])
    need(inverse == before_text, "whole exact unit inverse")

    def census(unit):
        return {"definitions": len(unit["definitions"]), "imports": len(unit["imports"]),
                "signatures": len(unit["signatures"]), "exports": len(unit["exports"]),
                "blocks": len(re.findall(r"^block ", unit["raw"], re.M)),
                "instructions": unit["raw"].count(" = "),
                "source_bytes": len(unit["raw"].encode("ascii"))}

    need(census(before) == D["before_census"] and census(parsed) == D["after_census"],
         "all complete component physical counts")
    return after.encode("ascii"), helper.encode("ascii"), {
        "complete_mode_projections": projections, "old_audit": old_audit,
        "new_audit": new_audit, "all88_other_bodies_unchanged": True,
        "all94_original_ABI_headers_unchanged": True,
        "full_unit_inverse_equal": True, "new_lifetime_operations": [],
        "u32_component_scope_verified": True, "historical_u64_typed_gate_unchanged": True,
        "actual_compiler_or_native_executed": False}
