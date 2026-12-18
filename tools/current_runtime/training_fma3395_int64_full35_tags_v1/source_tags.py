"""Full original format check through the actual read-only state-header wrapper."""
import ast
import hashlib
import itertools
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCE = "0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
NATIVE = "cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5"
CAPTURE = "a34cda586d06c1535fed7b168655bce632fe5322c33f671ca8de3f45d2b643f8"
READONLY = frozenset("bit.and bit.or bool.or buffer.len buffer.load call compare.eq compare.ge compare.gt compare.lt compare.ne const int.add.wrap int.cast int.mul.wrap int.shl.checked int.shr.checked int.sub.wrap select".split())
ORIGINAL_TAG_FUNCTION_SHA = "4eab0c64f20fb35976492acda90c5be86782fe83c7063184812af96c4f180cf6"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual state-header format domain: " + message)


def function_bytes(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one entire original Python function")
    n = nodes[0]
    return b"".join(raw.splitlines(keepends=True)[n.lineno - 1:n.end_lineno])


def blocks(raw):
    lines = raw.decode().splitlines()
    entry = re.fullmatch(r"fn state_header\(v0:mutbuf\) -> \(u64\) effects\(read,write,trap\) entry\(([A-Za-z0-9_]+)\)", lines[0])
    need(entry is not None and lines[-1] == "end", "entire actual wrapper header/end")
    result = {}
    current = None
    for line in lines[1:-1]:
        m = re.fullmatch(r"block ([A-Za-z0-9_]+)\(([^)]*)\)", line)
        if m:
            current = m[1]
            need(current not in result, "unique real block")
            params = [x.split(":")[0] for x in m[2].split(",") if x]
            result[current] = (params, [])
        else:
            need(current is not None and line.startswith("  "), "all wrapper bytes parsed")
            result[current][1].append(line.strip())
    return entry[1], result


def equal(left, right):
    if left == right:
        return True
    if isinstance(left, int) and isinstance(right, int):
        return False
    if right == 0 and left in ("arbitrary-old-nonzero-u64", "arbitrary-nonempty-length-u64"):
        return False
    if left == "arbitrary-other-family-u64" and right in (0, 217, 220):
        return False
    raise ValueError("unpartitioned symbolic equality")


def wrapper_case(raw, old, length, family):
    """Interpret every actual instruction over equality-complete u64 classes."""
    entry, program = blocks(raw)
    block, values = entry, ["same-physical-buffer"]
    trace, calls = [], []
    for _ in range(128):
        params, instructions = program[block]
        need(len(params) == len(values), "whole real block arity")
        env = dict(zip(params, values))
        trace.append({"block": block, "parameters": values})
        advanced = False
        for instruction in instructions:
            branch = re.fullmatch(r"branch (v[0-9]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)", instruction)
            returned = re.fullmatch(r"ret\((v[0-9]+)\)", instruction)
            if returned:
                need(len(calls) >= 1 and calls[0] == ["ua2019_state_header", ["same-physical-buffer"]],
                     "original full checker always called first on identical buffer")
                need(sum(x[0] == "ua2019_state_header" for x in calls) == 1, "exactly one original full checker call")
                return env[returned[1]], trace, calls
            if branch:
                condition = env[branch[1]]
                need(type(condition) is bool, "resolved complete symbolic partition")
                block, arguments = (branch[2], branch[3]) if condition else (branch[4], branch[5])
                values = [env[x] for x in arguments.split(",") if x]
                advanced = True
                break
            m = re.fullmatch(r"(v[0-9]+):(?:u64|usize|bool) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?", instruction)
            need(m is not None, "no skipped wrapper instructions")
            target, op, arguments, attributes = m.groups()
            args = [env[x] for x in arguments.split(",") if x]
            attrs = json.loads(attributes) if attributes else {}
            if op == "const":
                value = attrs["value"]
                need(type(value) is int and 0 <= value < 2 ** 64, "real u64 constant")
            elif op == "call":
                callee = attrs["function"]
                calls.append([callee, args])
                if callee == "ua2019_state_header":
                    need(args == ["same-physical-buffer"] and len(calls) == 1, "old checker dominates all reads")
                    value = old
                else:
                    need(callee == "getw" and args == ["same-physical-buffer", 4088]
                         and old == 0 and length != 0, "only actual family read after original success and nonempty")
                    value = family
            elif op == "buffer.len":
                need(args == ["same-physical-buffer"] and old == 0, "same actual buffer size")
                value = length
            elif op == "int.cast":
                need(attrs == {"mode": "wrap"} and len(args) == 1, "original same-width wrap cast")
                value = args[0]
            elif op == "compare.eq":
                need(len(args) == 2, "equality arity")
                value = equal(*args)
            elif op == "bool.or":
                need(len(args) == 2 and all(type(x) is bool for x in args), "boolean partition")
                value = args[0] or args[1]
            elif op == "select":
                need(len(args) == 3 and type(args[0]) is bool, "real select condition")
                value = args[1] if args[0] else args[2]
            else:
                raise ValueError("unexpected actual wrapper operation: " + op)
            env[target] = value
        need(advanced, "complete block terminal")
    raise ValueError("actual wrapper exceeds proof limit")


def prove(bodies, capture):
    need(capture["source"]["sha256"] == SOURCE and capture["source"]["bytes"] == 11118177
         and capture["all3395_names_equal"] is True and capture["all_selected_bodies_equal_actual_parent"] is True
         and capture["changed_functions"] == ["ranknmm_restore_v1_previous_argument"]
         and capture["missing_callees"] == [], "whole captured actual/parent identities")
    selected = capture["selected_bodies"]
    need(len(selected) == 13 and len(capture["checker_closure"]) == 11, "complete producer/checker/callee census")
    for name, row in selected.items():
        raw = row["body"].encode()
        need(type(bodies.get(name)) is bytes and bodies[name] == raw
             and len(raw) == row["bytes"] and sha(raw) == row["sha256"], "entire actual body: " + name)
    seen, pending, edges = set(), ["state_header", "so_state_header"], {}
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        need(name in selected, "complete readonly closure; no missing callee")
        seen.add(name)
        raw = bodies[name]
        calls = sorted(set(re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', raw)))
        edges[name] = [x.decode() for x in calls]
        for line in raw.splitlines():
            if not line.startswith(b"  "):
                continue
            if line.strip().startswith((b"branch ", b"jump ", b"ret(")):
                continue
            m = re.fullmatch(rb"  (?:v[0-9]+:[A-Za-z0-9]+|_) = ([A-Za-z0-9_.]+)\(.*", line)
            need(m is not None and m[1].decode() in READONLY, "all closure instructions remain read-only")
        pending.extend(edges[name])
    need(seen == set(capture["checker_closure"]) and edges == capture["call_edges"], "all actual transitive call edges retained")
    partitions = []
    for old, length, family in itertools.product(
            (0, "arbitrary-old-nonzero-u64"), (0, "arbitrary-nonempty-length-u64"),
            (0, 217, 220, "arbitrary-other-family-u64")):
        result, trace, calls = wrapper_case(bodies["state_header"], old, length, family)
        expected = old if old != 0 else 0 if length == 0 or family in (0, 217, 220) else 7
        need(result == expected, "every complete equality partition preserves the full old checker")
        partitions.append(dict(old_return=old, buffer_length=length, family=family,
                               result=result, actual_blocks=trace, actual_calls=calls))
    return dict(schema="heptatorch.actual-state-header-format-domain.v1", status="PASS_SOURCE_DOMAIN_ONLY",
                source_sha256=SOURCE, native_sha256=NATIVE, selected_whole_bodies=13,
                readonly_closure=sorted(seen), actual_call_edges=edges,
                original_checker="ua2019_state_header", public_checker="state_header",
                full_u64_equality_partitions=partitions, old_nonzero_return_preserved=True,
                current_success_implies_original_success=True, arbitrary_nonzero_is_symbolic=True,
                no_mutation_or_allocation_added=True, original_magic_check_still_executed=True,
                native_execution_performed=False, numerical_qualification_transferred=False)


def checked_tags(build, bodies, directory, inputs, source_tag, observer_path):
    need(build["source_sha256"] == SOURCE and build["native_sha256"] == NATIVE
         and build["functions"] == 3395 and build["units_planned"] == 29, "one exact actual candidate")
    inputs.bind(HERE / "source_tags.py")
    capture_raw = inputs.bind(HERE / "complete-inputs.json", CAPTURE)
    source = inputs.bind(directory / "runtime.hepta", SOURCE)
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source))
    need(len(source) == 11118177 and len(matches) == 3395
         and HEADER + b"".join(m[0] for m in matches) == source, "whole physical source without dropped bytes")
    physical_bodies = {m[1].decode(): m[0] for m in matches}
    need(len(physical_bodies) == 3395 and bodies == physical_bodies, "all physical bodies equal original consumer input")
    observer = inputs.bind(Path(observer_path).resolve())
    need(sha(function_bytes(observer, "source_tag")) == ORIGINAL_TAG_FUNCTION_SHA,
         "the entire original magic-tag reader is unchanged")
    proof = prove(bodies, json.loads(capture_raw))
    state = source_tag(bodies, "init_state", "ua2019_state_header")
    backing = source_tag(bodies, "so_state_init", "so_state_header")
    proof["actual_original_magic_checks"] = dict(state=state.decode(), backing=backing.decode())
    return state, backing, proof
