"""Compose exact3394 F32 leaf no_grad fill admission from fixed whole3393 source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = {"bytes":11123221,"sha256":"d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"}
CANDIDATE = {"bytes":11128797,"sha256":"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"}
HELPER = {"bytes":5576,"sha256":"107a66f68d61d8515142d7fd504269f2cedfa8f54f7f1eeea1c2fc9c7725cd75"}
WRAPPERS = {"bytes":1394,"sha256":"fdc923049848a2a8e3cbd4244861a4d56a2a41de44fe401ee696d3d7a6cb3e14"}
CONTRACT_PIN = {"bytes":8305,"sha256":"d600831c5d667d7be885d696d43875a8108ae235e66c22eeffa29419181632da"}
CHANGED = ["ranknf64prefix_previous_u1524_rankn_fill_lookup","ranknf64prefix_previous_u1524_rankn_fill_admit"]
ADDED = "ranknf32fill3394_candidate"
DEPENDENCIES = json.loads(r'''[{"path":"tools/current_runtime/current_f32_opcode69_partition3393_v1/build_portable.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py","bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}]''')
ORIGINAL_LIMITS = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return tuple(getattr(info, field) for field in FIELDS)


def receive(path, expected):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "canonical ordinary complete source required: " + str(path))
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == physical(before), "same opened source")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.lstat())
         and len(raw) == before.st_size and identity(raw) == expected,
         "unchanged whole source and fixed identity: " + str(path))
    need(path.read_bytes() == raw and physical(path.lstat()) == physical(before),
         "complete independent source reread")
    return raw, physical(before)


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
                            need(operand_types == ["bool", "u64", "u64"] and out == "u64",
                                 "exact u64 select types")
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


def original_module(relative, inputs):
    module = types.ModuleType("current3394_" + relative.replace("/", "_").replace(".", "_").replace("-", "_"))
    module.__file__ = str(ROOT / relative)
    exec(compile(inputs[relative], module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def select_controls(current):
    helper = current[ADDED]
    controls = []
    mutations = (
        ("condition-u64", b"select(v34,v35,v36)", b"select(v35,v35,v36)"),
        ("else-bool", b"select(v34,v35,v36)", b"select(v34,v35,v34)"),
        ("then-bool", b"select(v34,v35,v36)", b"select(v34,v34,v36)"),
        ("result-bool", b"v37:u64 = select(v34,v35,v36)", b"v37:bool = select(v34,v35,v36)"),
        ("unknown-attribute", b"select(v34,v35,v36)", b'select(v34,v35,v36) {"unexpected":0}'),
    )
    for name, before, after in mutations:
        need(helper.count(before) == 1, "single complete select mutation")
        mutant = helper.replace(before, after, 1)
        error = None
        try:
            typed_affected({**current, ADDED: mutant}, (ADDED,))
        except ValueError as exc:
            error = str(exc)
        expected = "no unrecognized attributes" if name == "unknown-attribute" else "exact u64 select types"
        need(error == expected, "malformed select rejected by its exact gate")
        controls.append(dict(name=name, rejected=True, error=error, identity=identity(mutant)))
    fixtures = {}
    for kind in ("u64", "u8", "u16", "u32", "usize"):
        name = "select_" + kind
        source = (
            "fn %s(flag:bool,lhs:%s,rhs:%s) -> (%s) effects(read,write,trap) entry(start)\n"
            "block start(flag:bool,lhs:%s,rhs:%s)\n"
            "  result:%s = select(flag,lhs,rhs)\n"
            "  ret(result)\nend\n"
        ) % (name, kind, kind, kind, kind, kind, kind)
        raw = source.encode("ascii")
        fixtures[kind] = source
        error = None
        accepted = None
        try:
            accepted = typed_affected({name: raw}, (name,))
        except ValueError as exc:
            error = str(exc)
        if kind == "u64":
            need(error is None and accepted is not None, "standalone u64 select accepted")
        else:
            need(error == "exact u64 select types", "other consistent select type rejected")
        controls.append(dict(name=name, accepted=kind == "u64", error=error, identity=identity(raw)))
    return dict(positive_select_fixture=1, rejected_controls=9,
                complete_fixture_sources=fixtures, controls=controls)


def compose(parent_path):
    physical_inputs = {}
    inputs = {}

    def keep(path, expected):
        raw, facts = receive(path, expected)
        physical_inputs[str(path)] = (raw, facts, expected)
        return raw

    parent = keep(Path(parent_path).absolute(), PARENT)
    helper = keep(HERE / "candidate.hepta", HELPER)
    wrappers = keep(HERE / "wrappers.hepta", WRAPPERS)
    manifest = json.loads(keep(HERE / "contract.json", CONTRACT_PIN).decode("utf-8"))
    need(manifest["parent"] == PARENT and manifest["candidate"] == CANDIDATE
         and manifest["strict_select_type"] == "u64", "entire fixed component contract")
    for row in DEPENDENCIES:
        inputs[row["path"]] = keep(ROOT / row["path"],
                                  dict(bytes=row["bytes"], sha256=row["sha256"]))
    builder = original_module(DEPENDENCIES[0]["path"], inputs)
    structure = original_module(DEPENDENCIES[1]["path"], inputs)
    calls = original_module(DEPENDENCIES[2]["path"], inputs)
    slots = original_module(DEPENDENCIES[3]["path"], inputs)
    need(builder.LIMITS == ORIGINAL_LIMITS and slots.LIMIT == 2047,
         "all original compiler and SSA budgets")
    old_parse = builder.parse_source(parent)
    old = old_parse["definitions"]
    need(len(old) == 3393 and ADDED not in old, "entire unique3393 parent")
    component_source = parent.split(b"\n", 1)[0] + b"\n" + wrappers + helper
    component = builder.parse_source(component_source)["definitions"]
    need(list(component) == list(CHANGED) + [ADDED], "exact two wrappers and one helper")
    need(component[ADDED] == helper, "entire helper body")
    source = parent
    stages = []
    before_call = b'{"function":"f64ranknfill3219_candidate"}'
    after_call = b'{"function":"ranknf32fill3394_candidate"}'
    for name in CHANGED:
        original, replacement = old[name], component[name]
        need(identity(original) == manifest["original_wrapper_identities"][name]
             and identity(replacement) == manifest["current_wrapper_identities"][name],
             "both complete wrapper body identities")
        need(original.count(before_call) == replacement.count(after_call) == 1
             and original.replace(before_call, after_call, 1) == replacement
             and replacement.replace(after_call, before_call, 1) == original,
             "only the single original candidate call changes")
        need(source.count(original) == 1, "unique entire original wrapper")
        offset = source.index(original)
        before = source
        source = source.replace(original, replacement, 1)
        need(source[:offset] + original + source[offset + len(replacement):] == before,
             "whole wrapper coordinate inverse")
        stages.append(dict(name=name, offset=offset, before=original, after=replacement,
                           original=identity(before), derived=identity(source)))
    stages.append(dict(name=ADDED, offset=len(source), before=b"", after=helper,
                       original=identity(source), derived=identity(source + helper)))
    candidate = source + helper
    need(identity(candidate) == CANDIDATE, "entire exact3394 candidate")
    coordinate = candidate
    for stage in reversed(stages):
        at, before, after = stage["offset"], stage["before"], stage["after"]
        need(coordinate[at:at + len(after)] == after, "exact coordinate suffix/body")
        coordinate = coordinate[:at] + before + coordinate[at + len(after):]
        need(identity(coordinate) == stage["original"], "whole inverse stage identity")
    need(coordinate == parent, "entire coordinate parent restored")
    global_inverse = candidate[:-len(helper)]
    for name in reversed(CHANGED):
        need(global_inverse.count(component[name]) == 1, "unique inverse wrapper")
        global_inverse = global_inverse.replace(component[name], old[name], 1)
    need(global_inverse == parent, "entire global parent restored")
    census = helper
    for stage in reversed(manifest["helper_derivation"]):
        before, after = stage["before"].encode("ascii"), stage["after"].encode("ascii")
        at = stage["offset"]
        need(identity(census) == stage["derived"] and census.count(after) == 1
             and census[at:at + len(after)] == after, "whole helper inverse input")
        restored = census[:at] + before + census[at + len(after):]
        need(restored == census.replace(after, before, 1)
             and identity(restored) == stage["original"], "whole helper double inverse")
        census = restored
    need(census == old["stridedchain2414_incoming_valid"]
         and identity(census) == manifest["original_census_identity"],
         "entire unchanged original census donor restored")
    current_parse = builder.parse_source(candidate)
    current = current_parse["definitions"]
    need(len(current) == 3394 and list(current) == list(old) + [ADDED],
         "all complete function names and order")
    unchanged = {}
    for name, body in old.items():
        need(old_parse["signatures"][name] == current_parse["signatures"][name],
             "all complete original function ABIs")
        if name not in CHANGED:
            need(body == current[name], "complete unchanged original body: " + name)
            unchanged[name] = identity(body)
    need(len(unchanged) == 3391, "all3391 other original functions")
    high = {}
    for name, body in current.items():
        structure.check_function(name, body)
        high[name] = slots.highest_slot(body)
        need(high[name] <= 2047, "original SSA slot ceiling")
    external = calls.check_calls({n: b.decode("ascii") for n, b in old.items()},
                                 {n: b.decode("ascii") for n, b in current.items()})
    strict = typed_affected(current, tuple(CHANGED) + (ADDED,))
    controls = select_controls(current)
    for path, (before, facts, expected) in physical_inputs.items():
        after, after_facts = receive(path, expected)
        need(after == before and after_facts == facts, "all entire inputs unchanged")
    return candidate, dict(
        schema="heptatorch.current3394.f32-leaf-fill.literal-composition.v1",
        status="PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY",
        parent=PARENT, candidate=CANDIDATE, original_functions=3393,
        functions=3394, source_functions=3394, changed=list(CHANGED), added=[ADDED],
        whole_global_and_coordinate_inverses=True, whole_helper_donor_inverses=True,
        all_original_function_order_and_ABIs_unchanged=True,
        unchanged_original_bodies=3391, complete_unchanged_function_identities=unchanged,
        complete_input_identities={path: row[2] for path, row in physical_inputs.items()},
        all_inputs_unchanged=True, all_original_block_and_SSA_checks=True,
        maximum_highest_ssa_slot=max(high.values()), ssa_slot_limit=2047,
        complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external,
        strict_affected=strict, strict_select_type="u64", select_controls=controls,
        original_limits=ORIGINAL_LIMITS, recursive_parent_construction=False,
        HIA_executed=False, native_executed=False, Torch_executed=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")


def main():
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         "CPython3.12 -I -S -B with assertions required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", "--out", dest="output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    candidate, report = compose(args.parent.absolute())
    need(not args.output.exists() and not args.report.exists()
         and args.output.absolute() != args.report.absolute(), "fresh distinct output paths")
    for path in (args.output, args.report):
        path.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(candidate)
    with args.report.open("xb") as stream:
        stream.write((json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    need(args.output.read_bytes() == candidate, "complete written HIA output")
    print(json.dumps(dict(status=report["status"], candidate=CANDIDATE), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
