"""Original scoped typed-call and cycle checker for the complete3919 composition."""
import hashlib
import re

NAME = rb"[A-Za-z_][A-Za-z_0-9]*"
CALL = re.compile(rb"^  (.+) = call\(([^)]*)\) \{\"function\"\s*:\s*\"(" + NAME + rb")\"\}$")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def scoped_calls(modules):
    providers = {name: "aggregate" for name in modules["aggregate"]["definitions"]}
    for scope in ("rng03", "owners"):
        for name in modules[scope]["exports"]:
            need(name not in providers, "unique global export")
            providers[name] = scope
    graph, rows = {}, []
    for scope, parsed in modules.items():
        for name, raw in parsed["definitions"].items():
            types = {}
            def declare(text):
                if not text or text == b"_":
                    return
                if text.startswith(b"("):
                    need(text.endswith(b")"), "whole multi-result declaration")
                    text = text[1:-1]
                for part in text.split(b","):
                    match = re.fullmatch(rb"(" + NAME + rb"):(" + NAME + rb")", part)
                    need(match is not None, "whole typed declaration")
                    key, kind = match.groups()
                    need(key not in types or types[key] == kind, "consistent value type")
                    types[key] = kind
            for line in raw.splitlines():
                if line.startswith((b"fn ", b"block ")):
                    match = re.match(rb"^[^(]+\(([^)]*)\)", line)
                    need(match is not None, "complete header")
                    declare(match[1])
                elif line.startswith(b"  ") and b" = " in line:
                    declare(line[2:line.index(b" = ")])
            targets, count = set(), 0
            for line in raw.splitlines():
                if b" = call(" not in line:
                    continue
                match = CALL.fullmatch(line)
                need(match is not None, "entire call instruction")
                target = match[3].decode("ascii")
                target_scope = scope if target in parsed["definitions"] else providers.get(target)
                need(target_scope is not None, "complete callee provider: " + target)
                signature = modules[target_scope]["signatures"][target]
                if target_scope != scope and scope != "aggregate":
                    need(parsed["imports"].get(target) == signature, "exact support import ABI")
                arguments = match[2].split(b",") if match[2] else []
                need(all(arg in types for arg in arguments), "all arguments declared")
                results = tuple(part.split(b":")[1] for part in match[1].split(b","))
                need(tuple(types[arg] for arg in arguments) == signature[0] and
                     results == signature[1], "exact call/result ABI: " + name + " -> " + target)
                targets.add(target_scope + "::" + target)
                count += 1
            graph[scope + "::" + name] = sorted(targets)
            rows.append(dict(scope=scope, function=name, whole_body=pin(raw), calls=count,
                             callees=sorted(targets)))
    done, active = set(), set()
    def visit(node):
        need(node not in active and node in graph, "whole scoped DAG")
        if node in done:
            return
        active.add(node)
        for child in graph[node]:
            visit(child)
        active.remove(node)
        done.add(node)
    for node in graph:
        visit(node)
    need(len(done) == 3947, "all3919+18+10 complete scoped functions")
    return rows
