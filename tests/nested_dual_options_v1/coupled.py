#!/usr/bin/env python3
"""Run both AD engines through one Owner and one SGD optimizer against fresh coupled88."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/typed_owned_sgd_options_v1/run.py": "e71f22e1ea01d8885565dd9942c1d563956d4513365fee1b3bc333d6bad9882b",
    "tests/typed_owned_sgd_captured_v1/run.py": "21d34283924777fde54f7a56c2e2b988b26a1b73ad01a29aa648f7377327d7d0",
    "tests/typed_sgd_v1/run.py": "7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42",
    "tests/typed_backward_branching_v1/run.py": "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/typed_owned_sgd_options_v1/collect.py": "5e20853d3e9df8f16f284638d4aa6bb40b4455e627f11c508be2254287355509",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def read_reference(directory, fixtures, inputs):
    report = inputs.json(directory / "report.json")
    samples = fixtures.cases()
    need(report["schema"] == "heptatorch.dual-options.coupled-actual-reference.v1"
         and report["status"] == "PASS_ACTUAL_TORCH_DUAL_OPTIONS_REFERENCE88"
         and report["cases"] == 88 and report["actual_torch_executed"]
         and not report["native_executed"] and not report["arithmetic_model_executed"]
         and report["population_sha256"] == fixtures.FROZEN_SHA256
         and report["coverage"] == fixtures.coverage(samples), "whole separate actual coupled88 reference")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2"
         and report["exact_official_wheel_and_installed_members_verified"]
         and report["immutable_members_before_after_equal"] and report["immutable_installed_members"] == 12567
         and report["wheel"] == dict(bytes=209530490,
             sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
         and report["all_inputs_rechecked"]["wheel_bytes"] == 209530490,
         "complete pinned actual Torch wheel and installed-member custody")
    need(inputs.read(directory / "installed-before.json") == inputs.read(directory / "installed-after.json"),
         "whole immutable official inventories remain byte-identical")
    need(inputs.json(directory / "population.json") == samples, "complete new input population captured")
    for relative, pin in report["source_files"].items():
        inputs.read(ROOT / relative, dict(sha256=pin))
    producer = HERE / "reference.py"
    process = inputs.json(directory / "capture-process.json")
    producer_raw = inputs.read(producer)
    need(process["started"] and process["exit_code"] == 0 and process["stdout_EOF"]
         and process["stderr_EOF"] and not process["timed_out"]
         and process["producer"] == dict(bytes=len(producer_raw), sha256=sha(producer_raw)),
         "complete separately supervised current actual producer")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("capture." + channel), process[channel])
    need(process["stderr"]["bytes"] == 0, "actual reference completed with empty stderr")
    collection = inputs.json(directory / "collection.json")
    need(collection["status"] == "PASS_SUPERVISED_ACTUAL_REFERENCE"
         and collection["actual_torch_completion_verified"] and collection["no_native_or_analytic_fallback"],
         "unchanged explicit-producer actual collector admitted the child")
    reference = load(producer, "dual_options_reference_source_inverse")
    _, original, derived, proof = reference.derive()
    need(report["reference_derivation"] == proof
         and inputs.read(directory / "original-options-reference.py") == original
         and inputs.read(directory / "derived-options-reference.py") == derived,
         "entire original and two-real-backward reference derivation")
    raw = inputs.read(directory / "observations.jsonl.gz", report["observations"])
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    need(len(rows) == len(samples) == 88, "one original actual observation per coupled input")
    for sample, row in zip(samples, rows):
        need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
             and row["status"] == "OBSERVED_ACTUAL_TORCH_TYPED_SGD_OPTIONS"
             and row["actual_torch_executed"] and not row["native_executed"]
             and not row["arithmetic_model_executed"] and not row["native_wire_projection_included"]
             and row["witness_comparison_failures"] == 0, "literal complete actual observation without a model oracle")
        need([event["label"] for event in row["events"]] == fixtures.LABELS and len(row["steps"]) == 8,
             "entire inherited actual event and step schedule")
    need(sum(step["error"] is not None for row in rows for step in row["steps"])
         == report["actual_exceptions"] == 56 and report["actual_step_calls"] == 704,
         "entire captured actual exception and optimizer-call populations")
    return samples, rows, dict(report=sha(inputs.read(directory / "report.json")), observations=sha(raw),
        process=sha(inputs.read(directory / "capture-process.json")), population_sha256=fixtures.FROZEN_SHA256)


def make_case(options, base, captured, client):
    Parent = options.make_case(base, captured, client)

    class Case(Parent):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.backend_gradients = {}
            self.backend_calls = dict(A=0, B=0)
            self.mixed_steps = []

        def bind_round(self, index):
            label = f"bound-{index}"
            for name in self.sample["active_rounds"][index]:
                need(self.active[name] is None, "fresh real coupled gradient binding")
                spec = self.specs[name]
                engines = self.sample["gradient_engines"][name]
                for engine in engines:
                    raw = bytes.fromhex(spec["gradient_parts_raw16"][index][engine]
                        if self.sample["shared_leaf"] else spec["gradient_raw16"][index])
                    data = bytearray(b"\x55\x35" * (2 * spec["count"] + 1))
                    for at in range(spec["count"]):
                        data[2 * (1 + 2 * at):2 * (2 + 2 * at)] = raw[2 * at:2 * at + 2]
                    seed_role, view_role = "seed:" + name, "backward:" + name
                    self.tensor(seed_role, spec, bytes(data), [2] + [1] * (spec["rank"] - 1), 1)
                    geometry = base.geometry(spec["dtype"], spec["shape"], spec["strides"], 0, spec["count"])
                    opcode, action = (218, 1) if engine == "A" else (221, 7)
                    result, = self.call([(opcode, 1, action, self.tokens["parameter:" + name],
                        self.wire.Payload(geometry), len(geometry), 0, 0)], label + "-view-" + engine + "-" + name)
                    need(result["value"] and not result["payload"] and result["value"] not in self.tokens.values(),
                         "distinct actual view from the selected real AD engine")
                    self.tokens[view_role] = result["value"]
                    command = ((218, 1, 3, self.tokens[view_role], self.tokens[seed_role], 0, 0, 0)
                               if engine == "A" else
                               (221, 1, 1, self.tokens[view_role], self.tokens[seed_role], 1, 0, 0))
                    self.ack([command], label + "-backward-" + engine + "-" + name)
                    self.backend_calls[engine] += 1
                    release = (211, 4) if engine == "A" else (221, 10)
                    self.ack([(release[0], 1, release[1], self.tokens.pop(view_role), 0, 0, 0, 0),
                              (147, 1, 5, self.tokens.pop(seed_role), 0, 0, 0, 0)],
                             label + "-release-seed-view-" + engine + "-" + name)
                getter = 217 if engines[-1] == "A" else 221
                result, = self.call([(getter, 1, 2, self.tokens["parameter:" + name], 0, 0, 0, 0)],
                                   label + "-publish-gradient-" + name)
                need(result["value"] and not result["payload"] and result["value"] not in self.tokens.values(),
                     "one distinct public gradient after all actual contributions")
                role = "gradient:" + name + ":" + str(self.serial[name])
                self.serial[name] += 1
                self.tokens[role] = result["value"]
                self.gradients.append(role)
                self.active[name] = role
                self.backend_gradients[role] = tuple(engines)
            # Every original raw16, Version, state, lifetime and eight-table assertion
            # compares the entire fresh Torch event without adaptation.
            self.audit(label)

        def step(self, label):
            active = {name: role for name, role in self.active.items() if role is not None}
            engines = {engine for role in active.values() for engine in self.backend_gradients[role]}
            before = self.owner(label + "-coupled-owner-before") if engines == {"A", "B"} else None
            optimizer, session, pid = self.optimizer, self.session, self.session.pid
            super().step(label)
            if before is not None:
                after = self.owner(label + "-coupled-owner-after")
                need(optimizer == self.optimizer and self.session is session and self.session.pid == pid,
                     "both gradient families are trained by the same actual Owner and optimizer")
                same_group = any(
                    {engine for name in group["parameters"] if name in active
                     for engine in self.backend_gradients[active[name]]} == {"A", "B"}
                    for group in self.sample["groups"])
                self.mixed_steps.append(dict(label=label, optimizer=optimizer, pid=self.session.pid,
                    same_owner=True, same_optimizer=True, same_group=same_group,
                    shared_leaf=self.sample["shared_leaf"],
                    gradient_sources={name:list(self.backend_gradients[role]) for name,role in active.items()},
                    before=dict(bytes=len(before["bytes"]), sha256=sha(before["bytes"]), pointer=before["pointer"]),
                    after=dict(bytes=len(after["bytes"]), sha256=sha(after["bytes"]), pointer=after["pointer"]),
                    original_step_value_gradient_state_and_rollback_predicates_preserved=True))
    return Case


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated complete coupled native run")
    binding = load(HERE / "binding.py", "dual_options_coupled_binding")
    inputs = binding.Inputs()
    output = args.output.absolute()
    need(not output.exists(), "fresh complete coupled88 output")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = dict(schema="heptatorch.dual-options.coupled-native.v1", status="RUNNING",
        cases=[], native_executed=None, fresh_reference_compared=False, complete88=False,
        all_original_training_numeric_state_owner_and_rollback_predicates_preserved=True,
        original_options320_replaced=False, runtime_qualified=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    current = None
    try:
        inputs.read(Path(__file__).resolve())
        for relative, pin in PINS.items():
            inputs.read(ROOT / relative, dict(sha256=pin))
        for name in ("cases.py", "reference.py", "binding.py"):
            inputs.read(HERE / name)
        baseline, inverse, binary, cold = binding.admit_application(args.application, inputs)
        report.update(complete_current_build=baseline, source_and_reader_inverse=inverse, cold_pair=cold,
                      source_sha256=baseline["source_sha256"], native_sha256=baseline["native_sha256"])
        fixtures = load(HERE / "cases.py", "dual_options_native_fixtures")
        options = load(ROOT / "tests/typed_owned_sgd_options_v1/run.py", "dual_options_original_steps")
        captured = load(ROOT / "tests/typed_owned_sgd_captured_v1/run.py", "dual_options_original_owner")
        base = load(ROOT / "tests/typed_sgd_v1/run.py", "dual_options_original_transport")
        borrowed = load(ROOT / "tests/typed_backward_branching_v1/run.py", "dual_options_original_reader")
        wire, observer, dependencies = borrowed.dependencies(ROOT)
        for row in dependencies.values():
            inputs.read(row["path"], row)
        cas_module = load(ROOT / "tests/rankn_views/owner_cas.py", "dual_options_complete_owner_cas")
        cas = cas_module.Writer(output / "owner-cas")
        client_path = ROOT / "tools/current_runtime/typed_owned_sgd_options_v1/client.py"
        for path in (client_path, client_path.with_name("protocol.json"),
                     ROOT / "tools/current_runtime/typed_owned_sgd_captured_v1/client.py"):
            inputs.read(path)
        client = load(client_path, "dual_options_original_client")
        samples, observations, reference = read_reference(args.reference, fixtures, inputs)
        report["actual_reference"] = reference
        Case = make_case(options, base, captured, client)
        for sample, observed in zip(samples, observations):
            current = Case(sample, observed, binary, output / sample["id"], wire, observer, borrowed, cas)
            result = current.execute()
            need(set(current.backend_calls) == {"A", "B"} and all(current.backend_calls.values()),
                 "each actual trajectory executes both AD engines")
            result.update(engine_order=sample["engine_order"], shared_leaf=sample["shared_leaf"],
                actual_backwards_by_engine=current.backend_calls, mixed_training_steps=current.mixed_steps,
                original_training_case_completed=True)
            report["cases"].append(result)
            current = None
            dump(output / "report.json", report)
            print(json.dumps(dict(stage="native-coupled-options", completed=len(report["cases"]),
                                  id=sample["id"])), flush=True)
        need(len(report["cases"]) == 88, "entire coupled88 population without selection")
        report.update(backwards_by_engine={engine:sum(row["actual_backwards_by_engine"][engine] for row in report["cases"])
                      for engine in ("A", "B")},
                      mixed_gradient_sgd_steps=sum(len(row["mixed_training_steps"]) for row in report["cases"]),
                      same_group_mixed_sgd_steps=sum(step["same_group"] for row in report["cases"] for step in row["mixed_training_steps"]),
                      shared_leaf_mixed_sgd_steps=sum(step["shared_leaf"] for row in report["cases"] for step in row["mixed_training_steps"]))
        for name in ("parameter_updates", "none_gradient_steps", "caught_exceptions", "legacy_mode0_atomic_refusals",
                     "exact_owner_refusals", "actual_torch_events_compared", "actual_step_effects_compared",
                     "reference_mismatches", "frames", "owner_observations"):
            report[name] = sum(row[name] for row in report["cases"])
        need(report["backwards_by_engine"] == dict(A=444, B=444)
             and report["mixed_gradient_sgd_steps"] == 432 and report["same_group_mixed_sgd_steps"] == 408
             and report["shared_leaf_mixed_sgd_steps"] == 40
             and report["actual_torch_events_compared"] == 1672 and report["actual_step_effects_compared"] == 704
             and report["caught_exceptions"] == report["legacy_mode0_atomic_refusals"] == 56
             and report["exact_owner_refusals"] == 1992 and report["reference_mismatches"] == 0,
             "entire coupled and shared-leaf training, caught-state and whole-Owner rollback populations")
        readback = cas_module.Reader(output / "owner-cas")
        observed_count = logical_bytes = 0
        for row in report["cases"]:
            snapshots = inputs.json(output / row["id"] / "owners.json")
            need(len(snapshots) == row["owner_observations"] and snapshots,
                 "every complete coupled-case physical snapshot")
            previous_frame = 0
            for snapshot in snapshots:
                need(previous_frame <= snapshot["frame"] <= row["frames"]
                     and snapshot["length"] > 0, "ordered complete actual Owner observations")
                raw = readback.get(snapshot["sha256"], snapshot["length"])
                need(len(raw) == snapshot["length"] and sha(raw) == snapshot["sha256"],
                     "entire physical coupled Owner reread")
                previous_frame = snapshot["frame"]
                observed_count += 1
                logical_bytes += len(raw)
        need(observed_count == cas.observations and logical_bytes == cas.logical_bytes
             and readback.used_owners == cas.owners and readback.used_blocks == cas.blocks
             and {p.stem for p in (output / "owner-cas/owners").glob("*.json")} == cas.owners
             and {p.stem for p in (output / "owner-cas/blocks").glob("*.gz")} == cas.blocks,
             "exact complete coupled physical Owner and lossless block census")
        report.update(all_raw_owner_observations_read_back=observed_count,
                      complete_physical_owner_readback=True)
        need(read_reference(args.reference, fixtures, inputs)[2] == reference, "entire fresh reference unchanged")
        final, inverse_after, _, cold_after = binding.admit_application(args.application, inputs)
        need(final == baseline and inverse_after == inverse and cold_after == cold,
             "all complete source inverses and both cold builds unchanged")
        report.update(status="PASS_ACTUAL_TORCH_AND_NATIVE_COUPLED_DUAL_OPTIONS88",
            cases_executed=88, complete88=True, native_executed=True, fresh_reference_compared=True,
            all_cases_reclaimed=True, all_eight_tables_accounted=True,
            population_sha256=fixtures.FROZEN_SHA256, coverage=fixtures.coverage(samples),
            complete_inputs=inputs.recheck(), owner_storage=cas.report())
    except BaseException as error:
        if current is not None:
            current.abort()
        report.update(status="FAIL_COUPLED_DUAL_OPTIONS", error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        dump(output / "report.json", report)
    print(json.dumps({key:report[key] for key in (
        "status", "cases_executed", "mixed_gradient_sgd_steps", "same_group_mixed_sgd_steps",
        "shared_leaf_mixed_sgd_steps", "caught_exceptions", "reference_mismatches")}), flush=True)


if __name__ == "__main__":
    main()
