import hashlib
import json
import re

FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
HEADER=re.compile(rb"fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)\n")
BLOCK=re.compile(rb"^block (\w+)\(([^\n]*)\)\n",re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def functions(raw):
    ms = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in ms}
    need(len(ms) == len(bodies) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete functions")
    prefix = re.match(rb"hia-asm.v1 hepta.hia.program.v8 \w+\n", raw)
    need(prefix is not None and raw == prefix[0] + b"".join(bodies.values()),
         "complete aggregate including every separator")
    return bodies


def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "unique whole substitution")
    return raw.replace(before, after, 1)


def rename(raw, old, new):
    before = ("fn " + old + "(").encode()
    need(raw.startswith(before), "exact function header")
    return once(raw, before, ("fn " + new + "(").encode())


def params(raw):
    return [(x.split(b":")[0].decode(), x.split(b":")[1].decode())
            for x in raw.split(b",") if x]


def typed_edges(bodies, names):
    signatures = {}
    for name, body in bodies.items():
        h = HEADER.match(body)
        need(h is not None, "complete function signature")
        signatures[name] = ([t for _, t in params(h[2])],
                            [x.decode() for x in h[3].split(b",") if x])
    rows = []
    for name in names:
        body = bodies[name]
        bs = list(BLOCK.finditer(body))
        targets = {b[1].decode(): params(b[2]) for b in bs}
        h = HEADER.match(body)
        need(targets[h[5].decode()] == params(h[2]), "entry parameters exactly match")
        declarations, branch_count, call_count = [], 0, 0
        for i, block in enumerate(bs):
            local = dict(params(block[2]))
            declarations.extend(local)
            text = body[block.end():bs[i+1].start() if i+1 < len(bs) else len(body)-4]
            for line in text.decode().splitlines():
                assigned = re.fullmatch(r"  (\w+):(\w+) = (\S+)\(([^)]*)\)(.*)", line)
                effect = re.fullmatch(r"  _ = (\S+)\(([^)]*)\)(.*)", line)
                if assigned or effect:
                    op = assigned[3] if assigned else effect[1]
                    args = (assigned[4] if assigned else effect[2]).split(",")
                    args = [a for a in args if a]
                    need(all(a in local for a in args), "all instruction arguments in block: " + name)
                    if op == "call":
                        tail = assigned[5] if assigned else effect[3]
                        callee = json.loads(tail)["function"]
                        need(callee in signatures, "new call has complete local signature")
                        actual = [local[a] for a in args]
                        need(actual == signatures[callee][0], "typed call parameters: " + name + " -> " + callee)
                        if assigned:
                            need(signatures[callee][1] == [assigned[2]], "typed call result")
                        call_count += 1
                    if assigned:
                        need(assigned[1] not in local, "unique block definition")
                        declarations.append(assigned[1])
                        local[assigned[1]] = assigned[2]
                    continue
                if line.startswith("  branch ") or line.startswith("  jump "):
                    if line.startswith("  branch "):
                        condition = line.split()[1]
                        need(local.get(condition) == "bool", "typed branch predicate")
                    for target, arguments in re.findall(r"(\w+)\(([^)]*)\)", line):
                        args = [a for a in arguments.split(",") if a]
                        need(target in targets and all(a in local for a in args), "declared block target and arguments")
                        need([local[a] for a in args] == [t for _, t in targets[target]], "typed block edge")
                        branch_count += 1
                elif line.startswith("  ret("):
                    args = [x for x in line[6:-1].split(",") if x]
                    need(all(a in local for a in args), "defined return")
                    need([local[a] for a in args] == signatures[name][1], "typed return")
                else:
                    need(False, "unparsed new instruction: " + name + ": " + line)
        need(len(declarations) == len(set(declarations)), "whole-function SSA uniqueness: " + name)
        rows.append(dict(name=name, blocks=len(bs), calls=call_count, edges=branch_count,
                         max_block_parameters=max(len(p) for p in targets.values()), body=identity(body)))
    return rows

