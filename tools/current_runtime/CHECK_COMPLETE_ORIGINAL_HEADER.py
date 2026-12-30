#!/usr/bin/env python3
"""Execute the complete header emitter; validate the whole 44-function source.

This is a bounded, typed source model, not a compiler or a native execution.
The emitted original header is compared with an actual version-pinned image.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import time

MASK = (1 << 64) - 1
HEAD = re.compile(r"fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)")
BLOCK = re.compile(r"block (\w+)\(([^\n]*)\)")
ASSIGN = re.compile(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?")
VOID = re.compile(r"  _ = (buffer.store|buffer.fill_range)\(([^)]*)\)")
EDGE = re.compile(r"(\w+)\(([^)]*)\)")
ACTUAL_PREFIX = {"bytes": 65536, "sha256": "f8f0552f913b559cd863098cf9e4073ef5594aaa0337c3da481fd8779e2c8ec4"}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def args(raw):
    return raw.split(",") if raw else []


def params(raw):
    values = [tuple(v.split(":")) for v in args(raw)]
    need(all(len(v) == 2 for v in values), "complete typed parameters")
    return values


def parse(raw):
    lines = raw.decode().splitlines()
    h = HEAD.fullmatch(lines[0])
    need(h is not None and lines[-1] == "end", "complete function body")
    f = {"name": h[1], "params": params(h[2]), "returns": args(h[3]),
         "effects": args(h[4]), "entry": h[5], "blocks": {}}
    current = None
    for line in lines[1:-1]:
        m = BLOCK.fullmatch(line)
        if m:
            need(m[1] not in f["blocks"], "unique block")
            current = {"params": params(m[2]), "ops": []}
            f["blocks"][m[1]] = current
            continue
        need(current is not None, "instruction belongs to block")
        m = ASSIGN.fullmatch(line)
        v = VOID.fullmatch(line)
        if m:
            op = ["assign", m[1], m[2], m[3], args(m[4]), json.loads(m[5]) if m[5] else {}]
        elif v:
            op = ["void", v[1], args(v[2])]
        elif line.startswith("  jump "):
            e = EDGE.fullmatch(line[7:]); need(e is not None, "complete jump")
            op = ["jump", e[1], args(e[2])]
        elif line.startswith("  branch "):
            condition, yes, no = line[9:].split(" ")
            a, b = EDGE.fullmatch(yes), EDGE.fullmatch(no)
            need(a is not None and b is not None, "complete branch")
            op = ["branch", condition, a[1], args(a[2]), b[1], args(b[2])]
        elif line.startswith("  ret(") and line.endswith(")"):
            op = ["ret", args(line[6:-1])]
        else:
            raise AssertionError("unparsed instruction " + line)
        current["ops"].append(op)
    return f


def validate(fs):
    rows = []
    integers = {"u8", "u16", "u32", "u64", "usize"}
    arithmetic = {"bit.and", "bit.or", "bit.xor", "int.add.wrap", "int.sub.wrap",
                  "int.mul.wrap", "int.div.checked", "int.rem.checked", "int.shl.checked", "int.shr.checked"}
    comparisons = {"compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"}
    graph = {}
    for name, f in fs.items():
        bs = f["blocks"]
        need(f["entry"] in bs and bs[f["entry"]]["params"] == f["params"], "complete entry ABI")
        need(f["effects"] == ["read", "write", "trap"], "original effects")
        definitions, calls, edges, instructions = set(), [], 0, 0
        def edge(label, values, scope):
            nonlocal edges
            need(label in bs and [scope[x] for x in values] == [t for _, t in bs[label]["params"]], "typed branch edge")
            edges += 1
        for label, block in bs.items():
            need(len(block["params"]) <= 16, "original block parameter limit")
            scope = {}
            for n, t in block["params"]:
                need(n not in definitions and t in integers | {"readbuf", "mutbuf", "bool"}, "unique typed block parameter")
                definitions.add(n); scope[n] = t
            need(block["ops"] and block["ops"][-1][0] in ("jump", "branch", "ret"), "block terminal")
            for index, op in enumerate(block["ops"]):
                kind = op[0]
                need(index == len(block["ops"]) - 1 or kind not in ("jump", "branch", "ret"), "only final terminator")
                if kind == "assign":
                    _, result, typ, code, names, attrs = op
                    need(result not in definitions, "unique SSA assignment")
                    types = [scope[n] for n in names]
                    if code == "const":
                        need(not names and set(attrs) == {"value"} and type(attrs["value"]) is int and typ in integers,
                             "unsigned constant form")
                        need(0 <= attrs["value"] < 1 << (64 if typ == "usize" else int(typ[1:])), "constant width")
                    elif code == "call":
                        need(set(attrs) == {"function"} and attrs["function"] in fs, "fully resolved linker call")
                        callee = fs[attrs["function"]]
                        need(types == [t for _, t in callee["params"]] and callee["returns"] == [typ], "complete callee ABI")
                        calls.append(attrs["function"])
                    elif code in comparisons:
                        need(len(types) == 2 and types[0] == types[1] and typ == "bool" and not attrs, "comparison types")
                    elif code in ("bool.and", "bool.or"):
                        need(types == ["bool", "bool"] and typ == "bool" and not attrs, "boolean types")
                    elif code in arithmetic:
                        need(types == [typ, typ] and typ in integers and not attrs, "integer types")
                    elif code == "int.cast":
                        need(len(types) == 1 and types[0] in integers and typ in integers and attrs == {"mode": "wrap"}, "cast types")
                    elif code == "select":
                        need(types == ["bool", typ, typ] and not attrs, "selection types")
                    elif code == "buffer.len":
                        need(types in (["readbuf"], ["mutbuf"]) and typ == "usize" and not attrs, "buffer length types")
                    elif code == "buffer.load":
                        need(types in (["readbuf", "usize"], ["mutbuf", "usize"]) and typ == "u8" and not attrs, "byte load types")
                    else:
                        raise AssertionError("unsupported complete source operation " + code)
                    definitions.add(result); scope[result] = typ; instructions += 1
                elif kind == "void":
                    want = ["mutbuf", "usize", "u8"] if op[1] == "buffer.store" else ["mutbuf", "usize", "usize", "u8"]
                    need([scope[n] for n in op[2]] == want, "complete byte mutation types")
                    instructions += 1
                elif kind == "jump":
                    edge(op[1], op[2], scope)
                elif kind == "branch":
                    need(scope[op[1]] == "bool", "typed branch condition")
                    edge(op[2], op[3], scope); edge(op[4], op[5], scope)
                elif kind == "ret":
                    need([scope[n] for n in op[1]] == f["returns"], "return ABI")
        graph[name] = sorted(set(calls))
        rows.append({"name": name, "blocks": len(bs), "instructions": instructions,
                     "ssa_definitions": len(definitions), "typed_edges": edges,
                     "max_block_parameters": max(len(b["params"]) for b in bs.values()), "ordered_calls": calls})
    active, done = set(), set()
    def visit(name):
        need(name not in active, "original acyclic direct call graph")
        if name in done: return
        active.add(name)
        for callee in graph[name]: visit(callee)
        active.remove(name); done.add(name)
    for name in fs: visit(name)
    need(len(done) == 44, "all44 complete call graph nodes")
    return rows


class Cut(Exception):
    def __init__(self, function, block, values):
        self.function, self.block, self.values = function, block, values


class VM:
    def __init__(self, fs, cuts=()):
        self.fs, self.cuts = fs, set(cuts)
        self.steps, self.loads, self.stores, self.calls = 0, [], [], []

    def run(self, name, values, entry=None):
        f = self.fs[name]; label = f["entry"] if entry is None else entry
        self.calls.append(name)
        while True:
            if (name, label) in self.cuts: raise Cut(name, label, values)
            block = f["blocks"][label]
            need(len(values) == len(block["params"]), "actual block arity")
            env = {n: v for (n, _), v in zip(block["params"], values)}
            next_edge = None
            for inst in block["ops"]:
                self.steps += 1; need(self.steps <= 2000000, "bounded source interpreter")
                kind = inst[0]
                if kind == "assign":
                    _, result_name, dtype, op, names, attrs = inst
                    a = [env[n] for n in names]
                    if op == "const": value = attrs["value"]
                    elif op == "call": value = self.run(attrs["function"], a)
                    elif op == "compare.eq": value = a[0] == a[1]
                    elif op == "compare.ne": value = a[0] != a[1]
                    elif op == "compare.lt": value = a[0] < a[1]
                    elif op == "compare.le": value = a[0] <= a[1]
                    elif op == "compare.gt": value = a[0] > a[1]
                    elif op == "compare.ge": value = a[0] >= a[1]
                    elif op == "bool.and": value = a[0] and a[1]
                    elif op == "bool.or": value = a[0] or a[1]
                    elif op == "bit.and": value = a[0] & a[1]
                    elif op == "bit.or": value = a[0] | a[1]
                    elif op == "bit.xor": value = a[0] ^ a[1]
                    elif op == "int.add.wrap": value = (a[0] + a[1]) & MASK
                    elif op == "int.sub.wrap": value = (a[0] - a[1]) & MASK
                    elif op == "int.mul.wrap": value = (a[0] * a[1]) & MASK
                    elif op == "int.div.checked": need(a[1] != 0, "division trap"); value = a[0] // a[1]
                    elif op == "int.rem.checked": need(a[1] != 0, "remainder trap"); value = a[0] % a[1]
                    elif op in ("int.shl.checked", "int.shr.checked"):
                        need(0 <= a[1] < 64, "shift trap")
                        value = ((a[0] << a[1]) & MASK) if op == "int.shl.checked" else a[0] >> a[1]
                    elif op == "int.cast": value = a[0] & ((1 << (64 if dtype == "usize" else int(dtype[1:]))) - 1)
                    elif op == "select": value = a[1] if a[0] else a[2]
                    elif op == "buffer.len": value = len(a[0])
                    elif op == "buffer.load":
                        need(0 <= a[1] < len(a[0]), "byte load trap")
                        value = a[0][a[1]]; self.loads.append([a[1], value])
                    else: raise AssertionError("unknown modeled operation " + op)
                    if dtype == "bool": need(type(value) is bool, "actual boolean result")
                    elif dtype.startswith("u"):
                        need(type(value) is int and 0 <= value < 1 << (64 if dtype == "usize" else int(dtype[1:])), "actual unsigned result")
                    env[result_name] = value
                elif kind == "void":
                    a = [env[n] for n in inst[2]]
                    if inst[1] == "buffer.store":
                        need(0 <= a[1] < len(a[0]), "byte store trap")
                        a[0][a[1]] = a[2]; self.stores.append([a[1], a[2]])
                    else:
                        need(0 <= a[1] <= len(a[0]) and 0 <= a[2] <= len(a[0]) - a[1], "fill-range trap")
                        a[0][a[1]:a[1]+a[2]] = bytes([a[3]]) * a[2]
                elif kind == "jump": next_edge = (inst[1], [env[n] for n in inst[2]]); break
                elif kind == "branch":
                    target, names = (inst[2], inst[3]) if env[inst[1]] else (inst[4], inst[5])
                    next_edge = (target, [env[n] for n in names]); break
                elif kind == "ret":
                    need(len(inst[1]) == 1, "one original result")
                    return env[inst[1][0]]
            need(next_edge is not None, "complete runtime block terminal")
            label, values = next_edge


def header(fs, maximum_path, size, step, close, output_bytes=4096):
    output, work = bytearray(output_bytes), bytearray(128)
    for at, value in ((64, size), (88, step), (96, close), (104, maximum_path)):
        struct.pack_into("<Q", work, at, value)
    vm = VM(fs)
    result = vm.run("f6", [output, work])
    return result, bytes(output), {"steps": vm.steps, "ordered_calls": vm.calls,
                                 "complete_loads": vm.loads, "complete_stores": vm.stores}


def expected_layout(path):
    need(0 <= path <= 8384512, "oracle path admissible")
    exact = path + 4096
    usable = ((exact + 4095) // 4096) * 4096
    need(exact <= usable <= 8388608, "oracle original maximum")
    return exact, usable, usable + 8192, usable + 4096


def check_layout(raw, path):
    exact, usable, mapping, top = expected_layout(path)
    need(struct.unpack_from("<Q", raw, 372)[0] == exact, "exact unrounded proved budget retained")
    for at, value in ((248, mapping), (305, mapping), (317, usable), (353, top)):
        need(struct.unpack_from("<I", raw, at)[0] == value, "derived immediate " + str(at))
    need(mapping - top == 4096 and top - usable == 4096 and top % 16 == 0,
         "both4096 guards and original16-byte alignment")


def main():
    here = Path(__file__).resolve().parent
    start = time.monotonic()
    spec = importlib.util.spec_from_file_location("page_stack_whole_source", here / "PAGE_STACK_LINKER_SOURCE.py")
    source = importlib.util.module_from_spec(spec); spec.loader.exec_module(source)
    old = (here / "stack-original/image16_linker.original.hepta").read_bytes()
    new, inverse = source.derive(old)
    original = {n: parse(body) for n, body in source.functions(old).items()}
    current = {n: parse(body) for n, body in source.functions(new).items()}
    typed_before, typed_after = validate(original), validate(current)
    actual = (here / "failure-resource-v2/native.page0.bin").read_bytes()
    need(pin(actual) == ACTUAL_PREFIX, "whole actual version-pinned first64KiB")
    size = struct.unpack_from("<Q", actual, 96)[0]
    step = 879 + struct.unpack_from("<i", actual, 875)[0]
    close = 1361 + struct.unpack_from("<i", actual, 1357)[0]
    maximum_path = struct.unpack_from("<Q", actual, 372)[0] - 4096
    need((size, maximum_path) == (16773120, 464224), "actual complete image and machine stack fact")
    r0, prior_prefix, trace0 = header(original, maximum_path, size, step, close)
    r1, next_prefix, trace1 = header(current, maximum_path, size, step, close)
    need(r0 == r1 == 0 and prior_prefix == actual[:4096], "entire original4096B emitter equals actual image")
    check_layout(next_prefix, maximum_path)
    allowed = {i for at, width, _, _ in source.PATCH_FIELDS for i in range(at, at+width)}
    need(all(a == b for i, (a, b) in enumerate(zip(prior_prefix, next_prefix)) if i not in allowed),
         "entire startup, two guards, calls, original RSP save, error and cleanup instructions unchanged")
    need(trace0["complete_loads"] == trace1["complete_loads"], "same complete original work reads")
    need(trace1["complete_stores"][:len(trace0["complete_stores"])] == trace0["complete_stores"],
         "all original header byte writes retained in original order")
    full_rows = []
    for path in (0, 1, 4095, 4096, 4097, 464224, 8384511, 8384512):
        status, raw, trace = header(current, path, size, step, close)
        need(status == 0, "whole current header success")
        check_layout(raw, path)
        full_rows.append({"path": path, "prefix": pin(raw), "status": status, "steps": trace["steps"]})
    boundary_rows = []
    boundaries = sorted({n for k in range(2049) for n in (k*4096-1, k*4096, k*4096+1) if 0 <= n <= 8384512})
    for path in boundaries:
        vm, out = VM(current), bytearray(4096)
        status = vm.run("f6", [out, path], entry="page_stack_layout")
        need(status == 0, "complete page-layout block success")
        check_layout(out, path)
        boundary_rows.append([path, *expected_layout(path)])
    refusals = []
    for path in (8384513, 8388608, (1 << 32)-1, (1 << 63)-1, MASK-4095, MASK):
        status, raw, trace = header(current, path, size, step, close)
        need(status == 1, "whole header refuses out-of-bound and overflow inputs")
        refusals.append({"path": path, "status": status, "steps": trace["steps"], "prefix": pin(raw)})
    caller_rows = []
    for path in (0, 464224, 8384512, 8384513, MASK):
        work, output = bytearray(128), bytearray(4096)
        for at, value in ((64, 4096), (88, step), (96, close), (104, path)): struct.pack_into("<Q", work, at, value)
        vm = VM(current, cuts={("f0", "b57")})
        try:
            status = vm.run("f0", [bytes(), output, work, 4096], entry="b56")
            need(path > 8384512 and status == 4294967295, "emitter refusal reaches original linker error result")
            outcome = {"return": status}
        except Cut as cut:
            need(path <= 8384512 and cut.function == "f0" and cut.block == "b57" and cut.values[-1] == 0,
                 "success reaches complete unchanged object-copy suffix")
            outcome = {"unchanged_suffix": cut.block, "parameter_types": [type(v).__name__ for v in cut.values], "last": cut.values[-1]}
        caller_rows.append({"path": path, "outcome": outcome, "steps": vm.steps})
    mutants = [
        ("lose_round_up", b'page_stack_page_minus_one:u64 = const() {"value":4095}', b'page_stack_page_minus_one:u64 = const() {"value":0}'),
        ("one_guard_only", b'page_stack_guards:u64 = const() {"value":8192}', b'page_stack_guards:u64 = const() {"value":4096}'),
        ("wrong_stack_top", b'page_stack_top:u64 = int.add.wrap(page_stack_rounded,page_stack_guard)', b'page_stack_top:u64 = int.add.wrap(page_stack_rounded,page_stack_guards)'),
        ("rounded_budget", b'call(page_stack_output,page_stack_budget_at,page_stack_exact)', b'call(page_stack_output,page_stack_budget_at,page_stack_rounded)'),
        ("wrong_map_length", b'call(page_stack_output,page_stack_mmap_at,page_stack_map,page_stack_word)', b'call(page_stack_output,page_stack_mmap_at,page_stack_rounded,page_stack_word)'),
        ("wrong_saved_mapping", b'call(page_stack_output,page_stack_saved_length_at,page_stack_map,page_stack_word)', b'call(page_stack_output,page_stack_saved_length_at,page_stack_rounded,page_stack_word)'),
        ("mprotect_includes_guard", b'call(page_stack_output,page_stack_mprotect_at,page_stack_rounded,page_stack_word)', b'call(page_stack_output,page_stack_mprotect_at,page_stack_map,page_stack_word)'),
        ("wrong_top_immediate", b'page_stack_top_at:u64 = const() {"value":353}', b'page_stack_top_at:u64 = const() {"value":354}'),
        ("wrong_round_mask", b'page_stack_page_mask:u64 = const() {"value":18446744073709547520}', b'page_stack_page_mask:u64 = const() {"value":18446744073709543424}'),
    ]
    negative_rows = []
    for name, a, b in mutants:
        need(new.count(a) == 1, "one complete mutant context")
        text = new.replace(a, b, 1)
        fs = {n: parse(body) for n, body in source.functions(text).items()}
        validate(fs)
        rejected = None
        try:
            status, raw, trace = header(fs, 464225, size, step, close)
            need(status == 0, "mutant normal return")
            check_layout(raw, 464225)
        except AssertionError as error: rejected = str(error)
        need(rejected is not None, "complete modeled mutant rejected " + name)
        negative_rows.append({"name": name, "source": pin(text), "old_utf8": a.decode(), "new_utf8": b.decode(), "rejected": rejected})
    guard_mutants = [
        ("remove_preoverflow_path_guard", 18446744073709551615, [
            (b'page_stack_path_limit:u64 = const() {"value":8384512}', b'page_stack_path_limit:u64 = const() {"value":18446744073709551615}')]),
        ("weaken_original_eight_MiB_maximum", 8384513, [
            (b'page_stack_path_limit:u64 = const() {"value":8384512}', b'page_stack_path_limit:u64 = const() {"value":16773120}'),
            (b'page_stack_limit:u64 = const() {"value":8388608}', b'page_stack_limit:u64 = const() {"value":16777216}')]),
    ]
    for name, path, changes in guard_mutants:
        text = new
        for before, after in changes:
            need(text.count(before) == 1, "one complete bound mutant context")
            text = text.replace(before, after, 1)
        fs = {n: parse(body) for n, body in source.functions(text).items()}
        validate(fs)
        status, raw, trace = header(fs, path, size, step, close)
        need(status != 1, "weakened bound mutant concretely violates required refusal")
        negative_rows.append({"name": name, "source": pin(text), "path": path, "actual_return": status,
            "expected_original_refusal": 1, "edits": [{"old_utf8": a.decode(), "new_utf8": b.decode()} for a, b in changes],
            "rejected": "original eight-MiB bound or overflow refusal is lost"})
    before = b'page_stack_header_refused:bool = compare.ne(v589,v585)'
    after = b'page_stack_header_refused:bool = compare.eq(v589,v585)'
    need(new.count(before) == 1, "one complete caller mutant context")
    text = new.replace(before, after, 1)
    fs = {n: parse(body) for n, body in source.functions(text).items()}
    validate(fs)
    work = bytearray(128)
    for at, value in ((64, 4096), (88, step), (96, close), (104, 8384513)): struct.pack_into("<Q", work, at, value)
    try:
        VM(fs, cuts={("f0", "b57")}).run("f0", [bytes(), bytearray(4096), work, 4096], entry="b56")
        raise AssertionError("mutated caller must wrongly reach success suffix")
    except Cut as cut:
        need((cut.function, cut.block) == ("f0", "b57"), "caller mutant loses original error propagation")
    negative_rows.append({"name": "ignore_header_refusal", "source": pin(text), "old_utf8": before.decode(),
        "new_utf8": after.decode(), "rejected": "emitter refusal wrongly reaches original success suffix"})
    report = {"schema": "r54.image16.proved-page-stack.local-checks.v1", "status": "PASS_COMPLETE_SOURCE_MODEL_ONLY",
        "source": pin(new), "original": pin(old), "complete_source_inverse": pin(enc(inverse)),
        "actual_fixed_first64KiB": ACTUAL_PREFIX, "original_header_equals_actual4096": True,
        "original_header": pin(prior_prefix), "candidate_header": pin(next_prefix),
        "actual_image_bytes": size, "actual_path_bytes": maximum_path, "required_stack_bytes": maximum_path+4096,
        "derived_usable_stack_bytes": expected_layout(maximum_path)[1], "derived_mapping_bytes": expected_layout(maximum_path)[2],
        "old_startup_address_bytes_before_kernel_stack": size+2101248+8396800,
        "new_startup_address_bytes_before_kernel_stack": size+2101248+expected_layout(maximum_path)[2],
        "original_address_test_bytes": 24 << 20, "maximum_stack_bytes_unchanged": 8 << 20,
        "two_guard_pages_each": 4096, "alignment_unchanged": 16, "whole_original42_functions_equal": True,
        "before_all44_typed_SSA_CFG": typed_before, "after_all44_typed_SSA_CFG": typed_after,
        "original_full_header_trace": trace0, "current_full_header_trace": trace1,
        "full_header_checks": full_rows, "all_page_boundary_layout_checks": boundary_rows,
        "out_of_range_and_overflow_refusals": refusals, "caller_error_and_success_suffix_checks": caller_rows,
        "complete_source_mutants": negative_rows,
        "elapsed_seconds": time.monotonic()-start, "H_executed": False, "native_executed": False,
        "compiler_verified": None, "native_tool_identity": None, "native_application_identity": None,
        "numerical_qualification": None, "SOURCE_qualification": None}
    out = Path("/tmp/heptatorch-page-stack-linker-v1")
    out.mkdir(exist_ok=True)
    for name, raw in (("LOCAL_CHECKS.json", enc(report)), ("ACTUAL_ORIGINAL_HEADER.bin", prior_prefix), ("MODELED_CANDIDATE_HEADER.bin", next_prefix)):
        (out/name).write_bytes(raw)
    print(json.dumps({"status": report["status"], "source": report["source"], "report": pin(enc(report)),
        "full_header_checks": len(full_rows), "page_boundary_checks": len(boundary_rows), "refusals": len(refusals),
        "mutants": len(negative_rows), "elapsed_seconds": report["elapsed_seconds"]}, sort_keys=True))


if __name__ == "__main__":
    main()
