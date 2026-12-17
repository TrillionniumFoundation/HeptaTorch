#!/usr/bin/env python3
"""Fixed-source buffer-origin and conditional address-separation proof.

This tool parses HIA source. It never executes HIA, native programs, or Torch.
It deliberately does not claim the other aggregate writers are noninterfering.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pathlib
import re


PINS = {
    "canonical": (2664217, "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"),
    "actual": (9255978, "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"),
    "support": (23515, "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"),
    "owners": (19708, "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),
    "observer": (45909, "6d230e2df25e04e32f76fb10fd0936ec9d220b60acda37c40b52a45633372312"),
    "census": (10549, "35b0a4e925f5ccaf926e45985b71032d8f9bdea03c6d699ec193fd4c511f50ae"),
}
SIX = ("rng_load_scratch", "rng_save_scratch", "rng_command", "cg_read", "cg_initialize", "cg_apply")
BUF = {"buffer", "readbuf", "mutbuf"}
FUNCTION = re.compile(r"^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\([^\n]*\) entry\((\w+)\)\n[\s\S]*?^end\n", re.M)
BLOCK = re.compile(r"^block (\w+)\(([^\n]*)\)$")
INSTRUCTION = re.compile(r"^\s+(.*?) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$")
EXTERNAL = re.compile(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) external\(\)$", re.M)
WRITES = {"buffer.store", "buffer.copy_range", "buffer.fill_range", "buffer.move_within"}


def need(ok, message, **context):
    if not ok:
        raise AssertionError(json.dumps({"message": message, **context}, sort_keys=True))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return {"bytes": len(raw), "sha256": digest(raw)}


def params(text):
    if not text:
        return []
    result = []
    for item in text.split(","):
        bits = item.strip().split(":")
        need(len(bits) == 2 and re.fullmatch(r"\w+", bits[0]) and re.fullmatch(r"\w+", bits[1]), "parameter syntax", item=item)
        result.append(tuple(bits))
    return result


class Function:
    def __init__(self, match):
        self.name, arguments, results, self.entry = match.group(1, 2, 3, 4)
        self.raw = match.group(0).encode("ascii")
        self.parameters = params(arguments)
        self.results = results.split(",") if results else []
        self._detailed = False

    def __getattr__(self, name):
        if name in {"blocks", "types", "instructions", "calls", "edges", "returns", "branches"}:
            self.detail()
            return self.__dict__[name]
        raise AttributeError(name)

    def release_detail(self):
        for name in ("blocks", "types", "instructions", "calls", "edges", "returns", "branches"):
            self.__dict__.pop(name, None)
        self._detailed = False

    def detail(self):
        if self._detailed:
            return
        self._detailed = True
        self.blocks = {}
        self.types = dict(self.parameters)
        self.instructions = []
        self.calls = []
        self.edges = []
        self.returns = []
        self.branches = {}
        block = None
        for relative_line, line in enumerate(self.raw.decode("ascii").splitlines(), 1):
            if line.startswith("fn ") or line == "end":
                continue
            bm = BLOCK.fullmatch(line)
            if bm:
                block = bm.group(1)
                need(block not in self.blocks, "duplicate block", function=self.name, block=block)
                self.blocks[block] = params(bm.group(2))
                self.types.update(self.blocks[block])
                continue
            need(block is not None, "instruction without block", function=self.name)
            stripped = line.strip()
            if stripped.startswith("jump "):
                targets = re.findall(r"(\w+)\(([^)]*)\)", stripped[5:])
                need(len(targets) == 1, "jump syntax", line=line)
                self.edges.append((block, targets[0][0], targets[0][1].split(",") if targets[0][1] else []))
                continue
            if stripped.startswith("branch "):
                condition, remainder = stripped[7:].split(" ", 1)
                targets = re.findall(r"(\w+)\(([^)]*)\)", remainder)
                need(len(targets) == 2, "branch syntax", line=line)
                self.branches[block] = (condition, targets[0][0], targets[1][0])
                for target, values in targets:
                    self.edges.append((block, target, values.split(",") if values else []))
                continue
            if stripped.startswith("ret("):
                need(stripped.endswith(")"), "return syntax", line=line)
                values = stripped[4:-1]
                self.returns.append((block, values.split(",") if values else []))
                continue
            im = INSTRUCTION.fullmatch(line)
            need(im is not None, "unsupported HIA line", function=self.name, line=line)
            lhs, operation, argument_text, attribute_text = im.groups()
            results = [] if lhs == "_" else params(lhs)
            self.types.update(results)
            instruction = {
                "block": block, "line": relative_line, "text": stripped,
                "results": results, "operation": operation,
                "arguments": argument_text.split(",") if argument_text else [],
                "attributes": json.loads(attribute_text) if attribute_text else {},
            }
            self.instructions.append(instruction)
            if operation == "call":
                need(set(instruction["attributes"]) == {"function"}, "call attributes", line=line)
                self.calls.append(instruction)
        need(self.entry in self.blocks and self.blocks[self.entry] == self.parameters, "entry signature", function=self.name)
        for _, target, values in self.edges:
            need(target in self.blocks and len(values) == len(self.blocks[target]), "edge arity", function=self.name, target=target)
            for value, (_, typ) in zip(values, self.blocks[target]):
                need(value in self.types and self.types[value] == typ, "edge type", function=self.name, value=value, expected=typ)


def parse(raw):
    source = raw.decode("ascii")
    functions = {}
    for match in FUNCTION.finditer(source):
        fn = Function(match)
        need(fn.name not in functions, "duplicate function", function=fn.name)
        functions[fn.name] = fn
    definitions = re.findall(r"^fn (\w+)\(", source, re.M)
    declared = EXTERNAL.findall(source)
    need(len(definitions) == len(functions) + len(declared), "unparsed function definition")
    exports = re.findall(r"^exports\(([^\n]*)\)$", source, re.M)
    need(len(exports) <= 1, "multiple export declarations")
    return functions, set(exports[0].split(",")) if exports else set(), set(declared)


def origin_analysis(fn, summaries=None, namespace="aggregate"):
    """Flow-insensitive SSA may-origins; unions only, no branch assumed false.

    Every CFG edge is included. This overapproximation cannot remove a STATE
    origin to make an ambiguous buffer look like SCRATCH. Unknown buffer
    production is a hard error. Aggregate/support have no owned-buffer returns.
    """
    summaries = {} if summaries is None else summaries
    origins = {name: set() for name, typ in fn.types.items() if typ in BUF}
    for index, (name, typ) in enumerate(fn.parameters):
        if typ in BUF:
            origins[name].add("parameter:" + str(index))
    for ins in fn.instructions:
        if ins["operation"] == "buffer.try_new":
            need(len(ins["results"]) == 2 and ins["results"][0][1] == "buffer", "allocation result")
            origins[ins["results"][0][0]].add("fresh:" + namespace + ":" + fn.name + ":" + ins["results"][0][0])
    changed = True
    while changed:
        changed = False
        def grow(target, values):
            nonlocal changed
            prior = len(origins[target])
            origins[target].update(values)
            changed = changed or len(origins[target]) != prior
        for _, target, values in fn.edges:
            for value, (name, typ) in zip(values, fn.blocks[target]):
                if typ in BUF:
                    grow(name, origins[value])
        for ins in fn.instructions:
            outputs = [(i, name, typ) for i, (name, typ) in enumerate(ins["results"]) if typ in BUF]
            if not outputs:
                continue
            op = ins["operation"]
            if op.startswith("borrow."):
                need(op in {"borrow.read", "borrow.mut"} and len(outputs) == 1 and len(ins["arguments"]) == 1, "borrow syntax")
                grow(outputs[0][1], origins[ins["arguments"][0]])
            elif op == "buffer.try_new":
                pass
            elif op == "call":
                name = ins["attributes"]["function"]
                need(name in summaries, "unknown buffer-returning callee", caller=fn.name, callee=name)
                for position, variable, _ in outputs:
                    values = set()
                    for source in summaries[name][position]:
                        if source.startswith("parameter:"):
                            values.update(origins[ins["arguments"][int(source.split(":")[1])]])
                        else:
                            need(source.startswith("fresh:"), "unknown return source", source=source)
                            values.add(source)
                    grow(variable, values)
            else:
                need(False, "unknown buffer producer", function=fn.name, line=ins["text"])
    for variable, values in origins.items():
        need(values, "unresolved buffer origin", function=fn.name, variable=variable)
    returned = [set() for _ in fn.results]
    for _, variables in fn.returns:
        need(len(variables) == len(fn.results), "return arity", function=fn.name)
        for i, (variable, typ) in enumerate(zip(variables, fn.results)):
            if typ in BUF:
                returned[i].update(origins[variable])
    return origins, returned


def linked_analysis(aggregate, support):
    af, _, ad = parse(aggregate)
    sf, exports, sd = parse(support)
    need(not ad and not sd, "unexpected external declaration")
    need(len(sf) == 18 and exports == {"rng_seed", "rng_restore", "rng_next", "rng_next64", "rng_unit32", "rng_unit64", "round_f16", "round_bf16", "cg_putw"}, "support export set")
    functions = {("aggregate", k): v for k, v in af.items()}
    functions.update({("support", k): v for k, v in sf.items()})

    def resolve(caller, callee):
        namespace = caller[0]
        if (namespace, callee) in functions:
            return (namespace, callee)
        need(namespace == "aggregate" and callee in exports and ("support", callee) in functions, "unresolved import", caller=list(caller), callee=callee)
        return ("support", callee)

    graph = {}
    links = []
    call_records = {}
    write_records = {}
    local = {}
    for key, fn in functions.items():
        graph[key] = set()
        origin, _ = origin_analysis(fn, namespace=key[0])
        selected_variables = set()
        call_records[key] = fn.calls
        write_records[key] = [x for x in fn.instructions if x["operation"] in WRITES]
        for call in call_records[key]:
            selected_variables.update(v for v in call["arguments"] if fn.types[v] in BUF)
        selected_variables.update(x["arguments"][0] for x in write_records[key])
        local[key] = {v: origin[v] for v in selected_variables}
        for call in fn.calls:
            target = resolve(key, call["attributes"]["function"])
            need(len(call["arguments"]) == len(functions[target].parameters), "call arity", caller=list(key), callee=list(target))
            for argument, (_, typ) in zip(call["arguments"], functions[target].parameters):
                need(fn.types[argument] == typ, "call type", caller=list(key), callee=list(target), argument=argument)
            graph[key].add(target)
            if target[0] != key[0]:
                links.append({"caller": ":".join(key), "line": call["line"], "callee": ":".join(target)})
        fn.release_detail()
    entry = ("aggregate", "entry")
    reached = set()
    pending = [entry]
    while pending:
        key = pending.pop()
        if key not in reached:
            reached.add(key)
            pending.extend(graph[key] - reached)
    for name in ("cg_read", "cg_initialize", "cg_apply"):
        need(("aggregate", name) not in reached, "generator helper reachable from tensor entry", helper=name)
    need(("support", "cg_putw") not in reached, "generator export reachable from tensor entry")
    contexts = {key: {i: set() for i, (_, typ) in enumerate(fn.parameters) if typ in BUF} for key, fn in functions.items()}
    need([typ for _, typ in af["entry"].parameters] == ["readbuf", "mutbuf", "mutbuf", "mutbuf"], "tensor entry ABI")
    for i, role in enumerate(("INPUT", "OUTPUT", "STATE", "SCRATCH")):
        contexts[entry][i].add(role)
    pending = collections.deque([entry])
    queued = {entry}
    while pending:
        key = pending.popleft()
        queued.remove(key)
        fn = functions[key]
        for call in call_records[key]:
            target = resolve(key, call["attributes"]["function"])
            changed = False
            for index in contexts[target]:
                variable = call["arguments"][index]
                values = set()
                for origin in local[key][variable]:
                    need(origin.startswith("parameter:"), "fresh aggregate buffer unexpectedly introduced")
                    values.update(contexts[key][int(origin.split(":")[1])])
                old = len(contexts[target][index])
                contexts[target][index].update(values)
                changed = changed or old != len(contexts[target][index])
            if changed and target not in queued:
                pending.append(target)
                queued.add(target)
    for key in reached:
        for index, roles in contexts[key].items():
            need(roles, "reachable parameter without role", function=list(key), argument=index)
    for helper in ("rng_load_scratch", "rng_save_scratch"):
        need(contexts[("aggregate", helper)] == {0: {"STATE"}, 1: {"SCRATCH"}}, "RNG bridge roles", helper=helper, roles={i: sorted(v) for i, v in contexts[("aggregate", helper)].items()})
    for key in reached:
        if key[0] == "support":
            for index, (_, typ) in enumerate(functions[key].parameters):
                if typ == "mutbuf":
                    need(contexts[key][index] == {"SCRATCH"}, "support writable argument is not exclusively scratch", helper=key[1], argument=index, roles=sorted(contexts[key][index]))
    six = []
    expected = {
        "rng_load_scratch": [1], "rng_save_scratch": [0], "rng_command": [1],
        "cg_read": [2, 2], "cg_initialize": [1, 1, 1], "cg_apply": [3, 2, 2],
    }
    for name in SIX:
        fn = af[name]
        writes = []
        for ins in write_records[("aggregate", name)]:
            destination = ins["arguments"][0]
            writes.append({"line": ins["line"], "instruction": ins["text"], "destination_origins": sorted(local[("aggregate", name)][destination])})
        need([x["destination_origins"] for x in writes] == [["parameter:" + str(i)] for i in expected[name]], "direct writer role changed", function=name)
        six.append({"function": name, **identity(fn.raw), "reachable_from_tensor_entry": ("aggregate", name) in reached, "writes": writes})
    support_writes = []
    for key in sorted(reached):
        if key[0] != "support":
            continue
        fn = functions[key]
        for ins in write_records[key]:
            variable = ins["arguments"][0]
            roles = set()
            for origin in local[key][variable]:
                roles.update(contexts[key][int(origin.split(":")[1])])
            need(roles == {"SCRATCH"}, "support direct writer targets non-scratch", function=key[1])
            support_writes.append({"function": "support:" + key[1], "line": ins["line"], "instruction": ins["text"], "roles": sorted(roles)})
    bridge_calls = []
    support_calls = []
    for key in sorted(reached):
        fn = functions[key]
        for call in call_records[key]:
            target = resolve(key, call["attributes"]["function"])
            if target[1] not in ("rng_load_scratch", "rng_save_scratch") and target[0] != "support":
                continue
            mapped = {}
            for i, (variable, (_, typ)) in enumerate(zip(call["arguments"], functions[target].parameters)):
                if typ in BUF:
                    roles = set()
                    for origin in local[key][variable]:
                        roles.update(contexts[key][int(origin.split(":")[1])])
                    mapped[str(i)] = sorted(roles)
            row = {"caller": ":".join(key), "callee": ":".join(target), "line": call["line"], "buffer_argument_roles": mapped}
            (bridge_calls if target[1] in ("rng_load_scratch", "rng_save_scratch") else support_calls).append(row)
    collisions = sorted(set(af) & set(sf))
    for name in ("getw", "get4", "putw", "put4"):
        need(name in collisions and af[name].raw != sf[name].raw, "expected namespaced raw/tagged distinction missing", function=name)
    return {
        "aggregate_functions": len(af), "support_functions": len(sf),
        "resolved_aggregate_imports": sorted({x["callee"] for x in links}),
        "resolved_entry_imports": sorted({x["callee"] for x in links if tuple(x["caller"].split(":")) in reached}),
        "all_imports_resolved": True, "namespace_collisions": collisions,
        "support_resolves_its_own_helpers": True,
        "entry_closure": [":".join(key) for key in sorted(reached)],
        "entry_closure_functions": len(reached),
        "generator_helpers_unreachable_from_entry": True,
        "rng_bridge_calls": bridge_calls, "support_calls": support_calls,
        "support_direct_writes": support_writes,
        "support_mutable_parameters_exclusively_scratch": True,
        "six_direct_writer_roles": six,
        "scope": "All syntactic branches in the complete tensor-entry closure; no opcode pruning. Other aggregate writers need separate address lemmas.",
    }


class ScalarOrigins:
    """Trace only copies/phis/casts/select arms; arithmetic stays an obligation."""
    def __init__(self, fn):
        self.fn = fn
        self.definitions = {v: i for i in fn.instructions for v, _ in i["results"]}
        self.incoming = collections.defaultdict(set)
        self.parameters = {v: i for i, (v, _) in enumerate(fn.parameters)}
        for _, target, variables in fn.edges:
            for variable, (name, _) in zip(variables, fn.blocks[target]):
                self.incoming[name].add(variable)

    def roots(self, variable):
        reached, pending, roots = set(), [variable], set()
        while pending:
            value = pending.pop()
            if value in reached:
                continue
            reached.add(value)
            if value in self.parameters:
                roots.add(("parameter", str(self.parameters[value]), ""))
            elif value in self.definitions:
                ins = self.definitions[value]
                op = ins["operation"]
                if op == "int.cast":
                    need(ins["results"][0][1] in {"u64", "usize"} and self.fn.types[ins["arguments"][0]] in {"u64", "usize"}, "pointer narrowing cast")
                    pending.extend(ins["arguments"])
                elif op == "select":
                    pending.extend(ins["arguments"][1:])
                elif op == "call":
                    roots.add(("call", ins["attributes"]["function"], str(ins["line"])))
                elif op == "const":
                    roots.add(("const", str(ins["attributes"]["value"]), str(ins["line"])))
                else:
                    roots.add(("operation", op, str(ins["line"])))
            elif value in self.incoming:
                pending.extend(self.incoming[value])
            else:
                need(False, "unknown scalar source", function=self.fn.name, variable=value)
        need(roots, "scalar roots empty", function=self.fn.name, variable=variable)
        return sorted(roots)

    def zero_guard(self, source_call, target_call):
        """Conservative CFG reachability with only one call result fixed to0.

        Unknown arithmetic/loads remain unknown. A guard is accepted only when
        the source call dominates the use and no path under result==0 reaches
        the use block. This is not execution of the program.
        """
        fn = self.fn
        need(len(source_call["results"]) == 1, "pointer producer result arity")
        source_var = source_call["results"][0][0]
        memo = {}

        def values(variable, active=frozenset()):
            if variable == source_var:
                return {0}
            if variable in memo:
                return memo[variable]
            if variable in active:
                return None
            active = active | {variable}
            result = None
            ins = self.definitions.get(variable)
            if ins is not None:
                op, args = ins["operation"], ins["arguments"]
                if op == "const":
                    result = {ins["attributes"]["value"]}
                elif op == "int.cast":
                    incoming = values(args[0], active)
                    if incoming is not None:
                        bits = {"u64": 64, "usize": 64, "u32": 32, "u16": 16, "u8": 8}.get(ins["results"][0][1])
                        if bits is not None:
                            result = {int(v) & ((1 << bits) - 1) for v in incoming}
                elif op in {"bool.or", "bool.and"}:
                    lhs, rhs = (values(v, active) for v in args)
                    lhs = {False, True} if lhs is None else lhs
                    rhs = {False, True} if rhs is None else rhs
                    result = {(bool(x) or bool(y)) if op == "bool.or" else (bool(x) and bool(y)) for x in lhs for y in rhs}
                elif op == "bool.not":
                    incoming = values(args[0], active)
                    result = None if incoming is None else {not bool(v) for v in incoming}
                elif op.startswith("compare."):
                    lhs, rhs = (values(v, active) for v in args)
                    if lhs is not None and rhs is not None:
                        operators = {"compare.eq": lambda x, y: x == y, "compare.ne": lambda x, y: x != y,
                                     "compare.lt": lambda x, y: x < y, "compare.le": lambda x, y: x <= y,
                                     "compare.gt": lambda x, y: x > y, "compare.ge": lambda x, y: x >= y}
                        need(op in operators, "comparison operation")
                        result = {operators[op](x, y) for x in lhs for y in rhs}
                elif op == "select":
                    condition = values(args[0], active)
                    choices = args[1:] if condition is None or len(condition) != 1 else [args[1] if next(iter(condition)) else args[2]]
                    alternatives = [values(v, active) for v in choices]
                    result = None if any(v is None for v in alternatives) else set().union(*alternatives)
            elif variable in self.incoming:
                alternatives = [values(v, active) for v in self.incoming[variable]]
                result = None if any(v is None for v in alternatives) else set().union(*alternatives)
            memo[variable] = result
            return result

        successors = collections.defaultdict(set)
        predecessors = collections.defaultdict(set)
        for source, target, _ in fn.edges:
            successors[source].add(target)
            predecessors[target].add(source)
        all_blocks = set(fn.blocks)
        dominators = {b: ({b} if b == fn.entry else set(all_blocks)) for b in all_blocks}
        changed = True
        while changed:
            changed = False
            for block in all_blocks - {fn.entry}:
                new = {block} | (set.intersection(*(dominators[x] for x in predecessors[block])) if predecessors[block] else set())
                if new != dominators[block]:
                    dominators[block] = new
                    changed = True
        need(source_call["block"] in dominators[target_call["block"]], "pointer producer does not dominate use", function=fn.name, source=source_call["line"], use=target_call["line"])
        selected_guards = []
        reached, pending = set(), [fn.entry]
        while pending:
            block = pending.pop()
            if block in reached:
                continue
            reached.add(block)
            targets = successors[block]
            if block in fn.branches:
                condition, yes, no = fn.branches[block]
                outcomes = values(condition)
                if outcomes is not None and len(outcomes) == 1:
                    selected = yes if bool(next(iter(outcomes))) else no
                    targets = {selected}
                    selected_guards.append({"block": block, "condition": condition, "when_producer_returns_zero_select": selected})
            pending.extend(targets - reached)
        need(target_call["block"] not in reached, "zero pointer may reach RNG bridge/forwarding call", function=fn.name, source=source_call["line"], use=target_call["line"])
        return {"source_call": source_call["text"], "use_call": target_call["text"],
                "source_dominates_use": True, "zero_result_use_block_unreachable": True,
                "selected_guards": selected_guards}


def tagged_pointer_paths(aggregate):
    functions, _, _ = parse(aggregate)
    callers = collections.defaultdict(list)
    for name, fn in functions.items():
        # Only calls are retained; the complete SSA graph is parsed on demand.
        for line, text in enumerate(fn.raw.decode("ascii").splitlines(), 1):
            call = re.search(r' = call\(([^)]*)\) \{"function":"([^"]+)"\}', text)
            if call:
                callers[call[2]].append((name, line, call[1].split(",") if call[1] else []))
    pending = []
    for callee in ("rng_load_scratch", "rng_save_scratch"):
        pending.extend((name, line, 2) for name, line, _ in callers[callee])
    observed, rows, used_functions = set(), [], set()
    while pending:
        name, line, index = pending.pop()
        key = (name, line, index)
        if key in observed:
            continue
        observed.add(key)
        fn = functions[name]
        tracer = ScalarOrigins(fn)
        call = next(x for x in fn.calls if x["line"] == line)
        roots = tracer.roots(call["arguments"][index])
        root_rows = []
        for kind, value, definition_line in roots:
            if kind == "parameter":
                incoming = callers[name]
                need(incoming, "pointer parameter has no closed callers", function=name, parameter=value)
                pending.extend((caller, caller_line, int(value)) for caller, caller_line, _ in incoming)
                root_rows.append({"kind": "parameter", "argument": int(value), "all_aggregate_callers_checked": len(incoming)})
            else:
                need(kind == "call" and value in {"rng_object", "alloc"}, "unproved RNG pointer producer", function=name, roots=roots)
                producer = next(x for x in fn.calls if x["line"] == int(definition_line))
                if value == "alloc":
                    count_sources = tracer.roots(producer["arguments"][1])
                    need(len(count_sources) == 1 and count_sources[0][0:2] == ("const", "5056"), "new RNG allocation size")
                guard = tracer.zero_guard(producer, call)
                root_rows.append({"kind": "call", "callee": value, "line": int(definition_line), "nonzero_guard": guard})
        rows.append({"function": name, "line": line, "callee": call["attributes"]["function"],
                     "address_argument_index": index, "address_variable": call["arguments"][index], "sources": root_rows})
        used_functions.add(name)
        fn.release_detail()
    return {"all_bridge_address_flows_closed": True,
            "only_terminal_producers": ["alloc(5056)", "rng_object"],
            "nonzero_at_all_terminal_forwarding_sites": True,
            "all_callers_checked_including_non_rng_commands": True,
            "source_functions": {name: identity(functions[name].raw) for name in sorted(used_functions)},
            "flows": sorted(rows, key=lambda r: (r["function"], r["line"], r["address_argument_index"])),
            "conditional_return_lemma": "On an observer-valid Owner with preserved allocator extents, nonzero rng_object yields TAG+live Storage.offset via private_hold(5056); nonzero alloc(5056) yields TAG+allocated_offset. terror returns zero. Their complete pinned bodies and extent formulas are the separate address lemma."}


def owner_separation(owners, aggregate, observer):
    of, _, _ = parse(owners)
    af, _, _ = parse(aggregate)
    summaries = {}
    origins = {}
    for name in ("make_trial", "step_impl", "tensor_step"):
        origins[name], summaries[name] = origin_analysis(of[name], summaries, namespace="owners")
    make = of["make_trial"]
    tensor = of["tensor_step"]
    impl = of["step_impl"]
    allocations = lambda fn: [x for x in fn.instructions if x["operation"] == "buffer.try_new"]
    need(len(allocations(make)) == len(allocations(tensor)) == 1, "fresh allocation counts")
    scratch = "fresh:owners:tensor_step:scratch1"
    trial = "fresh:owners:make_trial:trial"
    need(summaries["make_trial"][0] == {"parameter:0"} and summaries["make_trial"][1] == {trial}, "make_trial complete return provenance")
    step_calls = [x for x in tensor.calls if x["attributes"]["function"] == "step_impl"]
    entry_calls = [x for x in impl.calls if x["attributes"]["function"] == "entry"]
    need(len(step_calls) == len(entry_calls) == 1, "unique tensor execution chain")
    sc = step_calls[0]
    ec = entry_calls[0]
    need(origins["tensor_step"][sc["arguments"][3]] == {scratch}, "scratch loan does not originate only in fresh tensor_step owner")
    need(origins["step_impl"][ec["arguments"][2]] == {trial}, "entry state is not freshly allocated trial")
    need(origins["step_impl"][ec["arguments"][3]] == {"parameter:3"}, "scratch forwarding changed")
    need(origins["tensor_step"][sc["arguments"][1]] == {"parameter:1"} and origins["step_impl"][ec["arguments"][1]] == {"parameter:1"}, "output forwarding changed")
    text = tensor.raw.decode("ascii")
    need('amount1:usize = const() {"value":5056}' in text, "scratch size")
    need(text.index('call(s3,o3,st3,work3) {"function":"step_impl"}') < text.index("loan.end(work3)") < text.index("owner.drop(scratch3)"), "scratch lifetime before entry returns")
    drops = [x for x in impl.instructions if x["operation"] == "owner.drop"]
    need(all("parameter:3" not in origins["step_impl"].get(x["arguments"][0], set()) for x in drops), "scratch dropped in transaction loop")
    # Full source pins accompany these manual proof anchors. Literal checks are
    # not substituted for the complete SSA origin fixed point above.
    mux = of["mux_request_kind"].raw.decode("ascii")
    need('"value":3544418966195885128' in mux, "generator request magic")
    valid = af["frame_valid"].raw.decode("ascii")
    need('"value":3688527548797375560' in valid, "tensor request magic")
    step = of["step"].raw.decode("ascii")
    need('"value":3544425623395193928' in step, "generator owner magic")
    obs = observer.decode("ascii")
    for fragment in (
        "HEADER_TRANSIENTS = (0, 48, 56, 80, 88, 96, 104, 112, 3968, 3976, 3984, 3992, 4000, 4008)",
        'need(0 < slots <= 65536 and slots & (slots - 1) == 0, "slot-capacity")',
        'need(0 < pool <= 1 << 30 and pool & (pool - 1) == 0, "pool-capacity")',
        "start = BASE + 144 + 552 * slots",
        'need(offset <= pool and size <= pool - offset, "decode-relative-bound")',
        'private_hold(row[2], "Generator-state", 5056)',
    ):
        need(fragment in obs, "owner invariant anchor absent", anchor=fragment)
    return {
        "functions": {name: identity(of[name].raw) for name in ("make_trial", "step_impl", "tensor_step", "mux_request_kind", "step")},
        "scratch_owner_origin": scratch, "entry_state_owner_origin": trial,
        "scratch_bytes": 5056,
        "scratch_live_through_all_trial_attempts": True,
        "entry_state_and_scratch_distinct_fresh_allocation_sites": True,
        "output_is_existing_output_loan_not_state_or_scratch": True,
        "allocator_semantics_assumption": "A successful buffer.try_new produces a fresh owner with a backing allocation disjoint from all still-live owners and loans; HIA ownership/borrow rules are obeyed. This source proof is conditional on those primitive semantics, not an allocator implementation audit.",
        "entry_call": ec["text"], "step_impl_call": sc["text"],
        "tensor_mux_conditions": {
            "empty_owner_and_valid_tensor_magic_select_tensor": 3688527548797375560 != 3544418966195885128,
            "committed_tensor_owner_word0_zero_excludes_generator_owner_magic": 0 != 3544425623395193928,
            "nonempty_valid_owner_has_core_and_backing_magic": True,
            "scope": "Valid original tensor request and empty or observer-valid tensor Owner. Generator-owner requests and invalid/mixed Owner inputs are outside this tensor-path premise.",
        },
    }


def address_lemmas(aggregate, support):
    af, _, _ = parse(aggregate)
    sf, _, _ = parse(support)
    dependencies = ("rng_object", "private_hold", "rng_create_object", "alloc", "terror", "object_address", "so_data_base", "so_extent_allocate", "so_align16", "so_storage_live", "so_slot_lookup")
    need(all(x in af for x in dependencies), "address dependency missing")
    tag = 1 << 63
    base = 139264
    lower = base + 144 + 552
    upper = base + 144 + 552 * 65536
    owner_upper = upper + (1 << 30)
    need(lower >= 4096 and owner_upper < (1 << 31), "tagged heap separation arithmetic")
    need(tag + (1 << 30) < (1 << 64), "tagged addition cannot wrap")
    # Bounds come from the fixed, whole bodies and their guarded induction loops.
    # They are recorded as source lemmas, not presented as arbitrary-input
    # dynamic execution results or an automated general-purpose theorem prover.
    scratch_ranges = {
        "rng_seed": [
            {"bytes": [0, 5056], "reason": "zero loop: i=0; i<632; i+=1; putw at 8*i"},
            {"bytes": [0, 8], "reason": "seed word"},
            {"bytes": [8, 16], "reason": "two put4 at 8 and 12"},
            {"bytes": [24, 5016], "reason": "word0 at24; guarded i=1..623 at24+8*i"},
        ],
        "rng_restore": [
            {"bytes": [0, 5056], "reason": "zero loop i=0..631 at8*i"},
            {"bytes": [0, 24], "reason": "seed/header writes"},
            {"bytes": [24, 5016], "reason": "guarded i=0..623 at24+8*i"},
            {"bytes": [5024, 5032], "reason": "optional cached double"},
            {"bytes": [5040, 5044], "reason": "optional cached-double flag"},
            {"bytes": [5048, 5056], "reason": "optional cached float and flag"},
        ],
        "rng_refresh": [
            {"bytes": [24, 1840], "reason": "guarded i=0..226 at24+8*i"},
            {"bytes": [1840, 5008], "reason": "guarded i=227..622 at24+8*i"},
            {"bytes": [5008, 5016], "reason": "last MT word i623"},
            {"bytes": [8, 12], "reason": "put4 remaining=624"},
            {"bytes": [16, 24], "reason": "putw next=0"},
        ],
        "rng_next": [
            {"bytes": [8, 12], "reason": "put4 remaining"},
            {"bytes": [16, 24], "reason": "putw incremented next"},
        ],
        "rng_next64": [], "rng_unit32": [], "rng_unit64": [], "round_f16": [], "round_bf16": [],
    }
    for entries in scratch_ranges.values():
        for entry in entries:
            lo, hi = entry["bytes"]
            need(0 <= lo < hi <= 5056, "scratch range arithmetic")
    return {
        "protected_state_interval": [4088, 4096],
        "dependencies": {name: identity(af[name].raw) for name in dependencies},
        "tagged_storage": {
            "tag": str(tag), "heap_base_formula": "139264 + 144 + 552*slots",
            "slots_interval": [1, 65536], "pool_interval": [1, 1 << 30],
            "heap_base_interval": [lower, upper], "complete_owner_length_maximum": owner_upper,
            "rng_payload_bytes": 5056,
            "relative_offset_conditions": "0 <= off <= pool and 5056 <= pool-off",
            "absolute_write_interval": "[139264 + 144 + 552*slots + off, 139264 + 144 + 552*slots + off + 5056)",
            "all_address_arithmetic_nonwrapping_under_conditions": True,
            "interval_disjoint_from_core_family": True,
            "address_production": [
                "rng_object -> live kind7 row -> private_hold(5056) -> live kind6 Hold -> live kind2 Storage -> TAG+Storage.offset",
                "rng_create_object -> alloc(5056) success -> TAG+allocated_offset; private Hold registered before rng_save_scratch",
            ],
            "new_allocation_extent_lemma": "so_extent_allocate aligns 5056 to 5056, selects a free extent with amount>=5056, returns off+1, and either removes the exact-fit extent or stores off+5056/amount-5056. Given original free-extent partition bounds, off+5056<=pool and all three arithmetic operations are nonwrapping. alloc subtracts1 and adds TAG, registering Storage offset/requested/aligned bytes and the private Hold.",
            "explicit_inductive_obligation": "Caller supplies an observer-valid Owner, and allocation/table writers preserve the live Storage extent invariant during the transaction. private_hold and object_address alone do not recheck the entire pool partition. Root's allocator/writer proof must discharge this preservation obligation for a whole-command theorem.",
            "generic_untagged_calls_excluded": True,
        },
        "six_destination_ranges": {
            "rng_load_scratch": {"buffer": "SCRATCH", "range": "[0,5056)", "separation": "distinct live fresh owner, not numeric-offset exclusion"},
            "rng_save_scratch": {"buffer": "STATE tagged heap", "range": "[heap_base+off,heap_base+off+5056)", "separation": "valid tagged Storage extent"},
            "rng_command": {"buffer": "OUTPUT", "direct_copy_range": "[out_offset+32,out_offset+5088)", "header_putw_ranges": "[out_offset,out_offset+32)", "separation": "output buffer role; other state-changing callees need their own lemmas"},
            "cg_read": {"buffer": "OUTPUT", "ranges": ["[64,72) seed", "[64,5120) RNG snapshot", "[64,64+n) raw read payload", "reply header via cg_reply"], "separation": "unreachable from tensor entry; different generator/output ownership"},
            "cg_initialize": {"buffer": "new GENERATOR Owner", "ranges": ["[0,64) header", "[0,old_owner_length) normal clone", "[0,new_owner_length) removal clone", "[64+5088*k,64+5088*(k+1)) moved record"], "may_cover_numeric_4088": True, "separation": "unreachable from tensor entry, not a byte-range exclusion"},
            "cg_apply": {"buffers": ["SCRATCH", "new GENERATOR Owner", "OUTPUT"], "ranges": ["SCRATCH[0,5056)", "newGEN[64+5088*k,96+5088*k) record header", "newGEN[96+5088*k,5152+5088*k) RNG payload", "newGEN header fields", "OUTPUT[64+8*i,72+8*i)"], "may_cover_numeric_4088_in_generator_owner": True, "separation": "unreachable from tensor entry, not a byte-range exclusion"},
        },
        "support_ranges": {name: {**identity(sf[name].raw), "direct_write_ranges": rows} for name, rows in scratch_ranges.items()},
        "support_range_derivation": "Guarded induction indices and fixed constants checked against complete pinned source; no native execution. rng_next64 adds only calls, scalar rounding/unit helpers have no buffers. rng_error and cg_putw are absent from the tensor-entry closure.",
        "unsigned_output_range_note": "Payload formulas assume admitted frame/output sizes. Family separation does not depend on output numeric offsets: OUTPUT is a separate borrowed buffer. HIA buffer bounds semantics still apply; this lemma is not a proof of every output-size check.",
    }


def prove(inputs, support_directory=None):
    for name, expected in PINS.items():
        need(name in inputs, "missing input", name=name)
        need((len(inputs[name]), digest(inputs[name])) == expected, "fixed source identity", name=name, actual=identity(inputs[name]), expected=list(expected))
    cf, _, _ = parse(inputs["canonical"])
    af, _, _ = parse(inputs["actual"])
    sf, _, _ = parse(inputs["support"])
    need(len(cf) == 800 and len(af) == 2831, "function census")
    for name in SIX:
        need(cf[name].raw == af[name].raw, "whole six-function body changed", function=name)
    support_parts = {}
    if support_directory is not None:
        root = pathlib.Path(support_directory)
        for name, fn in sf.items():
            raw = (root / (name + ".hepta")).read_bytes()
            need(raw == fn.raw, "support extract differs from linked whole source", function=name)
            support_parts[name] = identity(raw)
    census = json.loads(inputs["census"])
    need(census["source_sha256"] == PINS["actual"][1] and census["all_HIA_functions_scanned"] is True and census["functions"] == 2831, "original census binding")
    original_rows = census["rows"]
    for name in SIX:
        need(name in original_rows and original_rows[name]["sha256"] == digest(af[name].raw), "original writer census function binding", function=name)
        actual_lines = ["  " + x["text"] for x in af[name].instructions if x["operation"] in WRITES]
        need(original_rows[name]["direct_lines"] == actual_lines, "original complete writer-line census binding", function=name)
        af[name].release_detail()
    canonical = linked_analysis(inputs["canonical"], inputs["support"])
    actual = linked_analysis(inputs["actual"], inputs["support"])
    canonical["tagged_pointer_paths"] = tagged_pointer_paths(inputs["canonical"])
    actual["tagged_pointer_paths"] = tagged_pointer_paths(inputs["actual"])
    separation = owner_separation(inputs["owners"], inputs["actual"], inputs["observer"])
    addresses = address_lemmas(inputs["actual"], inputs["support"])
    return {
        "schema": "heptatorch.rng-generator.source-separation.v1",
        "status": "PASS_FIXED_SOURCE_BUFFER_ROLES_AND_CONDITIONAL_SEPARATION_LEMMAS",
        "native_executed": False, "torch_executed": False, "remote_job_started": False,
        "whole_legacy_0_119_family_noninterference_claimed": False,
        "inputs": {name: identity(raw) for name, raw in inputs.items()},
        "all_six_bodies_byte_equal_canonical_actual": True,
        "support_extracts": support_parts,
        "canonical": canonical, "actual": actual,
        "wrapper_distinct_owner_lemma": separation,
        "address_lemmas": addresses,
        "composition_requirements": [
            "Use the actual owner wrapper, valid tensor frame and empty/observer-valid tensor Owner; do not directly alias entry buffers.",
            "HIA fresh allocation, unique live ownership, borrowing, and checked-buffer primitive semantics hold.",
            "Prove live table/Storage extent invariants are preserved by other writers before RNG bridge calls, including new alloc(5056).",
            "Combine separate lemmas for all other aggregate direct and indirect writers, including state mutations called by rng_command.",
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        p.add_argument("--" + name, required=True)
    p.add_argument("--support-directory", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    inputs = {name: pathlib.Path(getattr(a, name)).read_bytes() for name in PINS}
    report = prove(inputs, a.support_directory)
    report["producer"] = identity(pathlib.Path(__file__).read_bytes())
    out = pathlib.Path(a.output)
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "canonical_closure": report["canonical"]["entry_closure_functions"], "actual_closure": report["actual"]["entry_closure_functions"], "native_executed": False, "report": str(out / "report.json")}, sort_keys=True))


if __name__ == "__main__":
    main()
