#!/usr/bin/env python3
"""Check complete original source inverses and real help CLIs without native or Torch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GATES = ROOT / "tests/rankn_clone_leaf_overlap_v1"


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if raw != path.read_bytes():
        raise ValueError("whole imported source unchanged")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    if output.exists() or output.is_relative_to(ROOT):
        raise ValueError("fresh explicit source-review output outside repository")
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("source review requires original isolated -I -S -B invocation")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status="FAIL_RECONSTRUCTED_HOSTED_SOURCE_PREFLIGHT_PRESERVED",
        native_executed=False, Torch_executed=False, compiler_executed=False,
        native_qualification_granted=False, actual_reference_capture_executed=False)
    try:
        coordinator = load(HERE / "run.py", "fresh2711_source_review_coordinator")
        need, identity, save = coordinator.need, coordinator.identity, coordinator.save
        lock, before = coordinator.fixed_inputs()
        need(not (GATES / "execution-lock.json").exists(), "source-only review never invents a native identity")
        for name, pin in before.items():
            path, target = ROOT / name, output / "producer" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = path.read_bytes()
            target.write_bytes(raw)
            need(identity(target) == pin, "every complete initial source capture")
        for name in lock["coordinator_files"]:
            path = HERE / name
            if path.suffix == ".py":
                compile(path.read_bytes(), str(path), "exec")
        original_lock, original_before = coordinator.original.fixed_inputs()
        planned = output / "planned-execution"
        old_plan = coordinator.original.make_plan(planned, original_lock, original_before)
        prefix_plan = coordinator.prefix.make_plan(planned, original_lock, original_before)
        need(len(old_plan["stages"]) == 20 and len(prefix_plan["stages"]) == 9
             and prefix_plan["stages"] == old_plan["stages"][:9],
             "all nine actual predecessor commands remain byte-for-byte identical to the original full plan")
        plan = coordinator.make_plan(planned, lock, before)
        need(len(plan["stages"]) == 19 and plan["stages"][:9] == prefix_plan["stages"],
             "exact complete fresh nineteen-stage sequence")
        save(output / "complete-fresh-plan.json", plan)
        probe, full = coordinator.gate_modules()
        need(len(probe.cases.cases()) == 8 and len(full.cases.cases()) == 300,
             "complete independent original8 and full300 fixed case populations")
        adapter = load(GATES / "full_adapter.py", "fresh2711_entire_original300_adapter")
        reference = load(GATES / "reference.py", "fresh2711_entire_original300_collector")
        resource_inverse = json.loads((HERE / "resource-insertion.json").read_bytes())
        current_run = (HERE / "run.py").read_bytes()
        need(hashlib.sha256(current_run).hexdigest() == resource_inverse["derived_sha256"],
             "entire current coordinator for the explicit resource insertion")
        restored_run = current_run.decode()
        for edit in reversed(resource_inverse["edits"]):
            need(restored_run.count(edit["after"]) == edit["occurrences"] == 1,
                 "every complete resource-coordinator inverse site")
            restored_run = restored_run.replace(edit["after"], edit["before"])
        need(hashlib.sha256(restored_run.encode()).hexdigest() == resource_inverse["original_sha256"],
             "whole prereviewed coordinator restores before any resource additions")
        compile(restored_run, "entire-original-pre-resource-coordinator", "exec")
        resources = coordinator.resource_module(lock)
        process_source, process_inverse = resources.derived_process()
        compile(process_source, "complete-original-process-with-resource-observer", "exec")
        inverses = dict(nine_prerequisites=coordinator.prefix.DERIVATION,
                        entire_original_process_resource_insertion=process_inverse,
                        whole_coordinator_resource_insertion=resource_inverse)
        for kind, expected in (
            ("run", "0e0a5c36dff2bba65a78393c1f47c9787352437e23ed3d1cfaede619a3ba2ded"),
            ("replay", "b84d5b909afc9265e684d0fe27339c48878c862134448cebc9782b6837d811ab")):
            source, proof = adapter.derive(kind)
            compile(source, "original-complete300-" + kind, "exec")
            need(hashlib.sha256(source.encode()).hexdigest() == expected,
                 "every byte of the whole originally published effective300 driver")
            inverses["complete300_" + kind] = proof
        source, proof = reference.derive()
        compile(source, "original-complete300-reference", "exec")
        inverses["complete300_reference"] = proof
        workflow = json.loads(coordinator.WORKFLOW.read_bytes())
        need(workflow["permissions"] == {"contents": "read"}, "hosted gate has read-only repository permission")
        job = workflow["jobs"]["complete2711"]
        need(job["runs-on"] == "ubuntu-24.04", "explicit hosted CPU environment")
        need(job["steps"][0]["uses"] == "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
             "fixed checkout action")
        for step in job["steps"]:
            if step.get("uses", "").startswith("actions/upload-artifact@"):
                need(step["uses"] == "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
                     "fixed complete-evidence transport action")
        source_patterns = set(line.lstrip("/") for line in job["steps"][0]["with"]["sparse-checkout"].splitlines())
        need(all(name in source_patterns or any(pattern.endswith("/") and name.startswith(pattern)
                 for pattern in source_patterns) for name in before),
             "checkout includes every actual complete source and capsule")
        help_paths = [
            ROOT / "tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py",
            GATES / "probe_reference.py", GATES / "reference.py",
            GATES / "probe_successor.py", GATES / "probe_replay.py",
            GATES / "run.py", GATES / "replay.py",
            HERE / "observe_build.py", HERE / "run.py"]
        supervisor = load(ROOT / "tests/current_runtime_process.py", "fresh2711_original_help_supervisor")
        helps = []
        for index, path in enumerate(help_paths):
            directory = output / ("help-%02d" % index)
            directory.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(path), "--help"]
            save(directory / "request.json", dict(argv=argv))
            receipt = supervisor.execute(argv, directory, 120, cwd=ROOT)
            save(directory / "process.json", receipt)
            coordinator.complete_process(receipt, directory)
            helps.append(dict(path=str(path.relative_to(ROOT)), receipt=receipt))
        after_lock, after = coordinator.fixed_inputs()
        need(after_lock == lock and after == before, "all original and reconstructed source inputs unchanged")
        need("torch" not in sys.modules and "numpy" not in sys.modules,
             "source preflight imports neither Torch nor NumPy")
        result.update(status="PASS_RECONSTRUCTED_SOURCE_COMPLETE_INVERSES_AND_NINE_REAL_HELP_CLIS",
            complete_original_inverses=inverses, all_original_2711_files=lock["frozen_2711_files"],
            whole_source_inputs=before, original_prefix_exact_commands=True,
            total_stages=19, original_prefix_stages=9, original_native_and_pure_files_modified=False,
            fresh_reference_populations=[8,300], fresh_reference_actual_calls=[40,1500],
            help_processes=helps, source_and_original_predicates_unchanged=True,
            execution_lock_absent_and_not_invented=not (GATES / "execution-lock.json").exists())
    except BaseException:
        result["traceback"] = traceback.format_exc()
        raise
    finally:
        (output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], source_inputs=len(result["whole_source_inputs"]),
                         stages=19, actual_help_processes=len(result["help_processes"])), sort_keys=True))


if __name__ == "__main__":
    main()
