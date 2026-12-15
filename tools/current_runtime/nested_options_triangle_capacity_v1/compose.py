#!/usr/bin/env python3
"""Change only the capacity planner in the exact failed complete2366 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2366
PARENT_FUNCTIONS = 2366
PREFIX = "hianestedtrianglecapacity"
ARGUMENTS = ("parent", "parent_admission")
EXACT_PARENT = dict(bytes=7353241,
    sha256="23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7")
MODULES = {
    "nested_options_triangle_v1/compose.py": "6ffbe8eb575933d28fa78b449b77da41940dfcb1f710c6755e3631cfc7bc4265",
    "extent_tail_growth_v1/patch.py": "30ae99ed3cb07cf73f43a99f2aa4f50c3f95bbee8702032a54f2e624c2bbdf19",
    "extent_tail_growth_v1/storage_capacity.hepta": "bb824fea8e66e3e5182cd80a01642d7e68d6b9d0994718dbbb2db3a98030b662",
    "extent_tail_growth_v1/body-edit.json": "d117b0b41da82d38bd7c2547a44d98df915ea37105f0e2a810de3e5898c8f0a5",
    "extent_tail_growth_v1/README.md": "e2a7e71646eee35300020b02901cd548ce86168193caaf62f1af221a8ff1366e",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "integrated_is_set_to1317_v1/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "integrated_is_set_to1317_v1/build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
}
OWNER_UNIT = "integrated_is_set_to1317_v1/owners.hepta"
PORTABLE_READER = "integrated_is_set_to1317_v1/build_portable.py"
OWNER_FUNCTIONS = {
    "make_trial": {
        "bytes": 1214,
        "sha256": "ef9304b5e6f8909aa9a9f38bb86db4a001bdac39630cc3c601b75fae501b0643"
    },
    "step_impl": {
        "bytes": 5953,
        "sha256": "1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"
    },
    "close": {
        "bytes": 118,
        "sha256": "ee408cc7711a32c08a0588029cd520fb9638c8c4958afb25cce6ed01a64fef21"
    },
    "tensor_step": {
        "bytes": 1069,
        "sha256": "b49b1976bcef58e247e3c65673fcc224ff082c24a0e01336ab5680bb98a2dc4f"
    },
    "cg_error": {
        "bytes": 351,
        "sha256": "5a5280ade80c0fb920281bae0aa4d48453b6d67acf2c9e7d622e921431027aaf"
    },
    "generator_step": {
        "bytes": 3427,
        "sha256": "0e4b14b1973168287faeb87769cdb4eacdd2ec30a1cee0dce2f62df7fed31641"
    },
    "mux_request_kind": {
        "bytes": 632,
        "sha256": "3d2f94c141f04a67e7b34c31ef44aab015da28043fe578065005494705b452ff"
    },
    "mux_refuse_generator": {
        "bytes": 1106,
        "sha256": "db5dc4f4173ef9b49665ce14ca2020feb5b5bda2b6643965b7af3991df9b2be5"
    },
    "mux_refuse_tensor": {
        "bytes": 940,
        "sha256": "7434b28ddcdd0033fd2b8a52eab1860d09cd15c69fe5388f068ac7d9a57b68bc"
    },
    "step": {
        "bytes": 3193,
        "sha256": "92cd68a9251f39acc50886db9c13f8a2ee09facf8a0fa87f8c7b739a2a44f9b0"
    }
}
OWNER_CALLS = {
    "make_trial": [
        "clone_state",
        "init_state",
        "object_size"
    ],
    "step_impl": [
        "entry",
        "frame_valid",
        "getw",
        "make_trial",
        "native_targeted_grad_commit_error",
        "native_targeted_grad_error_clear_reply",
        "reply_error",
        "so_uget",
        "state_header"
    ],
    "close": [],
    "tensor_step": [
        "reply_error",
        "step_impl"
    ],
    "cg_error": [
        "cg_reply"
    ],
    "generator_step": [
        "cg_apply",
        "cg_error",
        "cg_mutates",
        "cg_payload",
        "cg_read",
        "cg_reply",
        "cg_size",
        "cg_validate"
    ],
    "mux_request_kind": [
        "getr"
    ],
    "mux_refuse_generator": [
        "cg_error",
        "cg_validate"
    ],
    "mux_refuse_tensor": [
        "frame_valid",
        "reply_error"
    ],
    "step": [
        "generator_step",
        "getr",
        "mux_refuse_generator",
        "mux_refuse_tensor",
        "mux_request_kind",
        "tensor_step"
    ]
}


def need(ok, reason):
    if not ok:
        raise ValueError("triangle2366 capacity source: " + reason)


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
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "whole imported producer remains unchanged")
    return value



def owner_support(capture):
    """Admit the actual separately compiled Owner unit, including every local body."""
    raw = capture(CURRENT / OWNER_UNIT, dict(sha256=MODULES[OWNER_UNIT]))
    portable_path = CURRENT / PORTABLE_READER
    capture(portable_path, dict(sha256=MODULES[PORTABLE_READER]))
    portable = load(portable_path, "capacity_exact_portable_owner_unit_reader")
    need(portable.SUPPORT["owners"] == MODULES[OWNER_UNIT],
         "unchanged production linker/partition Owner support identity")
    parsed = portable.parse_source(raw, unit=True)
    need(parsed["exports"] == ["step", "close"]
         and tuple(parsed["definitions"]) == tuple(OWNER_FUNCTIONS)
         and parsed["functions"] == 10,
         "all ten actual Owner support bodies and both public exports")
    for name, fact in OWNER_FUNCTIONS.items():
        need(identity(parsed["definitions"][name]) == fact
             and sorted(parsed["calls"][name]) == OWNER_CALLS[name],
             "entire actual Owner body and exact complete call set: " + name)
    proof = dict(path=OWNER_UNIT, source=identity(raw),
        complete_functions=OWNER_FUNCTIONS, complete_calls=OWNER_CALLS,
        exports=parsed["exports"], imported_functions=sorted(parsed["imports"]),
        complete_unit_parser=identity(read(portable_path)),
        owner_unit_not_part_of_aggregate_function_count=True,
        complete_original_owner_unit_unchanged=True,
        actual_runtime_entry="entry", actual_transaction_route=
            ["step", "tensor_step", "step_impl", "entry"],
        complete_trial_constructor_route=["step_impl", "make_trial", "clone_state"])
    return raw, parsed, proof, portable

def compose(parent, parent_admission):
    paths = {name: Path(path).resolve(strict=True)
             for name, path in zip(ARGUMENTS, (parent, parent_admission))}
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == expected[key] for key in expected),
             "complete fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "complete repeated input remains identical")
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    recipient = load(CURRENT / "nested_options_triangle_v1/compose.py",
                     "capacity_complete_original_triangle2366")
    patch = load(CURRENT / "extent_tail_growth_v1/patch.py", "capacity_exact_single_body_patch")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "capacity_complete_hia_reader")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "capacity_complete_ssa_reader")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "capacity_complete_native_call_reader")
    parent_raw = capture(paths["parent"], EXACT_PARENT)
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-triangle.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedtriangle"
         and parent_proof["source"] == EXACT_PARENT,
         "exact original failed2366 parent and entire original source admission")
    reconstructed, reconstructed_proof = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in recipient.ARGUMENTS))
    need(reconstructed == parent_raw and reconstructed_proof == parent_proof
         and parent_proof["complete_parent_inverse"]
         and parent_proof["complete_original_forward2275_inverse"]
         and parent_proof["complete_current_and_original_donor_sources_reexecuted"],
         "every original2366/2360 and all training/layout/AD/dtype source ancestor replayed")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)

    candidate, capacity = patch.apply(parent_raw, PARENT_FUNCTIONS, EXACT_PARENT["sha256"])
    before, after = primitives.functions(parent_raw), primitives.functions(candidate)
    need(len(before) == len(after) == FUNCTIONS and list(before) == list(after)
         and HEADER + b"".join(before.values()) == parent_raw
         and HEADER + b"".join(after.values()) == candidate,
         "all complete function names/order and source header retained")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["storage_capacity"] and capacity["added_functions"] == []
         and capacity["unchanged_functions"] == 2365
         and capacity["parent"] == EXACT_PARENT and capacity["source"] == identity(candidate)
         and capacity["complete_receiving_source_inverse"]
         and capacity["all_other_complete_function_bodies_unchanged"],
         "one entire capacity function changed; all2365 other functions byte-identical")
    original, replacement, policies, static = patch.source_check()
    need(after["storage_capacity"] == replacement and before["storage_capacity"] == original
         and candidate.replace(replacement, original, 1) == parent_raw
         and static == capacity["source_proof"],
         "entire output source inverses to the exact failed-image source")
    for relative, fact in static["complete_inputs"].items():
        capture(ROOT / relative, fact)
    need(len(policies) == 11 and all(before[name] == body for name, body in policies.items()),
         "all ten complete current pool/layout/allocation policy bodies exactly match the candidate proof")
    # Owner transaction functions are provided by the separately compiled owners
    # unit. The complete aggregate owns entry and all allocation/numerical roots.
    owner_raw, owners, owner_proof, portable = owner_support(capture)
    need(not (set(owners["definitions"]) & set(before))
         and not (set(owners["definitions"]) & set(after)),
         "no Owner support body is hidden in or shadowed by the aggregate")
    parent_signatures = portable.parse_source(parent_raw)["signatures"]
    candidate_signatures = portable.parse_source(candidate)["signatures"]
    for name, signature in owners["imports"].items():
        need(name in before and name in after
             and parent_signatures[name] == signature == candidate_signatures[name]
             and before[name] == after[name],
             "complete original Owner import resolves to the unchanged runtime ABI/body: " + name)
    retained_roots = (
        "command", "entry", "clone_state", "so_state_migrate",
        "so_extent_release", "alloc", "object_size", *recipient.NAMES)
    retained = {}
    for name in retained_roots:
        need(name in before and name in after and before[name] == after[name],
             "entire unchanged native transaction/numerical root: " + name)
        retained[name] = identity(after[name])
    need(capture(CURRENT / OWNER_UNIT, dict(sha256=MODULES[OWNER_UNIT])) == owner_raw,
         "entire separately linked Owner transaction unit remains unchanged")
    need(primitives.external(before) == primitives.external(after),
         "no added native external dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete native callable parameter bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    call_audit = calls.audit(after, calls.functions(rng))
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete constructor inputs unchanged")
    report = dict(
        schema="heptatorch.nested-options-triangle-capacity.source.v1",
        status="PASS_COMPLETE_NESTED_TRIANGLE_CAPACITY_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent=EXACT_PARENT, parent_functions=PARENT_FUNCTIONS,
        entire_original2366_admission=identity(read(paths["parent_admission"])),
        complete_original2366_source_reconstructed=True,
        complete_original2366_admission_reexecuted=True,
        exact_failed_image_policy_functions_matched=True,
        complete_parent_inverse=True, changed_parent_functions=changed,
        added_functions=[], unchanged_parent_functions=2365,
        complete_capacity_patch=capacity, complete_capacity_static_proof=static,
        retained_complete_transaction_and_triangle_bodies=retained,
        complete_separately_compiled_owner_support=owner_proof,
        complete_call_audit=call_audit,
        original_failure=patch.ORIGINAL_FAILURE,
        allocator_deallocator_and_owner_transaction_bodies_unchanged=True,
        original_resource_limit_bytes=20 << 20,
        original_resource_comparison_unchanged=True,
        original_source_numerical_qualification_transferred=False,
        required_same_image_tests=dict(original_forward_cases=4944,
            original_forward_physical_replay=True, original_resource_sessions=12,
            original_address_limit_bytes=20 << 20, original_actual_allocation_failures=36,
            original_same_process_recoveries=12, original_count_control=True,
            original_autograd_refusals=24, original_complete_owner_replays=True),
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False,
        original_failed_run_requalified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "entire candidate output byte readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
