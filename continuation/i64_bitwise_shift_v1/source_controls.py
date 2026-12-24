#!/usr/bin/env python3
"""Finite SOURCE controls for complete I64 shift HIA bodies; never executes a HIA image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import types

MASK = (1 << 64) - 1
NAME = r"[A-Za-z_][A-Za-z_0-9]*"
PARAM = re.compile(r"(" + NAME + r"):(u64|bool|readbuf|mutbuf)")
INS = re.compile(r"  (" + NAME + r"):(u64|bool) = ([a-z.]+)\(([^()]*)\)(?: (\{.*\}))?")
TARGET = re.compile(r"(" + NAME + r")\(([^()]*)\)")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def params(text):
    rows = [] if not text else text.split(",")
    matches = [PARAM.fullmatch(row) for row in rows]
    need(all(matches), "complete typed HIA parameters")
    return [(m[1], m[2]) for m in matches]


def parse(raw):
    text = raw.decode("ascii") if isinstance(raw, bytes) else raw
    lines = text.splitlines()
    header = re.fullmatch(r"fn (" + NAME + r")\(([^()]*)\) -> \(u64\) effects\(read,write,trap\) entry\((" + NAME + r")\)", lines[0])
    need(header is not None and lines[-1] == "end" and text.endswith("\n"), "complete scalar or command HIA function")
    blocks, active, defined = {}, None, set()
    for line in lines[1:-1]:
        b = re.fullmatch(r"block (" + NAME + r")\(([^()]*)\)", line)
        if b:
            need(b[1] not in blocks, "unique HIA block")
            typed = params(b[2])
            for name, _ in typed:
                need(name not in defined, "unique SSA block argument")
                defined.add(name)
            active = dict(parameters=typed, instructions=[], terminal=None)
            blocks[b[1]] = active
            continue
        need(active is not None and active["terminal"] is None, "instruction before complete terminal")
        i = INS.fullmatch(line)
        if i:
            need(i[1] not in defined, "unique SSA instruction result")
            defined.add(i[1])
            args = [] if not i[4] else i[4].split(",")
            attrs = json.loads(i[5]) if i[5] else {}
            active["instructions"].append((i[1], i[2], i[3], args, attrs))
        else:
            need(line.startswith(("  branch ", "  jump ", "  ret(")), "known HIA terminal")
            active["terminal"] = line.strip()
    need(all(b["terminal"] is not None for b in blocks.values()), "all HIA blocks terminate")
    need(header[3] in blocks and blocks[header[3]]["parameters"] == params(header[2]), "exact entry parameters")
    for block in blocks.values():
        names = {n for n, _ in block["parameters"]}
        for name, _, op, args, attrs in block["instructions"]:
            need(all(a in names for a in args), "all uses local to current block")
            need(op in {"const", "compare.eq", "compare.ne", "compare.ge", "compare.le",
                        "compare.lt", "compare.gt", "bit.and", "bit.or", "bit.xor",
                        "bool.and", "bool.or", "int.add.wrap", "int.sub.wrap", "int.mul.wrap",
                        "int.shl.checked", "int.shr.checked", "select", "call"}, "allowed source opcode")
            need((op == "const" and set(attrs) == {"value"} and not args)
                 or (op == "call" and set(attrs) == {"function"})
                 or (op not in {"const", "call"} and not attrs), "exact HIA instruction attributes")
            names.add(name)
    return dict(name=header[1], entry=header[3], blocks=blocks, parameters=params(header[2]))


def execute(program, arguments, call=None):
    block_name, block_args, steps = program["entry"], list(arguments), 0
    while True:
        block = program["blocks"][block_name]
        need(len(block_args) == len(block["parameters"]), "exact block argument arity")
        values = dict(zip([n for n, _ in block["parameters"]], block_args))
        for name, kind, op, args, attrs in block["instructions"]:
            steps += 1
            need(steps <= 256, "finite SOURCE interpreter instruction bound")
            v = [values[a] for a in args]
            if op == "const":
                out = attrs["value"]
            elif op.startswith("compare."):
                a, b = v
                out = {"eq": lambda: a == b, "ne": lambda: a != b, "ge": lambda: a >= b,
                       "le": lambda: a <= b, "lt": lambda: a < b, "gt": lambda: a > b}[op[8:]]()
            elif op == "bit.and":
                out = v[0] & v[1]
            elif op == "bit.or":
                out = v[0] | v[1]
            elif op == "bit.xor":
                out = v[0] ^ v[1]
            elif op == "bool.and":
                out = v[0] and v[1]
            elif op == "bool.or":
                out = v[0] or v[1]
            elif op == "int.add.wrap":
                out = (v[0] + v[1]) & MASK
            elif op == "int.sub.wrap":
                out = (v[0] - v[1]) & MASK
            elif op == "int.mul.wrap":
                out = (v[0] * v[1]) & MASK
            elif op in {"int.shl.checked", "int.shr.checked"}:
                need(0 <= v[1] < 64, "HIA checked shift count")
                out = v[0] << v[1] if op == "int.shl.checked" else v[0] >> v[1]
                need(0 <= out <= MASK, "HIA checked shift result")
            elif op == "select":
                need(type(v[0]) is bool, "select boolean condition")
                out = v[1] if v[0] else v[2]
            elif op == "call":
                need(call is not None, "explicit SOURCE call observer required")
                out = call(attrs["function"], v)
            else:
                raise ValueError("unhandled HIA opcode")
            need(type(out) is bool if kind == "bool" else type(out) is int and 0 <= out <= MASK,
                 "typed SOURCE result")
            values[name] = out
        terminal = block["terminal"]
        if terminal.startswith("ret("):
            m = re.fullmatch(r"ret\((" + NAME + r")\)", terminal)
            need(m is not None and m[1] in values, "complete typed return")
            return values[m[1]]
        if terminal.startswith("jump "):
            next_text = terminal[5:]
        else:
            m = re.fullmatch(r"branch (" + NAME + r") (" + NAME + r"\([^()]*\)) (" + NAME + r"\([^()]*\))", terminal)
            need(m is not None and type(values[m[1]]) is bool, "complete conditional branch")
            next_text = m[2] if values[m[1]] else m[3]
        target = TARGET.fullmatch(next_text)
        need(target is not None and target[1] in program["blocks"], "known complete branch target")
        block_name = target[1]
        block_args = [] if not target[2] else [values[n] for n in target[2].split(",")]
        steps += 1
        need(steps <= 256, "finite SOURCE interpreter transition bound")


def signed(word):
    return word if word < (1 << 63) else word - (1 << 64)


def oracle(action, left, right):
    if action == 1:
        return left & right
    if action == 2:
        return left | right
    if action == 3:
        return left ^ right
    count = signed(right)
    if action == 4:
        return ((left << count) & MASK) if 0 <= count < 64 else 0
    need(action == 5, "exact independently specified operation")
    value = signed(left)
    return (value >> (count if 0 <= count < 63 else 63)) & MASK


def witness_words():
    values = {0, 1, 2, 3, 7, 255, 256, (1 << 31) - 1, 1 << 31,
              (1 << 32) - 1, 1 << 32, (1 << 63) - 1, 1 << 63, MASK}
    for bit in range(64):
        values.update({1 << bit, MASK ^ (1 << bit)})
    state = 0x123456789ABCDEF0
    for _ in range(64):
        state = (state * 6364136223846793005 + 1442695040888963407) & MASK
        values.add(state)
    return sorted(values)


def scalar_controls(before, after):
    old, current = parse(before), parse(after)
    need(old["name"] == current["name"] == "rankn_i64_bitwise_combine", "complete exact scalar function name")
    words = witness_words()
    counts = list(range(66)) + [127, 255, (1 << 31) - 1, (1 << 32) - 1,
                              (1 << 63) - 1, 1 << 63, MASK - 1, MASK]
    legacy, shifts = 0, 0
    for action in (1, 2, 3):
        for left in words:
            for right in words[::17] + [MASK]:
                expected = oracle(action, left, right)
                need(execute(old, [action, left, right]) == expected
                     and execute(current, [action, left, right]) == expected, "original bitwise action regression")
                legacy += 1
    for action in (4, 5):
        for left in words:
            for right in counts:
                need(execute(current, [action, left, right]) == oracle(action, left, right),
                     "I64 shift independently computed integer value")
                shifts += 1
    return dict(legacy_witnesses=legacy, shift_witnesses=shifts, distinct_input_words=len(words),
                count_witnesses=len(counts), every_valid_count_0_through63=True,
                negative_count_encodings_checked=True, full_u64_input_extrema_checked=True)


def command_observation(program, version, action, reserves=(0, 0, 0), handles=(11, 22)):
    record = {8: version, 16: action, 24: handles[0], 32: handles[1],
              40: reserves[0], 48: reserves[1], 56: reserves[2]}
    observed, error = [], 0

    def call(name, values):
        nonlocal error
        observed.append([name, list(values)])
        if name == "getr":
            need(values[0] == "request" and values[1] in record, "command reads only complete fixed fields")
            return record[values[1]]
        if name == "r43_local_getw_scan3920v1_13":
            need(values == ["owner", 8], "command reads only original node count")
            return 99
        if name == "rankn_lookup":
            need(values[0] == "owner", "lookup owner")
            return {11: 101, 22: 202, 0: 0}[values[1]]
        if name == "rankn_i64_bitwise_tensor":
            need(values == ["owner", 101, 202, action], "exact tensor dispatch arguments")
            return 303
        if name == "rankn_created_result":
            need(values == ["owner", 303, 99], "exact created result arguments")
            return 404
        if name == "rankn_i64_bitwise_emit_response":
            need(values[:3] == ["owner", "output", 128] and values[3:] in ([404, 0], [0, 0]),
                 "exact original response arguments")
            return 512
        if name == "terror":
            need(values == ["owner", 7], "original format error code")
            error = 7
            return 0
        raise ValueError("unexpected SOURCE call: " + name)

    result = execute(program, ["request", "output", "owner", 0, 128, 0], call)
    return dict(result=result, error=error, calls=observed)


def command_controls(before, after):
    old, current = parse(before), parse(after)
    need(old["name"] == current["name"] == "rankn_i64_bitwise_command", "complete exact command function name")
    legacy, newly_admitted = 0, 0
    for version in (0, 1, 2, MASK):
        for action in (0, 1, 2, 3, 4, 5, 6, 1 << 63, MASK):
            for reserves in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
                a = command_observation(old, version, action, reserves)
                b = command_observation(current, version, action, reserves)
                success = version == 1 and 1 <= action <= 5 and reserves == (0, 0, 0)
                dispatched = [row for row in b["calls"] if row[0] == "rankn_i64_bitwise_tensor"]
                need(bool(dispatched) == success, "exact new protocol action admission")
                need(b["error"] == (0 if success else 7), "original format failure code retained")
                if action not in (4, 5) or version != 1:
                    need(a == b, "all original observed command actions unchanged")
                    legacy += 1
                elif success:
                    need(a["error"] == 7 and not any(row[0] == "rankn_lookup" for row in a["calls"]),
                         "complete original refuses the two now-supported actions")
                    newly_admitted += 1
    for action in (1, 2, 3, 4, 5):
        for handles in ((0, 22), (11, 0)):
            row = command_observation(current, 1, action, handles=handles)
            need(not any(x[0] == "rankn_i64_bitwise_tensor" for x in row["calls"]),
                 "missing handle never enters tensor operation")
            if action <= 3:
                need(row == command_observation(old, 1, action, handles=handles),
                     "old missing-handle sequence unchanged")
    return dict(original_trace_pairs=legacy, newly_admitted_actions=newly_admitted,
                invalid_version_action_reserved_cases=144 - 5,
                missing_handle_cases=10, original_format_code=7)


def run_controls(before_combine, after_combine, before_command, after_command):
    scalar = scalar_controls(before_combine, after_combine)
    command = command_controls(before_command, after_command)
    return dict(schema="heptatorch.i64-shift.source-controls.v1",
                status="PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS",
                scalar=scalar, command=command,
                actual_CPython_SOURCE_controls=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, Torch_executed=False,
                native_numeric_qualification=False, full_pytorch_rewrite_complete=False)


def mutation_controls(after_combine, after_command):
    mutants = [
        ("left_count_equal64", "compare.lt(ls_right,left_shift_width)",
         "compare.le(ls_right,left_shift_width)", [4, 1, 64], "HIA checked shift count"),
        ("left_count63_lost", 'left_shift_width:u64 = const() {"value":64}',
         'left_shift_width:u64 = const() {"value":63}', [4, 1, 63], None),
        ("left_wrap_operation", "int.mul.wrap(lb_left,left_power)",
         "int.add.wrap(lb_left,left_power)", [4, 3, 1], None),
        ("negative_sign_mask", "int.sub.wrap(sign_zero,sign_bit)",
         "int.add.wrap(sign_zero,sign_bit)", [5, (-8) & MASK, 1], None),
        ("arithmetic_sign_restore", "bit.xor(shifted_positive_bits,sign_mask)",
         "bit.or(shifted_positive_bits,sign_mask)", [5, (-8) & MASK, 1], None),
        ("right_count_selection", "select(right_count_bounded,rs_right,sign_count)",
         "select(right_count_bounded,sign_count,rs_right)", [5, (-8) & MASK, 1], None),
    ]
    results = []
    text = after_combine.decode("ascii") if isinstance(after_combine, bytes) else after_combine
    for name, before, after, arguments, expected_error in mutants:
        need(text.count(before) == 1, "one targeted scalar mutation")
        program = parse(text.replace(before, after))
        actual, failure = None, None
        try:
            actual = execute(program, arguments)
        except ValueError as exc:
            failure = str(exc)
        if expected_error is None:
            need(failure is None and actual != oracle(*arguments), "specific scalar semantic mutation detected")
        else:
            need(failure == expected_error, "specific checked shift protection mutation detected")
        results.append(name)
    command = after_command.decode("ascii") if isinstance(after_command, bytes) else after_command
    original = 'ac_three:u64 = const() {"value":5}'
    need(command.count(original) == 1, "one exact action ceiling")
    broad = parse(command.replace(original, 'ac_three:u64 = const() {"value":6}'))
    row = command_observation(broad, 1, 6)
    need(row["error"] == 0 and any(x[0] == "rankn_i64_bitwise_tensor" for x in row["calls"]),
         "action6 mutation violates exact protocol ceiling")
    results.append("action6_ceiling_broadening")
    narrow = parse(command.replace(original, 'ac_three:u64 = const() {"value":4}'))
    row = command_observation(narrow, 1, 5)
    need(row["error"] == 7 and not any(x[0] == "rankn_i64_bitwise_tensor" for x in row["calls"]),
         "action5 mutation loses new right-shift admission")
    results.append("action5_admission_removed")
    return results


def verify_shift_functions(original_functions, final_functions):
    names = ("rankn_i64_bitwise_combine", "rankn_i64_bitwise_command")
    before_hashes = ("9587025fa6c7855df319628c8bf827de986bcb874eefe192701aeb5fe23248f0",
                     "584e7ea6e81f403d7882fe451df3a3cc088c0a23f210062037e062164cc8efb0")
    after_hashes = ("4eca1d0ef5f9f6088671b30cd86ec036a4eb6bbb85104e028bfc292087c4188f",
                    "cfde439a55e5b10dfaf450f8822626f64dd6de60190123bbd08634f55f326447")
    need(len(original_functions) == 4211, "complete original current4211 function map")
    for name, old_hash, new_hash in zip(names, before_hashes, after_hashes):
        need(name in original_functions and name in final_functions, "both complete shift targets present")
        need(hashlib.sha256(original_functions[name]).hexdigest() == old_hash
             and hashlib.sha256(final_functions[name]).hexdigest() == new_hash,
             "whole original and final shift function identities")
    report = run_controls(original_functions[names[0]], final_functions[names[0]],
                          original_functions[names[1]], final_functions[names[1]])
    need(report["scalar"] == dict(legacy_witnesses=7761, shift_witnesses=29452,
             distinct_input_words=199, count_witnesses=74, every_valid_count_0_through63=True,
             negative_count_encodings_checked=True, full_u64_input_extrema_checked=True),
         "complete finite scalar control roster")
    need(report["command"]["original_trace_pairs"] == 136
         and report["command"]["newly_admitted_actions"] == 2, "complete finite command roster")
    report["semantic_mutation_controls"] = mutation_controls(final_functions[names[0]], final_functions[names[1]])
    need(len(report["semantic_mutation_controls"]) == 8, "all eight distinct semantic mutation controls")
    report["complete_fixed_functions_checked"] = list(names)
    report["source_inputs_are_complete_final_composed_functions"] = True
    return report
