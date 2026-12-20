"""Run exact3908 exp source preflight with unchanged parent, builders and bounds."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import zlib

MANIFEST_PIN = {"bytes":71275,"sha256":"6803cf5e82b1af4beb3d8026bb0e746cdebb28333778df6948663d72f07ea827"}
MANIFEST_PATH = "tools/current_runtime/main3908_exp_preflight_v1/input-pins.json"
SOURCE_NS = "tools/current_runtime/main3908_exp_source_v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_NAMES = (
    "input-custody-before.json", "prepared/source/composition.json",
    "prepared/source/source-admission.json", "prepared/source/source-admission.json.parts/index.json",
    "prepared/partition/manifest.json", "prepared/partition/partition.json",
    "prepared/independent-check-only/build.json", "prepared/independent-check-only/manifest.json",
    "prepared/report.json", "prepared/report.json.parts/index.json", "prepared/failure.json",
    "input-custody-after.json", "result.json", "workflow-context.json",
    "prepared/parent-preparation/report.json",
    "prepared/parent-preparation/source/composition.json",
    "prepared/parent-preparation/source/source-admission.json",
    "prepared/parent-preparation/source/source-admission.json.parts/index.json")


def need(value, reason):
    if not value:
        raise ValueError("main3908 exp source preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def physical(value):
    return {key: str(getattr(value, key)) for key in FIELDS}


def read(path):
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical whole-file path " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link file " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    states = [physical(value) for value in (before, opened, closed, path.lstat())]
    need(all(value == states[0] for value in states) and len(raw) == before.st_size,
         "stable whole physical file " + str(path))
    return raw, states[0]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode("ascii")
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path)[0] == raw, "whole output readback " + str(path))
    return raw


def context():
    names = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")
    return {key: os.environ[key] for key in names if key in os.environ}


def verify_inputs(workspace, manifest):
    rows = {}
    for name, pin in manifest["inputs"].items():
        path = workspace / name
        raw, state = read(path)
        need(identity(raw) == pin, "complete fixed input " + name)
        if name.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        rows[name] = dict(identity=identity(raw), physical=state)
    need(len(rows) == manifest["complete_inputs"] == 307 and sum(row["identity"]["bytes"] for row in rows.values()) == manifest["input_bytes"] == 135141144,
         "exact complete input extent")
    return rows


def before(workspace, output, manifest):
    output.mkdir(parents=True, exist_ok=False)
    rows = verify_inputs(workspace, manifest)
    result = dict(schema="heptatorch.main3908.exp.source-preflight.input-custody.v1", phase="before",
                  official_context=context(), manifest=MANIFEST_PIN, complete_inputs=rows,
                  Python_sources_compiled=manifest["Python_source_count"], actual_native_execution=False)
    write(output / "input-custody-before.json", result)
    print(json.dumps(dict(status="PASS_COMPLETE_MAIN3908_EXP_PREFLIGHT_INPUTS", inputs=len(rows),
                          input_bytes=manifest["input_bytes"], native_executed=False), sort_keys=True), flush=True)


def after(workspace, output, manifest):
    old = decode(read(output / "input-custody-before.json")[0])
    current = verify_inputs(workspace, manifest)
    need(old["complete_inputs"] == current, "every complete physical input remains unchanged")
    write(output / "input-custody-after.json",
          dict(schema="heptatorch.main3908.exp.source-preflight.input-custody.v1", phase="after",
               official_context=context(), manifest=MANIFEST_PIN, complete_inputs=current,
               all_inputs_unchanged=True, actual_native_execution=False))
    names = ("prepared/report.json", "prepared/source/composition.json",
             "prepared/source/source-admission.json", "prepared/partition/partition.json",
             "prepared/partition/manifest.json", "prepared/independent-check-only/build.json",
             "prepared/independent-check-only/manifest.json",
             "prepared/parent-preparation/report.json")
    raws = {name:read(output / name)[0] for name in names}
    reports = {name:decode(value) for name,value in raws.items()}
    preparation = reports["prepared/report.json"]
    admission = reports["prepared/source/source-admission.json"]
    composition = reports["prepared/source/composition.json"]
    partition = reports["prepared/partition/partition.json"]
    build = reports["prepared/independent-check-only/build.json"]
    parent = reports["prepared/parent-preparation/report.json"]
    metrics = manifest["source_metrics"]
    derivation = manifest["body_derivation"]
    need(preparation["status"] == "PASS_COMPLETE3908_EXP_CPYTHON_SOURCE_AND64_CHECK_ONLY"
         and preparation["source"] == manifest["source"] and preparation["parent"] == manifest["parent"]
         and preparation["functions"] == metrics["functions"]
         and preparation["units_planned"] == metrics["units_planned"]
         and preparation["Owner_source"] == manifest["Owner_source"]
         and preparation["RNG_source"] == manifest["RNG_source"],
         "whole actual preparation source identities")
    need(preparation["source_report"] == identity(raws["prepared/source/source-admission.json"])
         and preparation["partition_report"] == identity(raws["prepared/partition/partition.json"])
         and preparation["independent_build_report"] == identity(raws["prepared/independent-check-only/build.json"])
         and preparation["parent_report"] == identity(raws["prepared/parent-preparation/report.json"])
         and preparation["complete_original_partition_report"] == partition
         and preparation["complete_original_build_report"] == build
         and preparation["complete_original_parent_report"] == parent,
         "all complete current and original parent reports")
    need(parent["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"
         and parent["source"] == manifest["parent"] and parent["functions"] == 3908
         and parent["units_planned"] == 64 and parent["complete_all64_source_bytes_read_back"] is True
         and parent["source_all_calls"] == 43583
         and parent["source_external_calls"] == manifest["original_parent_external_calls"] == 32732
         and parent["strict_global_prediction_accepted"] is True
         and parent["compiler_executed"] is False and parent["native_executed"] is False
         and parent["qualification"] == "HOLD",
         "unchanged complete original3908 parent producer and accepted bounded prediction")
    historical = parent["complete_original_parent_report"]
    need(historical["source_external_call_prediction"] == 40265
         and historical["original_global_prediction_accepted"] is False
         and historical["native_executed"] is False and historical["qualification"] == "HOLD",
         "whole nested original3884 refusal remains preserved")
    need(admission["status"] == "PASS_COMPLETE3908_EXP_SOURCE_ONLY"
         and admission["source"] == manifest["source"] and admission["parent"] == manifest["parent"]
         and admission["functions"] == metrics["functions"]
         and admission["scoped_functions"] == metrics["scoped_definitions"]
         and admission["original_functions"] == admission["original_ABIs_preserved"] == derivation["original_functions"]
         and admission["unchanged_original_bodies"] == derivation["unchanged_original_bodies"]
         and admission["changed_original_bodies"] == derivation["changed_original_bodies"]
         and admission["complete_current_facts_recomputed"] is True
         and admission["current_facts_raw"] == manifest["current_facts_raw"]
         and admission["current_facts_canonical"] == manifest["current_facts_canonical"],
         "actual complete original and candidate body and canonical facts")
    need(admission["complete_parent_global_inverse"] is True
         and admission["complete_parent_coordinate_inverse"] is True
         and len(admission["complete_body_edits"]) == derivation["changed_original_bodies"] == 1
         and admission["complete_body_edits"][0]["name"] == "expf"
         and admission["complete_body_edits"][0]["prefix_bytes_retained"] == derivation["original_guard_prefix_bytes"] == 870
         and len(admission["complete_body_relocations"]) == derivation["unchanged_body_relocations"] == 19
         and all(row["body_changed"] is False for row in admission["complete_body_relocations"])
         and len(admission["complete_parent_unit_bindings"]) == 64
         and len(admission["complete_candidate_unit_bindings"]) == 64
         and sum(row["changed"] for row in admission["complete_candidate_unit_bindings"]) == derivation["changed_units"] == 6
         and sum(not row["changed"] for row in admission["complete_candidate_unit_bindings"]) == derivation["unchanged_units"] == 58,
         "whole arithmetic repair, untouched guards, nineteen unchanged bodies and complete64 units")
    need(admission["complete_original_exp_callers"] == manifest["complete_existing_exp_caller_bindings"]
         and len(admission["complete_original_exp_callers"]) == derivation["existing_exp_callers"] == 16
         and sum(row["multiplicity"] for row in admission["complete_original_exp_callers"]) == derivation["existing_exp_call_sites"] == 17
         and all(row["complete_body_unchanged"] is True for row in admission["complete_original_exp_callers"])
         and admission["every_affected_caller_actual_regression_required"] is True
         and admission["numerical_evidence_is_bounded_SOURCE_only"] is True
         and admission["full_binary32_domain_proved"] is False,
         "all complete existing callers and explicit future native regression boundary")
    need(len(admission["complete_original_source_and_SSA_checks"]) == metrics["scoped_definitions"]
         and all(row["original_structural_checker"] is True and row["highest_ssa_slot"] <= 2047
                 for row in admission["complete_original_source_and_SSA_checks"])
         and len(admission["complete_scoped_calls"]) == metrics["scoped_definitions"]
         and sum(row["calls"] for row in admission["complete_scoped_calls"]) == metrics["all_calls"],
         "every original structural/SSA check and complete typed call/result census")
    need(composition["source"] == manifest["source"] and composition["parent"] == manifest["parent"]
         and composition["unchanged_original_bodies"] == derivation["unchanged_original_bodies"]
         and composition["complete_body_edits"] == admission["complete_body_edits"]
         and composition["complete_body_relocations"] == admission["complete_body_relocations"]
         and composition["complete_original_exp_callers"] == admission["complete_original_exp_callers"]
         and composition["complete_original_units"] == admission["complete_parent_unit_bindings"]
         and composition["complete_candidate_units"] == admission["complete_candidate_unit_bindings"]
         and composition["complete_packing_order_adjustment"] == admission["complete_packing_order_adjustment"]
         and composition["global_inverse"] is True and composition["coordinate_inverse"] is True,
         "complete actual two-way whole source transaction and exact packing correction")
    need(admission["complete_support"] == dict(owners=manifest["Owner_source"],
         rng03=manifest["RNG_source"], Owner_imports=21), "unchanged supports and21 Owner imports")
    need(admission["parent_external_calls"] == manifest["original_parent_external_calls"] == 32732
         and admission["candidate_all_source_calls"] == metrics["all_calls"]
         and admission["candidate_external_source_calls"] == metrics["external_calls"]
         and admission["strict_global_source_limit"] == manifest["strict_global_call_limit"] == 32768
         and admission["candidate_strict_global_prediction_accepted"] is True
         and metrics["external_calls"] < manifest["strict_global_call_limit"],
         "original strict predicate and both fixed lineage predictions retained")
    for report in (partition, build):
        need(report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and report["source_sha256"] == manifest["source"]["sha256"]
             and all(report[key] == metrics[key] for key in
                     ("functions", "blocks", "instructions", "units_planned",
                      "complete_core_bodies_matched", "global_exports")),
             "complete unchanged original checker actual counts")
    need(partition["compiler_executed"] is False and partition["runtime_executed"] is False
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == metrics["all_calls"]
         and partition["predicted_external_source_call_sites"] == metrics["external_calls"]
         and partition["original_global_prediction_accepted"] is True
         and partition["streamed_linker_native_qualification"] == "HOLD"
         and partition["actual_ELF_relocation_rows_received"] is False,
         "source prediction is distinct from actual native qualification")
    need(build["processes"] == [] and build["units"] == [] and build["all_inputs_unchanged"] is True,
         "original check-only executes no compiler or linker")
    for key in ("objects_reused", "historical_runtime_executed", "result_executable_executed",
                "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
        need(build[key] is False, "source-only original builder " + key)
    for key in ("compiler_executed", "linker_executed", "HIA_VM_executed", "native_executed", "Torch_executed"):
        need(preparation[key] is False, "current preparation source-only " + key)
    need(preparation["qualification"] == admission["qualification"] == "HOLD"
         and preparation["native_image"] is None and admission["native_image"] is None
         and preparation["actual_ELF_relocation_rows_received"] is False
         and preparation["actual_stack_path_checked"] is False
         and preparation["actual_performance_compared"] is False,
         "no ELF, stack, numerical or performance qualification transferred")
    need(raws["prepared/partition/manifest.json"] == raws["prepared/independent-check-only/manifest.json"],
         "whole independent manifest preserved")
    plan = decode(read(workspace / SOURCE_NS / "complete-plan.json")[0])
    need(reports["prepared/partition/manifest.json"] == plan["manifest"]
         and build["limits"] == admission["original_hard_limits"] == plan["unchanged_original_builder_limits"]
         and admission["original_packing_limits"] == plan["unchanged_original_packing_limits"],
         "complete fixed emitted manifest and all original limits")
    model = decode(read(workspace / SOURCE_NS / "model.json")[0])
    packing_raw = read(workspace / SOURCE_NS / "packing-order-correction.json")[0]
    packing = decode(packing_raw)
    need(admission["complete_body_edits"] == model["complete_body_edits"]
         and admission["complete_body_relocations"] == model["complete_body_relocations"]
         and admission["complete_packing_order_adjustment"] == identity(packing_raw)
         and packing["complete_group_order_corrections"] == model["complete_packing_order_adjustment"]
         and len(packing["complete_group_order_corrections"]) == derivation["group_order_corrections"] == 3
         and packing["complete_module_order"] == [row["name"] for row in plan["unit_roster"]]
         and packing["all_body_bytes_preserved"] is True and packing["all_ABIs_preserved"] is True,
         "whole source model, exact packing-order file and original deterministic DFS")
    units = []
    for wanted in plan["unit_roster"]:
        frozen = read(workspace / SOURCE_NS / wanted["path"])[0]
        emitted = read(output / "prepared/partition" / wanted["path"])[0]
        independent = read(output / "prepared/independent-check-only" / (wanted["name"] + ".hepta"))[0]
        need(frozen == emitted == independent and identity(frozen) == wanted["source"],
             "complete three-way unit equality " + wanted["name"])
        units.append(dict(name=wanted["name"], source=identity(frozen), complete_three_way_equal=True))
    need(len(units) == metrics["units_planned"], "all64 actual units")
    for name in ("prepared/source/aggregate.hepta", "prepared/partition/runtime.hepta",
                 "prepared/independent-check-only/runtime.hepta"):
        need(identity(read(output / name)[0]) == manifest["source"], "complete actual aggregate " + name)
    for name in ("owners", "rng03"):
        expected = manifest["Owner_source" if name == "owners" else "RNG_source"]
        need(identity(read(output / "prepared/partition/units" / (name + ".hepta"))[0]) == expected,
             "actual unchanged support " + name)
    for name in ("prepared/report.json", "prepared/source/source-admission.json"):
        index = decode(read(output / (name + ".parts/index.json"))[0])
        need(index["whole"] == identity(raws[name]) and index["maximum_part_bytes"] == 900000,
             "whole source report and ordered index")
        assembled, position = bytearray(), 0
        for ordinal, piece in enumerate(index["parts"]):
            need(piece["ordinal"] == ordinal and piece["offset"] == position
                 and 0 < piece["bytes"] <= 900000, "complete bounded contiguous source report part")
            part = read((output / name).parent / piece["path"])[0]
            part.decode("utf-8", "strict")
            need(identity(part) == {k:piece[k] for k in ("bytes","sha256")}, "whole source report part")
            assembled.extend(part)
            position += len(part)
        need(bytes(assembled) == raws[name], "complete source report parts reassemble without loss")
    result = dict(schema="heptatorch.main3908.exp.python-source-preflight.result.v1",
                  status="PASS_COMPLETE_MAIN3908_EXP_PYTHON_SOURCE_PREFLIGHT_ONLY",
                  official_context=context(), source_publication=os.environ.get("GITHUB_SHA"),
                  parent=manifest["parent"], source=manifest["source"],
                  Owner_source=manifest["Owner_source"], functions=metrics["functions"],
                  units=units, complete_reports={name:identity(raw) for name,raw in raws.items()},
                  complete_fixed_inputs=manifest["complete_inputs"], all_inputs_unchanged=True,
                  actual_exp_repair_composition_executed=True, original_parent_prepare_executed=True,
                  original_check_only_builder_executed=True,
                  old_global_prediction_accepted=True, candidate_global_prediction_accepted=True,
                  source_all_calls=metrics["all_calls"], source_external_calls=metrics["external_calls"],
                  HIA_VM_executed=False, native_executed=False, Torch_executed=False,
                  actual_ELF_relocation_rows_received=False, actual_stack_or_performance_checked=False,
                  runtime_qualified=False, qualification="HOLD")
    write(output / "result.json", result)
    print(json.dumps({key:result[key] for key in ("status","source","Owner_source","functions","native_executed","qualification")},
                     sort_keys=True), flush=True)


def export(output, manifest):
    output.mkdir(parents=True, exist_ok=True)
    write(output / "workflow-context.json",
          dict(schema="heptatorch.main3908.exp.source-preflight.workflow-context.v1",
               official_context=context(), result_exists=(output / "result.json").is_file(),
               source_publication=manifest["source_publication"], native_executed=False, qualification="HOLD"))
    limits = manifest["limits"]
    files, planned = [], []
    total_raw = total_encoded = 0
    for name in REPORT_NAMES:
        path = output / name
        if not path.exists():
            continue
        raw, state = read(path)
        decode(raw)
        need(len(raw) <= limits["single_report_bytes"], "original complete report bound " + name)
        total_raw += len(raw)
        parts = []
        for start in range(0, len(raw), limits["part_bytes"]):
            part = raw[start:start + limits["part_bytes"]]
            compressed = zlib.compress(part, 9)
            encoded = base64.b64encode(compressed).decode("ascii")
            chunks = [encoded[i:i + limits["chunk_characters"]] for i in range(0, len(encoded), limits["chunk_characters"])]
            meta = dict(index=len(parts), start=start, end=start + len(part), identity=identity(part),
                        compressed_identity=identity(compressed), encoded_characters=len(encoded), chunk_count=len(chunks))
            parts.append(meta)
            planned.append((name, meta, chunks))
            total_encoded += len(encoded)
        files.append(dict(path=name, identity=identity(raw), physical=state, parts=parts))
    need(total_raw <= limits["total_report_bytes"] and total_encoded <= limits["total_encoded_characters"],
         "complete export totals stay bounded")
    record = dict(schema="heptatorch.main3908.exp.source-preflight.complete-export.v1",
                  status="COMPLETE_MAIN3908_EXP_SOURCE_PREFLIGHT_REPORT_EXPORT",
                  files=files, missing=[name for name in REPORT_NAMES if not (output / name).exists()],
                  total_report_bytes=total_raw, total_encoded_characters=total_encoded,
                  limits=limits, result_exists=(output / "result.json").is_file(), native_executed=False)
    write(output / "complete-export.json", record)
    print(json.dumps(record, sort_keys=True), flush=True)
    for name, meta, chunks in planned:
        for index, data in enumerate(chunks):
            print(json.dumps(dict(schema="heptatorch.main3908.exp.source-preflight.complete-chunk.v1",
                                  path=name, part=meta["index"], index=index, count=len(chunks),
                                  encoding="base64-zlib", data=data), sort_keys=True), flush=True)
    for row in files:
        raw, state = read(output / row["path"])
        need(identity(raw) == row["identity"] and state == row["physical"], "export unchanged " + row["path"])
    print(json.dumps(dict(status="COMPLETE_MAIN3908_EXP_SOURCE_PREFLIGHT_EXPORT_EOF",
                          manifest=identity(read(output / "complete-export.json")[0]), files=len(files),
                          all_exported_bytes_unchanged=True), sort_keys=True), flush=True)


def main():
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "CPython3.12 isolated no-site no-bytecode nonoptimized")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("before", "after", "export"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    raw, _ = read(workspace / MANIFEST_PATH)
    need(identity(raw) == MANIFEST_PIN, "complete source preflight contract")
    manifest = decode(raw)
    need(os.environ["GITHUB_REPOSITORY"] == manifest["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/" + manifest["branch"]
         and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"]) is not None,
         "exact repository branch and current commit context")
    output = args.output.absolute()
    need(output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / "hia-main3908-exp-source-preflight",
         "fixed fresh output root")
    if args.phase == "before":
        before(workspace, output, manifest)
    elif args.phase == "after":
        after(workspace, output, manifest)
    else:
        export(output, manifest)


if __name__ == "__main__":
    main()
