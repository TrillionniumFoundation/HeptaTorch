#!/usr/bin/env python3
"""Append explicit signed Int32 reductions without changing any original I64 reduction body."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER_SHA = "6eb381137119d20c6f0c27564739c2d989e06d8b16026f9f4d38fda649c9f277"
BINARY_PATCH_SHA = "68f7847b6407f3e3e5e3a53536956fb50afbaaae40a072d8e6725d23dde3a225"
PARENTS = (2384,)
KERNELS = ("rankn_int32_reduce_load32","rankn_int32_reduce_load","rankn_int32_reduce_store","rankn_int32_reduce_seed","rankn_int32_reduce_extrema_valid","rankn_int32_reduce_initialize","rankn_int32_reduce_fill","rankn_int32_reduce_tensor","rankn_int32_reduce_header","rankn_int32_reduce_command","rankn_int32_reduce_emit_response",)
ALIAS = "rankn_int32_reduce_previous_command"
ADDED = (*KERNELS, ALIAS)
CHANGED = ("command",)
OPCODE = 60016


def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 reduction: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete input stable throughout read")
    return raw


def load(path, label):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "complete imported source remains unchanged")
    return value


def edit(original, edits):
    body, positions = original, []
    for row in edits:
        need(set(row) == {"before", "after", "count"}
             and type(row["count"]) is int and row["count"] > 0,
             "complete explicit source substitution")
        before, after, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(before and after and before != after and body.count(before) == count,
             "exact complete source preimage")
        cursor = 0
        for _ in range(count):
            position = body.index(before, cursor)
            body = body[:position] + after + body[position + len(before):]
            positions.append((position, before, after))
            cursor = position + len(after)
    inverse = body
    for position, before, after in reversed(positions):
        need(inverse[position:position + len(after)] == after, "exact complete source inverse span")
        inverse = inverse[:position] + before + inverse[position + len(after):]
    need(inverse == original, "every original source byte recovered")
    return body


def collisions(functions):
    # Scan every complete function, including all inherited command aliases,
    # before constructing a replacement or appending any new source bytes.
    return [name for name, body in functions.items()
            if re.search(rb'\{\s*"value"\s*:\s*60016\s*\}', body)]


def require_vacant_opcode(functions):
    found = collisions(functions)
    need(not found, "opcode60016 already occurs in complete parent functions: " + repr(found))
    return dict(opcode=OPCODE, complete_functions_scanned=len(functions),
                matching_functions=found, every_inherited_function_scanned=True)


def static_sources():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed source " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated source inputs unchanged")
        return raw

    binary_path = CURRENT / "rankn_int32_binary_v1/patch.py"
    capture(binary_path, dict(sha256=BINARY_PATCH_SHA))
    binary = load(binary_path, "int32_reduce_complete_prior_binary")
    binary_ledger, binary_bodies, inherited = binary.static_sources()
    for path, fact in inherited.items():
        capture(path, fact)
    unary, unary_bodies = binary_bodies["unary"], binary_bodies["unary_bodies"]
    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-reduction.complete-source-derivations.v1"
         and ledger["parent_functions"] == list(PARENTS) and ledger["functions"] == 2396
         and ledger["kernel_functions"] == list(KERNELS) and ledger["alias_function"] == ALIAS
         and ledger["changed_functions"] == list(CHANGED) and ledger["new_opcodes"] == [OPCODE]
         and ledger["opcode"] == OPCODE and ledger["version"] == 1
         and ledger["actions"] == {"1": "sum", "2": "prod", "3": "amin", "4": "amax"}
         and ledger["input_dtype_id"] == ledger["extrema_dtype_id"] == 7
         and ledger["input_width"] == 4 and ledger["geometry_width"] == 8
         and ledger["default_arithmetic_dtype_id"] == 2
         and ledger["explicit_arithmetic_dtype_ids"] == [2, 7]
         and ledger["none_dim_count"] == "18446744073709551615"
         and ledger["maximum_axis_count"] == 64
         and ledger["old_reduction_opcodes_unchanged"] == [148, 151, 152],
         "only the explicit independent Int32 arithmetic reduction contract")
    dependency = ledger["complete_binary_dependency"]
    need(dependency["patch_path"] == binary_path.relative_to(ROOT).as_posix()
         and dependency["patch_identity"] == identity(read(binary_path))
         and dependency["kernels"] == binary_ledger["kernels"]
         and dependency["command"] == binary_ledger["command"]
         and dependency["added_functions"] == list(binary.ADDED)
         and dependency["changed_functions"] == list(binary.CHANGED)
         and ledger["original_fixed_helpers"] == binary_ledger["original_fixed_helpers"],
         "entire original binary and unary byte-storage and input-policy dependency")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_reduce_complete_function_parser")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_reduce_complete_ssa_parser")
    originals, derived = {}, {}
    for name, row in ledger["whole_original_derivations"].items():
        original = capture(ROOT / row["original_path"], row["original"])
        need(tuple(primitives.functions(original)) == (row["original_name"],),
             "one complete original function " + name)
        body = edit(original, row["edits"])
        need(identity(body) == row["derived"] and tuple(primitives.functions(body)) == (name,),
             "whole derived function and exact original inverse " + name)
        originals[name], derived[name] = original, body
    need(len(derived) == 8 and set(derived) == {
         "rankn_int32_reduce_load32", "rankn_int32_reduce_extrema_valid",
         "rankn_int32_reduce_initialize", "rankn_int32_reduce_fill",
         "rankn_int32_reduce_tensor", "rankn_int32_reduce_command",
         "rankn_int32_reduce_emit_response", "command"},
         "all eight explicit complete original function derivations")
    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    functions = primitives.functions(kernels)
    need(tuple(functions) == KERNELS and b"".join(functions.values()) == kernels
         and command == derived["command"], "entire ordered kernel and router sources")
    for name, body in functions.items():
        if name in derived:
            need(body == derived[name], "whole native body equals its original derivation")
        else:
            need(identity(body) == ledger["authored_functions"][name],
                 "entire newly authored bounded-width or protocol function")
    need(set(ledger["authored_functions"]) == {
         "rankn_int32_reduce_load", "rankn_int32_reduce_store",
         "rankn_int32_reduce_seed", "rankn_int32_reduce_header"},
         "exact four complete authored helpers")
    original_reductions = {}
    for name, row in ledger["original_reduction_functions"].items():
        body = capture(ROOT / row["path"], row["identity"])
        need(tuple(primitives.functions(body)) == (name,), "complete original reduction entry")
        original_reductions[name] = body
    need(len(original_reductions) == 30,
         "all thirty original all-axis, single-axis and multiple-axis functions retained")
    for name, body in {**functions, "command": command}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16,
             "all complete native function parameter bounds")
        need(not re.search(rb"\b(?:float|f32|f64)\.", body),
             "all new native arithmetic remains integral")
    capture(Path(__file__).resolve())
    capture(HERE / "README.md")
    capture(HERE / "PROTOCOL.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    return ledger, dict(binary=binary, binary_ledger=binary_ledger, binary_bodies=binary_bodies,
        unary=unary, unary_bodies=unary_bodies, originals=originals, derived=derived,
        kernels=kernels, command=command, added=functions,
        original_reductions=original_reductions), inputs

def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_reduce_source_function_controls")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_reduce_source_ssa_controls")
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("changed complete reduction source accepted: " + label)

    reject("truncated-complete-source",
           lambda: primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function",
           lambda: primitives.functions(bodies["kernels"] + bodies["added"][KERNELS[0]]))
    reject("unparsed-native-suffix",
           lambda: primitives.functions(bodies["kernels"] + b"# invalid source suffix\n"))
    header = bodies["added"]["rankn_int32_reduce_header"]
    duplicate = edit(header, [dict(before="  one:u64 = const()",
                                  after="  version:u64 = const()", count=1)])
    reject("duplicate-native-SSA",
           lambda: parser.check_ssa("rankn_int32_reduce_header", duplicate))
    wrong_arity = edit(header, [dict(before="action(r,s,rec,floor)",
                                    after="action(r,s,rec)", count=1)])
    reject("wrong-native-block-arity",
           lambda: parser.check_ssa("rankn_int32_reduce_header", wrong_arity))
    controls = (
        ("wrong-signed32-extension", "rankn_int32_reduce_load32",
         'high_bits:u64 = const() {"value":18446744069414584320}',
         'high_bits:u64 = const() {"value":0}'),
        ("removed-explicit32-modulo", "rankn_int32_reduce_store",
         'mask32:u64 = const() {"value":4294967295}',
         'mask32:u64 = const() {"value":18446744073709551615}'),
        ("removed-empty-product-identity", "rankn_int32_reduce_extrema_valid",
         "identity_action:bool = compare.le(action,two)",
         "identity_action:bool = compare.lt(action,two)"),
        ("wrong-default-output-type", "rankn_int32_reduce_command",
         "default_type:u64 = select(arithmetic,int64_dtype,int32_dtype)",
         "default_type:u64 = select(arithmetic,int32_dtype,int64_dtype)"),
        ("truncated-metadata-width", "rankn_int32_reduce_tensor",
         'width:u64 = const() {"value":8}', 'width:u64 = const() {"value":4}'),
    )
    for label, name, before, after in controls:
        original = bodies["added"][name]
        changed = edit(original, [dict(before=before, after=after, count=1)])
        reject(label, lambda changed=changed, original=original:
               need(changed == original, "entire independently pinned native function"))
    legacy = bodies["original_reductions"]["rankn_i64_reduce_combine"]
    reject("altered-complete-original-I64-body",
           lambda: need(identity(legacy[:-1]) ==
               ledger["original_reduction_functions"]["rankn_i64_reduce_combine"]["identity"],
               "whole original legacy reduction source"))
    collision_fixture = dict(legacy_previous_command=bodies["command"])
    reject("existing-opcode-in-inherited-function",
           lambda: require_vacant_opcode(collision_fixture))
    need(len(rejected) == 12, "all twelve original/source/namespace corruption controls")
    prior = bodies["binary"].check_sources()
    need(prior["status"] == "PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES"
         and prior["rejected_source_control_count"] == 7
         and prior["prior_unary_source_control_count"] == 7,
         "entire original signed32 unary and binary dependency controls")
    for path, fact in prior["inputs"].items():
        need(identity(read(path)) == fact, "entire fixed prior source")
        need(inputs.setdefault(path, fact) == fact, "identical prior complete input")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all source inputs remain unchanged")
    return dict(schema="heptatorch.int32-reduction.static-source.v1",
        status="PASS_COMPLETE_INT32_REDUCTION_SOURCE_INVERSES",
        kernels=len(KERNELS), eventual_added_functions=len(ADDED),
        whole_original_function_inverses=8, authored_complete_helpers=4,
        original_I64_complete_functions=30, fixed_parent_helpers=len(ledger["original_fixed_helpers"]),
        rejected_source_controls=rejected, rejected_source_control_count=len(rejected),
        prior_binary_source_controls=prior, complete_original_I64_implementation_preserved=True,
        opcode=OPCODE, version=1, full_parent_collision_scan_required_before_composition=True,
        parent_reconstructed_by_this_patch=False, complete_parent_reconstruction_required=True,
        inputs=inputs, source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def apply(parent, parent_functions):
    need(parent_functions in PARENTS, "only the complete binary and AD2384 source parent")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_reduce_full_parent_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_reduce_full_parent_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_reduce_full_parent_call_audit")
    before = primitives.functions(parent)
    need(len(before) == parent_functions and HEADER + b"".join(before.values()) == parent,
         "entire ordered receiving source without omitted bytes")
    # This must precede any candidate construction. A textual search of a
    # repository subset or an earlier source profile is never sufficient.
    collision_scan = require_vacant_opcode(before)
    need(not set(ADDED) & set(before), "all twelve new function names vacant")
    for name, raw in bodies["original_reductions"].items():
        need(before[name] == raw, "every whole original I64 reduction function: " + name)
    for name, fact in ledger["original_fixed_helpers"].items():
        need(identity(before[name]) == fact, "whole unchanged inherited helper: " + name)

    binary, binary_bodies = bodies["binary"], bodies["binary_bodies"]
    unary, unary_bodies = bodies["unary"], bodies["unary_bodies"]
    for name, raw in {**binary_bodies["added"], **unary_bodies["added"]}.items():
        need(before[name] == raw, "entire previously admitted integer implementation")
    need(before[binary.CHANGED[0]] == binary_bodies["command"]
         and before[unary.CHANGED[0]] == unary_bodies["command"],
         "entire existing public binary and unary command implementations")
    for name, raw in unary_bodies["byte_helpers"].items():
        need(before[name] == raw, "entire actual raw four-byte helper and full original inverse")
    constructor = bodies["binary_ledger"]["complete_private_constructor"]["name"]
    need(before[constructor] == unary_bodies["constructor"],
         "whole actual private signed32 constructor and publication closure")
    view_name = bodies["binary_ledger"]["current_private_view_admission"]["name"]
    original_views = before["rankn_views_admit"]
    private_views = unary_bodies["fill"].edit(original_views,
        unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"])
    need(before[view_name] == private_views,
         "complete actual view admission equals the exact scoped original inverse")

    original_command = before["command"]
    alias = original_command.replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1)
    need(alias.replace(("fn " + ALIAS + "(").encode(), b"fn command(", 1) == original_command,
         "the entire current dispatcher is retained with only its declaration renamed")
    suffix = bodies["kernels"] + alias
    candidate = primitives.once(parent, original_command, bodies["command"]) + suffix
    after = primitives.functions(candidate)
    need(tuple(after) == (*before, *ADDED) and len(after) == ledger["functions"]
         and HEADER + b"".join(after.values()) == candidate
         and {name for name in before if before[name] != after[name]} == {"command"},
         "only the outer router changes and every prior complete body remains identical")
    need(candidate.endswith(suffix), "complete ordered new kernel and fallback suffix")
    inverse = primitives.once(candidate[:-len(suffix)], bodies["command"],
                              alias.replace(("fn " + ALIAS + "(").encode(), b"fn command(", 1))
    need(inverse == parent, "every byte of the complete actual2384 parent is restored")
    for name, raw in bodies["original_reductions"].items():
        need(after[name] == raw, "all thirty complete original reduction bodies unchanged")
    for name, raw in bodies["added"].items():
        need(after[name] == raw, "all eleven complete new kernels appear unchanged")
    need(after[ALIAS] == alias and primitives.abi(after["command"]) == primitives.abi(original_command),
         "complete outer dispatcher ABI and prior fallthrough preserved")
    need(primitives.external(after) == primitives.external(before),
         "no additional external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete function signatures bounded")
    rng_path = CURRENT / "integrated_is_set_to1317_v1/rng03.hepta"
    rng = read(rng_path)
    need(identity(rng)["sha256"] == unary.RNG_SHA, "whole independent external native source")
    audit = calls.audit(after, calls.functions(rng))
    closure = {name: primitives.closure(after, name) for name in KERNELS}
    required = {name for row in closure.values() for name in row["functions"] if name in before}
    helper_bodies = {name: dict(identity=identity(before[name]), abi=primitives.abi(before[name]),
        whole_receiving_body_unchanged=after[name] == before[name]) for name in sorted(required)}
    need("command" not in required and all(row["whole_receiving_body_unchanged"]
         for row in helper_bodies.values()), "every actual transitive kernel helper is unchanged")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete inputs unchanged after actual composition")
    return candidate, dict(schema="heptatorch.int32-reduction.complete-source.v1",
        status="PASS_COMPLETE_INT32_REDUCTION_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent), source=identity(candidate), parent_functions=parent_functions,
        functions=len(after), added_functions=list(ADDED), changed_functions=list(CHANGED),
        unchanged_parent_functions=parent_functions - 1, complete_parent_inverse=True,
        complete_opcode_collision_scan=collision_scan,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        exact_original_I64_reduction_functions=ledger["original_reduction_functions"],
        complete_current_dispatcher_inverse=dict(original=identity(original_command), alias=identity(alias),
            only_declaration_renamed=True, complete_original_function_inverse=True),
        all_original_I64_reduction_implementations_and_refusals_unchanged=True,
        all_other_parent_functions_unchanged=True, old_opcodes_preserved=[148, 151, 152],
        entire_private_views_inverse=dict(original=identity(original_views), derived=identity(private_views),
            edits=unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"],
            complete_original_function_inverse=True),
        complete_receiving_dependency_bodies=helper_bodies, complete_call_closures=closure,
        complete_call_audit=audit, opcode=OPCODE, version=1,
        input_dtype_id=7, default_arithmetic_dtype_id=2, extrema_dtype_id=7,
        explicit_arithmetic_dtype_ids=[2, 7], data_width=4, geometry_width=8,
        sign_extension_precedes_I64_accumulation=True, explicit_Int32_accumulation_modulo32=True,
        no_gradient_only=True, multi_axis_product_unsupported=True,
        empty_product_tuple_unsupported=True, no_dimension_product_keepdim_unsupported=True,
        full_parent_reconstruction_required_by_caller=True, parent_reconstructed_by_this_patch=False,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs)


def main():
    need(__debug__, "all source assertions remain enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--parent-functions", type=int, choices=PARENTS)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.parent is None:
        need(args.parent_functions is None, "source-only preflight claims no reconstructed parent")
        report = check_sources()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    else:
        need(args.parent_functions is not None, "explicit complete receiving parent")
        source, report = apply(read(args.parent), args.parent_functions)
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        need(read(args.output / "aggregate.hepta") == source, "entire emitted HIA source readback")
    print(json.dumps({key: report[key] for key in ("status", "native_executed", "runtime_qualified")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
