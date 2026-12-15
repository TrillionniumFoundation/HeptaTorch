#!/usr/bin/env python3
"""Extend the complete native default binary entry with signed Int32 add, sub and mul."""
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
LEDGER_SHA = "6e97a167cfa3388d6fc4fba055c723316c2298b2b8246e4ddb3edd0675192ddc"
UNARY_PATCH_SHA = "cc126736bf9a1795d1780b04e4d4937c8f93a6338c72dd5609f00aada0cb783d"
ADDED = ("rankn_int32_binary_combine", "rankn_int32_binary_fill",
         "rankn_int32_binary_tensor", "rankn_int32_binary_dispatch")
CHANGED = ("rankn_i64_default_command",)
PARENTS = (2371,)

def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 binary: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every byte of a stable source input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def edit(original, edits):
    body, positions = original, []
    for row in edits:
        a, b, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(a != b and type(count) is int and count > 0 and body.count(a) == count,
             "every exact complete source substitution")
        cursor = 0
        for _ in range(count):
            at = body.index(a, cursor)
            body = body[:at] + b + body[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    inverse = body
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "every complete original inverse offset")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == original, "whole original source recovered byte for byte")
    return body



def common():
    path = CURRENT / "rankn_int32_unary_v1/patch.py"
    need(identity(read(path))["sha256"] == UNARY_PATCH_SHA,
         "whole fixed prior unary derivation and source admission")
    return load(path, "int32_binary_complete_prior_unary")


def static_sources():
    unary = common()
    unary_ledger, unary_bodies, prior_inputs = unary.static_sources()
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated source inputs unchanged")
        return raw
    for path, fact in prior_inputs.items():
        capture(path, fact)
    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-binary.complete-source-derivations.v1"
         and ledger["parent_functions"] == list(PARENTS)
         and ledger["added_functions"] == list(ADDED) and ledger["changed_functions"] == list(CHANGED)
         and ledger["new_opcodes"] == [] and ledger["opcode"] == 150
         and ledger["actions"] == {"1":"add", "2":"sub", "3":"mul"}
         and ledger["dtype_id"] == 7 and ledger["dtype_width"] == 4
         and ledger["geometry_width"] == 8 and ledger["word_maximum"] == 4294967295
         and ledger["same_dtype_no_gradient_only"],
         "only the three signed32 actions, raw32 data, full64 geometry and existing command hook")
    dependency = ledger["complete_unary_dependency"]
    need(dependency["patch_path"] == "tools/current_runtime/rankn_int32_unary_v1/patch.py"
         and dependency["patch_sha256"] == UNARY_PATCH_SHA
         and dependency["kernels"] == unary_ledger["kernels"]
         and dependency["command"] == unary_ledger["command"]
         and dependency["added_functions"] == list(unary.ADDED)
         and dependency["changed_functions"] == list(unary.CHANGED),
         "entire fixed prior unary implementation is the private Int32 input policy")
    for key in ("existing_four_byte_helper_derivations", "complete_private_constructor",
                "current_private_view_admission"):
        need(ledger[key] == unary_ledger[key], "whole unchanged prior " + key)
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_binary_full_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_binary_full_ssa")
    originals, derived = {}, {}
    derivations = ledger["whole_original_derivations"]
    need(set(derivations) == set(ADDED[:-1]) | set(CHANGED) and len(derivations) == 4,
         "all three complete original binary bodies and the entire original command")
    for name, row in derivations.items():
        raw = capture(ROOT / row["original_path"], row["original"])
        need(tuple(primitives.functions(raw)) == (row["original_name"],),
             "one whole original native source")
        originals[row["original_name"]] = raw
        body = edit(raw, row["edits"])
        need(identity(body) == row["derived"] and tuple(primitives.functions(body)) == (name,),
             "whole new binary body and complete original inverse " + name)
        derived[name] = body
    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    functions = primitives.functions(kernels)
    need(tuple(functions) == ADDED and b"".join(functions.values()) == kernels,
         "exact ordered four-function implementation with every source byte parsed")
    need(command == derived[CHANGED[0]],
         "complete original command changes only its tensor callee")
    for name in ADDED[:-1]:
        need(functions[name] == derived[name],
             "entire new binary body equals its full original derivation")
    dispatch = ledger["authored_dispatch"]
    need(dispatch["name"] == ADDED[-1] and identity(functions[ADDED[-1]]) ==
         {key:dispatch[key] for key in ("bytes","sha256")},
         "complete new binary dtype dispatch identity")
    for name, body in {**functions, CHANGED[0]:command}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16,
             "all complete function signatures bounded")
    need(set(primitives.direct(functions[ADDED[-1]])) ==
         {"tensor_dtype", "rankn_int32_binary_tensor", "rankn_i64_default_tensor"},
         "Int32 routes privately and every other dtype retains the full original implementation")
    need(primitives.abi(command) == primitives.abi(originals[CHANGED[0]]),
         "complete original public binary command ABI retained")
    need(functions["rankn_int32_binary_fill"].count(
         b'width:u64 = const() {"value":4}') == 1
         and functions["rankn_int32_binary_tensor"].count(
         b'width:u64 = const() {"value":8}') == 1,
         "data words are32 bits and dimension-stride geometry remains64 bits")
    for name, body in unary_bodies["byte_helpers"].items():
        need(not re.search(rb"\b(?:float|f32|f64)\.", body),
             "existing raw byte helper has no floating-point arithmetic")
    capture(Path(__file__).resolve())
    capture(HERE / "README.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static inputs unchanged")
    return ledger, dict(originals=originals, derived=derived, kernels=kernels,
        command=command, added=functions, unary=unary, unary_ledger=unary_ledger,
        unary_bodies=unary_bodies), inputs


def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_binary_static_function_parser")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_binary_static_function_ssa")
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted changed complete binary source: " + label)
    reject("truncated-complete-function",
           lambda: primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function",
           lambda: primitives.functions(bodies["kernels"] + bodies["added"][ADDED[0]]))
    reject("unparsed-source-suffix",
           lambda: primitives.functions(bodies["kernels"] + b"# invalid suffix\n"))
    value = bodies["added"]["rankn_int32_binary_combine"]
    duplicate = edit(value, [dict(before="  ad_mask:u64 = const()",
                                  after="  ad_left:u64 = const()", count=1)])
    reject("duplicate-SSA", lambda: parser.check_ssa("rankn_int32_binary_combine", duplicate))
    wrong_arity = edit(value, [dict(before="addition(left,right)",
                                    after="addition(left,right,action)", count=1)])
    reject("wrong-block-arity",
           lambda: parser.check_ssa("rankn_int32_binary_combine", wrong_arity))
    altered = edit(value, [dict(
        before='ad_mask:u64 = const() {"value":4294967295}',
        after='ad_mask:u64 = const() {"value":18446744073709551615}', count=1)])
    reject("wrong-32bit-result-mask", lambda: need(
        identity(altered) == ledger["whole_original_derivations"][ADDED[0]]["derived"],
        "whole original signed32 arithmetic derivation"))
    fill_name = "rankn_int32_binary_fill"
    changed_fill = edit(bodies["added"][fill_name], [dict(
        before='call(el_s,left_at) {"function":"get4"}',
        after='call(el_s,left_at) {"function":"getw"}', count=1)])
    reject("wrong-data-load-width", lambda: need(
        identity(changed_fill) == ledger["whole_original_derivations"][fill_name]["derived"],
        "whole raw four-byte load derivation"))
    need(len(rejected) == 7, "all seven source and arithmetic controls rejected")
    prior = bodies["unary"].check_sources()
    need(prior["status"] == "PASS_COMPLETE_INT32_UNARY_SOURCE_INVERSES"
         and prior["rejected_source_control_count"] == 7,
         "all complete prior unary controls remain required")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every static input unchanged after controls")
    return dict(schema="heptatorch.int32-binary.static-source.v1",
        status="PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES",
        added_functions=list(ADDED), changed_functions=list(CHANGED),
        whole_original_function_inverses=4, existing_four_byte_helper_inverses=3,
        fixed_parent_helpers=len(ledger["original_fixed_helpers"]),
        rejected_source_controls=rejected, rejected_source_control_count=7,
        prior_unary_source_controls=prior["rejected_source_controls"],
        prior_unary_source_control_count=7, complete_prior_unary_source=prior,
        old_I64_implementation_unchanged=True, parent_reconstructed_by_this_patch=False,
        complete_parent_reconstruction_required=True, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def apply(parent, parent_functions):
    need(parent_functions in PARENTS, "the explicit complete2371 source parent")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_binary_complete_parent_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_binary_complete_parent_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_binary_complete_call_audit")
    before = primitives.functions(parent)
    need(len(before) == parent_functions and HEADER + b"".join(before.values()) == parent,
         "entire ordered receiving native source without omitted bytes")
    need(not set(ADDED) & set(before), "all four new function names vacant")
    for name, raw in bodies["originals"].items():
        need(before[name] == raw,
             "whole original I64 binary implementation and command retained: " + name)
    for name, fact in ledger["original_fixed_helpers"].items():
        need(identity(before[name]) == fact,
             "complete unchanged current binary helper: " + name)
    unary = bodies["unary"]
    unary_bodies = bodies["unary_bodies"]
    for name, raw in unary_bodies["added"].items():
        need(before[name] == raw, "all five complete prior unary bodies retained")
    need(before[unary.CHANGED[0]] == unary_bodies["command"],
         "whole prior unary public command retained")
    for name, raw in unary_bodies["byte_helpers"].items():
        need(before[name] == raw, "whole current raw four-byte helper equals original derivation")
    constructor = ledger["complete_private_constructor"]["name"]
    need(before[constructor] == unary_bodies["constructor"],
         "whole existing private Int32 constructor retained")
    view_name = ledger["current_private_view_admission"]["name"]
    full_original_views = before["rankn_views_admit"]
    full_private_views = unary_bodies["fill"].edit(full_original_views,
        unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"])
    need(before[view_name] == full_private_views,
         "full actual parent view policy equals its original scoped-copy inverse")
    command_name = CHANGED[0]
    candidate = primitives.once(parent, before[command_name], bodies["command"]) + bodies["kernels"]
    after = primitives.functions(candidate)
    need(len(after) == parent_functions + 4 and tuple(after) == (*before, *ADDED)
         and set(after) == set(before) | set(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "only one tensor call changes and exactly four complete functions are appended")
    need(candidate.endswith(bodies["kernels"]) and
         HEADER + b"".join(after.values()) == candidate, "entire emitted successor source")
    inverse = primitives.once(candidate[:-len(bodies["kernels"])],
                              bodies["command"], before[command_name])
    need(inverse == parent, "entire new source reverses to the complete actual2371 parent")
    for name, body in bodies["added"].items():
        need(after[name] == body, "all four full new bodies appear unchanged")
    need(primitives.external(after) == primitives.external(before),
         "no added external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16,
             "all complete native callable signatures bounded")
    rng_path = CURRENT / "integrated_is_set_to1317_v1/rng03.hepta"
    rng = read(rng_path)
    need(identity(rng)["sha256"] == unary.RNG_SHA,
         "whole independent native dependency source")
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {name:primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    helper_names = {name for closure in closures.values()
                   for name in closure["functions"] if name in before}
    dependency_proof = {name:dict(identity=identity(before[name]),
        abi=primitives.abi(before[name]), complete_receiving_body_unchanged=after[name] == before[name])
        for name in sorted(helper_names) if name not in CHANGED}
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input unchanged after composition")
    return candidate, dict(schema="heptatorch.int32-binary.complete-source.v1",
        status="PASS_COMPLETE_INT32_BINARY_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent), source=identity(candidate),
        parent_functions=parent_functions, functions=len(after),
        added_functions=list(ADDED), changed_functions=list(CHANGED), new_opcodes=[],
        complete_parent_inverse=True, unchanged_parent_functions=parent_functions-1,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        complete_existing_four_byte_helper_inverses=ledger["existing_four_byte_helper_derivations"],
        original_fixed_helper_identities=ledger["original_fixed_helpers"],
        complete_prior_unary_dependency=ledger["complete_unary_dependency"],
        exact_private_constructor=ledger["complete_private_constructor"],
        entire_private_views_inverse=dict(original=identity(full_original_views),
            derived=identity(full_private_views),
            edits=unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"],
            complete_original_function_inverse=True),
        complete_receiving_dependency_bodies=dependency_proof, complete_call_closures=closures,
        complete_call_audit=call_audit, opcode=150, version=1, actions=ledger["actions"],
        dtype_id=7, dtype_width=4, geometry_width=8, signed32_modular_arithmetic=True,
        raw_four_byte_load_store_and_layout=True, old_I64_implementation_unchanged=True,
        all_prior_unary_bodies_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        input_and_output_ownership_policies_unchanged=True, same_dtype_no_gradient_only=True,
        full_parent_reconstruction_required_by_caller=True, parent_reconstructed_by_this_patch=False,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--parent-functions", type=int, choices=PARENTS)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.parent is None:
        need(args.parent_functions is None, "static source admission has no claimed native parent")
        report = check_sources()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    else:
        need(args.parent_functions is not None, "explicit complete parent profile")
        source, report = apply(read(args.parent), args.parent_functions)
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        need(read(args.output / "aggregate.hepta") == source, "whole emitted HIA source readback")
    print(json.dumps({key:report[key] for key in ("status","native_executed","runtime_qualified")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
