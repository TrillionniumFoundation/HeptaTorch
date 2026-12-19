"""Apply one complete fixed Int64 gateway to3439 and verify the unchanged literal Owner."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "4b16e5ef375d76e185e396a30e5fd189ed63c24e7a4f117f2d58bc76b4b7c2ff":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("bool3435_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save


import argparse


def owner_inverse(original, candidate, lock):
    current = original
    for row in lock["complete_Owner_derivation"]["edits"]:
        before, after, at = row["before"].encode("ascii"), row["after"].encode("ascii"), row["offset"]
        need(identity(current) == row["whole_before"] and current.count(before) == 1
             and current.find(before) == at, "whole original Owner edit context")
        current = current.replace(before, after, 1)
        need(identity(current) == row["whole_after"], "whole intermediate Owner identity")
    need(current == candidate, "entire unchanged published candidate Owner")
    global_inverse = coordinate_inverse = candidate
    for row in reversed(lock["complete_Owner_derivation"]["edits"]):
        before, after, at = row["before"].encode("ascii"), row["after"].encode("ascii"), row["offset"]
        need(global_inverse.count(after) == 1 and coordinate_inverse[at:at+len(after)] == after,
             "whole Owner inverse intervals")
        global_inverse = global_inverse.replace(after, before, 1)
        coordinate_inverse = coordinate_inverse[:at] + before + coordinate_inverse[at+len(after):]
    need(global_inverse == coordinate_inverse == original, "both complete original Owner inverses")


def compose(parent_path, output, base, contract):
    inputs = common.bind_inputs(base, contract)
    lock_raw = inputs.read(HERE / "retained-source-lock.json",
                           contract["local_inputs"]["retained-source-lock.json"])
    lock = decode(lock_raw)
    need(lock["schema"] == "heptatorch.retained3439-Int64-python-composition-lock.v1"
         and lock["parent"] == contract["parent"] and lock["source"] == common.SOURCE
         and lock["Owner"] == contract["Owner_source"] and lock["highest_ssa_slot_limit"] == 2047,
         "fixed complete parent candidate Owner and original SSA capacity")
    parent = inputs.read(parent_path, contract["parent"])
    helper_path = contract["retained_helpers_path"]
    helpers = inputs.read(common.relative(common.ROOT, helper_path),
                          contract["repository_inputs"][helper_path])
    need(identity(helpers) == lock["helpers"], "entire unchanged four-helper source suffix")
    builder_path = contract["affinity_builder_path"]
    builder = inputs.module(common.relative(common.ROOT, builder_path), "retained3439_fixed_original_parser",
                            contract["repository_inputs"][builder_path])
    need(builder.LIMITS == contract["source_partition_limits"]
         and builder.SUPPORT["owners"] == lock["Owner"]["sha256"],
         "all original parser limits and exact candidate Owner support identity")
    previous = builder.parse_source(parent)
    target = lock["target"]
    before_path, after_path = contract["int64_before_path"], contract["int64_after_path"]
    before = inputs.read(common.relative(common.ROOT, before_path), lock["target_before"])
    after = inputs.read(common.relative(common.ROOT, after_path), lock["target_after"])
    need(target == "ranknmm_restore_v1_previous_argument"
         and target not in lock["complete_retained_closure"]
         and previous["definitions"][target] == before
         and before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0]
         and parent.count(before) == 1,
         "exact published Int64 body outside all532 retained dependencies, same full declaration")
    offset = parent.find(before)
    source = parent[:offset] + after + parent[offset+len(before):]
    current = builder.parse_source(source)
    retained_helpers = lock["helper_names"]
    need(len(previous["definitions"]) == len(current["definitions"]) == 3439
         and list(current["definitions"]) == list(previous["definitions"]),
         "entire3439 original function order without new functions")
    for name, original in previous["definitions"].items():
        need(current["definitions"][name] == (after if name == target else original)
             and current["signatures"][name] == previous["signatures"][name],
             "exact target or whole unchanged function, with every original ABI: " + name)
    need(b"".join(current["definitions"][name] for name in retained_helpers) == helpers,
         "all four retained helper bodies unchanged")
    need(source.count(after) == 1 and source.replace(after, before, 1) == parent
         and source[offset:offset+len(after)] == after
         and source[:offset] + before + source[offset+len(after):] == parent,
         "whole global and coordinate parent inverses")
    need(identity(source) == common.SOURCE, "entire current3439 native source identity")
    literal = b"".join(inputs.read(common.relative(common.ROOT, row["path"]),
                                   dict(bytes=row["bytes"], sha256=row["sha256"]))
                       for row in lock["source_parts"])
    need(literal == source, "whole computed3439 source equals all complete published literal parts")
    checker_paths = contract["basis_checker_paths"]
    structure = inputs.module(common.relative(common.ROOT, checker_paths["structure"]),
                              "retained3439_original_block_checker",
                              contract["repository_inputs"][checker_paths["structure"]])
    calls = inputs.module(common.relative(common.ROOT, checker_paths["calls"]),
                          "retained3439_original_call_checker",
                          contract["repository_inputs"][checker_paths["calls"]])
    ssa = inputs.module(common.relative(common.ROOT, checker_paths["ssa"]),
                        "retained3439_original_ssa_capacity_checker",
                        contract["repository_inputs"][checker_paths["ssa"]])
    need(ssa.LIMIT == 2047, "unchanged original per-function SSA slot capacity")
    structure.check_function(target, current["definitions"][target])
    for name in retained_helpers:
        structure.check_function(name, current["definitions"][name])
    external = calls.check_calls(
        {name: body.decode("ascii") for name, body in previous["definitions"].items()},
        {name: body.decode("ascii") for name, body in current["definitions"].items()})
    core_slots = {name: ssa.highest_slot(body) for name, body in current["definitions"].items()}
    need(all(value <= ssa.LIMIT for value in core_slots.values()), "every current core function respects original SSA limit")
    reached, outside = {}, set()
    def visit(name):
        if name not in current["definitions"]:
            outside.add(name)
            return
        if name in reached:
            return
        reached[name] = identity(current["definitions"][name])
        for called in current["calls"][name]:
            visit(called)
    for name in retained_helpers:
        visit(name)
    need(target not in reached and len(reached) == 532
         and dict(sorted(reached.items())) == lock["complete_retained_closure"]
         and sorted(outside) == lock["retained_external_helpers"],
         "all532 complete retained dependencies and both original external interfaces")
    owner_path, original_owner_path = contract["owners_path"], contract["original_owners_path"]
    owner = inputs.read(common.relative(common.ROOT, owner_path), lock["Owner"])
    original_owner = inputs.read(common.relative(common.ROOT, original_owner_path), lock["original_Owner"])
    owner_inverse(original_owner, owner, lock)
    parsed_owner, parsed_original_owner = builder.parse_source(owner, unit=True), builder.parse_source(original_owner, unit=True)
    need(list(parsed_owner["definitions"]) == list(parsed_original_owner["definitions"])
         and len(parsed_owner["definitions"]) == 10 and parsed_owner["exports"] == parsed_original_owner["exports"] == ["step", "close"],
         "ten complete original Owner definitions and exact two exports")
    owner_slots = {}
    for name, body in parsed_owner["definitions"].items():
        need(parsed_owner["signatures"][name] == parsed_original_owner["signatures"][name],
             "whole defined Owner ABI unchanged: " + name)
        structure.check_function(name, body)
        owner_slots[name] = ssa.highest_slot(body)
        need(owner_slots[name] <= ssa.LIMIT, "whole Owner SSA bound: " + name)
    owner_imports = {name: [[value.decode("ascii") for value in part] for part in signature]
                     for name, signature in parsed_owner["imports"].items()}
    need(owner_imports == lock["Owner_imports"] and len(owner_imports) == 20,
         "all twenty complete candidate Owner imports")
    for name, signature in parsed_owner["imports"].items():
        need(name in current["signatures"] and current["signatures"][name] == signature,
             "whole Owner import matches actual current3439 ABI: " + name)
    output.mkdir(parents=True, exist_ok=False)
    common.write_new(output / "aggregate.hepta", source)
    helper_identities = {name: identity(current["definitions"][name]) for name in retained_helpers}
    report = dict(schema="heptatorch.retained3439-Int64.complete-Python-composition.v1",
        status="PASS_COMPLETE_RETAINED_BOOL_ORDINARY57_INT64_3439_COMPOSITION",
        parent=identity(parent), source=identity(source), functions=3439,
        unchanged_original_functions=3438, added_functions=[], changed_functions=[target],
        target=target, target_before=identity(before), target_after=identity(after), target_offset=offset,
        complete_parent_inverse=True, whole_parent_global_inverse=True,
        whole_parent_coordinate_inverse=True, all_original_function_order_preserved=True,
        all_original_function_ABIs_preserved=True, whole_published_candidate_parts_equal=True,
        preserved_retained_helper_names=retained_helpers,
        complete_helper_identities=helper_identities, complete_retained_dependency_closure=dict(sorted(reached.items())),
        retained_external_helpers=sorted(outside), original_call_DAG_and_arity_checked=True,
        original_external_interfaces=external,
        original_block_checker_executed=True, original_ssa_slot_checker_executed=True,
        original_ssa_limit=ssa.LIMIT, complete_core_functions_SSA_checked=len(core_slots),
        maximum_core_highest_ssa_slot=max(core_slots.values()),
        complete_retained_helper_ssa_slots={name: core_slots[name] for name in retained_helpers},
        complete_target_highest_ssa_slot=core_slots[target],
        original_Owner_source=identity(original_owner), Owner_source=identity(owner),
        whole_original_Owner_global_inverse=True, whole_original_Owner_coordinate_inverse=True,
        Owner_defined_functions=10, complete_Owner_import_ABIs=owner_imports,
        complete_Owner_highest_ssa_slots=owner_slots, Owner_declared_ABIs_preserved=True,
        source_lock=identity(lock_raw), complete_inputs=inputs.finish(),
        HIA_VM_executed=False, native_executed=False, Torch_executed=False,
        application_executed=False, runtime_qualified=False,
        other_image_qualification_transferred=False, full_pytorch_rewrite_complete=False,
        independent_Int64_argument_patch_included=True, qualification="HOLD")
    save(output / "source-admission.json", report)
    return report


def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base", type=Path, required=True)
    args = parser.parse_args()
    contract = decode(read(HERE / "contract.json")[0])
    result = compose(args.parent.absolute(), args.output.absolute(), args.base.absolute(), contract)
    print(common.canonical({key: result[key] for key in ("status", "source", "functions", "Owner_source", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
