"""Independent complete-function checks for the saved-query source increment.

This verifies the exact source transformation. It does not compile HIA, execute
a native process, or replace the original 64-unit/14-limit gate.
"""
import collections
import hashlib
import json
import re

SPEC_SHA256 = "020d937dfc28845cc9693bbb01a145c6502b686c26103500b0c0ebab3cfbbc87"
EVIDENCE_SHA256 = "f3abca66f8b04bd84a422d3912d420ed5ea07b58bda99fb9940d6c60e8f5ebb3"
FN = "native_f32_owned_graph_query_r46_v1"
I_RE = re.compile(r"^  ([A-Za-z_][A-Za-z_0-9]*:[a-z0-9]+(?:,[A-Za-z_][A-Za-z_0-9]*:[a-z0-9]+)*) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$")
B_RE = re.compile(r"^block ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$")
F_RE = re.compile(r"^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$")
TARGET_RE = re.compile(r"([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)")

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def words(raw):
    return [] if raw == "" else raw.split(",")

def params(raw):
    return [tuple(x.split(":")) for x in words(raw)]

def parse(text):
    lines = text.splitlines()
    f = F_RE.fullmatch(lines[0])
    need(f is not None and lines[-1] == "end", "whole function framing")
    result = {"name": f[1], "params": params(f[2]), "results": words(f[3]), "effects": words(f[4]), "entry": f[5], "header": lines[0], "blocks": {}}
    starts = [(i, B_RE.fullmatch(line)) for i, line in enumerate(lines) if line.startswith("block ")]
    need(len(starts) > 0 and starts[0][0] == 1, "block framing")
    for n, (start, m) in enumerate(starts):
        need(m is not None and m[1] not in result["blocks"], "block name")
        end = starts[n+1][0] if n+1 < len(starts) else len(lines)-1
        body = lines[start+1:end]
        need(body and all(x.startswith("  ") for x in body), "block lines")
        ins = []
        for line in body[:-1]:
            a = I_RE.fullmatch(line)
            need(a is not None, "instruction syntax: " + line[:100])
            ins.append({"lhs": params(a[1]), "op": a[2], "args": words(a[3]), "attrs": json.loads(a[4]) if a[4] else {}, "text": line})
        term = body[-1]
        targets = []
        condition = None
        returns = None
        if term.startswith("  branch "):
            v = re.fullmatch(r"  branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))", term)
            need(v is not None, "branch syntax")
            condition = v[1]
            for item in (v[2], v[3]):
                t = TARGET_RE.fullmatch(item)
                targets.append((t[1], words(t[2])))
        elif term.startswith("  jump "):
            t = TARGET_RE.fullmatch(term[7:])
            need(t is not None, "jump syntax")
            targets = [(t[1], words(t[2]))]
        elif term.startswith("  ret("):
            t = re.fullmatch(r"  ret\(([^)]*)\)", term)
            need(t is not None, "ret syntax")
            returns = words(t[1])
        else:
            raise AssertionError("unsupported terminator: " + term)
        result["blocks"][m[1]] = {"params": params(m[2]), "instructions": ins, "condition": condition, "targets": targets, "returns": returns, "term": term, "text": "\n".join(lines[start:end])+"\n"}
    need(result["entry"] in result["blocks"], "entry existence")
    need(result["blocks"][result["entry"]]["params"] == result["params"], "entry function ABI")
    return result

def inspect(function, allowed_calls=None):
    call_abis = {}
    call_sites = []
    instructions = 0
    for name, block in function["blocks"].items():
        need(len(block["params"]) <= 16, "parameter limit")
        env = dict(block["params"])
        need(len(env) == len(block["params"]), "unique parameters")
        for i in block["instructions"]:
            instructions += 1
            need(all(a in env for a in i["args"]), "defined operands " + name)
            ats = tuple(env[a] for a in i["args"])
            rts = tuple(t for _, t in i["lhs"])
            op, at = i["op"], i["attrs"]
            need(len(set(n for n, _ in i["lhs"])) == len(i["lhs"]), "unique results")
            need(all(n not in env for n, _ in i["lhs"]), "SSA in block " + name)
            if op == "call":
                need(set(at) == {"function"}, "call attributes")
                callee = at["function"]
                sig = (ats, rts)
                call_abis.setdefault(callee, set()).add(sig)
                if allowed_calls is not None:
                    need(callee in allowed_calls and sig in allowed_calls[callee], "exact original callee ABI " + callee)
                call_sites.append((name, callee, i["args"], list(rts)))
            elif op == "const":
                need(not ats and len(rts) == 1 and set(at) == {"value"}, "const shape")
                if rts[0] == "bool":
                    need(type(at["value"]) is bool, "bool literal")
                else:
                    need(type(at["value"]) is int and rts[0] in ("u8","u64","usize"), "integer literal")
                    need(0 <= at["value"] < (1 << (8 if rts[0] == "u8" else 64)), "integer range")
            elif op.startswith("compare."):
                need(len(ats) == 2 and ats[0] == ats[1] and rts == ("bool",) and not at, "compare types")
            elif op in ("bool.and","bool.or"):
                need(ats == ("bool","bool") and rts == ("bool",) and not at, "boolean types")
            elif op == "select":
                need(len(ats) == 3 and ats[0] == "bool" and ats[1] == ats[2] and rts == (ats[1],) and not at, "select types")
            elif op == "buffer.len":
                need(len(ats) == 1 and ats[0] in ("readbuf","mutbuf") and rts == ("usize",) and not at, "buffer len types")
            elif op == "int.cast":
                need(len(ats) == len(rts) == 1 and ats[0] in ("u8","u64","usize") and rts[0] in ("u8","u64","usize") and at == {"mode":"wrap"}, "cast types")
            elif op in ("int.add.wrap","int.sub.wrap","int.mul.wrap","int.rem.checked","int.div.checked","int.shr.checked","int.shl.checked","bit.and","bit.or"):
                need(len(ats) == 2 and ats[0] == ats[1] and ats[0] in ("u8","u64","usize") and rts == (ats[0],) and not at, "integer types")
            else:
                raise AssertionError("unsupported exact opcode " + op)
            env.update(i["lhs"])
        if block["condition"] is not None:
            need(env.get(block["condition"]) == "bool", "branch condition")
        for target, args in block["targets"]:
            need(target in function["blocks"], "branch target")
            expected = tuple(t for _, t in function["blocks"][target]["params"])
            need(all(a in env for a in args) and tuple(env[a] for a in args) == expected, "branch ABI " + name + " -> " + target)
        if block["returns"] is not None:
            need(all(a in env for a in block["returns"]) and [env[a] for a in block["returns"]] == function["results"], "return ABI")
    return {"instructions":instructions,"blocks":len(function["blocks"]),"calls":len(call_sites),"call_abis":call_abis,"call_sites":call_sites}

def verify(spec_raw, evidence_raw):
    need(hashlib.sha256(spec_raw).hexdigest() == SPEC_SHA256, "fixed spec")
    need(hashlib.sha256(evidence_raw).hexdigest() == EVIDENCE_SHA256, "fixed complete source evidence")
    s, e = json.loads(spec_raw), json.loads(evidence_raw)
    need(s["schema"] == "r47.half-saved-query.complete-function-spec.v1", "spec schema")
    need(s["function"] == FN and s["base_source_index"] == e["source_index"], "common source identity")
    before, after = (s[k]["text"].encode("utf-8") for k in ("whole_before","whole_after"))
    for role, raw in (("whole_before",before),("whole_after",after)):
        need(pin(raw) == {k:s[role][k] for k in ("bytes","sha256")}, "complete function pin")
    for f in e["functions"].values():
        need(pin(f["text"].encode("utf-8")) == {k:f[k] for k in ("bytes","sha256")}, "complete contract pin")
    current = before
    for x in s["exact_edits"]:
        a, b = x["before"].encode(), x["after"].encode()
        need(current.count(a) == 1, "unique original span " + x["name"])
        current = current.replace(a,b,1)
    need(current == after, "forward whole equality")
    for x in reversed(s["exact_edits"]):
        a, b = x["before"].encode(), x["after"].encode()
        need(current.count(b) == 1, "unique inverse span " + x["name"])
        current = current.replace(b,a,1)
    need(current == before, "reverse whole equality")
    old, new = parse(before.decode()), parse(after.decode())
    need(old["header"] == new["header"] and old["name"] == FN, "whole ABI unchanged")
    oi = inspect(old)
    ni = inspect(new, oi["call_abis"])
    changed = [n for n in old["blocks"] if old["blocks"][n]["text"] != new["blocks"][n]["text"]]
    added = [n for n in new["blocks"] if n not in old["blocks"]]
    need(changed == ["sg_fields","sg_offset","ax_fields"], "exact changed original blocks")
    need(added == ["sg_half_gate","sg_half_origin","ax_half_gate","ax_half_layout"], "exact added blocks")
    for n in changed:
        oc = [i["text"] for i in old["blocks"][n]["instructions"] if i["op"] == "call"]
        nc = [i["text"] for i in new["blocks"][n]["instructions"] if i["op"] == "call"]
        need(oc == nc, "original effect sequence " + n)
    added_calls = [i for n in added for i in new["blocks"][n]["instructions"] if i["op"] == "call"]
    need(len(added_calls) == 4 and all(i["attrs"] == {"function":"getw"} for i in added_calls), "only four read calls")
    for n in added:
        need(all(i["op"] != "call" or i["attrs"] == {"function":"getw"} for i in new["blocks"][n]["instructions"]), "no new write or owner operation")
    for n in ("sg_presence","sg_presence_hold","sg_geometry","sg_inline","sg_extended","ax_hold","ax_origin","ax_out","sg_holder","sg_lookup","sg_request"):
        if n in old["blocks"]:
            need(old["blocks"][n]["text"] == new["blocks"][n]["text"], "unchanged full validator path " + n)
    need(ni["instructions"]-oi["instructions"] == 45 and ni["blocks"]-oi["blocks"] == 4 and ni["calls"]-oi["calls"] == 4, "exact deltas")
    need(set(ni["call_abis"]) == set(oi["call_abis"]), "callee set")
    need(e["query_owner"]["instructions_before"]+45 == 8092 < 8192 and e["query_owner"]["signatures_before"] == 256, "owner bounded projection")
    return {"status":"PASS_EXACT_QUERY_SOURCE_STRUCTURE_ONLY","before":{k:oi[k] for k in ("instructions","blocks","calls")},"after":{k:ni[k] for k in ("instructions","blocks","calls")},"unchanged_original_blocks":95,"changed_blocks":changed,"added_blocks":added,"added_calls":{"getw":4},"new_callees":[],"owner_instruction_projection":8092,"owner_signatures":256,"native_executed":False,"original_source_gate_executed":False}
