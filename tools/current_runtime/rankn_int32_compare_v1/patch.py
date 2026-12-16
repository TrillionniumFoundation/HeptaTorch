#!/usr/bin/env python3
"""Add private signed Int32 comparisons to the complete frozen opcode153 entry."""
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
LEDGER_SHA = "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d"
UNARY_PATCH_SHA = "cc126736bf9a1795d1780b04e4d4937c8f93a6338c72dd5609f00aada0cb783d"
ADDED = ("rankn_int32_compare_combine", "rankn_int32_compare_fill",
         "rankn_int32_compare_tensor", "rankn_int32_compare_dispatch")
CHANGED = ("rankn_i64_compare_command",)
PARENT_FUNCTIONS = 2440
PARENT_PROFILE = "nestedint32publicadacquire_2440"
FUNCTIONS = 2444


def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 comparison: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source")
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
         "whole fixed unary source admission and private Int32 input policy")
    return load(path, "int32_compare_complete_prior_unary")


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
        need(inputs.setdefault(str(path), fact) == fact,
             "all repeated source inputs unchanged")
        return raw
    for path, fact in prior_inputs.items():
        capture(path, fact)
    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-compare.complete-source-derivations.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS
         and ledger["parent_profile"] == PARENT_PROFILE and ledger["functions"] == FUNCTIONS
         and ledger["added_functions"] == list(ADDED)
         and ledger["changed_functions"] == list(CHANGED) and ledger["new_opcodes"] == []
         and ledger["opcode"] == 153 and ledger["version"] == 1
         and ledger["actions"] == {"1":"eq", "2":"ne", "3":"lt", "4":"le", "5":"gt", "6":"ge"}
         and ledger["input_dtype_id"] == 7 and ledger["input_dtype_width"] == 4
         and ledger["output_dtype_id"] == 1 and ledger["output_dtype_width"] == 1
         and ledger["geometry_width"] == 8 and ledger["word_maximum"] == 4294967295
         and ledger["maximum_rank"] == 64 and ledger["same_dtype_only"]
         and ledger["maximum_nonempty_output_elements"] == 16777216,
         "six signed32 comparisons, Bool output, full64 geometry and exactly one existing entry")
    dependency = ledger["complete_unary_dependency"]
    need(dependency["path"] == "tools/current_runtime/rankn_int32_unary_v1/patch.py"
         and dependency["sha256"] == UNARY_PATCH_SHA
         and identity(capture(ROOT / dependency["path"])) ==
             {key:dependency[key] for key in ("bytes", "sha256")}
         and dependency["kernels"] == unary_ledger["kernels"]
         and dependency["admit"]["name"] == "rankn_int32_unary_admit"
         and identity(unary_bodies["added"]["rankn_int32_unary_admit"]) ==
             {key:dependency["admit"][key] for key in ("bytes", "sha256")},
         "the entire established Int32 admission is reused without widening gradient policies")
    need(ledger["current_private_view_admission"] == unary_ledger["current_private_view_admission"],
         "the full current private view derivation remains unchanged")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_compare_full_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_compare_full_ssa")
    originals = {}
    for name, row in ledger["complete_original_I64_compare"].items():
        raw = capture(ROOT / row["path"], {key:row[key] for key in ("bytes", "sha256")})
        parsed = primitives.functions(raw)
        need(tuple(parsed) == (name,) and b"".join(parsed.values()) == raw,
             "one complete original I64 comparison body: " + name)
        originals[name] = raw
    need(len(originals) == 12 and set(CHANGED) <= set(originals),
         "all twelve complete original comparison bodies retained")
    layout = {}
    for name, row in ledger["complete_existing_raw_layout_and_constructor_bodies"].items():
        raw = capture(ROOT / row["path"], {key:row[key] for key in ("bytes", "sha256")})
        parsed = primitives.functions(raw)
        need(tuple(parsed) == (name,) and b"".join(parsed.values()) == raw,
             "one complete current raw layout or Bool constructor: " + name)
        need(not re.search(rb"\b(?:float|f32|f64)\.", raw),
             "four-byte operand ordering and Bool layout use no floating arithmetic")
        layout[name] = raw
    need(len(layout) == 7, "all seven complete layout and Bool-constructor sources")
    available = ledger["existing_four_byte_available_derivation"]
    old_available = capture(ROOT / available["original_path"], available["original"])
    new_available = edit(old_available, available["edits"])
    need(identity(new_available) == available["current"]
         and new_available == unary_bodies["byte_helpers"]["rankn_f32_binary_available"],
         "whole original available-byte body, exact four-byte specialization and inverse")
    derived = {}
    derivations = ledger["whole_original_derivations"]
    need(set(derivations) == set(ADDED[:-1]) | set(CHANGED) and len(derivations) == 4,
         "all three complete original numeric bodies and the entire original command")
    for name, row in derivations.items():
        raw = capture(ROOT / row["original_path"], row["original"])
        need(raw == originals[row["original_name"]], "the same complete original body")
        body = edit(raw, row["edits"])
        parsed = primitives.functions(body)
        need(identity(body) == row["derived"] and tuple(parsed) == (name,)
             and b"".join(parsed.values()) == body,
             "whole new body and complete original inverse: " + name)
        derived[name] = body
    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    functions = primitives.functions(kernels)
    need(tuple(functions) == ADDED and b"".join(functions.values()) == kernels,
         "exact ordered four-function implementation with every source byte parsed")
    need(command == derived[CHANGED[0]],
         "complete original header, lookup, response and error order; only one tensor callee changes")
    for name in ADDED[:-1]:
        need(functions[name] == derived[name],
             "entire new body equals its complete original derivation")
    dispatch = ledger["authored_dispatch"]
    need(dispatch["name"] == ADDED[-1] and identity(functions[ADDED[-1]]) ==
         {key:dispatch[key] for key in ("bytes", "sha256")},
         "complete new private dtype dispatcher identity")
    need(set(primitives.direct(functions[ADDED[-1]])) ==
         {"tensor_dtype", "rankn_int32_compare_tensor", "rankn_i64_compare_tensor"},
         "Int32 routes privately; every other dtype retains the complete original entry")
    need(primitives.abi(command) == primitives.abi(originals[CHANGED[0]]),
         "whole original public comparison command ABI preserved")
    for name, body in {**functions, CHANGED[0]:command}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16,
             "all complete native function signatures bounded")
    need(functions[ADDED[1]].count(b'width:u64 = const() {"value":4}') == 1
         and functions[ADDED[2]].count(b'width:u64 = const() {"value":8}') == 1
         and functions[ADDED[2]].count(b'dtype:u64 = const() {"value":1}') == 1,
         "only data words are32 bits; geometry stays64 bits and output is Bool")
    need(functions[ADDED[0]].count(b'sign:u64 = const() {"value":2147483648}') == 1,
         "the exact signed32 order key is2**31")
    capture(Path(__file__).resolve())
    capture(HERE / "README.md")
    capture(HERE / "PROTOCOL.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static inputs unchanged")
    return ledger, dict(originals=originals, layout=layout, derived=derived,
        kernels=kernels, command=command, added=functions, available=new_available,
        unary=unary, unary_ledger=unary_ledger, unary_bodies=unary_bodies), inputs


def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_compare_static_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_compare_static_ssa")
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted changed complete comparison source: " + label)
    reject("truncated-complete-function",
           lambda: primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function",
           lambda: primitives.functions(bodies["kernels"] + bodies["added"][ADDED[0]]))
    reject("unparsed-source-suffix",
           lambda: primitives.functions(bodies["kernels"] + b"# invalid suffix\n"))
    value = bodies["added"][ADDED[0]]
    duplicate = edit(value, [dict(before="  true_word:u64 = const()",
                                  after="  false_word:u64 = const()", count=1)])
    reject("duplicate-SSA", lambda: parser.check_ssa(ADDED[0], duplicate))
    wrong_arity = edit(value, [dict(before="equal(left,right)",
                                    after="equal(left,right,action)", count=1)])
    reject("wrong-block-arity", lambda: parser.check_ssa(ADDED[0], wrong_arity))
    for label, name, before, after in (
        ("wrong-signed32-sign-bit", ADDED[0],
         'sign:u64 = const() {"value":2147483648}',
         'sign:u64 = const() {"value":9223372036854775808}'),
        ("wrong-data-load-width", ADDED[1],
         'call(el_s,left_at) {"function":"get4"}',
         'call(el_s,left_at) {"function":"getw"}'),
        ("wrong-output-dtype", ADDED[2],
         'dtype:u64 = const() {"value":1}', 'dtype:u64 = const() {"value":7}'),
        ("wrong-data-offset-width", ADDED[1],
         'width:u64 = const() {"value":4}', 'width:u64 = const() {"value":8}'),
    ):
        altered = edit(bodies["added"][name], [dict(before=before, after=after, count=1)])
        reject(label, lambda altered=altered, name=name: need(
            identity(altered) == ledger["whole_original_derivations"][name]["derived"],
            "whole signed32-to-Bool implementation and exact original inverse"))
    need(len(rejected) == 9, "all nine complete source and signed32 controls rejected")
    prior = bodies["unary"].check_sources()
    need(prior["status"] == "PASS_COMPLETE_INT32_UNARY_SOURCE_INVERSES"
         and prior["rejected_source_control_count"] == 7,
         "all seven complete prior unary controls remain required")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every static input unchanged after controls")
    return dict(schema="heptatorch.int32-compare.static-source.v1",
        status="PASS_COMPLETE_INT32_COMPARE_SOURCE_INVERSES",
        parent_functions=PARENT_FUNCTIONS, parent_profile=PARENT_PROFILE, functions=FUNCTIONS,
        added_functions=list(ADDED), changed_functions=list(CHANGED), new_opcodes=[],
        whole_original_function_inverses=4, complete_original_I64_bodies=12,
        complete_existing_layout_and_constructor_bodies=7,
        existing_four_byte_available_inverse=True,
        fixed_parent_helpers=len(ledger["original_fixed_helpers"]),
        rejected_source_controls=rejected, rejected_source_control_count=9,
        complete_prior_unary_source=prior, old_I64_math_and_layout_unchanged=True,
        complete_parent_reconstruction_required=True,
        parent_reconstructed_by_this_patch=False, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def apply(parent, whole_parent_identity):
    need(type(parent) is bytes and type(whole_parent_identity) is dict
         and set(whole_parent_identity) == {"bytes", "sha256"}
         and type(whole_parent_identity["bytes"]) is int
         and whole_parent_identity == identity(parent),
         "explicit exact identity of the entire externally reconstructed acquire2440 parent")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_compare_parent_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_compare_parent_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_compare_parent_calls")
    before = primitives.functions(parent)
    need(len(before) == PARENT_FUNCTIONS and HEADER + b"".join(before.values()) == parent,
         "entire ordered receiving2440 source without omitted bytes")
    need(not set(ADDED) & set(before), "all four private function names vacant")
    for name, raw in {**bodies["originals"], **bodies["layout"]}.items():
        need(before[name] == raw, "whole current original comparison/layout body: " + name)
    for name, fact in ledger["original_fixed_helpers"].items():
        need(identity(before[name]) == fact,
             "complete unchanged current comparison helper: " + name)
    unary_bodies = bodies["unary_bodies"]
    need(before["rankn_int32_unary_admit"] == unary_bodies["added"]["rankn_int32_unary_admit"],
         "whole current Int32 input policy retained")
    need(before["rankn_f32_binary_available"] == bodies["available"],
         "whole current four-byte availability body retained")
    full_original_views = before["rankn_views_admit"]
    full_private_views = unary_bodies["fill"].edit(
        full_original_views, unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"])
    view_name = ledger["current_private_view_admission"]["name"]
    need(before[view_name] == full_private_views,
         "full actual parent view policy equals the original scoped-copy inverse")
    command_name = CHANGED[0]
    candidate = primitives.once(parent, before[command_name], bodies["command"]) + bodies["kernels"]
    after = primitives.functions(candidate)
    need(len(after) == FUNCTIONS and tuple(after) == (*before, *ADDED)
         and set(after) == set(before) | set(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "exactly one tensor call changes and four whole private functions are appended")
    need(candidate.endswith(bodies["kernels"]) and HEADER + b"".join(after.values()) == candidate,
         "entire emitted successor source")
    inverse = primitives.once(candidate[:-len(bodies["kernels"])],
                              bodies["command"], before[command_name])
    need(inverse == parent, "whole successor reverses to the entire actual acquire2440 parent")
    for name, body in bodies["added"].items():
        need(after[name] == body, "all four full new bodies appear unchanged")
    need(primitives.external(after) == primitives.external(before),
         "no additional external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16,
             "all complete native callable signatures bounded")
    rng = read(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    need(identity(rng)["sha256"] == bodies["unary"].RNG_SHA,
         "whole independent native dependency source")
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {name:primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    outer = primitives.closure(after, "command")
    need(command_name in outer["functions"] and set(ADDED) <= set(outer["functions"]),
         "the actual complete outer dispatcher reaches opcode153 and all four private bodies")
    helper_names = {name for closure in closures.values()
                   for name in closure["functions"] if name in before and name not in CHANGED}
    dependency_proof = {name:dict(identity=identity(before[name]),
        abi=primitives.abi(before[name]), complete_receiving_body_unchanged=after[name] == before[name])
        for name in sorted(helper_names)}
    need(all(row["complete_receiving_body_unchanged"] for row in dependency_proof.values()),
         "every complete transitive helper remains unchanged")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged after composition")
    return candidate, dict(schema="heptatorch.int32-compare.complete-source.v1",
        status="PASS_COMPLETE_INT32_COMPARE_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent), source=identity(candidate), parent_functions=PARENT_FUNCTIONS,
        parent_profile=PARENT_PROFILE, functions=FUNCTIONS,
        added_functions=list(ADDED), changed_functions=list(CHANGED), new_opcodes=[],
        complete_parent_inverse=True, unchanged_parent_functions=PARENT_FUNCTIONS-1,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        complete_original_I64_compare=ledger["complete_original_I64_compare"],
        complete_existing_raw_layout_and_constructor_bodies=
            ledger["complete_existing_raw_layout_and_constructor_bodies"],
        original_fixed_helper_identities=ledger["original_fixed_helpers"],
        complete_prior_unary_dependency=ledger["complete_unary_dependency"],
        complete_existing_four_byte_available_inverse=
            ledger["existing_four_byte_available_derivation"],
        entire_private_views_inverse=dict(original=identity(full_original_views),
            derived=identity(full_private_views),
            edits=unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"],
            complete_original_function_inverse=True),
        complete_receiving_dependency_bodies=dependency_proof, complete_call_closures=closures,
        complete_outer_dispatch_closure=outer, complete_call_audit=call_audit,
        opcode=153, version=1, actions=ledger["actions"],
        input_dtype_id=7, input_dtype_width=4, output_dtype_id=1, output_dtype_width=1,
        geometry_width=8, signed32_comparisons=True, canonical_Bool_results=True,
        existing_raw_operand_order_and_Bool_layout=True,
        old_I64_math_and_Bool_layout_bodies_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        input_and_output_ownership_policies_unchanged=True, same_dtype_no_gradient_only=True,
        full_parent_reconstruction_required_by_caller=True, parent_reconstructed_by_this_patch=False,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--parent-sha256")
    parser.add_argument("--parent-bytes", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.parent is None:
        need(args.parent_sha256 is None and args.parent_bytes is None,
             "static source admission has no claimed native parent")
        report = check_sources()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    else:
        need(args.parent_sha256 is not None and args.parent_bytes is not None,
             "explicit complete externally reconstructed parent identity")
        source, report = apply(read(args.parent),
            dict(bytes=args.parent_bytes, sha256=args.parent_sha256))
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        need(read(args.output / "aggregate.hepta") == source, "whole emitted native source readback")
    print(json.dumps({key:report[key] for key in ("status", "native_executed", "runtime_qualified")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
