#!/usr/bin/env python3
"""Extend opcode60010 tril/triu with private Int32 lookup and construction."""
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
LEDGER_SHA = "b6f2d74c3c5c38a48e6859742a4cd8a163924ef779e49b0e515973479fdc939e"
UNARY_PATCH_SHA = "cc126736bf9a1795d1780b04e4d4937c8f93a6338c72dd5609f00aada0cb783d"
ADDED = ("rankn_int32_triangle_admit", "rankn_int32_triangle_lookup",
         "rankn_int32_triangle_tensor", "rankn_int32_triangle_dispatch")
CHANGED = ("rankn_triangle60010_command",)
PARENTS = (2384,)

def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 triangle: " + reason)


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
         "whole fixed prior unary source and scoped Int32 admission")
    return load(path, "int32_triangle_complete_prior_unary")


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
    need(ledger["schema"] == "heptatorch.int32-triangle.complete-source-derivations.v1"
         and ledger["parent_functions"] == list(PARENTS)
         and ledger["added_functions"] == list(ADDED)
         and ledger["changed_functions"] == list(CHANGED)
         and ledger["new_opcodes"] == [] and ledger["opcode"] == 60010
         and ledger["version"] == 1 and ledger["actions"] == {"1":"tril", "2":"triu"}
         and ledger["dtype_id"] == 7 and ledger["dtype_width"] == 4
         and ledger["geometry_width"] == 8 and ledger["rank_bounds"] == [2,64]
         and ledger["signed_diagonal_bits"] == 64 and ledger["no_gradient_only"]
         and ledger["nonempty_element_limit"] == 16777216,
         "existing tril/triu entry with private Int32 and unchanged checked geometry domain")
    dependency = ledger["complete_unary_dependency"]
    need(dependency["patch_path"] == "tools/current_runtime/rankn_int32_unary_v1/patch.py"
         and dependency["patch_sha256"] == UNARY_PATCH_SHA
         and dependency["kernels"] == unary_ledger["kernels"]
         and dependency["command"] == unary_ledger["command"]
         and dependency["added_functions"] == list(unary.ADDED)
         and dependency["changed_functions"] == list(unary.CHANGED),
         "complete existing unary and Int32 policies retained")
    for key in ("complete_private_constructor", "current_private_view_admission"):
        need(ledger[key] == unary_ledger[key], "whole unchanged prior " + key)
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_triangle_full_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_triangle_full_ssa")
    triangle_row = ledger["complete_original_triangle"]
    triangle_raw = capture(ROOT / triangle_row["path"], triangle_row["source"])
    triangle = primitives.functions(triangle_raw)
    need(tuple(triangle) == tuple("rankn_triangle60010_" + n for n in
         ("mask","fill","tensor","command","emit_response"))
         and b"".join(triangle.values()) == triangle_raw
         and {name:identity(body) for name,body in triangle.items()} == triangle_row["functions"],
         "all five original complete triangle bodies, ordered without omitted source")
    originals, derived = dict(triangle), {}
    derivations = ledger["whole_original_derivations"]
    need(set(derivations) == {ADDED[1], ADDED[2], CHANGED[0]} and len(derivations) == 3,
         "whole original lookup, tensor and command derivations")
    for name, row in derivations.items():
        raw = capture(ROOT / row["original_path"], row["original_source"])
        functions = primitives.functions(raw)
        need(b"".join(functions.values()) == raw and row["original_name"] in functions,
             "every byte of the complete original function container")
        original = functions[row["original_name"]]
        need(identity(original) == row["original"], "whole selected original function identity")
        originals[row["original_name"]] = original
        body = edit(original, row["edits"])
        need(identity(body) == row["derived"] and tuple(primitives.functions(body)) == (name,),
             "whole new body and exact complete original inverse " + name)
        derived[name] = body
    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    added = primitives.functions(kernels)
    need(tuple(added) == ADDED and b"".join(added.values()) == kernels,
         "exact ordered four new functions with all source bytes parsed")
    need(command == derived[CHANGED[0]], "original command changes exactly two private callees")
    for name in (ADDED[1], ADDED[2]):
        need(added[name] == derived[name], "entire new lookup and tensor match complete inverses")
    need(set(ledger["authored_functions"]) == {ADDED[0], ADDED[3]},
         "exactly two explicit Int32 selection functions")
    for name, fact in ledger["authored_functions"].items():
        need(identity(added[name]) == fact, "whole authored dtype dispatch identity")
    raw_row = ledger["existing_raw_store_derivation"]
    original_store = capture(ROOT / raw_row["original_path"], raw_row["original"])
    raw_store = edit(original_store, raw_row["edits"])
    need(tuple(primitives.functions(raw_store)) == (raw_row["name"],)
         and identity(raw_store) == raw_row["current"],
         "whole existing raw store and complete original clone-store inverse")
    old_deriver = raw_row["complete_original_deriver"]
    capture(ROOT / old_deriver["path"], old_deriver["identity"])
    checked = {}
    need(set(ledger["original_checked_helpers"]) == {
         "rankn_i64_binary_count","rankn_i64_binary_strides","rankn_clone_common_available"},
         "complete checked count, strides and storage-span source population")
    for name, row in ledger["original_checked_helpers"].items():
        body = capture(ROOT / row["path"], row["identity"])
        need(tuple(primitives.functions(body)) == (name,)
             and row["identity"] == ledger["original_fixed_helpers"][name],
             "whole unchanged checked geometry or storage helper")
        checked[name] = body
    for name, body in {**triangle, **checked, raw_row["name"]:raw_store,
                       **added, CHANGED[0]:command}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all whole callable signatures bounded")
    need(set(primitives.direct(added[ADDED[0]])) ==
         {"tensor_dtype","rankn_int32_fill_views_admit","rankn_views_admit"},
         "only Int32 selects the existing private policy; all other dtypes use the old policy")
    need(set(primitives.direct(added[ADDED[3]])) ==
         {"tensor_dtype","rankn_int32_triangle_tensor","rankn_triangle60010_tensor"},
         "only Int32 selects the private constructor; all other dtypes use the old tensor")
    need(primitives.abi(command) == primitives.abi(originals[CHANGED[0]])
         and primitives.abi(added[ADDED[1]]) == primitives.abi(originals["rankn_repeat226_lookup"])
         and primitives.abi(added[ADDED[2]]) == primitives.abi(originals["rankn_triangle60010_tensor"]),
         "entire original command, lookup and tensor ABI retained")
    need(b'"function":"rankn_triangle60010_fill"' in added[ADDED[2]]
         and b'"function":"rankn_triangle60010_mask"' in triangle["rankn_triangle60010_fill"]
         and b'"function":"typed_load"' in triangle["rankn_triangle60010_fill"]
         and b'"function":"typed_store"' in raw_store
         and not re.search(rb"\b(?:float|f32|f64)\.", triangle_raw + raw_store),
         "the whole unchanged mask/fill/store path copies selected raw words without float arithmetic")
    capture(Path(__file__).resolve())
    capture(HERE / "README.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static inputs unchanged")
    return ledger, dict(originals=originals, derived=derived, kernels=kernels,
        command=command, added=added, raw_store=raw_store, checked=checked,
        triangle=triangle, unary=unary, unary_ledger=unary_ledger, unary_bodies=unary_bodies), inputs


def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_triangle_static_parser")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_triangle_static_ssa")
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted changed complete triangle source: " + label)
    reject("truncated-complete-function",
           lambda: primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function",
           lambda: primitives.functions(bodies["kernels"] + bodies["added"][ADDED[0]]))
    reject("unparsed-source-suffix",
           lambda: primitives.functions(bodies["kernels"] + b"# invalid suffix\n"))
    admit = bodies["added"][ADDED[0]]
    duplicate = edit(admit, [dict(before="  int32_dtype:u64 = const()",
                                  after="  dtype:u64 = const()", count=1)])
    reject("duplicate-SSA", lambda: parser.check_ssa(ADDED[0], duplicate))
    wrong_arity = edit(admit, [dict(before="int32(s,node)",
                                    after="int32(s,node,node)", count=1)])
    reject("wrong-block-arity", lambda: parser.check_ssa(ADDED[0], wrong_arity))
    changed_dtype = edit(admit, [dict(before='{"value":7}', after='{"value":2}', count=1)])
    reject("wrong-private-dtype", lambda: need(
        identity(changed_dtype) == ledger["authored_functions"][ADDED[0]],
        "whole private dtype predicate"))
    tensor = bodies["added"][ADDED[2]]
    changed_constructor = edit(tensor, [dict(
        before='"function":"rankn_triidx32_make_descriptor"',
        after='"function":"rankn_make_descriptor"', count=1)])
    reject("wrong-public-constructor", lambda: need(
        identity(changed_constructor) == ledger["whole_original_derivations"][ADDED[2]]["derived"],
        "whole private constructor selection"))
    changed_rank = edit(tensor, [dict(before="compare.ge(rank,minimum)",
                                      after="compare.gt(rank,minimum)", count=1)])
    reject("wrong-rank-bound", lambda: need(
        identity(changed_rank) == ledger["whole_original_derivations"][ADDED[2]]["derived"],
        "whole original rank predicate"))
    need(len(rejected) == 8, "all eight full source and dtype-routing controls rejected")
    prior = bodies["unary"].check_sources()
    need(prior["status"] == "PASS_COMPLETE_INT32_UNARY_SOURCE_INVERSES"
         and prior["rejected_source_control_count"] == 7,
         "all complete prior unary source controls remain required")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input unchanged after controls")
    return dict(schema="heptatorch.int32-triangle.static-source.v1",
        status="PASS_COMPLETE_INT32_TRIANGLE_SOURCE_INVERSES",
        added_functions=list(ADDED), changed_functions=list(CHANGED),
        whole_original_function_inverses=3, whole_original_triangle_functions=5,
        existing_raw_store_complete_inverse=True,
        fixed_parent_helpers=len(ledger["original_fixed_helpers"]),
        rejected_source_controls=rejected, rejected_source_control_count=8,
        complete_prior_unary_source=prior, prior_unary_source_control_count=7,
        original_six_dtype_implementations_unchanged=True, original_mask_and_fill_unchanged=True,
        parent_reconstructed_by_this_patch=False, complete_parent_reconstruction_required=True,
        inputs=inputs, source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def apply(parent, parent_functions):
    need(parent_functions in PARENTS, "the explicit complete2384 source parent")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_triangle_parent_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_triangle_parent_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_triangle_parent_call_audit")
    before = primitives.functions(parent)
    need(len(before) == parent_functions and HEADER + b"".join(before.values()) == parent,
         "entire ordered receiving native source without omitted bytes")
    need(not set(ADDED) & set(before), "all four private triangle names vacant")
    for name, raw in bodies["originals"].items():
        need(before[name] == raw, "complete original triangle or lookup body retained: " + name)
    for name, fact in ledger["original_fixed_helpers"].items():
        need(identity(before[name]) == fact, "whole unchanged current helper: " + name)
    need(before["rankn_flip_rawbool_store"] == bodies["raw_store"],
         "complete actual raw store equals original source derivation")
    for name, raw in bodies["checked"].items():
        need(before[name] == raw, "entire actual checked addressing helper retained")
    unary, unary_bodies = bodies["unary"], bodies["unary_bodies"]
    for name, raw in unary_bodies["added"].items():
        need(before[name] == raw, "all five complete prior unary bodies retained")
    need(before[unary.CHANGED[0]] == unary_bodies["command"], "whole prior unary command retained")
    constructor = ledger["complete_private_constructor"]["name"]
    need(before[constructor] == unary_bodies["constructor"], "whole existing private constructor retained")
    view_name = ledger["current_private_view_admission"]["name"]
    full_original_views = before["rankn_views_admit"]
    full_private_views = unary_bodies["fill"].edit(full_original_views,
        unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"])
    need(before[view_name] == full_private_views,
         "full actual parent view policy equals its scoped-copy original inverse")
    fill_inputs = unary_bodies["fill"].static_sources()
    for path, fact in fill_inputs[2].items():
        need(path in inputs and inputs[path] == fact, "complete repeated private policy inputs retained")
    for name, key in (("rankn_int32_fill_index_admit","derived_index"),
                      ("rankn_int32_fill_legacy_views_admit","derived_legacy")):
        need(before[name] == fill_inputs[1][key],
             "whole existing Int32 legacy and index admission retained")
    command_name = CHANGED[0]
    candidate = primitives.once(parent, before[command_name], bodies["command"]) + bodies["kernels"]
    after = primitives.functions(candidate)
    need(len(after) == parent_functions + 4 and tuple(after) == (*before, *ADDED)
         and set(after) == set(before) | set(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "one command changes two private callees and exactly four complete functions are added")
    need(candidate.endswith(bodies["kernels"]) and HEADER + b"".join(after.values()) == candidate,
         "entire emitted successor source without unparsed suffix")
    inverse = primitives.once(candidate[:-len(bodies["kernels"])], bodies["command"], before[command_name])
    need(inverse == parent, "whole candidate reverses to the complete actual2384 parent")
    for name, body in bodies["added"].items():
        need(after[name] == body, "all four full new bodies emitted unchanged")
    need(primitives.external(after) == primitives.external(before), "no added external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete native signatures bounded")
    rng_path = CURRENT / "integrated_is_set_to1317_v1/rng03.hepta"
    rng = read(rng_path)
    need(identity(rng)["sha256"] == unary.RNG_SHA, "whole native dependency source")
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {name:primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    helper_names = {name for closure in closures.values() for name in closure["functions"] if name in before}
    dependency_proof = {name:dict(identity=identity(before[name]), abi=primitives.abi(before[name]),
        complete_receiving_body_unchanged=after[name] == before[name])
        for name in sorted(helper_names) if name not in CHANGED}
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged after composition")
    return candidate, dict(schema="heptatorch.int32-triangle.complete-source.v1",
        status="PASS_COMPLETE_INT32_TRIANGLE_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent), source=identity(candidate), parent_functions=parent_functions,
        functions=len(after), added_functions=list(ADDED), changed_functions=list(CHANGED),
        new_opcodes=[], complete_parent_inverse=True, unchanged_parent_functions=parent_functions-1,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        complete_original_triangle=ledger["complete_original_triangle"],
        existing_raw_store_complete_inverse=ledger["existing_raw_store_derivation"],
        original_fixed_helper_identities=ledger["original_fixed_helpers"],
        complete_prior_unary_dependency=ledger["complete_unary_dependency"],
        exact_private_constructor=ledger["complete_private_constructor"],
        entire_private_views_inverse=dict(original=identity(full_original_views),
            derived=identity(full_private_views),
            edits=unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"],
            complete_original_function_inverse=True),
        complete_receiving_dependency_bodies=dependency_proof, complete_call_closures=closures,
        complete_call_audit=call_audit, opcode=60010, version=1, actions=ledger["actions"],
        dtype_id=7, dtype_width=4, geometry_width=8, rank_bounds=[2,64], signed_diagonal_bits=64,
        nonempty_element_limit=16777216, independent_contiguous_output=True,
        selected_int32_raw_words_preserved=True, masked_words_are_zero=True,
        original_six_dtype_implementations_unchanged=True, original_mask_and_fill_unchanged=True,
        all_prior_unary_bodies_unchanged=True,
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
