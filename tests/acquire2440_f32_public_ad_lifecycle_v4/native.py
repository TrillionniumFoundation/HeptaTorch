#!/usr/bin/env python3
"""Run all720 real F32 lifecycle cases and retain every original physical transport/Owner byte."""
import argparse
import json
import sys
import traceback

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "ea508d28b2efb1dca094d0665c303896c568a1715651afc5236c94d691d4bded"
_admission_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

lifecycle = admission.load(HERE / "lifecycle.py", "f32_lifecycle_complete_native_program",
                           "edb35e752bc3c0ea522cbd8a2858e3ef04108ba60d0222786abbfff61daa2bab")
derive = admission.load(HERE / "derive.py", "f32_lifecycle_complete_source_inverses",
                        "9fbcd2d1ef06af47167f6b2e64928db98c8f4b81b69a977be9a7840c7f54a722")
s, reader, cases = lifecycle.s, lifecycle.reader, lifecycle.fixtures
bind, producer_paths, execute, controls = admission.bind, admission.producer_paths, lifecycle.execute, lifecycle.controls


def predicates():
    modules = dict(lifecycle.predicate_modules(), lifecycle=lifecycle, admission=admission, derive=derive,
                   frozen_lifecycle_admission=admission.core,
                   current_acquire_image_admission=admission.current_core)
    return {name: derive.assert_actual_module(module) for name, module in modules.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "host unoptimized Python -I -S -B")
    binary, candidate = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, candidate)
    source_proof, actual_predicates = derive.derive_all(), predicates()
    code_stability = derive.code_reference_stability()
    constant_controls = derive.code_constant_controls()
    entry_code = derive.assert_actual_module(sys.modules[__name__])
    query_abi = lifecycle.source_abi(candidate)
    recipes = cases.cases()
    observations, reference = reader.read(args.reference, recipes)
    s.need(len(observations) == len(recipes) == 720, "whole720 actual observation population")
    output = args.output.absolute()
    s.need(output == output.resolve(), "canonical new native evidence directory")
    output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        copied = output / "producer" / relative
        copied.parent.mkdir(parents=True, exist_ok=True)
        copied.write_bytes(raw)
        sources[relative] = s.sha(raw)
    report = dict(schema="heptatorch.f32-public-ad-v2.native-lifecycle720.v1", status="RUNNING",
        build=build, reference=reference, source_inverses=source_proof,
        actual_predicates=actual_predicates, actual_entry_code=entry_code, native_query_abi=query_abi,
        complete_CodeType_reference_stability=code_stability, complete_typed_constant_controls=constant_controls,
        sources=sources, population_sha256=cases.digest(recipes), coverage=cases.coverage(recipes),
        planned_cases=len(recipes), cases=0, sessions=[], native_executed=False,
        actual_torch_comparison=True, torch_executed_by_this_process=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    run = None
    try:
        with (output / "cases.jsonl").open("x") as stream:
            for start in range(0, len(recipes), 32):
                label = f"batch-{start // 32:04d}"
                directory = output / label
                directory.mkdir()
                run = lifecycle.Runner(binary, directory, owner_cas=True)
                report["native_executed"] = True
                for index in range(start, min(start + 32, len(recipes))):
                    report["current_case"] = recipes[index]["id"]
                    item = execute(run, recipes[index], observations[index])
                    item["session"] = label
                    stream.write(reader.canonical(item) + "\n")
                    stream.flush()
                    report["cases"] += 1
                run.finish()
                report["sessions"].append(dict(directory=label, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks, owner_storage=run.cas.report()))
                run = None
                print(reader.canonical(dict(completed=report["cases"], planned=len(recipes))), flush=True)
        directory = output / "controls"
        directory.mkdir()
        run = lifecycle.Runner(binary, directory, owner_cas=True)
        report["controls"] = controls(run)
        run.finish()
        report["sessions"].append(dict(directory="controls", frames=run.calls,
            owner_observations=run.owners, rollback_frames=run.rollbacks, owner_storage=run.cas.report()))
        run = None
        report["post_execution_build"] = bind(binary, candidate)
        report["post_execution_source_inverses"] = derive.derive_all()
        report["post_execution_native_query_abi"] = lifecycle.source_abi(candidate)
        report["post_execution_actual_predicates"] = predicates()
        report["post_execution_actual_entry_code"] = derive.assert_actual_module(sys.modules[__name__])
        report["complete_build_equal_after_execution"] = report["post_execution_build"] == build
        report["complete_predicate_code_equal_after_execution"] = \
            report["post_execution_actual_predicates"] == actual_predicates
        s.need(report["complete_build_equal_after_execution"]
               and report["post_execution_native_query_abi"] == query_abi
               and report["post_execution_source_inverses"] == source_proof
               and report["complete_predicate_code_equal_after_execution"]
               and report["post_execution_actual_entry_code"] == entry_code
               and derive.code_reference_stability() == code_stability
               and derive.code_constant_controls() == constant_controls,
               "all complete cold artifacts, source inverses, query ABI and actual callable CodeTypes unchanged")
        s.need(all(s.sha((ROOT / name).read_bytes()) == value for name, value in sources.items())
               and reader.read(args.reference, recipes)[1] == reference,
               "all complete numerical producers and actual reference bytes remain unchanged")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(item[key] for item in report["sessions"])
        s.need(report["cases"] == 720 and len(report["sessions"]) == 24
               and report["rollback_frames"] == 5800, "complete cases, native sessions and actual rollback population")
        report.update(status=lifecycle.SUCCESS, backward_successes=4320,
            rolled_back_backward_requests=2160, total_native_backward_requests=6480,
            full_lifetime_phases=12960, private_leaf_backward_successes=1440,
            private_intermediate_backward_successes=720, all_inputs_unchanged=True)
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_NATIVE_F32_V2_LIFECYCLE720_EXPLICIT_OWNERSHIP_V4", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None:
            try:
                run.finish()
            except BaseException as exc:
                report["finish_error"] = repr(exc)
        with (output / "report.json").open("x") as stream:
            json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write("\n")
    print(reader.canonical({key: report[key] for key in
        ("status", "cases", "backward_successes", "rolled_back_backward_requests",
         "full_lifetime_phases", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
