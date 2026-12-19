"""Run and preserve complete source-only main3777 Adam-order preflight custody and reports."""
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

MANIFEST_PIN = {"bytes":41198,"sha256":"53cb5bdc9b98761d88db7b2f7358248618bc2eb169813e9ab1d49e0f305ec7be"}
MANIFEST_PATH = "tools/current_runtime/main3777_adam_order_source_v1/preflight-inputs.json"
SOURCE_NS = "tools/current_runtime/main3777_adam_order_source_v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_NAMES = (
    "input-custody-before.json",
    "ancestor/composition.json",
    "ancestor/composition.json.parts.json",
    "ancestor/source-admission.json",
    "ancestor/source-admission.json.parts.json",
    "focused-patch.json",
    "source/composition.json",
    "source/composition.json.parts.json",
    "source/source-admission.json",
    "source/source-admission.json.parts.json",
    "source/partition.json",
    "source/partition.json.parts.json",
    "source/manifest.json",
    "source/facts.json",
    "source/reference-composition.json",
    "source/failure.json",
    "independent/build.json",
    "independent/manifest.json",
    "input-custody-after.json",
    "result.json",
    "workflow-context.json",
)


def need(value, reason):
    if not value:
        raise ValueError("main3777 Adam order source preflight: " + reason)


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
    return {key: os.environ[key] for key in names}


def verify_inputs(workspace, manifest):
    rows = {}
    for name, pin in manifest["inputs"].items():
        path = workspace / name
        raw, state = read(path)
        need(identity(raw) == pin, "complete fixed input " + name)
        if name.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        rows[name] = dict(identity=identity(raw), physical=state)
    need(len(rows) == manifest["input_count"] == 185
         and sum(row["identity"]["bytes"] for row in rows.values()) == manifest["input_bytes"]
         and sum(name.endswith(".py") for name in rows) == manifest["Python_source_count"] == 9,
         "exact complete successor and original input extent")
    original_raw, _ = read(workspace / manifest["original_input_manifest"]["path"])
    need(identity(original_raw) == manifest["original_input_manifest"]["identity"],
         "entire immutable original99 input manifest")
    original = decode(original_raw)
    need(len(original["inputs"]) == 99
         and sum(row["bytes"] for row in original["inputs"].values()) == 52262375
         and all(manifest["inputs"].get(name) == row for name, row in original["inputs"].items()),
         "all99 original inputs and exact bytes preserved")
    return rows


def before(workspace, output, manifest):
    output.mkdir(parents=True, exist_ok=False)
    rows = verify_inputs(workspace, manifest)
    result = dict(schema="heptatorch.main3777-adam-order.source-preflight.input-custody.v1", phase="before",
                  official_context=context(), manifest=MANIFEST_PIN, complete_inputs=rows,
                  Python_sources_compiled=manifest["Python_source_count"], actual_native_execution=False)
    write(output / "input-custody-before.json", result)
    print(json.dumps(dict(status="PASS_COMPLETE_MAIN3777_ADAM_ORDER_PREFLIGHT_INPUTS", inputs=len(rows),
                          input_bytes=manifest["input_bytes"], native_executed=False), sort_keys=True), flush=True)


def after(workspace, output, manifest):
    before_report = decode(read(output / "input-custody-before.json")[0])
    rows = verify_inputs(workspace, manifest)
    need(rows == before_report["complete_inputs"], "all input bytes and physical identities unchanged")
    write(output / "input-custody-after.json",
          dict(schema="heptatorch.main3777-adam-order.source-preflight.input-custody.v1", phase="after",
               official_context=context(), manifest=MANIFEST_PIN, complete_inputs=rows,
               all_inputs_unchanged=True))
    selected = ("ancestor/composition.json", "ancestor/source-admission.json", "focused-patch.json",
                "source/composition.json", "source/source-admission.json", "source/partition.json",
                "source/manifest.json", "source/facts.json", "source/reference-composition.json",
                "independent/build.json", "independent/manifest.json")
    report_raws = {name: read(output / name)[0] for name in selected}
    reports = {name: decode(raw) for name, raw in report_raws.items()}
    contract = decode(read(workspace / manifest["source_contract"]["path"])[0])
    parent_pins = decode(read(workspace / manifest["original_input_manifest"]["path"])[0])
    ancestor = reports["ancestor/source-admission.json"]
    ancestor_composition = reports["ancestor/composition.json"]
    patch = reports["focused-patch.json"]
    admission = reports["source/source-admission.json"]
    composition = reports["source/composition.json"]
    partition = reports["source/partition.json"]
    build = reports["independent/build.json"]
    need(ancestor["status"] == "PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"
         and ancestor["source"] == manifest["parent_source"]
         and ancestor["Owner_source"] == manifest["Owner_source"]
         and ancestor["functions"] == 3777 and ancestor["blocks"] == 40065
         and ancestor["instructions"] == 171456 and ancestor["original_ssa_slot_limit"] == 2047
         and ancestor["complete_composition_report"] == identity(report_raws["ancestor/composition.json"])
         and ancestor["old_global_prediction_accepted"] is False and ancestor["qualification"] == "HOLD",
         "complete unchanged original3777 ancestor source admission")
    for key in ("actual_two_parent_composition_executed", "all348_main_added_bodies_unchanged",
                "all3727_main_ABIs_unchanged", "published_literal_parts_equal",
                "complete_original_body_facts_equal", "original_block_checker_executed",
                "original_ssa_slot_checker_executed", "original_call_DAG_and_arity_checked",
                "all_inputs_unchanged", "Python_executed"):
        need(ancestor[key] is True, "original ancestor predicate " + key)
    for key in ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified"):
        need(ancestor[key] is False, "original ancestor source-only boundary " + key)
    need(ancestor_composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and ancestor_composition["source"] == manifest["parent_source"]
         and ancestor_composition["Owner_source"] == manifest["Owner_source"]
         and ancestor_composition["original_functions"] == 3727
         and ancestor_composition["functions"] == 3777
         and len(ancestor_composition["complete_body_checks"]) == 3727
         and len(ancestor_composition["added"]) == 50 and len(ancestor_composition["changed"]) == 8
         and all(ancestor_composition[key] is True for key in
                 ("whole_global_forward", "whole_global_inverse", "whole_coordinate_inverse")),
         "entire actual original two-parent composition and inverses")
    expected_patch = {row["path"].split("/patch/", 1)[1]:
                      {"bytes": row["bytes"], "sha256": row["sha256"]}
                      for row in contract["original_patch_inputs"]}
    need(patch["status"] == "PASS_FOCUSED_REVERSIBLE_PATCH_ONLY"
         and patch["functions"] == 3700 and patch["changed_functions"] == manifest["changed_functions"]
         and patch["added_functions"] == [] and patch["source_inputs"] == expected_patch
         and len(expected_patch) == 9 and len(patch["whole_function_inverses"]) == 2
         and len(patch["negative_controls"]) == 4
         and [row["name"] for row in patch["negative_controls"]] ==
             [name + "/" + label for name in manifest["changed_functions"]
              for label in ("restored_old_tail", "changed_denominator")]
         and all(row["status"] == "REJECTED" and isinstance(row["error"], str) and row["error"]
                 for row in patch["negative_controls"])
         and patch["all_inputs_unchanged"] is True,
         "complete original unchanged focused patch and its four actual rejection controls")
    need(patch["complete_common3700_source_producer_executed"] is False
         and patch["complete_common3700_inverse_required"] is True
         and patch["original_all17_ancestor_gates_required"] is True
         and patch["original_global_patch_capacity"] == 32768
         and patch["expected_external_call_delta"] == 2,
         "historical3700 scope retained and never claimed as newly executed")
    for key in ("Torch_executed", "native_compilation_executed", "numerical_qualification_granted",
                "full_PyTorch_rewrite_complete"):
        need(patch[key] is False, "focused patch qualification remains pending " + key)
    need(admission["status"] == "PASS_COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_ADMISSION_ONLY"
         and admission["source"] == manifest["source"] and admission["parent_source"] == manifest["parent_source"]
         and admission["Owner_source"] == manifest["Owner_source"]
         and (admission["functions"], admission["blocks"], admission["instructions"]) == (3777, 40065, 171458)
         and admission["source_contract"] == manifest["source_contract"]["identity"],
         "complete actual successor source admission")
    for key in ("original_ancestor_prepare_executed", "original_patch_checker_executed",
                "all3775_unmodified_bodies_equal", "all3777_ABIs_unchanged", "published_literal_parts_equal",
                "complete_original_body_facts_equal", "original_block_checker_executed",
                "original_ssa_slot_checker_executed", "original_call_DAG_and_arity_checked",
                "all63_original_source_checks_executed", "all_inputs_unchanged", "Python_executed"):
        need(admission[key] is True, "complete successor source predicate " + key)
    for key in ("HIA_VM_executed", "compiler_executed", "linker_executed",
                "native_executed", "Torch_executed", "runtime_qualified", "actual_ELF_relocation_rows_received"):
        need(admission[key] is False, "successor source-only boundary " + key)
    need(admission["original_ssa_slot_limit"] == 2047 and admission["qualification"] == "HOLD"
         and admission["old_global_prediction_accepted"] is False
         and admission["actual_new_native_image"] is None and admission["actual_original_patch_controls"] == 4
         and admission["unchanged_complete_unit_count"] == 62
         and admission["complete_source_call_sites"] == 42252
         and admission["predicted_external_source_call_sites"] == 38028,
         "unchanged limits, source call counts and unpromoted native qualification")
    for key, name in (
        ("complete_ancestor_admission", "ancestor/source-admission.json"),
        ("complete_ancestor_composition", "ancestor/composition.json"),
        ("complete_focused_patch_report", "focused-patch.json"),
        ("complete_composition_report", "source/composition.json"),
        ("complete_partition_report", "source/partition.json"),
        ("complete_frozen_facts", "source/facts.json"),
        ("complete_hosted_composition_report", "source/reference-composition.json"),
    ):
        need(admission[key] == identity(report_raws[name]), "complete actual report identity " + name)
    for report, allowed in ((ancestor, parent_pins["inputs"]), (admission, manifest["inputs"])):
        for name, row in report["complete_inputs"].items():
            need(name in allowed and row["identity"] == allowed[name],
                 "every source producer input is independently fixed " + name)
    need(composition["status"] == "PASS_EXACT_TWO_BODY_CPYTHON_COMPOSITION_ONLY"
         and composition["source"] == manifest["source"] and composition["parent_source"] == manifest["parent_source"]
         and composition["functions"] == 3777 and composition["unchanged_functions"] == 3775
         and composition["changed_functions"] == manifest["changed_functions"]
         and len(composition["complete_body_checks"]) == 3777
         and len(composition["complete_runtime_edits"]) == 2
         and len(composition["complete_unit38_edits"]) == 2,
         "all current whole body rows and exact two complete replacements")
    for key in ("whole_runtime_global_inverse", "whole_runtime_coordinate_inverse",
                "whole_unit_global_inverse", "whole_unit_coordinate_inverse",
                "complete_original_ABIs_unchanged", "complete_original_order_unchanged",
                "complete_original_topological_order_unchanged"):
        need(composition[key] is True, "complete successor inverse or preservation " + key)
    for report in (partition, build):
        need(report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and report["source_sha256"] == manifest["source"]["sha256"]
             and report["functions"] == 3777 and report["blocks"] == 40065
             and report["instructions"] == 171458 and report["units_planned"] == 63
             and report["complete_core_bodies_matched"] == 3777
             and report["global_exports"] == 3788, "complete original source checker counts")
    need(partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["original_fixed_groups_unchanged"] is True
         and partition["unchanged_unit_count"] == 62 and partition["changed_unit_count"] == 1
         and partition["complete_source_call_sites"] == 42252
         and partition["predicted_external_source_call_sites"] == 38028
         and partition["original_strict_threshold"] == 32768
         and partition["original_global_prediction_accepted"] is False
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False
         and partition["actual_ELF_relocation_rows_received"] is False
         and partition["actual_native_image"] is None and partition["qualification"] == "HOLD",
         "all63 complete fixed groups, original source-call refusal and no actual native image")
    need(build["processes"] == [] and build["units"] == [] and build["all_inputs_unchanged"] is True
         and build["limits"] == manifest["original_builder_limits"],
         "original check-only builder has unchanged limits and no native child")
    for key in ("objects_reused", "historical_runtime_executed", "result_executable_executed",
                "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
        need(build[key] is False, "check-only builder predicate " + key)
    need("native_sha256" not in build and report_raws["source/manifest.json"] == report_raws["independent/manifest.json"],
         "same complete manifest and no inherited native digest")
    published_manifest = read(workspace / manifest["source_namespace"] / "manifest.json")[0]
    need(report_raws["source/manifest.json"] == published_manifest, "entire immutable successor manifest")
    frozen_facts = read(workspace / contract["complete_expected_facts"]["path"])[0]
    frozen_composition = read(workspace / contract["complete_composition_report"]["path"])[0]
    need(report_raws["source/facts.json"] == frozen_facts
         and report_raws["source/reference-composition.json"] == frozen_composition
         and reports["source/reference-composition.json"]["complete_body_checks"] == composition["complete_body_checks"]
         and len(reports["source/facts.json"]["core"]) == 3777,
         "complete immutable facts and hosted proof; all body rows independently match")
    plan = decode(read(workspace / manifest["parent_namespace"] / "complete-plan.json")[0])
    actual_manifest = reports["source/manifest.json"]
    need(len(actual_manifest["units"]) == len(partition["complete_unit_roster"]) == 63
         and partition["module_dependencies"] == build["module_dependencies"] == plan["module_dependencies"],
         "all63 ordered source units and complete unchanged module DAG")
    units = []
    for ordinal, (entry, actual, old) in enumerate(zip(actual_manifest["units"],
                                                       partition["complete_unit_roster"], plan["unit_roster"])):
        wanted = contract["current_unit_group38"] if ordinal == 39 else old
        need(actual == wanted and entry["name"] == wanted["name"]
             and entry["path"] == wanted["path"] and entry["sha256"] == wanted["source"]["sha256"],
             "every complete unit roster field " + entry["name"])
        frozen = read(workspace / manifest["source_namespace"] / entry["path"])[0]
        prepared = read(output / "source" / entry["path"])[0]
        independent = read(output / "independent" / (entry["name"] + ".hepta"))[0]
        need(frozen == prepared == independent and identity(frozen) == wanted["source"],
             "three complete copies of every source unit " + entry["name"])
        parent_unit = read(workspace / manifest["parent_namespace"] / entry["path"])[0]
        need(identity(parent_unit) == old["source"] and (ordinal == 39 or frozen == parent_unit),
             "all62 unchanged parent units; separately pinned original unit38")
        units.append(dict(name=entry["name"], source=identity(frozen),
                          complete_three_way_equal=True, unchanged_from_parent=ordinal != 39))
    source_rows = []
    for name in ("source/aggregate.hepta", "source/runtime.hepta", "independent/runtime.hepta"):
        raw, state = read(output / name)
        need(identity(raw) == manifest["source"], "complete successor source output " + name)
        source_rows.append(dict(path=name, identity=identity(raw), physical=state))
    need(identity(read(output / "ancestor/aggregate.hepta")[0]) == manifest["parent_source"]
         and identity(read(output / "source/owners.hepta")[0]) == manifest["Owner_source"]
         and read(output / "source/owners.hepta")[0] == read(output / "ancestor/owners.hepta")[0],
         "complete actual parent source and unchanged whole Owner")
    part_indexes = {}
    for name in ("ancestor/composition.json", "ancestor/source-admission.json",
                 "source/composition.json", "source/source-admission.json", "source/partition.json"):
        raw = report_raws[name]
        path = output / name
        index_path = path.with_name(path.name + ".parts.json")
        index_raw = read(index_path)[0]
        index = decode(index_raw)
        need(index["schema"] == "heptatorch.main3727-saved6.complete-report-parts.v1"
             and index["whole"] == identity(raw) and index["whole_path"] == path.name
             and index["maximum_part_bytes"] == manifest["limits"]["part_bytes"] == 900000
             and index["full_report_preserved"] is True,
             "complete original bounded report index " + name)
        parts, offset = [], 0
        for ordinal, row in enumerate(index["parts"]):
            expected_name = path.name + ".part-" + str(ordinal).zfill(3) + ".json"
            need(row["ordinal"] == ordinal and row["offset"] == offset and row["path"] == expected_name,
                 "exact bounded report part path and contiguous range " + name)
            part = read(path.with_name(expected_name))[0]
            part.decode("utf-8", "strict")
            need(identity(part) == {"bytes": row["bytes"], "sha256": row["sha256"]}
                 and 0 < len(part) <= 900000, "complete bounded original report part " + name)
            parts.append(part)
            offset += len(part)
        need(offset == len(raw) and b"".join(parts) == raw, "all original report bytes and exact EOF " + name)
        part_indexes[name] = identity(index_raw)
    result = dict(schema="heptatorch.main3777-adam-order.python-source-preflight.result.v1",
        status="PASS_COMPLETE_MAIN3777_ADAM_ORDER_PYTHON_SOURCE_PREFLIGHT_ONLY",
        official_context=context(), source_publication=manifest["source_publication"],
        source=manifest["source"], parent_source=manifest["parent_source"], Owner_source=manifest["Owner_source"],
        functions=3777, units=units, complete_source_outputs=source_rows,
        complete_reports={name: identity(raw) for name, raw in report_raws.items()},
        complete_report_part_indexes=part_indexes, complete_fixed_inputs=manifest["input_count"],
        original_fixed_input_count=99, all_inputs_unchanged=True,
        original_ancestor_prepare_executed=True, original_four_patch_controls_executed=True,
        original_check_only_builder_executed=True, old_global_prediction_accepted=False,
        complete_source_call_sites=42252, predicted_external_source_call_sites=38028,
        HIA_VM_executed=False, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
    write(output / "result.json", result)
    print(json.dumps({key: result[key] for key in
                     ("status", "source", "Owner_source", "functions", "native_executed", "qualification")},
                     sort_keys=True), flush=True)


def export(output, manifest):
    output.mkdir(parents=True, exist_ok=True)
    write(output / "workflow-context.json",
          dict(schema="heptatorch.main3777-adam-order.source-preflight.workflow-context.v1",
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
    record = dict(schema="heptatorch.main3777-adam-order.source-preflight.complete-export.v1",
                  status="COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT_REPORT_EXPORT",
                  files=files, missing=[name for name in REPORT_NAMES if not (output / name).exists()],
                  total_report_bytes=total_raw, total_encoded_characters=total_encoded,
                  limits=limits, result_exists=(output / "result.json").is_file(), native_executed=False)
    write(output / "complete-export.json", record)
    print(json.dumps(record, sort_keys=True), flush=True)
    for name, meta, chunks in planned:
        for index, data in enumerate(chunks):
            print(json.dumps(dict(schema="heptatorch.main3777-adam-order.source-preflight.complete-chunk.v1",
                                  path=name, part=meta["index"], index=index, count=len(chunks),
                                  encoding="base64-zlib", data=data), sort_keys=True), flush=True)
    for row in files:
        raw, state = read(output / row["path"])
        need(identity(raw) == row["identity"] and state == row["physical"], "export unchanged " + row["path"])
    print(json.dumps(dict(status="COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT_EXPORT_EOF",
                          manifest=identity(read(output / "complete-export.json")[0]), files=len(files),
                          all_exported_bytes_unchanged=True), sort_keys=True), flush=True)


def main():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12) and sys.flags.isolated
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
         and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"]) is not None
         and os.environ["GITHUB_JOB"] == "source_preflight"
         and os.environ["GITHUB_WORKFLOW_REF"] == manifest["repository"] + "/" + manifest["workflow_path"]
             + "@refs/heads/" + manifest["branch"],
         "exact repository branch workflow and current commit context")
    output = args.output.absolute()
    need(output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / "hia-main3777-adam-order-source-preflight",
         "fixed fresh output root")
    if args.phase == "before":
        before(workspace, output, manifest)
    elif args.phase == "after":
        after(workspace, output, manifest)
    else:
        export(output, manifest)


if __name__ == "__main__":
    main()
