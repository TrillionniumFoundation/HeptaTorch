#!/usr/bin/env python3
"""Execute exact3393 composition and whole-runtime source partition."""
import argparse
import base64
import hashlib
import json
import os
import re
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types
import zlib

CONFIG = json.loads(r'''{"namespace":"tools/current_runtime/current_f32_opcode69_partition3393_v1","component":"tools/current_runtime/current_f32_opcode69_view3393_v1","parent":{"bytes":11120421,"sha256":"6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f"},"candidate":{"bytes":11123221,"sha256":"d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"},"parent_parts":[{"path":"reports/rankn_graph147_query_v1/source-v1/aggregate.part-0.hepta","bytes":2778736,"sha256":"a2f17390abc5f3cec9d1c034e93f6a10095fa60ef35c812ac124e230854fb7c9"},{"path":"reports/rankn_graph147_query_v1/source-v1/aggregate.part-1.hepta","bytes":2778763,"sha256":"334b0ceada829b1f6a07ced7230b7f9911756e7402a4e893233cddbe0882705f"},{"path":"reports/rankn_graph147_query_v1/source-v1/aggregate.part-2.hepta","bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"path":"reports/rankn_graph147_query_v1/source-v1/aggregate.part-3.hepta","bytes":2784186,"sha256":"a922c17ccb79a02efcd07e5d90fdcb320121e8ff178dd7ca8ef7cbeb78665e47"}],"candidate_parts":[{"path":"reports/current_f32_opcode69_view_source_v1/current3393-source-v1/aggregate.part-0.hepta","bytes":2778744,"sha256":"bedb36d402953945c470f9890fbd67678adff94a804049f8b82e4ef889caaf99"},{"path":"reports/current_f32_opcode69_view_source_v1/current3393-source-v1/aggregate.part-1.hepta","bytes":2778763,"sha256":"334b0ceada829b1f6a07ced7230b7f9911756e7402a4e893233cddbe0882705f"},{"path":"reports/current_f32_opcode69_view_source_v1/current3393-source-v1/aggregate.part-2.hepta","bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"path":"reports/current_f32_opcode69_view_source_v1/current3393-source-v1/aggregate.part-3.hepta","bytes":2786978,"sha256":"1a8275bdc3d0386935b0e974add74097156771a8d2c656e5005399687b9fea23"}],"new_component_files":[{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/partition_portable.py","bytes":7662,"sha256":"5851138f41553803746ce156beed2d7bc8eb5e521d8845ceedf66f16d8f884d2"},{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/build_portable.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/original_partition_portable.py","bytes":6372,"sha256":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/complete-plan.json","bytes":1821438,"sha256":"2919262a3c8c847033cf3975827e724b26677f2d56025a372e8fbdb49b88c67a"},{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/partition-derivation.json","bytes":19989,"sha256":"89e1d906e482874aabbb6d722c258a1c37128aa2de767f167725278b96c88d26"},{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/plan.js","bytes":9514,"sha256":"b6daece36a401fa8555d911c6920b75788ecfce899067662eeab9cbdfa43224e"}],"existing_inputs":[{"path":"tools/current_runtime/current_f32_opcode69_view3393_v1/compose.py","bytes":6367,"sha256":"9b9d92e0a3fc8a9db0724398dc8140370551c3d51750a9fc98e1bf55ccfd5a3b"},{"path":"tools/current_runtime/current_f32_opcode69_view3393_v1/helper.hepta","bytes":2792,"sha256":"198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb"},{"path":"tools/current_runtime/current_f32_opcode69_view3393_v1/rng_command.hepta","bytes":25166,"sha256":"803cfad98a90d3b20e00896006bf14db8ce7065588a00d138fea448fb9c1fcc1"},{"path":"tools/current_runtime/source/units/rng03.hepta","bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"path":"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta","bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py","bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}],"original_limits":{"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096},"original_old_units":65,"expected_new_units":62,"prefix":"owner69_3393_v1","profile":"current3393-owner69-complete-public-v1","strict_affected":{"owner69_f32_strided_view":{"bytes":2792,"sha256":"198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb","blocks":9,"edges":14,"assignments":31,"terminators":9,"instructions":40,"calls":10,"maximum_block_arguments":5,"effects":["read","write","trap"]}},"exact_call_bridge":{"caller":"rng_command","original_callee":"rng_strided_view","derived_callee":"owner69_f32_strided_view","complete_call_ABI":{"arguments":["readbuf","mutbuf","u64","u64","u64"],"returns":["u64"],"effects":["read","write","trap"]},"original_caller":{"bytes":25158,"sha256":"d99d606eadf6472643f49968319131dd488d9a687493033bfea5f6e6b78bfdaa"},"derived_caller":{"bytes":25166,"sha256":"803cfad98a90d3b20e00896006bf14db8ce7065588a00d138fea448fb9c1fcc1"},"unchanged_original_constructor":{"bytes":1188,"sha256":"f27d65b391f8d0ca431a32d48e329fcf037c7e7aba01ea0f4c4677eee9798b67"},"whole_original_command_around_call_unchanged":true,"whole_original_constructor_unchanged":true}}''')

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "whole byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(st):
    return {name: getattr(st, name) for name in FIELDS}


def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link whole file: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(physical(opened) == physical(before), "opened input identity")
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(physical(before) == physical(opened) == physical(closed) == physical(after)
         and len(raw) == before.st_size, "whole input stable during read")
    if expected is not None:
        need(pin(raw) == expected, "whole fixed input pin: " + str(path))
    return raw, physical(after)


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(whole(path)[0] == raw, "whole newly written file readback")
    return pin(raw)



def invoke(argv, evidence):
    evidence.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", *map(str, argv)]
    timed_out = False
    try:
        result = subprocess.run(argv, cwd=evidence, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600,
            env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "TZ": "UTC"}, check=False)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr = None, exc.stdout or b"", exc.stderr or b""
        timed_out = True
    record = dict(argv=argv, cwd=str(evidence), started=True, exit_code=code,
        timed_out=timed_out, stdout_EOF=not timed_out, stderr_EOF=not timed_out,
        timeout_seconds=600, complete_stdout=write(evidence / "stdout.bin", stdout),
        complete_stderr=write(evidence / "stderr.bin", stderr))
    write(evidence / "process.json", encode(record))
    return record, stdout, stderr


def original_module(root, relative, inputs):
    value = types.ModuleType("current3393_" + relative.replace("/", "_").replace(".", "_").replace("-", "_"))
    value.__file__ = str(root / relative)
    exec(compile(inputs[relative], value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def check_inverse(inputs, ns, derivation):
    old = inputs[ns + "/original_partition_portable.py"]
    new = inputs[ns + "/partition_portable.py"]
    need(pin(old) == derivation["original"] and pin(new) == derivation["current"]
         and old.decode("ascii") == derivation["complete_original_source"]
         and new.decode("ascii") == derivation["complete_derived_source"], "entire partitioner sources")
    e = derivation["edit"]
    before, after, at = e["before"].encode("ascii"), e["after"].encode("ascii"), e["at"]
    need(old.count(before) == new.count(after) == 1 and old[at:at + len(before)] == before
         and new[at:at + len(after)] == after, "unique whole partitioning block")
    need(old.replace(before, after, 1) == new == old[:at] + after + old[at + len(before):],
         "whole global and coordinate forward")
    need(new.replace(after, before, 1) == old == new[:at] + before + new[at + len(after):],
         "whole global and coordinate inverse")
    return dict(original=pin(old), current=pin(new), one_grouping_block_changed=True,
                whole_global_and_coordinate_forwards=True, whole_global_and_coordinate_inverses=True)


identity = pin
ADDED = "owner69_f32_strided_view"
HEADER = re.compile(r"^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n")


def parameters(text):
    result = []
    if text:
        for item in text.split(","):
            match = re.fullmatch(r"([A-Za-z_]\w*):([A-Za-z_]\w*)", item)
            need(match is not None, "whole typed parameter")
            result.append((match[1], match[2]))
    return result


def typed_affected(all_functions, selected):
    signatures = {}
    for name, raw in all_functions.items():
        match = HEADER.match(raw.decode("ascii"))
        need(match is not None and match[1] == name, "whole actual HIA header")
        signatures[name] = (parameters(match[2]), match[3].split(",") if match[3] else [],
                            match[4].split(",") if match[4] else [], match[5])
    report = {}
    for name in selected:
        raw = all_functions[name]
        args, returns, effects, entry = signatures[name]
        blocks, defined, current = {}, set(), None
        instructions, assignments, calls, edges = 0, 0, 0, 0
        for line in raw.decode("ascii").splitlines()[1:]:
            if line == "end":
                continue
            match = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
            if match:
                need(match[1] not in blocks, "unique block")
                block_args = parameters(match[2])
                need(len(block_args) <= 16, "original complete block argument bound")
                for variable, _ in block_args:
                    need(variable not in defined, "unique complete SSA parameter")
                    defined.add(variable)
                current = {"args": block_args, "lines": [], "targets": []}
                blocks[match[1]] = current
            else:
                need(current is not None and line.startswith("  "), "whole instruction line")
                current["lines"].append(line)
        need(entry in blocks and [t for _, t in blocks[entry]["args"]] == [t for _, t in args],
             "complete entry argument types")
        for label, block in blocks.items():
            env = dict(block["args"])
            def value_type(variable):
                need(variable in env, "defined local value: " + name + "." + label + "." + variable)
                return env[variable]
            def target(target_name, encoded):
                nonlocal edges
                need(target_name in blocks, "existing target")
                values = encoded.split(",") if encoded else []
                need([value_type(v) for v in values] == [t for _, t in blocks[target_name]["args"]],
                     "exact branch/jump argument types")
                block["targets"].append(target_name)
                edges += 1
            ended = False
            for line in block["lines"]:
                need(not ended, "no instruction after terminator")
                instructions += 1
                m = re.fullmatch(r"  (\w+):(\w+) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
                if m:
                    variable, out, op, encoded, attrs = m.groups()
                    values = encoded.split(",") if encoded else []
                    operand_types = [value_type(v) for v in values]
                    need(variable not in defined, "unique complete SSA assignment")
                    defined.add(variable)
                    assignments += 1
                    if op == "const":
                        c = re.fullmatch(r'\{"value":([0-9]+)\}', attrs or "")
                        need(not values and re.fullmatch(r"u(?:8|16|32|64)", out) and c,
                             "exact unsigned constant")
                        need(int(c[1]) < 1 << int(out[1:]), "constant inside exact type")
                    elif op == "call":
                        c = re.fullmatch(r'\{"function":"(\w+)"\}', attrs or "")
                        need(c and c[1] in signatures, "complete local callee")
                        callee_args, callee_returns, callee_effects, _ = signatures[c[1]]
                        need(operand_types == [t for _, t in callee_args] and [out] == callee_returns,
                             "exact callee argument/result types")
                        need(set(callee_effects) <= set(effects), "complete effect subset")
                        calls += 1
                    else:
                        need(attrs is None, "no unrecognized attributes")
                        if op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
                            need(len(operand_types) == 2 and operand_types[0] == operand_types[1]
                                 and re.fullmatch(r"u(?:8|16|32|64)", operand_types[0]) and out == "bool",
                                 "exact comparison types")
                        elif op in ("bool.and", "bool.or"):
                            need(operand_types == ["bool", "bool"] and out == "bool", "exact Boolean types")
                        elif op == "select":
                            need(len(operand_types) == 3 and operand_types[0] == "bool"
                                 and operand_types[1] == operand_types[2] == out, "exact select types")
                        elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
                            need(operand_types == [out, out] and re.fullmatch(r"u(?:8|16|32|64)", out),
                                 "exact integer types")
                        else:
                            raise ValueError("unrecognized affected opcode " + op)
                    env[variable] = out
                    continue
                m = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line)
                if m:
                    target(m[1], m[2])
                    ended = True
                    continue
                m = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
                if m:
                    need(value_type(m[1]) == "bool", "exact branch condition")
                    target(m[2], m[3])
                    target(m[4], m[5])
                    ended = True
                    continue
                m = re.fullmatch(r"  ret\(([^)]*)\)", line)
                if m:
                    actual_returns = [value_type(v) for v in m[1].split(",")] if m[1] else []
                    need(actual_returns == returns, "exact return types")
                    ended = True
                    continue
                raise ValueError("unrecognized whole instruction: " + line)
            need(ended, "all blocks terminated")
        seen, pending = set(), [entry]
        while pending:
            label = pending.pop()
            if label not in seen:
                seen.add(label)
                pending.extend(blocks[label]["targets"])
        need(seen == set(blocks), "all affected blocks reachable")
        report[name] = {**identity(raw), "blocks": len(blocks), "edges": edges, "assignments": assignments,
                        "terminators": len(blocks), "instructions": instructions, "calls": calls,
                        "maximum_block_arguments": max(len(b["args"]) for b in blocks.values()),
                        "effects": effects}
    return report


def exact_call_bridge(old, current, ledger):
    row, = ledger["replacements"]
    before = b'  v710:u64 = call(v693,v695,v701,v702,v699) {"function":"rng_strided_view"}\n'
    after = b'  v710:u64 = call(v693,v695,v701,v702,v699) {"function":"owner69_f32_strided_view"}\n'
    need(row["name"] == "rng_command" and old["rng_command"].count(before) == 1
         and current["rng_command"].count(after) == 1
         and old["rng_command"].replace(before, after, 1) == current["rng_command"]
         and current["rng_command"].replace(after, before, 1) == old["rng_command"],
         "entire original command changed only at the original opcode69 call")
    original = HEADER.match(old["rng_strided_view"].decode("ascii"))
    derived = HEADER.match(current[ADDED].decode("ascii"))
    def abi(match):
        need(match is not None, "complete exact callee header")
        return {"arguments": [t for _, t in parameters(match[2])],
                "returns": match[3].split(",") if match[3] else [],
                "effects": match[4].split(",") if match[4] else []}
    expected = {"arguments": ["readbuf", "mutbuf", "u64", "u64", "u64"],
                "returns": ["u64"], "effects": ["read", "write", "trap"]}
    need(abi(original) == abi(derived) == expected
         and current["rng_strided_view"] == old["rng_strided_view"],
         "same complete call ABI and unchanged original constructor body")
    return {"caller": "rng_command", "original_callee": "rng_strided_view",
            "derived_callee": ADDED, "complete_call_ABI": expected,
            "original_caller": identity(old["rng_command"]),
            "derived_caller": identity(current["rng_command"]),
            "unchanged_original_constructor": identity(old["rng_strided_view"]),
            "whole_original_command_around_call_unchanged": True,
            "whole_original_constructor_unchanged": True}




def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython3.12 -I -S -B with assertions required")
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    ns = CONFIG["namespace"]
    rows = CONFIG["parent_parts"] + CONFIG["candidate_parts"] + CONFIG["new_component_files"] + CONFIG["existing_inputs"]
    need(len(rows) == len({r["path"] for r in rows}) == 22, "exact22 fixed inputs")
    inputs, before = {}, {}
    for row in rows:
        path = root / row["path"]
        need(path.resolve(strict=True) == path and path.is_relative_to(root), "canonical whole input")
        raw, facts = whole(path, dict(bytes=row["bytes"], sha256=row["sha256"]))
        inputs[row["path"]], before[row["path"]] = raw, facts
        if row["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    own_raw, own_before = whole(Path(__file__).resolve(strict=True))
    write(output / "complete-input-identities.json", encode({
        name: dict(identity=pin(raw), physical={k: str(v) for k, v in before[name].items()})
        for name, raw in inputs.items()}))
    parent = b"".join(inputs[r["path"]] for r in CONFIG["parent_parts"])
    expected = b"".join(inputs[r["path"]] for r in CONFIG["candidate_parts"])
    need(pin(parent) == CONFIG["parent"] and pin(expected) == CONFIG["candidate"], "both whole published sources")
    plan = document(inputs[ns + "/complete-plan.json"])
    inverse = check_inverse(inputs, ns, document(inputs[ns + "/partition-derivation.json"]))
    need(plan["source"] == CONFIG["candidate"] and plan["complete_function_count"] == 3393
         and plan["units_planned"] == 62 and plan["original_contiguous_grouping"]["units"] == 65, "exact source plan")
    runtime, composition_path = output / "composed.hepta", output / "literal-composition.json"
    composed_process, _, stderr = invoke([root / CONFIG["component"] / "compose.py", "--root", root,
        "--output", runtime, "--report", composition_path], output / "process-compose")
    need(composed_process["exit_code"] == 0 and not composed_process["timed_out"] and not stderr,
         "actual production composer")
    composed = whole(runtime, CONFIG["candidate"])[0]
    need(composed == expected, "all actual output bytes equal published parts")
    composition = document(whole(composition_path)[0])
    need(composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and composition["parent"] == CONFIG["parent"] and composition["candidate"] == CONFIG["candidate"]
         and composition["functions"] == 3393 and composition["original_functions"] == 3392
         and composition["changed"] == ["rng_command"] and composition["added"] == ["owner69_f32_strided_view"]
         and composition["whole_global_and_coordinate_inverses"] is True and composition["all_inputs_unchanged"] is True,
         "actual composition proof")
    builder = original_module(root, ns + "/build_portable.py", inputs)
    basis = "tools/current_runtime/rankn_f32_retain3379_v1/"
    structure = original_module(root, basis + "basis-source-checker.py", inputs)
    calls = original_module(root, basis + "basis-call-checker.py", inputs)
    slots = original_module(root, basis + "basis-ssa-slot-checker.py", inputs)
    need(builder.LIMITS == CONFIG["original_limits"] and slots.LIMIT == 2047, "original full budgets")
    old_parse, current_parse = builder.parse_source(parent), builder.parse_source(composed)
    old, current = old_parse["definitions"], current_parse["definitions"]
    need(len(old) == 3392 and len(current) == 3393
         and [n for n in old if old[n] != current[n]] == ["rng_command"]
         and set(current) - set(old) == {"owner69_f32_strided_view"}, "all3391 unchanged original bodies")
    need(all(old_parse["signatures"][n] == current_parse["signatures"][n] for n in old), "all original ABIs")
    high = {}
    for name, raw in current.items():
        structure.check_function(name, raw)
        high[name] = slots.highest_slot(raw)
        need(high[name] <= 2047, "original per-function SSA slot bound")
    external = calls.check_calls({n: raw.decode("ascii") for n, raw in old.items()},
                                 {n: raw.decode("ascii") for n, raw in current.items()})
    strict = typed_affected(current, (ADDED,))
    need(strict == CONFIG["strict_affected"], "complete actual bridge typed CFG SSA and effect gate")
    bridge = exact_call_bridge(old, current, {"replacements": [{"name": "rng_command"}]})
    need(bridge == CONFIG["exact_call_bridge"], "complete actual unchanged caller context and callee ABI")
    source_gate = dict(functions=3393, unchanged_original_bodies=3391, changed=["rng_command"],
        added=["owner69_f32_strided_view"], all_original_ABIs_unchanged=True,
        all_original_block_and_SSA_checks=True, maximum_highest_ssa_slot=max(high.values()),
        ssa_slot_limit=2047, complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external,
        strict_affected=strict, exact_call_bridge=bridge)
    write(output / "original-source-gates.json", encode(source_gate))

    shared = ["--runtime", runtime, "--rng", root / "tools/current_runtime/source/units/rng03.hepta",
        "--owners", root / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
        "--name", CONFIG["profile"], "--prefix", CONFIG["prefix"]]
    old_output = output / "original65"
    old_process, _, old_stderr = invoke([root / ns / "original_partition_portable.py", *shared,
        "--output", old_output], output / "process-original65")
    need(old_process["exit_code"] not in (None, 0) and not old_process["timed_out"]
         and old_stderr.endswith(b"ValueError: invalid unit count\n")
         and not (old_output / "partition.json").exists(), "original65 refused by unchanged64-object gate")
    old_manifest = document(whole(old_output / "manifest.json")[0])
    need(len(old_manifest["units"]) == 65 and old_manifest["runtime"] == plan["manifest"]["runtime"],
         "all65 original units emitted before original refusal")
    old_receipts = []
    for entry, wanted in zip(old_manifest["units"], plan["original_contiguous_grouping"]["complete_unit_identities"]):
        need(entry["name"] == wanted["name"] and entry["path"] == "units/" + wanted["name"] + ".hepta"
             and entry["sha256"] == wanted["sha256"], "all original unit manifest records")
        raw = whole(old_output / entry["path"], dict(bytes=wanted["bytes"], sha256=wanted["sha256"]))[0]
        old_receipts.append(dict(name=entry["name"], identity=pin(raw)))
    packed = output / "packed62"
    packed_process, _, packed_stderr = invoke([root / ns / "partition_portable.py", *shared,
        "--output", packed], output / "process-packed62")
    need(packed_process["exit_code"] == 0 and not packed_process["timed_out"] and not packed_stderr,
         "actual packed Python partition and complete source gates")
    manifest_raw = whole(packed / "manifest.json", plan["manifest_identity"])[0]
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and document(manifest_raw) == plan["manifest"],
         "entire actual manifest equals independent complete plan")
    unit_receipts = []
    for wanted in plan["unit_roster"]:
        raw = whole(packed / wanted["path"], wanted["source"])[0]
        parsed = builder.parse_source(raw, unit=True)
        imports = {n: [[v.decode("ascii") for v in part] for part in signature]
                   for n, signature in parsed["imports"].items()}
        actual = dict(name=wanted["name"], path=wanted["path"], source=pin(raw),
            functions=parsed["functions"], signatures=len(parsed["signatures"]), blocks=parsed["blocks"],
            instructions=parsed["instructions"], exports=parsed["exports"], imports=imports,
            complete_defined_function_order=list(parsed["definitions"]))
        need(actual == wanted, "every whole unit, complete ABI and original function order")
        unit_receipts.append(dict(name=wanted["name"], source=pin(raw),
                                  functions=parsed["functions"], signatures=len(parsed["signatures"])))
    partition = document(whole(packed / "partition.json")[0])
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["source_sha256"] == CONFIG["candidate"]["sha256"]
         and partition["functions"] == 3393 and partition["units_planned"] == 62
         and partition["complete_core_bodies_matched"] == 3393 and partition["global_exports"] == 3404
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "actual whole-body/import/provider/module-DAG original source predicates")
    checked = output / "independent-source-check"
    check_process, _, check_stderr = invoke([root / ns / "build_portable.py",
        "--manifest", packed / "manifest.json", "--source-root", packed, "--check-only",
        "--output", checked], output / "process-independent-source-check")
    need(check_process["exit_code"] == 0 and not check_process["timed_out"] and not check_stderr,
         "independent unchanged builder check-only entrypoint")
    checked_report = document(whole(checked / "build.json")[0])
    need(checked_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and checked_report["functions"] == 3393 and checked_report["units_planned"] == 62
         and checked_report["complete_core_bodies_matched"] == 3393 and checked_report["global_exports"] == 3404
         and checked_report["module_dependencies"] == plan["module_dependencies"]
         and checked_report["limits"] == CONFIG["original_limits"]
         and checked_report["processes"] == [] and checked_report["units"] == []
         and checked_report["all_inputs_unchanged"] is True
         and checked_report["result_executable_executed"] is False and checked_report["torch_executed"] is False,
         "complete independent source check without native children")
    need(len(old_receipts) == 65 and len(unit_receipts) == 62
         and sum(r["functions"] for r in unit_receipts) == 3421, "all original and new units")
    for relative, raw in inputs.items():
        actual, facts = whole(root / relative, pin(raw))
        need(actual == raw and facts == before[relative], "every original input unchanged")
    own_after, own_facts = whole(Path(__file__).resolve(strict=True))
    need(own_after == own_raw and own_facts == own_before and whole(runtime)[0] == expected,
         "complete check runner and composed runtime unchanged")
    result = dict(schema="heptatorch.current3393.original-python-composition-and-partition.v1",
        status="PASS_ACTUAL_PYTHON3393_COMPOSITION_AND62_UNIT_SOURCE_PARTITION",
        source=pin(composed), parent=pin(parent), source_functions=3393,
        original_whole_grouping_inverse=inverse, complete_actual_composition=composition,
        complete_original_source_gates=source_gate, production_composer_process=composed_process,
        original65_refusal=dict(process=old_process, expected_error="ValueError: invalid unit count",
                               complete_emitted_units=old_receipts, original_object_limit=64),
        actual62_partition=dict(process=packed_process, complete_original_report=partition,
                                manifest=pin(manifest_raw), complete_units=unit_receipts),
        independent_source_check=dict(process=check_process, complete_original_report=checked_report),
        complete_fixed_inputs=22, all_complete_inputs_unchanged=True, original_Python_executed=True,
        all3393_original_block_SSA_and_call_gates_executed=True, original_object_limit=64,
        total_native_defined_functions=3421, global_exports=3404, compiler_executed=False,
        linker_executed=False, native_executed=False, Torch_executed=False,
        native_or_numerical_qualification=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    write(output / "result.json", encode(result))
    print(json.dumps(dict(status=result["status"], source=result["source"],
                          units=62, original65_refused=True, native_executed=False), sort_keys=True), flush=True)


def emit_complete_reports(output):
    names = ["result.json", "failure.json", "literal-composition.json", "original-source-gates.json",
             "complete-input-identities.json", "original65/manifest.json", "packed62/manifest.json",
             "packed62/partition.json", "independent-source-check/build.json"]
    for phase in ["compose", "original65", "packed62", "independent-source-check"]:
        names.extend("process-" + phase + "/" + name for name in ["process.json", "stdout.bin", "stderr.bin"])
    rows, total = [], 0
    for name in names:
        path = output / name
        if not path.exists():
            continue
        raw = whole(path)[0]
        need(len(raw) <= 1048576, "bounded whole source proof")
        compressed = zlib.compress(raw, 9)
        need(zlib.decompress(compressed) == raw, "whole compressed report roundtrip")
        encoded = base64.b64encode(compressed).decode("ascii")
        count = (len(encoded) + 16383) // 16384
        total += len(encoded)
        need(total <= 4194304, "complete inline proof bound")
        for index in range(count):
            chunk = encoded[index * 16384:(index + 1) * 16384]
            print(json.dumps(dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",
                original_member="current3393-source/" + name, role="current3393-complete-source-proof",
                complete_identity=pin(raw), compressed_identity=pin(compressed), encoding="base64-zlib",
                chunk_index=index, chunk_count=count, text_offset=index * 16384,
                chunk_text_sha256=hashlib.sha256(chunk.encode("ascii")).hexdigest(),
                complete_zlib_EOF_and_byte_roundtrip=True, encoded=chunk), sort_keys=True), flush=True)
        rows.append(dict(path=name, identity=pin(raw), compressed_identity=pin(compressed),
                         chunks=count, encoded_characters=len(encoded)))
    print(json.dumps(dict(status="COMPLETE_CURRENT3393_SOURCE_PROOF_EXPORT", streams=rows,
        complete_encoded_characters=total, native_executed=False, Torch_executed=False,
        public_qualification="HOLD"), sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except BaseException:
        if args.output.is_dir() and not (args.output / "failure.json").exists():
            write(args.output / "failure.json", encode(dict(status="FAIL", traceback=traceback.format_exc(),
                native_executed=False, Torch_executed=False, public_qualification="HOLD")))
        raise
    finally:
        if args.output.is_dir():
            emit_complete_reports(args.output)


if __name__ == "__main__":
    main()
