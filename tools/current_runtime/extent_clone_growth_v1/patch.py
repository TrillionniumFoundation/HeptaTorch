#!/usr/bin/env python3
"""Preserve complete transactional clones with a bounded geometric pool reserve.

Only storage_capacity changes. Whole2413 parent admission and both original
numerical/resource populations remain separate required receiving gates.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEDGER_SHA256 = "6f8bd356eb2a4041a3055d28856ec7ef0245dae6ec0e122df710c89d38933fe4"
PARENT_SHA256 = "7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09"
PARENT_FUNCTIONS = 2413
INITIAL = 131072
MAXIMUM = 1 << 30
MASK = (1 << 64) - 1


def need(ok, reason):
    if not ok:
        raise ValueError("extent-clone growth source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "entire input unchanged during read: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def linear_program(raw):
    """Decode every instruction in one actual pinned HIA straight-line block."""
    instructions = []
    terminal = None
    for line in raw.decode("ascii").splitlines():
        if line.startswith(("fn ", "block ")) or line == "end" or not line:
            continue
        if line.startswith("  ret("):
            need(terminal is None, "one linear return")
            terminal = line[len("  ret("):-1]
            continue
        if line.startswith("  jump b16("):
            need(terminal is None, "one original growth-loop continuation")
            terminal = line[:-1].rsplit(",", 1)[1]
            continue
        match = re.fullmatch(r'  (\w+):(u64|bool) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?', line)
        need(match is not None and terminal is None, "every actual growth instruction decoded")
        destination, kind, operation, operands, attributes = match.groups()
        instructions.append((destination, kind, operation,
                             operands.split(",") if operands else [],
                             json.loads(attributes) if attributes else {}))
    need(terminal is not None and instructions, "complete actual HIA block")
    return instructions, terminal


def execute_linear(program, arguments, align_program=None):
    values = dict(arguments)
    instructions, terminal = program
    for name, kind, operation, operands, attributes in instructions:
        need(name not in values, "unique actual SSA assignment in source evaluation")
        args = [values[item] for item in operands]
        if operation == "const":
            need(set(attributes) == {"value"} and not args, "exact constant operands")
            value = attributes["value"]
        elif operation == "compare.le":
            value = args[0] <= args[1]
        elif operation == "compare.gt":
            value = args[0] > args[1]
        elif operation == "int.shr.checked":
            need(0 <= args[1] < 64, "checked native shift range")
            value = args[0] >> args[1]
        elif operation == "select":
            value = args[1] if args[0] else args[2]
        elif operation == "int.sub.wrap":
            value = (args[0] - args[1]) & MASK
        elif operation == "int.add.wrap":
            value = (args[0] + args[1]) & MASK
        elif operation == "bit.and":
            value = args[0] & args[1]
        elif operation == "call":
            need(attributes == {"function": "so_align16"} and len(args) == 1
                 and align_program is not None, "only the entire preserved alignment helper")
            value = execute_linear(align_program, {"v0": args[0]})
        else:
            raise ValueError("unmodelled actual HIA source instruction: " + operation)
        need(type(value) is bool if kind == "bool" else type(value) is int and 0 <= value <= MASK,
             "native scalar width and type")
        values[name] = value
    need(terminal in values, "complete terminal value")
    return values[terminal]


def growth_source_checks(replacement, align):
    block = re.search(rb"^block b17\([^\n]*\)\n[\s\S]*?(?=^block |\Z)", replacement, re.M)
    need(block is not None, "one entire actual growth block")
    program = linear_program(block[0])
    align_program = linear_program(align)
    pools = set(range(16, 2 * INITIAL + 16, 16))
    for exponent in range(4, 31):
        for delta in (-32, -16, 0, 16, 32):
            pool = (1 << exponent) + delta
            if 16 <= pool <= MAXIMUM and pool % 16 == 0:
                pools.add(pool)
    pools.update(MAXIMUM - 16 * index for index in range(1025))
    seed = 22160011
    for _ in range(4096):
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        pools.add(16 * (1 + seed % (MAXIMUM // 16)))
    def actual(pool):
        return execute_linear(program, {"v149": pool}, align_program)
    for pool in sorted(pools):
        observed = actual(pool)
        expected = min(MAXIMUM, pool * 2 if pool <= INITIAL else ((3 * pool + 31) // 32) * 16)
        need(observed == expected and observed % 16 == 0 and pool <= observed <= MAXIMUM
             and (observed > pool) == (pool < MAXIMUM),
             "actual HIA arithmetic matches the independent closed-form bounded reserve")
    plans = []
    for pool in (16, INITIAL - 16, INITIAL, INITIAL + 16, 262144, 393216,
                 MAXIMUM - 32, MAXIMUM - 16, MAXIMUM):
        targets = {pool, min(MAXIMUM, pool + 16), min(MAXIMUM, pool + 65536), MAXIMUM}
        for target in sorted(targets):
            value, steps = pool, 0
            while value < target:
                value = actual(value)
                steps += 1
                need(steps <= 64, "growth reaches every admitted target with a bounded source loop")
            need(target <= value <= MAXIMUM and value % 16 == 0,
                 "exact cap and threshold requests retain all original pool bounds")
            plans.append(dict(pool=pool, requested_pool=target, result=value, iterations=steps))
    value = actual(262144)
    need(value == 393216 and value >= 303280, "actual observed medium reservation fits the new source policy")
    return dict(actual_hia_block=identity(block[0]), preserved_alignment_helper=identity(align),
        complete_scalar_cases=len(pools), exact_threshold_and_cap_plans=plans,
        source_instruction_evaluation=True, compiled_native_execution=False,
        observed303280_target_source_prediction=393216,
        general_bounds="valid current pool is16-aligned and at most2^30; remaining is nonnegative and16-aligned; the raw increment is clamped to remaining before alignment, so rounding cannot exceed remaining and addition cannot exceed2^30",
        original_slot_power_of_two_contract_unchanged=True,
        original_first_pool_growth_unchanged=True)


def source_check():
    inputs = {}
    def capture(relative, expected=None):
        raw = read(ROOT / relative)
        fact = identity(raw)
        need(expected is None or fact == expected, "fixed whole input: " + relative)
        need(inputs.setdefault(relative, fact) == fact, "unchanged repeated source")
        return raw
    relative_root = HERE.relative_to(ROOT).as_posix()
    ledger_raw = capture(relative_root + "/body-edit.json")
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA256, "complete fixed single-edit ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.extent-clone-growth.body-edit.v1"
         and ledger["changed_function"] == "storage_capacity"
         and ledger["functions_added"] == 0 and len(ledger["edits"]) == 1
         and ledger["receiving"] == dict(functions=PARENT_FUNCTIONS, source_sha256=PARENT_SHA256),
         "one fixed entire2413 receiving source and one existing function")
    prior_fact = ledger["previous_complete_source_checker"]
    capture(prior_fact["path"], {key:prior_fact[key] for key in ("bytes", "sha256")})
    prior = load(ROOT / prior_fact["path"], "clone_growth_complete_prior_tail_source")
    old_original, original, old_policies, prior_proof = prior.source_check()
    for relative, expected in prior_proof["complete_inputs"].items():
        capture(relative, expected)
    need(identity(original) == {key:ledger["original"][key] for key in ("bytes", "sha256")}
         and capture(ledger["original"]["source"]) == original,
         "complete5720-byte current tail-aware planner rederived from the entire3906-byte predecessor")
    units = {}
    for relative, expected in ledger["whole_baseline_units"].items():
        units[relative] = prior.functions(capture(relative, expected), complete=False)
    policies = {}
    for name, expected in ledger["preserved_source_roots"].items():
        body = units[expected["source"]][name]
        need(identity(body) == {key:expected[key] for key in ("bytes", "sha256")},
             "complete preserved allocator/size/header/alignment policy: " + name)
        if name in old_policies:
            need(body == old_policies[name], "entire previously admitted allocator policy")
        policies[name] = body
    need(len(policies) == 12 and set(old_policies) - {"storage_capacity"} <= set(policies),
         "all ten prior allocator policies plus complete header and alignment")
    replacement = capture(relative_root + "/storage_capacity.hepta")
    need(identity(replacement) == ledger["replacement"]
         and list(prior.functions(replacement)) == ["storage_capacity"],
         "one entire fixed replacement definition")
    derived = original
    for edit in ledger["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(type(count) is int and count > 0 and before != after
             and derived.count(before) == count and after not in derived,
             "exact positive-count full-block source edit")
        derived = derived.replace(before, after)
    need(derived == replacement, "whole replacement equals the exact literal derivation")
    recovered = replacement
    for edit in reversed(ledger["edits"]):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(recovered.count(after) == count, "exact reverse full-block census")
        recovered = recovered.replace(after, before)
    need(recovered == original, "all original5720 bytes recovered")
    old_calls = set(re.findall(rb'"function":"([^"]+)"', original))
    new_calls = set(re.findall(rb'"function":"([^"]+)"', replacement))
    need(old_calls == new_calls and len(re.findall(rb"^block ", original, re.M)) ==
         len(re.findall(rb"^block ", replacement, re.M)) == 24,
         "same24 native blocks and complete original callee set")
    arithmetic = growth_source_checks(replacement, policies["so_align16"])
    policies["storage_capacity"] = original
    capture(relative_root + "/patch.py")
    for relative, expected in inputs.items():
        need(identity(read(ROOT / relative)) == expected, "every complete source unchanged after checks")
    proof = dict(schema="heptatorch.extent-clone-growth.static.v1",
        status="PASS_COMPLETE_EXTENT_CLONE_SOURCE_INVERSE",
        changed_function="storage_capacity", functions_added=0,
        original=identity(original), replacement=identity(replacement),
        complete_function_inverse=True, literal_source_edits=1,
        previous_complete_tail_source_inverse=prior_proof,
        all12_preserved_policy_functions={name:identity(body) for name,body in policies.items()
                                         if name != "storage_capacity"},
        complete_inputs=inputs, arithmetic_source_checks=arithmetic,
        native_executed=False, original_resource_gates_passed=False,
        full_application_admitted=False, full_pytorch_rewrite_complete=False)
    return original, replacement, policies, proof


def apply(parent, expected_functions=PARENT_FUNCTIONS, expected_parent_sha256=PARENT_SHA256):
    need(type(parent) is bytes and expected_functions == PARENT_FUNCTIONS
         and expected_parent_sha256 == PARENT_SHA256
         and identity(parent)["sha256"] == PARENT_SHA256,
         "only the exact complete cold-admitted2413 parent")
    original, replacement, policies, static = source_check()
    prior_path = ROOT / "tools/current_runtime/extent_tail_growth_v1/patch.py"
    prior = load(prior_path, "clone_growth_complete_receiving_parser")
    before = prior.functions(parent)
    need(len(before) == PARENT_FUNCTIONS, "all2413 complete receiving functions")
    for name, body in policies.items():
        need(before.get(name) == body, "every entire current allocator/header policy: " + name)
    need(parent.count(original) == 1, "one entire original planner definition")
    candidate = parent.replace(original, replacement, 1)
    after = prior.functions(candidate)
    need(list(after) == list(before) and len(after) == PARENT_FUNCTIONS,
         "every function name, order and complete count preserved")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["storage_capacity"] and candidate.count(replacement) == 1
         and candidate.replace(replacement, original, 1) == parent,
         "whole receiving source inverse; all2412 other complete bodies unchanged")
    callers = {name:identity(body) for name,body in before.items()
               if b'"function":"storage_capacity"' in body}
    need(callers and all(after[name] == before[name] for name in callers),
         "every actual direct capacity caller remains byte-identical")
    proof = dict(schema="heptatorch.extent-clone-growth.source.v1",
        status="PASS_COMPLETE_EXTENT_CLONE_GROWTH_SOURCE_INVERSE",
        parent=identity(parent), source=identity(candidate), functions=PARENT_FUNCTIONS,
        added_functions=[], changed_functions=changed, unchanged_functions=PARENT_FUNCTIONS - 1,
        complete_receiving_source_inverse=True, all_other_complete_function_bodies_unchanged=True,
        before=identity(original), after=identity(replacement), source_proof=static,
        complete_unchanged_capacity_callers=callers,
        source_algorithm="double through initial128KiB, then grow3/2 with the increment clamped before16-byte alignment and addition",
        maximum_pool_bytes=MAXIMUM, preserved_extent_alignment_bytes=16,
        slot_growth_rules_unchanged=True, contiguous_tail_reuse_unchanged=True,
        allocator_deallocator_and_Owner_transaction_bodies_changed=False,
        original_failure_run=49677131068, original_diagnostic_run=49687143762,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        parent_whole_application_admitted_by_this_module=False,
        historical_numerical_qualification_transferred=False, native_executed=False,
        original4944_and906_resource_gates_passed=False, full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.parent is None:
        need(args.output is None, "source-only mode has no application output")
        _, _, _, proof = source_check()
    else:
        original = read(args.parent)
        candidate, proof = apply(original)
        need(read(args.parent) == original, "whole receiving input unchanged")
        if args.output is not None:
            args.output.mkdir(parents=True, exist_ok=False)
            (args.output / "aggregate.hepta").write_bytes(candidate)
            (args.output / "source-admission.json").write_text(
                json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(proof, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
