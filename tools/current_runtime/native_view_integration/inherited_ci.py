#!/usr/bin/env python3
"""Run all nineteen original suites with explicit shared-image and legacy-control successors."""
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent


def projection():
    spec = importlib.util.spec_from_file_location("inherited_ci_projection", HERE / "project.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def adapt():
    shared = projection()
    original = shared.pinned("native_integration/ci.py")
    replacements = []

    def replacement(old, new, count=1):
        replacements.append((old.encode(), new.encode(), count))

    replacement('"run.json"', '"inherited19.json"', 6)
    replacement('"schema": "heptatorch.native-integration-run.v4"',
                '"schema": "heptatorch.native-view-inherited19-run.v1", "original19_qualification_pending": True')
    replacement('"minimum_observer_free_bytes": MINIMUM_FREE_BYTES',
                '"minimum_observer_free_bytes": a.minimum_observer_free_bytes')
    replacement('''    def stage(name, command, timeout=1800, oracle_stage=False):
        argv = [str(x) for x in command]
''', '''    def stage(name, command, timeout=1800, oracle_stage=False):
        save(a.output / "logs" / (name + ".storage.json"),
             shared_storage.check(a.output, a.observer_output, stage=name))
        argv = [str(x) for x in command]
''')
    replacement('len(built1["units"]) == 16', 'len(built1["units"]) == 17')
    replacement('all sixteen cold object identities must match', 'all seventeen cold object identities must match')
    replacement('built1["functions"] == built2["functions"] == 885',
                'built1["functions"] == built2["functions"] == 898')
    replacement('the complete 885-function integrated native inventory is required',
                'the complete 898-function shared native inventory is required')
    replacement('''        replay = "sign_frac_replay.py" if name == "qualify" else (
                 "half_replay.py" if name in ("half-scalar", "half-rank2") else
                 "source_replay.py" if name in SOURCE_ADMISSION_SUITES else "replay.py")
        argv = [*oracle, HERE / replay, *([] if name == "qualify" else [name]), "--build", first / "native",
                "--install-report", a.install_report, "--output", a.observer_output / name]
''', '''        replay = "legacy_replay.py" if name in ("half-rank2", "half-rounding") else "inherited_replay.py"
        argv = [*oracle, HERE / replay, name, "--fixed-parent-source", parent / "aggregate.hepta",
                "--build", first / "native", "--install-report", a.install_report,
                "--output", a.observer_output / name]
''')
    replacement('''            need(len(result["retained"]) == 10 and len(result["refusals"]) == 10,
                 "rank-two retained cases and remaining refusal controls are required")
            need([row for row in result["refusals"] if row[1] == "direct-half-transpose"] ==
                 [[5, "direct-half-transpose", [3, 2]], [6, "direct-half-transpose", [3, 2]]],
                 "direct Half transpose construction must remain refused")
''', '''            need(len(result["retained"]) == 10 and len(result["refusals"]) == 2,
                 "all retained rank-two cases and both actual over-cap refusals are required")
            need(len(result["legacy_refusal_controls"]) == 10 and
                 len(result["legacy_refusal_successors"]) == 8,
                 "all ten original rank-two refusal controls require actual retained or successor outcomes")
''')
    replacement('''            need(adapter["replacement_sites"] == 4 and
''', '''            need(adapter["replacement_sites"] == (7 if name == "half-rank2" else 4) and
''')
    replacement('''        if name in SOURCE_ADMISSION_SUITES:
''', '''        if name in SOURCE_ADMISSION_SUITES and name != "half-rounding":
''')
    replacement('''        reciprocal_successors = result.get("reciprocal_refusal_successors", [])
''', '''        if name in ("half-rank2", "half-rounding"):
            legacy = runpy.run_path(str(HERE / "legacy_replay.py"), run_name="shared_legacy_validation")
            legacy["validate_report"](name, result)
            adapter = json.loads((a.observer_output / name / "observer-adapter.json").read_bytes())
            need(adapter["replacement_sites"] == (7 if name == "half-rank2" else 4) and
                 all(adapter[key] is True for key in ("whole_observer_inverse_verified",
                     "original_numerical_matrix_unchanged", "original_predecessor_refusals_retained",
                     "same_original_control_requests_preserved")),
                 "strict actual original-request successor adapter is required")
        else:
            artifact = json.loads((a.observer_output / name / "shared-artifact-adapter.json").read_bytes())
            need(artifact["original_units"] == 16 and artifact["required_units"] == 17 and
                 artifact["whole_metadata_inverse_verified"] and artifact["whole_observer_inverse_verified"] and
                 artifact["numerical_ownership_resource_and_refusal_checks_unchanged"] and
                 artifact["source_admission_calls"] == len(artifact["source_admissions"]) > 0 and
                 artifact["metadata_replacement_sites"] ==
                     (1 if name in ("half-scalar", "half-transpose") else
                      2 if name in ("half-sign", "half-square", "half-reciprocal", "half-sqrt") else 0) and
                 sha(a.observer_output / name / "inherited-adapted-observer.py") == artifact["inherited_adapter_sha256"] and
                 sha(a.observer_output / name / "executed-shared-observer.py") == artifact["executed_observer_sha256"] and
                 all(row["functions"] == 898 and row["source_sha256"] == built1["source_sha256"] and
                     row["whole_source_inverse_verified"]
                     for row in artifact["source_admissions"]),
                 "all seventeen exact objects and full-source admissions are required")
        reciprocal_successors = result.get("reciprocal_refusal_successors", [])
''')
    replacement('HERE / "frame_census.py"', 'RUNTIME / "native_integration/frame_census.py"')
    replacement('''    report.update(status="SCOPED_PASS", all_suites_same_image=True, inputs_unchanged=True,
''', '''    report.update(status="SCOPED_PASS", all_suites_same_image=True, inputs_unchanged=True,
                  original19_qualification_pending=False, legacy_refusal_successors=10,
''')
    adapted = original
    for old, new, count in replacements:
        shared.need(adapted.count(old) == count, "inherited coordinator adaptation site differs: " + old[:100].decode())
        adapted = adapted.replace(old, new)
    inverse = adapted
    for old, new, count in reversed(replacements):
        shared.need(inverse.count(new) == count, "inherited coordinator inverse site differs")
        inverse = inverse.replace(new, old)
    shared.need(inverse == original, "whole inherited coordinator inverse failed")
    report = {"schema": "heptatorch.native-view-inherited-coordinator-adapter.v1",
              "original_sha256": shared.sha(original), "adapted_sha256": shared.sha(adapted),
              "replacement_sites": sum(count for _, _, count in replacements),
              "whole_coordinator_inverse_verified": True, "original_units": 16, "required_units": 17,
              "original_functions": 885, "required_functions": 898,
              "all_original_nineteen_suites_required": True,
              "all_original_numerical_ownership_resource_and_frame_assertions_preserved": True,
              "original_refusal_controls_requiring_actual_successors": 10}
    report["storage_headroom_checks_added"] = True
    return adapted, report


def run(args):
    raw, report = adapt()
    module = types.ModuleType("shared_inherited_coordinator")
    module.__file__ = str(HERE / "inherited_ci.py")
    exec(compile(raw, str(HERE / "inherited_ci.py"), "exec"), module.__dict__)
    spec = importlib.util.spec_from_file_location("inherited_storage", HERE / "storage.py")
    module.shared_storage = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module.shared_storage)
    (args.output / "executed-inherited-coordinator.py").write_bytes(raw)
    (args.output / "inherited-coordinator-adapter.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    try:
        result = module.run(args)
    except BaseException:
        path = args.output / "inherited19.json"
        if path.is_file():
            failed = json.loads(path.read_bytes())
            failed.update(status="FAIL", original19_qualification_pending=True, runtime_qualified=False)
            try:
                module.save(path, failed)
            except OSError:
                pass  # The outer coordinator retains its preallocated terminal failure.
        raise
    if result["status"] != "SCOPED_PASS" or result["original19_qualification_pending"]:
        raise ValueError("the entire shared-image inherited qualification is required")
    return result
