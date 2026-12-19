"""Recompose fixed main3692 through all32 whole-source edits and original source checks."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "926f7291dc25ab101ccda7003ccfa5ec9effcedcfa3f2e2363da9f1ba3a6a9b8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3722_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save


import argparse


def joined_parts(inputs, rows, expected):
    need(isinstance(rows, list) and len(rows) == 4, "four complete published source parts")
    pieces, offset = [], 0
    for ordinal, row in enumerate(rows):
        need(type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and type(row["offset"]) is int and row["offset"] == offset,
             "complete source part order and contiguous offset")
        raw = inputs.read(common.relative(common.ROOT, row["path"]),
                          dict(bytes=row["bytes"], sha256=row["sha256"]))
        pieces.append(raw)
        offset += len(raw)
    whole = b"".join(pieces)
    need(identity(whole) == expected and offset == expected["bytes"],
         "complete published source, without separators or omitted bytes")
    return whole


def declared_inputs(inputs, contract):
    lock_raw = inputs.read(HERE / "source-lock.json", contract["local_inputs"]["source-lock.json"])
    lock = decode(lock_raw)
    need(lock["schema"] == "heptatorch.main_ordinary3722.complete-source-lock.v1"
         and lock["source"] == common.SOURCE == contract["candidate"]
         and lock["parent"] == contract["parent"]
         and lock["functions"] == contract["functions"] == 3722
         and lock["parent_functions"] == 3692 and lock["unchanged_original_functions"] == 3690
         and lock["highest_ssa_slot_limit"] == 2047
         and lock["Owner"] == contract["Owner_source"] == contract["original_Owner_source"]
         and lock["Owner_defined_functions"] == 10 and len(lock["Owner_imports"]) == 19
         and lock["latest_retained_layer_included"] is False,
         "independent exact main3692-to3722 source contract and original literal Owner")
    documents = {}
    for key in ("source_index", "parent_index", "composition"):
        row = lock[key]
        raw = inputs.read(common.relative(common.ROOT, row["path"]),
                          dict(bytes=row["bytes"], sha256=row["sha256"]))
        documents[key] = decode(raw)
    source_index, parent_index, composition = (
        documents["source_index"], documents["parent_index"], documents["composition"])
    need(source_index["source"] == common.SOURCE and source_index["functions"] == 3722
         and source_index["parents"]["main"] == parent_index["source"] == lock["parent"]
         and parent_index["functions"] == 3692
         and parent_index["fixed_commit"] == lock["parent_fixed_commit"]
         and composition["source"] == common.SOURCE and composition["functions"] == 3722
         and composition["parents"] == source_index["parents"]
         and composition["replaced"] == lock["changed_functions"] == ["backward_command", "gradient_assign"]
         and composition["added"] == lock["added_functions"] and len(lock["added_functions"]) == 30
         and composition["unchanged_main_functions"] == 3690
         and composition["complete_derivation"] == lock["complete_derivation"]
         and len(lock["complete_derivation"]) == lock["whole_source_stage_count"] == 32
         and composition["whole_source_global_and_coordinate_inverse"] is True
         and composition["final_MSE_rank_guard_unchanged"] is True
         and composition["whole_call_ABI_and_DAG"]["external"] == lock["complete_external_interfaces"]
         and composition["whole_call_ABI_and_DAG"]["whole_call_sites"] == lock["complete_core_call_sites"]
         and all(composition[key] is False for key in
                 ("Python_executed", "HIA_VM_executed", "native_executed", "Torch_executed", "whole_PyTorch_complete")),
         "whole original hosted composition is fixed source provenance, not inherited execution")
    keys = ("ordinal", "offset", "blob", "bytes", "sha256")
    for name, index in (("source_parts", source_index), ("parent_parts", parent_index)):
        need([{key: row[key] for key in keys} for row in lock[name]]
             == [{key: row[key] for key in keys} for row in index["parts"]],
             "all complete literal part records and exact published ordering")
    return lock_raw, lock, composition


def verify_report_parts(inputs, output, report_raw):
    index_raw = inputs.read(output / "source-admission.parts/index.json")
    index = decode(index_raw)
    need(index["schema"] == "heptatorch.complete-report-ordered-parts.v1"
         and index["whole_path"] == "source-admission.json"
         and index["whole"] == identity(report_raw)
         and index["encoding"] == "utf-8" and index["maximum_part_bytes"] == 900000
         and index["join"] == "concatenate complete part bytes in ordinal order without separators"
         and type(index["parts_count"]) is int and index["parts_count"] == len(index["parts"])
         and index["parts_count"] > 0,
         "complete whole composition report and explicit ordered lossless part index")
    assembled, offset = [], 0
    for ordinal, row in enumerate(index["parts"]):
        expected_path = "source-admission.parts/part-" + str(ordinal).zfill(3) + ".txt"
        need(type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and type(row["offset"]) is int and row["offset"] == offset and row["path"] == expected_path
             and type(row["bytes"]) is int and 0 < row["bytes"] <= 900000,
             "canonical complete report part order, offset and original bounded member")
        raw = inputs.read(common.relative(output, row["path"]),
                          dict(bytes=row["bytes"], sha256=row["sha256"]))
        raw.decode("utf-8")
        assembled.append(raw)
        offset += len(raw)
    need(offset == len(report_raw) and b"".join(assembled) == report_raw,
         "every complete report byte restored exactly; no summary substituted for whole report")
    return dict(index=identity(index_raw), complete_index=index, whole=identity(report_raw),
                all_parts_reassembled_byte_equal=True)


def save_report_with_parts(output, report):
    save(output / "source-admission.json", report)
    original, original_fact = read(output / "source-admission.json")
    original.decode("utf-8")
    rows, offset = [], 0
    while offset < len(original):
        end = min(offset + 900000, len(original))
        while end < len(original) and (original[end] & 192) == 128:
            end -= 1
        need(end > offset, "positive whole UTF8 report part")
        raw = original[offset:end]
        raw.decode("utf-8")
        path = "source-admission.parts/part-" + str(len(rows)).zfill(3) + ".txt"
        common.write_new(common.relative(output, path), raw)
        rows.append(dict(ordinal=len(rows), offset=offset, path=path, **identity(raw)))
        offset = end
    index = dict(schema="heptatorch.complete-report-ordered-parts.v1",
                 whole_path="source-admission.json", whole=identity(original), encoding="utf-8",
                 maximum_part_bytes=900000,
                 join="concatenate complete part bytes in ordinal order without separators",
                 parts_count=len(rows), parts=rows)
    save(output / "source-admission.parts/index.json", index)
    check = common.Inputs()
    verify_report_parts(check, output, original)
    check.finish()
    need(read(output / "source-admission.json") == (original, original_fact),
         "full original report unchanged after lossless sidecar creation")


def compose(parent_path, output, base, contract):
    inputs = common.bind_inputs(base, contract)
    lock_raw, lock, published = declared_inputs(inputs, contract)
    parent = inputs.read(parent_path, lock["parent"])
    need(joined_parts(inputs, lock["parent_parts"], lock["parent"]) == parent,
         "entire independently reconstructed main3692 equals all published parent parts")
    builder_path = contract["affinity_builder_path"]
    builder = inputs.module(common.relative(common.ROOT, builder_path), "main3722_original_complete_parser",
                            contract["repository_inputs"][builder_path])
    need(builder.LIMITS == contract["source_partition_limits"]
         and builder.SUPPORT["owners"] == lock["Owner"]["sha256"]
         and builder.SUPPORT["rng03"] == lock["rng"]["sha256"],
         "every original source budget and both unchanged support modules")
    checkers = {}
    for key in ("structure", "calls", "ssa"):
        path = contract["basis_checker_paths"][key]
        checkers[key] = inputs.module(common.relative(common.ROOT, path), "main3722_original_" + key,
                                     contract["repository_inputs"][path])
    structure, calls, ssa = checkers["structure"], checkers["calls"], checkers["ssa"]
    need(ssa.LIMIT == 2047, "unchanged original per-function SSA slot capacity")
    previous = builder.parse_source(parent)
    need(previous["functions"] == 3692, "whole original main function population")
    source, stage_facts = parent, []
    steps = lock["complete_derivation"]
    names = lock["changed_functions"] + lock["added_functions"]
    need(len(names) == len(set(names)) == 32, "two distinct replacements and thirty distinct additions")
    for ordinal, row in enumerate(steps):
        before, after = row["before"].encode("ascii"), row["after"].encode("ascii")
        at = row["offset_in_stage"]
        need(type(at) is int and 0 <= at <= len(source)
             and row["name"] == names[ordinal] and identity(source) == row["original"],
             "exact whole intermediate source and named stage")
        structure.check_function(row["name"], after)
        if ordinal < 2:
            need(row["kind"] == "replace" and before
                 and previous["definitions"][row["name"]] == before
                 and source.count(before) == 1 and source.find(before) == at,
                 "complete original main replacement at the unique fixed coordinate")
            structure.check_function(row["name"], before)
        else:
            need(row["kind"] == "append" and before == b"" and at == len(source)
                 and row["name"] not in previous["definitions"],
                 "new complete function appended only at the exact whole-source end")
        source = source[:at] + after + source[at+len(before):]
        need(identity(source) == row["derived"], "whole complete forward stage identity")
        stage_facts.append(dict(ordinal=ordinal, kind=row["kind"], name=row["name"], offset=at,
                                before_body=identity(before), after_body=identity(after),
                                original=row["original"], derived=row["derived"]))
    need(identity(source) == common.SOURCE
         and joined_parts(inputs, lock["source_parts"], common.SOURCE) == source,
         "computed whole3722 source exactly equals every published candidate byte")
    global_inverse = coordinate_inverse = source
    for row in reversed(steps):
        before, after, at = row["before"].encode("ascii"), row["after"].encode("ascii"), row["offset_in_stage"]
        need(identity(global_inverse) == identity(coordinate_inverse) == row["derived"]
             and global_inverse.count(after) == 1 and coordinate_inverse[at:at+len(after)] == after,
             "both complete inverse stage contexts")
        global_inverse = global_inverse.replace(after, before, 1)
        coordinate_inverse = coordinate_inverse[:at] + before + coordinate_inverse[at+len(after):]
        need(identity(global_inverse) == identity(coordinate_inverse) == row["original"],
             "both complete intermediate inverse identities")
    need(global_inverse == coordinate_inverse == parent, "both complete main3692 source inverses")
    current = builder.parse_source(source)
    need(current["functions"] == 3722
         and list(current["definitions"]) == list(previous["definitions"]) + lock["added_functions"],
         "every original function in original order followed by the thirty exact additions")
    replacement = {row["name"]: row["after"].encode("ascii") for row in steps[:2]}
    body_checks = {}
    for name, original in previous["definitions"].items():
        need(current["definitions"][name] == replacement.get(name, original)
             and current["signatures"][name] == previous["signatures"][name],
             "exact changed or unchanged whole main body and original ABI: " + name)
        body_checks[name] = dict(original=identity(original), current=identity(current["definitions"][name]),
                                 unchanged=name not in replacement, ABI_unchanged=True)
    for row in steps[2:]:
        need(current["definitions"][row["name"]] == row["after"].encode("ascii"),
             "every entire appended function")
    external = calls.check_calls(
        {name: body.decode("ascii") for name, body in previous["definitions"].items()},
        {name: body.decode("ascii") for name, body in current["definitions"].items()})
    need(external == lock["complete_external_interfaces"],
         "all original external interfaces, full current call arities and acyclic call graph")
    core_slots = {}
    for name, body in current["definitions"].items():
        structure.check_function(name, body)
        core_slots[name] = ssa.highest_slot(body)
        need(core_slots[name] <= ssa.LIMIT, "original SSA bound for every current function: " + name)
    actual_calls = sum(len(builder.CALL.findall(body)) for body in current["definitions"].values())
    actual_edges = sum(sum(target in current["definitions"] for target in targets)
                       for targets in current["calls"].values())
    need(actual_calls == lock["complete_core_call_sites"] == 41385
         and actual_edges == published["whole_call_ABI_and_DAG"]["unique_internal_edges"],
         "all current call occurrences and unique internal edges")
    owner = inputs.read(common.relative(common.ROOT, contract["owners_path"]), lock["Owner"])
    rng = inputs.read(common.relative(common.ROOT, contract["rng_path"]), lock["rng"])
    parsed_owner, parsed_rng = builder.parse_source(owner, unit=True), builder.parse_source(rng, unit=True)
    need(parsed_owner["functions"] == 10 and parsed_owner["exports"] == lock["Owner_exports"] == ["step", "close"]
         and parsed_rng["functions"] == 18, "complete unchanged support definitions and Owner exports")
    owner_imports = {name: [[value.decode("ascii") for value in part] for part in signature]
                     for name, signature in parsed_owner["imports"].items()}
    need(owner_imports == lock["Owner_imports"] and len(owner_imports) == 19,
         "nineteen complete original Owner import ABIs")
    for name, signature in parsed_owner["imports"].items():
        need(name in current["signatures"] and current["signatures"][name] == signature,
             "original Owner import matches actual3722 ABI: " + name)
    support_slots = {}
    for module_name, parsed in (("owners", parsed_owner), ("rng03", parsed_rng)):
        support_slots[module_name] = {}
        for name, body in parsed["definitions"].items():
            structure.check_function(name, body)
            slot = ssa.highest_slot(body)
            need(slot <= ssa.LIMIT, "original support SSA capacity: " + module_name + "/" + name)
            support_slots[module_name][name] = slot
    output.mkdir(parents=True, exist_ok=False)
    common.write_new(output / "aggregate.hepta", source)
    report = dict(schema="heptatorch.main_ordinary3722.complete-Python-composition.v1",
        status="PASS_COMPLETE_MAIN_ORDINARY3722_COMPOSITION", parent=identity(parent), source=identity(source),
        functions=3722, original_functions=3692, unchanged_original_functions=3690,
        changed_functions=lock["changed_functions"], added_functions=lock["added_functions"],
        complete_source_stages=stage_facts, complete_original_body_checks=body_checks,
        complete_parent_inverse=True, whole_parent_global_inverse=True, whole_parent_coordinate_inverse=True,
        all_original_function_order_preserved=True, all_original_function_ABIs_preserved=True,
        whole_published_parent_parts_equal=True, whole_published_candidate_parts_equal=True,
        final_MSE_rank_guard_unchanged=True, original_call_DAG_and_arity_checked=True,
        original_external_interfaces=external, complete_core_call_sites=actual_calls,
        complete_unique_internal_call_edges=actual_edges, original_block_checker_executed=True,
        complete_core_functions_block_checked=len(core_slots), original_ssa_slot_checker_executed=True,
        original_ssa_limit=ssa.LIMIT, complete_core_functions_SSA_checked=len(core_slots),
        maximum_core_highest_ssa_slot=max(core_slots.values()), complete_core_highest_ssa_slots=core_slots,
        Owner_source=identity(owner), original_Owner_source=identity(owner), Owner_defined_functions=10,
        complete_Owner_import_ABIs=owner_imports, whole_original_Owner_bytes_preserved=True,
        rng_source=identity(rng), complete_support_highest_ssa_slots=support_slots,
        source_lock=identity(lock_raw), published_composition=lock["composition"],
        complete_inputs=inputs.finish(), HIA_VM_executed=False, native_executed=False, Torch_executed=False,
        application_executed=False, runtime_qualified=False, other_image_qualification_transferred=False,
        latest_retained_layer_included=False, full_pytorch_rewrite_complete=False, qualification="HOLD")
    save_report_with_parts(output, report)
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
    print(common.canonical({key: result[key] for key in
          ("status", "source", "functions", "Owner_source", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
