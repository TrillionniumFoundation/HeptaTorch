#!/usr/bin/env python3
"""Extend the complete native unary entry with private signed Int32 operations."""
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
LEDGER_SHA = "680f240b0a53dac5422b09c3486a683691397c607186aaba4295bdf3f79d5403"
PRIMITIVES_SHA = "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3"
PARSER_SHA = "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
CALLS_SHA = "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43"
RNG_SHA = "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
ADDED = ("rankn_int32_unary_admit", "rankn_int32_unary_value",
         "rankn_int32_unary_fill", "rankn_int32_unary_tensor", "rankn_int32_unary_dispatch")
CHANGED = ("rankn_i64_unary_command",)
PARENTS = (2360, 2366)


def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 unary: " + reason)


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


def static_sources():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated source inputs unchanged")
        return raw
    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-unary.complete-source-derivations.v1"
         and ledger["parent_functions"] == list(PARENTS)
         and ledger["added_functions"] == list(ADDED) and ledger["changed_functions"] == list(CHANGED)
         and ledger["new_opcodes"] == [] and ledger["opcode"] == 157
         and ledger["actions"] == {"1":"neg", "2":"abs", "3":"sign", "4":"bitwise_not"}
         and ledger["dtype_id"] == 7 and ledger["dtype_width"] == 4
         and ledger["word_maximum"] == 4294967295,
         "only the declared four signed32 operations and one existing command hook")
    capture(CURRENT / "dual_autograd_v1/compose.py", dict(sha256=PRIMITIVES_SHA))
    capture(CURRENT / "typed_owned_sgd_v1/compose.py", dict(sha256=PARSER_SHA))
    capture(CURRENT / "rankn_roll_actual_v1/compose.py", dict(sha256=CALLS_SHA))
    capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta", dict(sha256=RNG_SHA))
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_unary_full_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_unary_full_ssa")
    originals, derived = {}, {}
    derivations = ledger["whole_original_derivations"]
    need(set(derivations) == set(ADDED[:-1]) | set(CHANGED) and len(derivations) == 5,
         "all four complete original bodies and entire original command")
    for name, row in derivations.items():
        raw = capture(ROOT / row["original_path"], row["original"])
        need(tuple(primitives.functions(raw)) == (row["original_name"],),
             "one full original native source")
        originals[row["original_name"]] = raw
        body = edit(raw, row["edits"])
        need(identity(body) == row["derived"] and tuple(primitives.functions(body)) == (name,),
             "whole new body and complete original inverse " + name)
        derived[name] = body
    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    functions = primitives.functions(kernels)
    need(tuple(functions) == ADDED and b"".join(functions.values()) == kernels,
         "exact ordered five-function implementation without source suffix")
    need(command == derived[CHANGED[0]], "complete existing command changes only its tensor callee")
    for name in ADDED[:-1]:
        need(functions[name] == derived[name], "entire new body equals its full original derivation")
    dispatch = ledger["authored_dispatch"]
    need(dispatch["name"] == ADDED[-1] and identity(functions[ADDED[-1]]) ==
         {key:dispatch[key] for key in ("bytes","sha256")},
         "complete new typed dispatcher identity")
    byte_helpers = {}
    for name, row in ledger["existing_four_byte_helper_derivations"].items():
        raw = capture(ROOT / row["original_path"], row["original"])
        current = edit(raw, row["edits"])
        need(identity(current) == row["current"] and tuple(primitives.functions(current)) == (name,),
             "whole unchanged existing four-byte helper and original I64 inverse")
        need(not re.search(rb"\b(?:float|f32|f64)\.", current),
             "raw byte helper contains no floating-point arithmetic")
        byte_helpers[name] = current
    need(set(byte_helpers) == {"rankn_f32_binary_available", "rankn_f32_binary_store",
                              "rankn_f32_binary_layout"}, "all three complete raw-width helper derivations")
    constructor = ledger["complete_private_constructor"]
    scoped = capture(ROOT / constructor["path"], constructor["source"])
    private = primitives.functions(scoped)
    need(identity(private[constructor["name"]]) == constructor["function"],
         "complete existing private Int32 constructor")
    view = ledger["current_private_view_admission"]
    capture(ROOT / view["source_patch"], dict(sha256=view["source_patch_sha256"]))
    fill = load(ROOT / view["source_patch"], "int32_unary_existing_private_view_derivation")
    fill_ledger, fill_bodies, fill_inputs = fill.static_sources()
    for path, fact in fill_inputs.items():
        capture(path, fact)
    for name, body in {**functions, **byte_helpers, CHANGED[0]: command}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete function signatures bounded")
    need(set(primitives.direct(functions[ADDED[-1]])) ==
         {"tensor_dtype", "rankn_int32_unary_tensor", "rankn_i64_unary_tensor"},
         "Int32 routes privately and every other dtype retains the complete old implementation")
    need(primitives.abi(command) == primitives.abi(originals[CHANGED[0]]),
         "original public unary command ABI retained")
    capture(Path(__file__).resolve())
    capture(HERE / "README.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static inputs unchanged")
    return ledger, dict(originals=originals, derived=derived, kernels=kernels,
        command=command, added=functions, byte_helpers=byte_helpers,
        constructor=private[constructor["name"]], fill=fill, fill_ledger=fill_ledger), inputs


def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_unary_static_function_parser")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_unary_static_function_ssa")
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted changed original source: " + label)
    reject("truncated-complete-function",
           lambda: primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function",
           lambda: primitives.functions(bodies["kernels"] + bodies["added"][ADDED[0]]))
    reject("unparsed-source-suffix",
           lambda: primitives.functions(bodies["kernels"] + b"# invalid suffix\n"))
    value = bodies["added"]["rankn_int32_unary_value"]
    duplicate = edit(value, [dict(before="  one:u64 = const()",
                                  after="  word:u64 = const()", count=1)])
    reject("duplicate-SSA", lambda: parser.check_ssa("rankn_int32_unary_value", duplicate))
    wrong_arity = edit(value, [dict(before="negative(negated)", after="negative(negated,word)", count=1)])
    reject("wrong-block-arity", lambda: parser.check_ssa("rankn_int32_unary_value", wrong_arity))
    for name, needle, change in (
        ("sign-bit", b'{"value":2147483648}', b'{"value":9223372036854775808}'),
        ("word-mask", b'word_mask:u64 = const() {"value":4294967295}',
                      b'word_mask:u64 = const() {"value":18446744073709551615}'),
    ):
        need(value.count(needle) == 1, "one exact signed32 arithmetic boundary")
        altered = value.replace(needle, change, 1)
        reject(name, lambda altered=altered: need(
            identity(altered) == ledger["whole_original_derivations"]["rankn_int32_unary_value"]["derived"],
            "whole original signed32 value implementation"))
    need(len(rejected) == 7, "all seven complete source and arithmetic controls rejected")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every static input unchanged after controls")
    return dict(schema="heptatorch.int32-unary.static-source.v1",
        status="PASS_COMPLETE_INT32_UNARY_SOURCE_INVERSES",
        added_functions=list(ADDED), changed_functions=list(CHANGED),
        whole_original_function_inverses=5, existing_four_byte_helper_inverses=3,
        fixed_parent_helpers=len(ledger["original_fixed_helpers"]),
        rejected_source_controls=rejected, rejected_source_control_count=7,
        old_I64_implementation_unchanged=True, parent_reconstructed_by_this_patch=False,
        complete_parent_reconstruction_required=True, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def apply(parent, parent_functions):
    need(parent_functions in PARENTS, "an explicit complete source parent")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_unary_complete_parent_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_unary_complete_parent_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_unary_complete_call_audit")
    before = primitives.functions(parent)
    need(len(before) == parent_functions and HEADER + b"".join(before.values()) == parent,
         "entire ordered receiving native source without omitted bytes")
    need(not set(ADDED) & set(before), "all five new function names vacant")
    for name, raw in bodies["originals"].items():
        need(before[name] == raw, "entire original I64 implementation and command retained: " + name)
    for name, fact in ledger["original_fixed_helpers"].items():
        need(identity(before[name]) == fact, "complete unchanged current unary helper: " + name)
    for name, raw in bodies["byte_helpers"].items():
        need(before[name] == raw, "whole current raw four-byte helper equals original derivation")
    constructor = ledger["complete_private_constructor"]["name"]
    need(before[constructor] == bodies["constructor"], "whole existing private constructor retained")
    view_name = ledger["current_private_view_admission"]["name"]
    full_original_views = before["rankn_views_admit"]
    full_private_views = bodies["fill"].edit(full_original_views,
        bodies["fill_ledger"]["dynamic_current_views"]["edits"])
    need(before[view_name] == full_private_views,
         "full actual parent view policy equals its original scoped-copy inverse")
    command_name = CHANGED[0]
    candidate = primitives.once(parent, before[command_name], bodies["command"]) + bodies["kernels"]
    after = primitives.functions(candidate)
    need(len(after) == parent_functions + 5 and tuple(after) == (*before, *ADDED)
         and set(after) == set(before) | set(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "only the one tensor call changes and exactly five complete functions are appended")
    need(candidate.endswith(bodies["kernels"]) and
         HEADER + b"".join(after.values()) == candidate, "entire emitted successor source")
    inverse = primitives.once(candidate[:-len(bodies["kernels"])],
                              bodies["command"], before[command_name])
    need(inverse == parent, "entire new source reverses to the complete actual parent")
    for name, body in bodies["added"].items():
        need(after[name] == body, "all five full new bodies appear unchanged")
    need(primitives.external(after) == primitives.external(before), "no added external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete native callable signatures bounded")
    rng_path = CURRENT / "integrated_is_set_to1317_v1/rng03.hepta"
    rng = read(rng_path)
    need(identity(rng)["sha256"] == RNG_SHA, "whole independent native dependency source")
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {name: primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    helper_names = {name for closure in closures.values() for name in closure["functions"] if name in before}
    dependency_proof = {name:dict(identity=identity(before[name]),
        abi=primitives.abi(before[name]), complete_receiving_body_unchanged=after[name] == before[name])
        for name in sorted(helper_names) if name not in CHANGED}
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input unchanged after composition")
    return candidate, dict(schema="heptatorch.int32-unary.complete-source.v1",
        status="PASS_COMPLETE_INT32_UNARY_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent), source=identity(candidate),
        parent_functions=parent_functions, functions=len(after),
        added_functions=list(ADDED), changed_functions=list(CHANGED), new_opcodes=[],
        complete_parent_inverse=True, unchanged_parent_functions=parent_functions-1,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        complete_existing_four_byte_helper_inverses=ledger["existing_four_byte_helper_derivations"],
        original_fixed_helper_identities=ledger["original_fixed_helpers"],
        exact_private_constructor=ledger["complete_private_constructor"],
        entire_private_views_inverse=dict(original=identity(full_original_views),
            derived=identity(full_private_views),
            edits=bodies["fill_ledger"]["dynamic_current_views"]["edits"],
            complete_original_function_inverse=True),
        complete_receiving_dependency_bodies=dependency_proof, complete_call_closures=closures,
        complete_call_audit=call_audit, opcode=157, version=1, actions=ledger["actions"],
        dtype_id=7, dtype_width=4, signed32_modular_arithmetic=True,
        raw_four_byte_load_store_and_layout=True, old_I64_implementation_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        input_and_output_ownership_policies_unchanged=True, no_gradient_only=True,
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
