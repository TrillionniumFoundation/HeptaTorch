"""Repeat the unchanged original140 full owner predicates over saved raw evidence.

The only original entry points called are readers, read_reference and
execute_plan(..., replay=True). Neither Live nor the qualifier main is called.
"""
import json
from pathlib import Path
import sys
import types
from common import need, sha, load, save

QUALIFIER_PIN = "b2b13f9ebfc3dbf842f3c824b108d8772f371454361805ef3331d396a7e4c095"
COUNTS = dict(legal_cases=40, half_legal_cases=36, unchanged_dtype_cases=4,
              fault_controls=96, rollback_controls=4, native_sessions=140, strict_Torch_reference_rows=40)


def verify(repository, directory, output, reader, build_directory, expected_build_sha,
           source_sha, native_sha, parent_source, parent_sha):
    qualifier_path = repository / "tools/current_runtime/half_view_owner_audit/geometry_v2/qualify.py"
    report = reader.json(directory / "report.json")
    need(report["schema"] == "heptatorch.half-view-owner.native.v1"
         and report["status"] == "PASS_HALF_VIEW_OWNER_FIX_ONLY"
         and {k: report[k] for k in COUNTS} == COUNTS and report["failures"] == [],
         "original complete140 geometry qualification")
    need(report["source_sha256"] == source_sha and report["native_sha256"] == native_sha
         and report["actual_build_sha256"] == expected_build_sha
         and report["functions"] == 933 and report["native_objects"] == 17,
         "owner140 uses the exact final933 source, build and image")
    need(report["native_executed"] is report["Torch_executed"]
         is report["complete_raw_physical_replay"] is report["strict_reference_qualified"]
         is report["all_inputs_unchanged"] is True
         and report["canonical35_plus1124_credit"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "original strict scoped complete owner execution")
    need(len(report["results"]) == 140 and len({r["name"] for r in report["results"]}) == 140,
         "all140 unique original results")
    for spelling, row in report["inputs"].items():
        need(set(row) == {"bytes", "mode", "sha256"}, "complete owner input identity")
        reader.digest(spelling, row["sha256"], row["bytes"], row["mode"])

    # These original modules are source-bound by the complete owner input set.
    original = load(qualifier_path, "readback_unchanged_owner140_qualifier", reader, QUALIFIER_PIN)
    here = qualifier_path.parent.parent
    def original_module(path, name):
        pin = report["inputs"][str(path)]["sha256"]
        return load(path, name, reader, pin)
    project = original_module(here / "geometry_v2/project.py", "readback_owner140_projection")
    cases = original_module(here / "cases.py", "readback_owner140_cases")
    proof = project.verify(reader.bind(parent_source, parent_sha),
                           reader.bind(build_directory / "runtime.hepta", source_sha))
    need(proof == report["source_proof"], "same complete owner native source inverse proof")
    need(cases.COUNTS == COUNTS and cases.CASE_SHA256 == report["case_sha256"],
         "unchanged frozen40/96/4 case contract")
    args = types.SimpleNamespace(build_directory=build_directory,
        expected_build_sha256=expected_build_sha, source_root=None,
        expected_source_sha256=source_sha, expected_native_sha256=native_sha)
    output.mkdir(parents=True, exist_ok=False)
    custody, admitted = original.readers(reader, output, args)
    need(reader.json(output / "reader-transition.json")
         == reader.json(directory / "reader-transition.json"),
         "exact original admission-only reader derivations")
    for name in ("custody.py", "qualification.py"):
        need(reader.bind(output / "derived" / name) == reader.bind(directory / "derived" / name),
             "complete original derived reader bytes")
    native = original_module(here / "native.py", "readback_owner140_all_original_predicates")
    need(native.owner_proof() == reader.json(directory / "owner-source-transition.json"),
         "whole original owner class inverse, every predicate preserved")
    reference = original.read_reference(directory / "reference", directory / "reference-execution",
                                        reader, custody, cases)
    need(reference["report_sha256"] == report["reference_sha256"]
         and reference["custody"]["original_eleven_checks_recomputed_from_raw_inputs"] is True,
         "complete strict raw reference custody independently recomputed")
    plans = native.recipes(reference)
    need(len(plans) == 140, "unchanged complete owner140 plan")
    frozen = reader.json(directory / "frozen-plan.json")
    need(frozen == json.loads(json.dumps(dict(counts=cases.COUNTS, case_sha256=cases.CASE_SHA256,
         legal=cases.LEGAL, fault_controls=cases.FAULTS, declared_before_native_execution=True))),
         "exact recorded pre-execution frozen plan")
    replayed, totals = [], dict(frames=0, owner_reads=0, mapping_reads=0, checks=0)
    for plan, row in zip(plans, report["results"]):
        need(plan[0] == row["name"], "all140 native sessions in exact original order")
        saved = reader.json(directory / plan[0] / "observation.json")
        replay = original.execute_plan(native, build_directory / "heptatorch", directory,
                                        plan, native.load_wire(repository, reader.bind),
                                        reference, reader, replay=True)
        need(saved == row == replay and replay["status"] == "PASS"
             and replay["original_native_process_observed"] is True,
             "all original numerical/frame/owner/mapping/EOF predicates replayed: " + plan[0])
        for key in ("frames", "owner_reads", "mapping_reads"):
            totals[key] += replay["finish"][key]
        totals["checks"] += replay["checks"]
        replayed.append(dict(name=plan[0], checks=replay["checks"], **replay["finish"]))
    need({k: report[k] for k in totals} == totals, "complete rederived owner140 census")
    result = dict(schema="heptatorch.full32.owner140-independent-physical-replay.v1",
        status="PASS_ORIGINAL140_COMPLETE_PHYSICAL_REPLAY", **COUNTS, **totals,
        source_sha256=source_sha, native_sha256=native_sha,
        original_qualifier_sha256=QUALIFIER_PIN, original_report_sha256=sha(reader.bind(directory / "report.json")),
        reference_sha256=reference["report_sha256"],
        original_eleven_checks_recomputed_from_raw_inputs=True,
        every_original_result_exactly_reproduced=True,
        whole_original_owner_class_inverse_exact=True,
        complete_raw_physical_replay=True, native_executed_by_readback=False,
        Torch_executed_by_readback=False, host_expected_tensor_arithmetic_performed=False,
        canonical35_plus1124_credit=False, full_pytorch_rewrite_complete=False, sessions=replayed)
    save(output / "report.json", result)
    return result
