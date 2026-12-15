#!/usr/bin/env python3
"""Compare the new public mode-1 step with all original actual domain56 rows."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER_SHA = "a01ca18bb54ae2de91ab5cbaac9aca8c86a85b0d380fe0a780d7bdbff892f891"
LOCK_SHA = "0d945b51b9416851e76e34b9cd895fb6d5ea9b8048b0d7f84f4e8c12cdc963e1"
FRONTEND_SHA = "ed7f8c0ca724e929e8c6626701f7c904cf081dd58f20d86bd3ff1753e233fa03"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def populations(repository, reference_root):
    directory = repository / "tests/typed_owned_sgd_weight_decay_v1"
    implementation = load(directory / "run.py", "pytorch_step_original_weight_decay_gate")
    fixtures = load(directory / "cases.py", "pytorch_step_original_fixtures")
    alpha = load(directory / "alpha_range_run.py", "pytorch_step_original_alpha_reader")
    lr = load(directory / "lr_range_run.py", "pytorch_step_original_lr_reader")
    _, _, domain_binding = implementation.read_reference(reference_root / "domain24", fixtures)
    domain_rows = [json.loads(line) for line in gzip.decompress(
        (reference_root / "domain24/domain-observations.jsonl.gz").read_bytes()).splitlines()]
    domain_binding["domain_observations"] = implementation.identity(reference_root / "domain24/domain-observations.jsonl.gz")
    domain_binding["domain_population_sha256"] = fixtures.DOMAIN_SHA256
    groups = dict(domain24=(fixtures.domain_cases(), domain_rows, domain_binding),
        wd16=alpha.read_reference_ranges(reference_root / "wd16", fixtures),
        lr16=lr.read_reference_ranges(reference_root / "lr16", fixtures))
    for label, (samples, rows, _) in groups.items():
        need(len(samples) == len(rows) == (24 if label == "domain24" else 16), "complete independent actual population")
        need(all(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
                 and row["actual_torch_executed"] is True and row["arithmetic_model_executed"] is False
                 and row["constructor"]["status"] == "succeeded"
                 and [event["label"] for event in row["events"]] ==
                     ["initial", "initial-none-step", "bound-0", "after-first-attempt"]
                 for sample, row in zip(samples, rows)), "unaltered actual inputs, constructor and four-event schedule")
    return implementation, groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "reference-root", "atomic-records", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--build-repository", type=Path, default=ROOT)
    parser.add_argument("--frontend", type=Path, default=ROOT / "tools/current_runtime/typed_owned_sgd_pytorch_v1/client.py")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    helper_path = ROOT / "tests/triangle_captured_training_v1/functional_sgd120.py"
    inherited_lock_path = helper_path.with_name("functional-sgd120-inputs.json")
    need(sha(helper_path.read_bytes()) == HELPER_SHA and sha(inherited_lock_path.read_bytes()) == LOCK_SHA,
         "complete frozen paired-build binding helper")
    helper = load(helper_path, "pytorch_step_complete_build_binding")
    inherited_lock = json.loads(inherited_lock_path.read_text())
    identity, dump = helper.identity, helper.dump
    source_lock_path = HERE / "original-inputs.json"
    source_lock = json.loads(source_lock_path.read_text())
    repository = args.repository.resolve(strict=True)
    application = args.application.resolve(strict=True)
    reference_root = args.reference_root.resolve(strict=True)
    frontend_path = args.frontend.resolve(strict=True)
    need(identity(frontend_path)["sha256"] == FRONTEND_SHA, "complete fixed public step implementation")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    pins = {str(path): identity(path) for path in
        (Path(__file__).resolve(), HERE / "case.py", HERE / "derive.py", HERE / "owner_replay.py", source_lock_path,
         helper_path, inherited_lock_path, frontend_path)}
    source_paths = {}
    for relative, expected in source_lock["sources"].items():
        path = (frontend_path.parent.parent / "typed_owned_sgd_captured_v1/client.py"
                if relative == "tools/current_runtime/typed_owned_sgd_captured_v1/client.py" else repository / relative)
        need(identity(path) == expected, "complete unmodified independent source: " + relative)
        source_paths[relative] = path
        pins[str(path)] = expected
    for label in ("domain24", "wd16", "lr16"):
        for path in (reference_root / label).iterdir():
            need(path.is_file(), "ordinary complete reference artifacts")
            pins[str(path)] = identity(path)
    report = dict(schema="heptatorch.pytorch-step.public56.v1", status="RUNNING", cases=[], processes=[],
        actual_torch_executed_this_run=False, actual_native_executed=True,
        native_arithmetic_executed_in_hia=True, host_expected_tensor_arithmetic=False,
        old_mode0_contract_modified=False, original_mode0_reports_reclassified=False,
        original_case_population_modified=False, new_version_state_audit_explicit=True,
        qualification_producers=pins, all_parent_training_gates_qualified=False, full_pytorch_rewrite_complete=False)
    current = None
    try:
        before, _ = helper.bind_application(application, args.build_repository.resolve(strict=True), inherited_lock)
        report["build"] = before
        binary = application / "native-first/heptatorch"
        report["binary"] = identity(binary)
        frontend = load(frontend_path, "pytorch_step_actual_public_frontend")
        implementation, groups = populations(repository, reference_root)
        report["actual_references"] = {label: value[2] for label, value in groups.items()}
        report["preserved_atomic_baseline"] = {}
        for label, (_, _, binding) in groups.items():
            path = args.atomic_records / label / "report.json"
            atomic = json.loads(path.read_text())
            need(atomic["status"] == "OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE"
                 and atomic["cases_executed"] == source_lock["populations"][label]["cases"]
                 and atomic["torch_error_state_namespace_differences"] == source_lock["populations"][label]["expected_mode0_state_differences"]
                 and atomic["reference_image_mismatches"] == 0 and atomic["all_inputs_unchanged"] is True
                 and atomic["native_transactional_refusal_contract_preserved"] is True
                 and atomic["binary"]["sha256"] == before["native_sha256"], "unchanged full atomic observation on the same image")
            for key in ("report", "observations"):
                need({k:atomic["actual_reference"][key][k] for k in ("bytes", "sha256")} ==
                     {k:binding[key][k] for k in ("bytes", "sha256")}, "both interfaces use the same independent actual reference bytes")
            pins[str(path)] = identity(path)
            report["preserved_atomic_baseline"][label] = dict(report=identity(path),
                status=atomic["status"], namespace_differences=atomic["torch_error_state_namespace_differences"])
        derivation = load(HERE / "derive.py", "pytorch_step_explicit_audit_derivation")
        audit, body, proof = derivation.derive(repository / "tests/typed_owned_sgd_weight_decay_v1/domain_run.py")
        (output / "derived-state-audit.py").write_bytes(body)
        dump(output / "audit-derivation.json", proof)
        report["audit_derivation"] = identity(output / "audit-derivation.json")
        base = load(repository / "tests/typed_sgd_v1/run.py", "pytorch_step_original_transport_case")
        borrowed = load(repository / "tests/typed_backward_branching_v1/run.py", "pytorch_step_original_owner_reader")
        wire, observer, dependencies = borrowed.dependencies(repository)
        casmodule = load(repository / "tests/rankn_views/owner_cas.py", "pytorch_step_original_lossless_cas")
        cas = casmodule.Writer(output / "owner-cas")
        case_module = load(HERE / "case.py", "pytorch_step_new_actual_case")
        Case = case_module.make_case(audit.make_domain_case(implementation, base), frontend, need, sha, audit.words)
        report["dependencies"] = dependencies
        dump(output / "report.json", report)
        for label, (samples, rows, _) in groups.items():
            directory = output / label
            directory.mkdir()
            for sample, reference in zip(samples, rows):
                current = Case(sample, reference, binary, directory / sample["id"], wire, observer, borrowed, cas)
                row = current.execute()
                current = None
                report["cases"].append(dict(population=label, **row))
                dump(output / "report.json", report)
            print(label + ": all original actual rows matched through public step", flush=True)
        need(len(report["cases"]) == 56 and all(row["status"] == "PASS_PUBLIC_MODE1_STEP_AND_ACTUAL_TORCH_CASE"
             for row in report["cases"]), "the complete original56 population actually passed through the new frontend")
        report["owner_storage"] = cas.report()
        execution = dict(schema="heptatorch.pytorch-step.actual-native-execution.v1",
            status="PASS_COMPLETE_PUBLIC56_NATIVE_EXECUTION", binary=report["binary"],
            cases=report["cases"], owner_storage=report["owner_storage"],
            qualification_producers=pins, actual_references=report["actual_references"],
            preserved_atomic_baseline=report["preserved_atomic_baseline"],
            actual_native_executed=True, actual_torch_executed_this_run=False)
        dump(output / "native-execution.json", execution)
        replay_module = load(HERE / "owner_replay.py", "pytorch_step_complete_recorded_owner_readback")
        replay = replay_module.replay(output, repository / "tests/rankn_views/owner_cas.py")
        dump(output / "owner-replay.json", replay)
        report["complete_owner_replay"] = identity(output / "owner-replay.json")
        report["native_execution"] = identity(output / "native-execution.json")
        after, _ = helper.bind_application(application, args.build_repository.resolve(strict=True), inherited_lock)
        need(before == after, "complete paired build and both parent inverses unchanged after the new actual execution")
        need(all(identity(Path(path)) == pin for path, pin in pins.items()), "every complete original/new producer and actual reference unchanged")
        _, reread = populations(repository, reference_root)
        need({key: value[2] for key, value in reread.items()} == report["actual_references"],
             "independent original reference readers agree after all actual calls")
        need(all(borrowed.identity(pin["path"]) == pin for pin in dependencies.values()),
             "complete original transport and physical readers unchanged")
        sums = {key: sum(row[key] for row in report["cases"]) for key in
            ("frames", "public_step_calls", "actual_torch_events_compared", "exact_actual_state_maps_compared",
             "parameter_updates", "caught_runtime_errors", "none_gradient_steps", "exact_owner_refusals",
             "reference_image_mismatches", "reference_state_mismatches", "owner_observations")}
        need(sums["public_step_calls"] == 168 and sums["actual_torch_events_compared"] == 224
             and sums["exact_actual_state_maps_compared"] == 224 and sums["parameter_updates"] == 16
             and sums["caught_runtime_errors"] == 40 and sums["none_gradient_steps"] == 112
             and sums["reference_image_mismatches"] == sums["reference_state_mismatches"] == 0,
             "complete bounded API actual comparison denominators")
        report.update(status="PASS_PUBLIC_MODE1_STEP56_ON_CAPTURED2305", cases_executed=56,
            complete_original56_population_executed=True, all_inputs_unchanged=True,
            original_mode0_namespace_differences_preserved=36,
            public_step_namespace_differences=0, all_processes_normal_exit_and_eof=True,
            complete_owner_readback=replay["complete_owner_observations"],
            complete_owner_logical_bytes=replay["cumulative_raw_bytes"], **sums)
        report["scope"] = ("A non-owning public kind-3 OwnedSGDStep.step selects mode 1, returns None or raises "
            "the actual Torch RuntimeError, and preserves actual partial state. All original56 cases and224 "
            "Torch events are compared in new native executions. The old mode0 atomic interface and its36 "
            "OPEN state differences remain unchanged. This does not implement full torch.optim.SGD.")
    except BaseException as error:
        if current is not None:
            current.abort()
        report.update(status="FAIL_PUBLIC_MODE1_STEP56", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases_executed", "public_step_calls",
        "caught_runtime_errors", "exact_actual_state_maps_compared", "original_mode0_namespace_differences_preserved",
        "public_step_namespace_differences", "complete_owner_readback", "complete_owner_logical_bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()

