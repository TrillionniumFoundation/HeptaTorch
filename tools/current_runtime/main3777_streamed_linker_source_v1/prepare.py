"""Recompose and admit the complete published main3777 source and its exact Owner.
This entry executes Python source checks only. It does not run HIA or native tools.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK_PIN = {"bytes":27255,"sha256":"171e4ed0ff5b2995ac8d07f2ea987d8ddde135ccf42138c7275d8182fd99ff94"}
BUILDER_PIN = {"bytes":18770,"sha256":"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"}
SOURCE = {"bytes": 12194906, "sha256": "038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}


def need(value, message):
    if not value:
        raise ValueError("fixed main3777 source preparation: " + message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def physical(path):
    row = path.stat()
    need(stat.S_ISREG(row.st_mode) and row.st_nlink == 1, "regular single-link source: " + str(path))
    return {"device": row.st_dev, "inode": row.st_ino, "mode": row.st_mode,
            "links": row.st_nlink, "bytes": row.st_size,
            "mtime_ns": row.st_mtime_ns, "ctime_ns": row.st_ctime_ns}


def bootstrap_builder():
    path = HERE / "build_portable.py"
    need(not path.is_symlink(), "fixed builder is not a symlink")
    before = physical(path)
    raw = path.read_bytes()
    need(identity(raw) == BUILDER_PIN and physical(path) == before, "complete fixed builder and physical file")
    module = types.ModuleType("main3777_original_portable_builder")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(module.read_file(path) == raw and physical(path) == before, "builder unchanged during import")
    return module


class Inputs:
    def __init__(self, root, builder):
        self.root, self.builder, self.records = root, builder, {}

    def read(self, path, expected=None):
        path = Path(path)
        relative = path.relative_to(self.root).as_posix()
        safe = self.builder.relative(self.root, relative)
        need(safe == path and not safe.is_symlink(), "exact source path within producer root")
        before = physical(safe)
        raw = self.builder.read_file(safe)
        need(physical(safe) == before, "source physical identity unchanged during read")
        current = {"path": relative, "identity": identity(raw), "physical": before}
        if expected is not None:
            need(current["identity"] == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
                 "complete pinned input: " + relative)
        if relative in self.records:
            need(current == self.records[relative], "same complete source file reread: " + relative)
        self.records[relative] = current
        return raw

    def relative(self, name, expected=None):
        return self.read(self.builder.relative(self.root, name), expected)

    def module(self, name, label, expected):
        path = self.builder.relative(self.root, name)
        raw = self.read(path, expected)
        module = types.ModuleType(label)
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        need(self.read(path, expected) == raw, "whole imported source remains unchanged")
        return module

    def finish(self):
        for name, row in list(self.records.items()):
            self.relative(name, row["identity"])
        return dict(sorted(self.records.items()))


def join_source(inputs, specification):
    index_raw = inputs.relative(specification["index"]["path"], specification["index"])
    index = decode(index_raw)
    need(index["schema"] == specification["schema"]
         and index["source"] == specification["source"]
         and index["functions"] == specification["functions"]
         and len(index["parts"]) == len(specification["parts"]),
         "complete fixed source index and population")
    pieces, offset = [], 0
    for ordinal, (row, actual) in enumerate(zip(specification["parts"], index["parts"])):
        need(row["ordinal"] == actual[specification["ordinal_key"]] == ordinal
             and row["offset"] == actual["offset"] == offset
             and row["blob"] == actual[specification["blob_key"]]
             and row["bytes"] == actual["bytes"] and row["sha256"] == actual["sha256"],
             "exact indexed source part range, order and complete identity")
        if "path" in actual:
            need(actual["path"] == row["path"], "published complete part path")
        raw = inputs.relative(row["path"], row)
        raw.decode("ascii", "strict")
        pieces.append(raw)
        offset += len(raw)
    source = b"".join(pieces)
    need(offset == len(source) and identity(source) == specification["source"],
         "whole source reconstructed without gaps or overlaps")
    return source, index_raw


EXPECTED_EXTERNAL = {"cg_putw": [3], "rng_next": [1], "rng_next64": [1],
                     "rng_restore": [3], "rng_seed": [2], "rng_unit32": [1],
                     "rng_unit64": [1], "round_bf16": [1], "round_f16": [1]}


def abi(signature):
    return [[item.decode("ascii") for item in part] for part in signature]


def function_fact(name, body, signature, ordinal, builder):
    called = [value.decode("ascii") for value in builder.CALL.findall(body)]
    need(len(called) == body.count(b" = call("), "every complete actual call: " + name)
    return dict(name=name, ordinal=ordinal, body=identity(body),
                header=body.split(b"\n", 1)[0].decode("ascii") + "\n",
                ABI=abi(signature), instructions=body.count(b" = "),
                blocks=len(re.findall(rb"^block ", body, re.M)),
                calls=[[target, count] for target, count in sorted(Counter(called).items())],
                call_sites=len(called))


def prepare(output, producer_root):
    need(producer_root == ROOT and producer_root.is_dir(), "exact producer checkout root")
    builder = bootstrap_builder()
    inputs = Inputs(producer_root, builder)
    lock_raw = inputs.read(HERE / "source-lock.json", LOCK_PIN)
    lock = decode(lock_raw)
    need(lock["schema"] == "heptatorch.main3777.portable-source-preparation-lock.v1"
         and lock["source"] == SOURCE and lock["functions"] == 3777
         and lock["units"] == 63 and lock["core_groups"] == 61,
         "exact complete preparation lock")
    for path, expected in lock["core_component_files"].items():
        inputs.relative(path, expected)
    inputs.read(Path(__file__))
    inputs.relative(lock["builder_path"], BUILDER_PIN)
    inputs.relative(lock["partitioner_path"], lock["current_files"][lock["partitioner_path"]])
    need(builder.LIMITS == lock["original_builder_limits"]
         and builder.SUPPORT["owners"] == lock["Owner_source"]["sha256"]
         and builder.SUPPORT["rng03"] == lock["RNG_source"]["sha256"],
         "unchanged original portable parser, limits and exact support pins")
    plan_raw = inputs.relative(lock["source_plan_path"], lock["current_files"][lock["source_plan_path"]])
    plan = decode(plan_raw)
    config = decode(inputs.relative(lock["config_path"], lock["current_files"][lock["config_path"]]))
    need(plan["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"
         and plan["source"] == SOURCE and plan["complete_function_count"] == 3777
         and plan["units_planned"] == 63 and plan["total_native_defined_functions"] == 3805
         and plan["global_exports"] == 3788 and plan["complete_import_declarations_checked"] == 5513
         and plan["complete_grouping"]["complete_config"] == config
         and plan["unchanged_original_builder_limits"] == builder.LIMITS
         and plan["unchanged_original_packing_limits"] == lock["original_packing_limits"]
         and len(plan["complete_grouping"]["complete_groups"]) == 61
         and plan["all_core_bodies_matched"] is True
         and plan["whole_original_support_units_unchanged"] is True,
         "exact actual emitted63 plan, complete grouping, support and original limits")
    need(plan["source_call_prediction"]["all_calls"] == 42250
         and plan["source_call_prediction"]["external_calls"] == 38026
         and plan["source_call_prediction"]["original_strict_threshold"] == 32768
         and plan["source_call_prediction"]["original_global_prediction_accepted"] is False
         and not (38026 < 32768)
         and plan["native_linker_requirement"] == lock["native_linker_requirement"]
         and plan["native_linker_requirement"]["qualification"] == "HOLD"
         and plan["native_linker_requirement"]["actual_binary_identity"] is None,
         "old global prediction is refused; no unreceived native qualification")
    parent_main, _ = join_source(inputs, lock["parents"]["main"])
    parent_donor, _ = join_source(inputs, lock["parents"]["donor"])
    composer = inputs.module(lock["core_composer"]["path"], "main3777_exact_published_composer",
                             lock["core_composer"])
    candidate, composed_owner, composition = composer.compose(parent_main.decode("ascii"), parent_donor.decode("ascii"))
    source, owner_raw = candidate.encode("ascii"), composed_owner.encode("ascii")
    del parent_main, parent_donor, candidate, composed_owner
    published, index_raw = join_source(inputs, lock["source_parts"])
    need(source == published and identity(source) == SOURCE
         and identity(owner_raw) == lock["Owner_source"],
         "actual whole two-parent composition equals all five published parts and exact Owner")
    del published
    need(index_raw == inputs.relative(lock["source_parts"]["published_index"]["path"],
                                      lock["source_parts"]["published_index"]),
         "whole copied source index equals the fixed published source index")
    need(owner_raw == inputs.relative(lock["owners_path"], lock["Owner_source"]),
         "entire composed26483 Owner equals frozen support module")
    need(composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and composition["source"] == SOURCE and composition["Owner_source"] == lock["Owner_source"]
         and composition["functions"] == 3777 and composition["original_functions"] == 3727
         and len(composition["added"]) == 50 and len(composition["changed"]) == 8
         and composition["all348_main_added_bodies_unchanged"] is True
         and composition["all3727_main_ABIs_unchanged"] is True
         and all(composition[key] is True for key in
                 ("whole_global_forward", "whole_global_inverse", "whole_coordinate_inverse"))
         and len(composition["complete_body_checks"]) == 3727,
         "complete original main preservation and all composition inverses")
    parsed = builder.parse_source(source)
    need({key: parsed[key] for key in ("functions", "blocks", "instructions")} ==
         {"functions": 3777, "blocks": 40065, "instructions": 171456},
         "all complete actual main3777 source counts")
    checker_paths = lock["basis_checker_paths"]
    structure = inputs.module(checker_paths["structure"],
                              "main3777_original_structure_checker",
                              lock["core_component_files"][checker_paths["structure"]])
    calls = inputs.module(checker_paths["calls"],
                          "main3777_original_call_checker",
                          lock["core_component_files"][checker_paths["calls"]])
    ssa = inputs.module(checker_paths["ssa"],
                        "main3777_original_ssa_slot_checker",
                        lock["core_component_files"][checker_paths["ssa"]])
    need(ssa.LIMIT == 2047, "unchanged original per-function SSA slot limit")
    core, slots = [], {}
    for ordinal, (name, body) in enumerate(parsed["definitions"].items()):
        structure.check_function(name, body)
        slots[name] = ssa.highest_slot(body)
        need(slots[name] <= ssa.LIMIT, "original SSA slot capacity: " + name)
        core.append(function_fact(name, body, parsed["signatures"][name], ordinal, builder))
    text = {name: body.decode("ascii") for name, body in parsed["definitions"].items()}
    external = calls.check_calls(text, text)
    need(external == EXPECTED_EXTERNAL,
         "all original current core call arities, acyclic graph and exact nine external interfaces")
    support, support_slots, providers, exported = [], {}, dict(parsed["signatures"]), set(parsed["definitions"])
    for name, path, expected in (
        ("rng03", lock["rng_path"], lock["RNG_source"]),
        ("owners", lock["owners_path"], lock["Owner_source"]),
    ):
        raw = inputs.relative(path, expected)
        unit = builder.parse_source(raw, unit=True)
        definitions, unit_slots = [], {}
        for ordinal, (fn, body) in enumerate(unit["definitions"].items()):
            structure.check_function(fn, body)
            unit_slots[fn] = ssa.highest_slot(body)
            need(unit_slots[fn] <= ssa.LIMIT, "original support SSA slot capacity: " + name + "::" + fn)
            definitions.append(function_fact(fn, body, unit["signatures"][fn], ordinal, builder))
        for fn in unit["exports"]:
            need(fn not in exported, "unique current global provider: " + fn)
            exported.add(fn)
            providers[fn] = unit["signatures"][fn]
        for fn, signature in unit["imports"].items():
            need(fn in providers and providers[fn] == signature,
                 "complete original support import ABI bound to actual current provider: " + name + "::" + fn)
        if name == "owners":
            need(unit["functions"] == 10 and unit["exports"] == ["step", "close"]
                 and len(unit["imports"]) == 21
                 and {"retainedfreed57_v1_prepare", "saved6prefix_v1_prepare"}.issubset(unit["imports"]),
                 "exact26483-byte21-import Owner; every import ABI is bound to the merged core")
        support_slots[name] = unit_slots
        support.append(dict(name=name, source=identity(raw), functions=unit["functions"],
                            blocks=unit["blocks"], instructions=unit["instructions"],
                            complete_defined_function_order=list(unit["definitions"]),
                            exports=unit["exports"], imports={fn: abi(sig) for fn, sig in unit["imports"].items()},
                            definitions=definitions))
    facts_path = lock["facts_path"]
    facts_raw = inputs.relative(facts_path, lock["current_files"][facts_path])
    facts = decode(facts_raw)
    rebuilt = dict(schema="heptatorch.complete-module-qualified-call-cost-facts.v1",
                   source=SOURCE, core=core,
                   aggregate={key: parsed[key] for key in ("functions", "blocks", "instructions")},
                   support=support, exact_original_scoped_parser=lock["original_scoped_parser"],
                   complete_body_bytes_preserved=True,
                   native_executed=False, actual_ELF_relocation_rows_received=False)
    need(rebuilt == facts and identity(builder.json_bytes(rebuilt)) ==
         plan["complete_grouping"]["complete_facts_identity"],
         "every actual current body, header, ABI, order and callee multiplicity matches complete frozen facts")
    need(len(core) == 3777 and sum(row["functions"] for row in support) == 28
         and len(exported) == 3788,
         "complete module-qualified function population and unique global exports")
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(source)
    (output / "owners.hepta").write_bytes(owner_raw)
    need(builder.read_file(output / "aggregate.hepta") == source
         and builder.read_file(output / "owners.hepta") == owner_raw,
         "whole candidate and exact Owner output readback")
    composition_parts = composer.write_report(output / "composition.json", composition)
    need(composition_parts["whole"] == identity((output / "composition.json").read_bytes()),
         "complete composition report and its ordered parts")
    report = dict(schema="heptatorch.main3777.complete-literal-source-admission.v1",
        status="PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY",
        source=SOURCE, functions=3777, blocks=40065, instructions=171456,
        source_index=identity(index_raw),
        actual_two_parent_composition_executed=True,
        complete_composition_report=composition_parts["whole"],
        complete_composition_report_path="composition.json",
        complete_composition_parts=composition_parts,
        complete_plan=identity(plan_raw),
        complete_preparation_lock=identity(lock_raw),
        all348_main_added_bodies_unchanged=True, all3727_main_ABIs_unchanged=True,
        published_literal_parts_equal=True, complete_original_body_facts_equal=True,
        complete_original_facts=identity(facts_raw),
        complete_rebuilt_facts=identity(builder.json_bytes(rebuilt)),
        complete_core_highest_ssa_slots=slots, complete_support_highest_ssa_slots=support_slots,
        original_block_checker_executed=True, original_ssa_slot_checker_executed=True,
        original_ssa_slot_limit=ssa.LIMIT,
        original_call_DAG_and_arity_checked=True, exact_external_interfaces=external,
        Owner_source=lock["Owner_source"], RNG_source=lock["RNG_source"],
        complete_support_import_ABIs={row["name"]: row["imports"] for row in support},
        independent_support_definitions=28, unique_global_exports=3788,
        old_global_prediction_accepted=False,
        complete_inputs=inputs.finish(), all_inputs_unchanged=True,
        Python_executed=True, HIA_VM_executed=False, native_executed=False,
        Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    composer.write_report(output / "source-admission.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--producer-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.output.absolute(), args.producer_root.resolve())
    print(json.dumps({key: result[key] for key in
                     ("status", "source", "functions", "Owner_source", "native_executed")},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
