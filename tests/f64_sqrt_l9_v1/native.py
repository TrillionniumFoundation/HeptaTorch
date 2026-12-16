#!/usr/bin/env python3
"""Execute all51 frozen F64 cases, retaining every frame and both complete Owner endpoints."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import compare
import engine
import evidence

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "build-report", "source-package", "reference-suite", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "isolated native gate and all predicates")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    inputs = binding.Inputs()
    result = dict(schema="heptatorch.f64-sqrt-runtime2475.native.v1", status="FAIL_INCOMPLETE", results=[], failures=[],
        numerical_failures=[], structural_failures=[], native_executed=False, Torch_executed=False,
        host_expected_values_computed=False, comparison_contract=compare.CONTRACT,
        source_sha256=binding.SOURCE, native_sha256=binding.IMAGE,
        repository=str(args.repository.resolve()), build_report=str(args.build_report.resolve()),
        source_package=str(args.source_package.resolve()), reference_suite=str(args.reference_suite.resolve()),
        frames=0, owner_reads=0, mapping_reads=0, checks=0)
    try:
        build, before = binding.admit(args.repository, args.build_report, args.source_package, inputs)
        binding.save(out / "complete-build-before.json", before)
        inputs.bind(out / "complete-build-before.json")
        reference = evidence.read_reference(args.reference_suite, args.repository, inputs)
        result.update(reference_report=reference["report_identity"], population=reference["report"]["population"],
                      actual_Torch_reference_admitted=True)
        original = binding.native_module(args.repository, inputs)
        wire = original.load_wire(args.repository.resolve(), inputs.bind)
        Live, _ = engine.session_classes(original)
        for row in reference["report"]["rows"]:
            index = row["index"]
            directory = out / ("case-%04d" % index)
            saved = dict(index=index, name=directory.name, status="FAIL_INCOMPLETE")
            session = observer = None
            try:
                session = Live(build / "heptatorch", wire, directory, inputs.bind)
                result["native_executed"] = True
                observer = original.Observer(session, wire, reference)
                saved["result"] = engine.execute(observer, row, original)
                saved["status"] = "PASS" if saved["result"]["accepted"] else "FAIL_NUMERICAL"
            except BaseException as error:
                saved.update(status="FAIL_STRUCTURAL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
            finally:
                if session is not None:
                    try:
                        saved["finish"] = session.finish()
                        saved["frame_endpoints"] = session.frame_endpoints
                        binding.need(len(saved["frame_endpoints"]) == saved["finish"]["frames"], "both full Owner endpoints on every frame")
                    except BaseException as error:
                        saved.update(status="FAIL_STRUCTURAL", finish_error=dict(type=type(error).__name__, message=str(error)))
                saved["checks"] = observer.checks if observer else 0
                if directory.exists():
                    binding.save(directory / "observation.json", saved)
            result["results"].append(saved)
            result["checks"] += saved["checks"]
            for key in ("frames", "owner_reads", "mapping_reads"):
                result[key] += saved.get("finish", {}).get(key, 0)
            if saved["status"] != "PASS":
                result["failures"].append(index)
                result["numerical_failures" if saved["status"] == "FAIL_NUMERICAL" else "structural_failures"].append(index)
            if index % 16 == 0 or saved["status"] != "PASS":
                print(json.dumps(dict(index=index, case=row["spec"]["name"], status=saved["status"],
                    mismatch_elements=len(saved.get("result", {}).get("numerical", {}).get("mismatches", [])),
                    error=saved.get("error"))), flush=True)
        _, after = binding.admit(args.repository, args.build_report, args.source_package, inputs)
        binding.save(out / "complete-build-after.json", after)
        binding.need(after == before, "every complete build input and source proof unchanged")
        inputs.bind(out / "complete-build-after.json")
        inputs.recheck()
        result.update(cases=len(result["results"]), summary=engine.summarize(result["results"]), all_inputs_unchanged=True,
            complete_build_before=binding.identity(inputs.bind(out / "complete-build-before.json")),
            complete_build_after=binding.identity(inputs.bind(out / "complete-build-after.json")),
            every_native_frame_has_both_complete_Owner_endpoints=not result["structural_failures"])
        result["status"] = "PASS_COMPLETE_ACTUAL_F64_SQRT51" if len(result["results"]) == 51 and not result["failures"] else "FAIL"
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result["inputs"] = inputs.records
    binding.save(out / "report.json", result)
    print(json.dumps({k: result.get(k) for k in ("status", "cases", "frames", "owner_reads", "failures", "summary", "error")}), flush=True)
    return 0 if result["status"] == "PASS_COMPLETE_ACTUAL_F64_SQRT51" else 1

if __name__ == "__main__":
    raise SystemExit(main())
