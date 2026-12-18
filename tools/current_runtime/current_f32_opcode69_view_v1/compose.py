#!/usr/bin/env python3
"""Register canonical F32 opcode69 view ownership on exact actual candidate3205."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import types
import warnings

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 10447236, "sha256": "60141d498b3ec6d5f986e880650be525093235726c9530891cca2473d437f743"}
TARGETS = ("rng_command",)
ADDED = "owner69_f32_strided_view"
FILES = {"compose.py", "kernels.hepta", "original-functions.hepta", "source-edits.json",
         "source-contract.json", "basis-source-checker.py", "basis-call-checker.py",
         "basis-build.py", "README.md"}
CODE_FIELDS = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
               "co_stacksize", "co_flags", "co_code", "co_consts", "co_names", "co_varnames",
               "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_lnotab",
               "co_linetable", "co_exceptiontable", "co_freevars", "co_cellvars")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
HEADER = re.compile(r"^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode("ascii")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete single-link source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "stable complete source: " + str(path))
    return raw


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def json_read(raw):
    def nonfinite(value):
        raise ValueError("nonfinite JSON " + value)
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=nonfinite)


def code_field(value, name):
    if name != "co_lnotab":
        return getattr(value, name)
    with warnings.catch_warnings(record=True) as observed:
        warnings.simplefilter("always", DeprecationWarning)
        result = getattr(value, name)
    need(len(observed) == 1
         and observed[0].category is DeprecationWarning
         and type(observed[0].message) is DeprecationWarning
         and str(observed[0].message) == "co_lnotab is deprecated, use co_lines instead."
         and type(result) is bytes,
         "one exact CPython3.12 co_lnotab warning and complete original bytes")
    return result


def code_value(value):
    if isinstance(value, types.CodeType):
        return {"code": {name: code_value(code_field(value, name)) for name in CODE_FIELDS}}
    if type(value) is bytes:
        return {"bytes": value.hex()}
    if type(value) is tuple:
        return {"tuple": [code_value(x) for x in value]}
    if type(value) in (str, int, bool) or value is None:
        return {"type": type(value).__name__, "value": value}
    if type(value) is float:
        return {"float_hex": value.hex()}
    if type(value) is complex:
        return {"complex_hex": [value.real.hex(), value.imag.hex()]}
    if type(value) is frozenset:
        rows = [code_value(x) for x in value]
        return {"frozenset": sorted(rows, key=lambda x: json.dumps(x, sort_keys=True))}
    if value is Ellipsis:
        return {"ellipsis": True}
    raise ValueError("unsupported original code constant: " + type(value).__name__)


def module(path, name, raw):
    tree = ast.parse(raw, filename=str(path))
    need(not any(isinstance(n, ast.ClassDef) for n in tree.body), "fixed original modules have no classes")
    names = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {c.co_name: c for c in compiled.co_consts
                if isinstance(c, types.CodeType) and c.co_name in names}
    need(set(expected) == names, "complete original top-level function inventory")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    actual = {n: v for n, v in vars(mod).items()
              if isinstance(v, types.FunctionType) and v.__module__ == name}
    need(set(actual) == names, "actual imported function inventory")
    proof = {}
    for n in sorted(names):
        before, after = code_value(expected[n]), code_value(actual[n].__code__)
        need(before == after, "whole actual imported CodeType: " + n)
        proof[n] = before
    need(read(path) == raw, "whole imported source unchanged")
    return mod, proof


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique function inventory")
    return result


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


def positions(raw, needle):
    need(needle, "nonempty complete source pattern")
    result, start = [], 0
    while True:
        at = raw.find(needle, start)
        if at < 0:
            return result
        result.append(at)
        start = at + len(needle)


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


def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "real isolated non-optimized source gate")
    index_raw = read(HERE / "source-index.json")
    index = json_read(index_raw)
    need(index["schema"] == "heptatorch.current-f32-opcode69-view.inputs.v1"
         and set(index["files"]) == FILES, "exact whole input manifest")
    need({p.name for p in HERE.iterdir()} == FILES | {"source-index.json"},
         "complete physical source package census")
    captured = {str(HERE / "source-index.json"): index_raw}
    for name in sorted(FILES):
        raw = read(HERE / name)
        need(identity(raw) == index["files"][name], "whole fixed input " + name)
        captured[str(HERE / name)] = raw
    def local(name):
        return captured[str(HERE / name)]
    contract = json_read(local("source-contract.json"))
    ledger = json_read(local("source-edits.json"))
    need(contract["schema"] == "heptatorch.current-f32-opcode69-view.contract.v1"
         and contract["parent_source"] == PARENT and contract["parent_functions"] == 3205
         and contract["functions"] == 3206 and contract["candidate_bytes"] == 10450036
         and contract["changed_functions"] == list(TARGETS) and contract["added_functions"] == [ADDED],
         "exact bounded successor contract")
    need(contract["qualification"] == "HOLD" and contract["opcode"] == 69
         and contract["dtype"] == "F32" and contract["original_constructor_guards_unchanged"] is True
         and contract["original_fourteen_fields_unchanged"] is True,
         "fixed original opcode69 construction and canonical F32 view metadata; no transferred qualification")
    need(ledger["schema"] == "heptatorch.current-f32-opcode69-view.whole-source-edits.v1"
         and ledger["parent_source"] == PARENT
         and [e["name"] for e in ledger["replacements"]] == list(TARGETS)
         and ledger["addition"]["name"] == ADDED, "exact complete edit ledger")
    parent_path = Path(parent_path).resolve(strict=True)
    parent = read(parent_path)
    need(identity(parent) == PARENT, "entire exact actual3205 parent")
    captured[str(parent_path)] = parent
    old = functions(parent)
    need(len(old) == 3205 and ADDED not in old, "whole parent census and fresh helper")
    originals = functions(local("original-functions.hepta"))
    kernels = functions(local("kernels.hepta"))
    need(tuple(originals) == TARGETS and b"".join(originals.values()) == local("original-functions.hepta"),
         "one complete original command function only")
    need(tuple(kernels) == (*TARGETS, ADDED) and b"".join(kernels.values()) == local("kernels.hepta"),
         "one complete command replacement and one complete bridge only")
    source, transactions = parent, []
    for row in ledger["replacements"]:
        name = row["name"]
        before, after = row["before"].encode("ascii"), row["after"].encode("ascii")
        need(before == originals[name] == old[name] and after == kernels[name],
             "whole physical original and derived function")
        need(identity(before) == row["original"] and identity(after) == row["derived"],
             "whole affected body identities")
        point = positions(source, before)
        need(len(point) == 1 and after not in source, "one complete forward replacement")
        before_source = source
        source = source.replace(before, after, 1)
        need(positions(source, after) == point, "whole replacement position")
        transactions.append({"name": name, "kind": "replace", "before": before.decode("ascii"),
            "after": after.decode("ascii"), "positions_before": point, "positions_after": point,
            "input": identity(before_source), "output": identity(source)})
    suffix = ledger["addition"]["body"].encode("ascii")
    need(suffix == kernels[ADDED] and identity(suffix) == ledger["addition"]["identity"],
         "entire new helper")
    before_source = source
    source += suffix
    transactions.append({"name": ADDED, "kind": "append", "body": suffix.decode("ascii"),
                         "position": len(before_source), "input": identity(before_source), "output": identity(source)})
    reverse_global = source
    reverse_position = source
    for row in reversed(transactions):
        need(identity(reverse_global) == row["output"] == identity(reverse_position),
             "whole inverse output stage")
        if row["kind"] == "append":
            body = row["body"].encode("ascii")
            need(reverse_global.endswith(body) and reverse_position[row["position"]:] == body,
                 "whole exact appended suffix inverse")
            reverse_global = reverse_global[:-len(body)]
            reverse_position = reverse_position[:row["position"]]
        else:
            before, after = row["before"].encode("ascii"), row["after"].encode("ascii")
            need(positions(reverse_global, after) == row["positions_after"], "whole global inverse position")
            reverse_global = reverse_global.replace(after, before, 1)
            at = row["positions_after"][0]
            need(reverse_position[at:at+len(after)] == after, "whole positional inverse body")
            reverse_position = reverse_position[:at] + before + reverse_position[at+len(after):]
        need(identity(reverse_global) == row["input"] == identity(reverse_position), "whole inverse input stage")
    need(reverse_global == parent == reverse_position, "all parent bytes restored by both inverses")
    current = functions(source)
    need(len(current) == 3206 and set(current) == set(old) | {ADDED}
         and [n for n in old if current[n] != old[n]] == list(TARGETS),
         "exact successor population and only one changed original command")
    need(len(source) == contract["candidate_bytes"] and FUNCTION.sub(b"", source) == FUNCTION.sub(b"", parent),
         "exact source length and unchanged nonfunction envelope")
    need(identity(source) == contract["candidate_source"], "exact full new3206 source identity")
    S, source_code = module(HERE / "basis-source-checker.py", "smallreduce_original_SSA", local("basis-source-checker.py"))
    C, calls_code = module(HERE / "basis-call-checker.py", "smallreduce_original_calls", local("basis-call-checker.py"))
    B, parser_code = module(HERE / "basis-build.py", "smallreduce_original_parser", local("basis-build.py"))
    parsed_old, parsed_new = B.parse_source(parent), B.parse_source(source)
    need(parsed_old["definitions"] == old and parsed_new["definitions"] == current
         and not parsed_old["imports"] and not parsed_new["imports"]
         and not parsed_old["exports"] and not parsed_new["exports"], "whole original production parser")
    for name, body in current.items():
        S.check_function(name, body)
    external = C.check_calls({n: b.decode("ascii") for n, b in old.items()},
                             {n: b.decode("ascii") for n, b in current.items()})
    strict = typed_affected(current, (ADDED,))
    need(strict == contract["strict_affected"], "complete new bridge typed CFG/SSA record")
    bridge = exact_call_bridge(old, current, ledger)
    need(bridge == contract["exact_call_bridge"], "complete ABI-equivalent original command call substitution")
    protected = {n: identity(b) for n, b in old.items() if n not in TARGETS}
    need(len(protected) == 3204 and all(current[n] == old[n] for n in protected),
         "all 3204 untouched original function bytes")
    for name, raw in captured.items():
        need(read(name) == raw, "all complete source inputs reread")
    report = {"schema": "heptatorch.current-f32-opcode69-view.source-admission.v1",
        "status": "PASS_COMPLETE_OPCODE69_F32_VIEW_SOURCE_ONLY", "source_only": True,
        "parent": identity(parent), "source": identity(source), "parent_functions": 3205, "functions": 3206,
        "changed_functions": list(TARGETS), "added_functions": [ADDED],
        "whole_source_transactions": transactions, "whole_parent_global_inverse": True,
        "whole_parent_positional_inverse": True, "complete_typed_SSA": strict, "complete_existing_call_substitution": bridge,
        "complete_untouched_function_identities": protected, "unchanged_original_functions": 3204,
        "complete_call_DAG_and_arities": True, "exact_external_calls": external,
        "original_parser": {"old": {k: parsed_old[k] for k in ("functions", "blocks", "instructions")},
                            "new": {k: parsed_new[k] for k in ("functions", "blocks", "instructions")}},
        "original_build_limits": B.LIMITS, "actual_imported_19_field_CodeType":
            {"source_checker": source_code, "call_checker": calls_code, "production_parser": parser_code},
        "inputs": {p: identity(r) for p, r in sorted(captured.items())},
        "compiler_executed": False, "native_executed": False, "Torch_executed": False,
        "runtime_qualified": False, "numerical_qualified": False,
        "previous_qualification_transferred": False, "qualification": "HOLD",
        "full_pytorch_rewrite_complete": False}
    return source, parent, report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, parent, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, raw in (("parent3205.hepta", parent), ("aggregate.hepta", source)):
        with (args.output / name).open("xb") as stream:
            stream.write(raw)
        need(read(args.output / name) == raw, "whole output source readback")
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    with (args.output / "source-admission.json").open("xb") as stream:
        stream.write(raw)
    need(read(args.output / "source-admission.json") == raw, "whole source report readback")
    print(json.dumps({k: report[k] for k in ("schema", "status", "parent", "source", "functions", "qualification")}),
          flush=True)


if __name__ == "__main__":
    main()
