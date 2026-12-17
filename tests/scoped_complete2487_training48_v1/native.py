#!/usr/bin/env python3
"""Real 60011 backward gradients consumed by original kind0 owned SGD."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent.parent / "triangle_owned_training_v1"
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ad = load(Path(__file__).resolve().parent / "ad_native.py",
          "triangle_owned_exact_common_ad_gate")
s = ad.s
cases = load(HERE / "cases.py", "triangle_owned_frozen48")
reader = load(HERE / "reference_rows.py", "triangle_owned_actual_reference_reader")
observer = load(HERE / "observer.py", "triangle_owned_full_owner_decoder")
bind = ad.bind
COUNTS = dict(cases=48, backward_calls=192, parameter_updates=192,
              none_gradient_steps=240, optimizer_calls=432, zero_grad_calls=192,
              step_prefix_rollbacks=192, zero_grad_prefix_rollbacks=192,
              stale_optimizer_refusals=48, stale_parameter_refusals=48)


class Runner(ad.Runner):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


def constructor(parameter, configuration):
    defaults = struct.pack("<6Q", *configuration)
    groups = struct.pack("<10Q", 1, 1, 0, 0, 0, 0, 0, 0, 0, parameter)
    return (71, 0, s.wire.Payload(defaults), s.wire.Payload(groups), 0, 0, 0, 0)


def signature(value):
    if value is None:
        return None
    keys = (*ad.VALUES, "rank")
    identity = value["identity"]
    return dict(values={key: value[key] for key in keys},
                identity={key: identity[key] for key in
                          ("node", "incarnation", "storage_handle", "version_handle",
                           "requires_grad", "is_leaf", "is_view", "graph_code",
                           "parent_node", "second_parent_node", "action", "diagonal_bits")})


def state_signature(state):
    return {key: signature(value) if key in ("parameter", "gradient", "momentum_buffer") else value
            for key, value in state.items() if key != "ownership"}


def compare_tensor(actual, expected, source, label):
    ad.compare(actual, expected, label)
    s.need(expected["shares_storage"] ==
           (actual["identity"]["storage_handle"] == source["identity"]["storage_handle"]),
           (label, "actual storage-sharing relationship"))
    s.need(expected["identity"]["base_is_input"] is False,
           (label, "declared population contains no true Tensor view"))
    code = actual["identity"]["graph_code"]
    expected_name = None if code == 0 else \
        "TrilBackward0" if actual["identity"]["action"] == 1 else "TriuBackward0"
    s.need(code in (0, 60011) and expected["identity"]["grad_fn"] == expected_name,
           (label, "actual triangular graph versus no-grad/leaf identity"))


def compare_state(actual, expected, label):
    for name in ("parameter", "gradient", "momentum_buffer"):
        s.need((actual[name] is None) == (expected[name] is None),
               (label, name, "actual Tensor/None state"))
        if actual[name] is not None:
            compare_tensor(actual[name], expected[name], actual["parameter"], label + ":" + name)
    for key in ("optimizer_state_exists", "optimizer_state_fields"):
        s.need(actual[key] == expected[key], (label, "actual optimizer state", key))


def state(run, parameter, optimizer, configuration, previous_momentum, label):
    publication = run.call([(77, optimizer, 0, 0, 0)], label + ":publish-state")[0]
    momentum = publication["value"]
    s.need(not publication["payload"] and (not previous_momentum or momentum == previous_momentum),
           "state publication is idempotent and retains the actual existing momentum identity")
    group, inventory = run.call([(74, optimizer, 0), (76, optimizer, 0, 0)],
                                label + ":optimizer-inventory")
    handles = dict(parameter=parameter)
    if momentum:
        handles["momentum_buffer"] = momentum
    images = ad.states(run, handles, label + ":tensors")
    gradient = ad.gradients(run, dict(parameter=parameter), label + ":gradients")["parameter"]
    memory = run.memory(label + ":ownership")
    ownership = memory.optimizer(optimizer, parameter, configuration, momentum, group, inventory)
    pn = memory.node(memory.row(1, parameter)[6])
    s.need(bool(pn[45]) == (gradient is not None), "public .grad agrees with its physical binding")
    if gradient is not None:
        s.need(pn[48:50] == (gradient["identity"]["node"], gradient["identity"]["incarnation"]),
               "backward-produced public gradient is the exact native optimizer leaf binding")
        s.need(gradient["identity"]["storage_handle"] != images["parameter"]["identity"]["storage_handle"]
               and (not momentum or gradient["identity"]["storage_handle"] !=
                    images["momentum_buffer"]["identity"]["storage_handle"]),
               "real parameter, genuine gradient and momentum have independent storage")
    return dict(parameter=images["parameter"], gradient=gradient,
                optimizer_state_exists=bool(momentum),
                optimizer_state_fields=["momentum_buffer"] if momentum else None,
                momentum_buffer=images.get("momentum_buffer"), ownership=ownership), momentum


def step(run, optimizer, label, none=False):
    before = run.owner(label + ":before") if none else None
    reply = run.call([(72, optimizer)], label)[0]
    s.need(reply["value"] == 1 and reply["payload"] == b"",
           "the original kind0 mode0 ABI acknowledges a completed native step with word one")
    if none:
        after = run.owner(label + ":after")
        # Successful transactions publish a new Owner and validation can reuse
        # then release scratch slots. Preserve all original bytes, but compare
        # the entire live allocation graph rather than dead-slot generations.
        s.need(observer.Memory(before["bytes"]).live_allocation_state() ==
               observer.Memory(after["bytes"]).live_allocation_state(),
               "all-None native step preserves every live Owner row, Storage byte and descriptor")
    return reply["value"]


def execute(run, row, observed=None):
    label = row["id"]
    replies = run.call([s.create(row["input"]), (202, 1, 1, s.wire.reference(1))],
                       label + ":leaf")
    parameter = replies[0]["value"]
    reply = run.call([constructor(parameter, row["configuration"])], label + ":optimizer")[0]
    optimizer = reply["value"]
    s.need(optimizer and reply["payload"] == struct.pack("<4Q", 1, 1, 1, 0),
           "complete original kind0 optimizer inventory: one group, occurrence, unique parameter and no duplicates")
    expected = None if observed is None else observed["outcome"]
    if expected is not None:
        s.need(observed["id"] == label and observed["recipe"] == row
               and expected["status"] == "success"
               and expected["manually_supplied_parameter_gradient"] is False,
               "same complete actual backward-driven Torch trajectory")
    initial, momentum = state(run, parameter, optimizer, row["configuration"], 0, label + ":initial")
    s.need(initial["gradient"] is None and initial["optimizer_state_exists"] is False,
           "real leaf starts with None gradient and no lazy optimizer state")
    for key in ("dtype", "shape", "strides", "offset", "width", "physical_hex"):
        s.need(initial["parameter"][key] == row["input"][key], "all initial raw parameter bytes/geometry")
    acknowledgments = [step(run, optimizer, label + ":initial-none-step", none=True)]
    initial_none, momentum = state(run, parameter, optimizer, row["configuration"], momentum,
                                   label + ":initial-none")
    s.need(state_signature(initial_none) == state_signature(initial),
           "initial all-None step preserves all tensors, versions and lazy-state absence")
    if expected is not None:
        compare_state(initial, expected["initial"], label + ":initial")
        compare_state(initial_none, expected["initial_none"], label + ":initial-none")
    attempts = []
    for index, seed_recipe in enumerate(row["seeds"]):
        name = label + f":iteration-{index}"
        before, momentum = state(run, parameter, optimizer, row["configuration"], momentum,
                                 name + ":input-before")
        s.need(before["gradient"] is None, "each real new graph begins with a None leaf gradient")
        result, seed_row = run.call([ad.command(parameter, row["action"], row["diagonal"]),
                                    s.create(seed_recipe)], name + ":forward-and-seed")
        output, seed = result["value"], seed_row["value"]
        forward = ad.states(run, dict(output=output, seed=seed), name + ":forward")
        s.need(len({parameter, output, seed}) == 3
               and forward["output"]["identity"]["graph_code"] == 60011
               and forward["output"]["identity"]["storage_handle"] !=
                   before["parameter"]["identity"]["storage_handle"],
               "fresh actual triangular graph and independent output Storage")
        run.call([(57, output, seed, 0)], name + ":backward")
        after_backward, momentum = state(run, parameter, optimizer, row["configuration"], momentum,
                                         name + ":after-backward")
        s.need(after_backward["gradient"] is not None
               and signature(after_backward["parameter"]) == signature(before["parameter"]),
               "actual graph backward creates the real leaf .grad without changing the parameter")
        after_forward = ad.states(run, dict(output=output, seed=seed), name + ":after-backward-inputs")
        s.need(all(signature(after_forward[key]) == signature(forward[key]) for key in forward),
               "actual graph backward preserves output and seed values, layout, identity and Version")
        bad = (60011, 1, 3, parameter, 0, 0, 0, 0)
        run.call([(72, optimizer), bad], name + ":step-prefix-rollback", status=7)
        acknowledgments.append(step(run, optimizer, name + ":step"))
        after_step, momentum = state(run, parameter, optimizer, row["configuration"], momentum,
                                     name + ":after-step")
        s.need(signature(after_step["gradient"]) == signature(after_backward["gradient"]),
               "owned SGD directly consumes and preserves the genuine backward-produced gradient")
        run.call([(73, optimizer, 1), bad], name + ":zero-grad-prefix-rollback", status=7)
        run.call([(73, optimizer, 1)], name + ":zero-grad")
        after_clear, momentum = state(run, parameter, optimizer, row["configuration"], momentum,
                                      name + ":after-zero-grad")
        s.need(after_clear["gradient"] is None, "actual owned zero_grad clears the real binding to None")
        acknowledgments.append(step(run, optimizer, name + ":none-step", none=True))
        after_none, momentum = state(run, parameter, optimizer, row["configuration"], momentum,
                                     name + ":after-none-step")
        s.need(state_signature(after_clear) == state_signature(after_none),
               "all-None step preserves complete observable parameters, gradients and momentum state")
        if expected is not None:
            target = expected["backward"][index]
            s.need(target["index"] == index and target["status"] == "success",
                   "actual Torch backward and owned update both succeeded")
            for field, actual in (("input_before", before), ("after_backward", after_backward),
                                  ("after_step", after_step), ("after_zero_grad", after_clear),
                                  ("after_none_step", after_none)):
                compare_state(actual, target[field], name + ":" + field)
            compare_tensor(forward["output"], target["output"], before["parameter"], name + ":output")
            compare_tensor(forward["seed"], target["seed"], forward["seed"], name + ":seed")
        attempts.append(dict(index=index, input_before=before, output=forward["output"],
            seed=forward["seed"], after_backward=after_backward, after_step=after_step,
            after_zero_grad=after_clear, after_none_step=after_none,
            genuine_native_backward=True, parameter_gradient_injected=False,
            complete_step_prefix_rollback=True, complete_zero_grad_prefix_rollback=True))
        run.call([(41, output), (41, seed)], name + ":release-graph-and-seed")
    final, momentum = state(run, parameter, optimizer, row["configuration"], momentum, label + ":final")
    if expected is not None:
        compare_state(final, expected["final"], label + ":final")
        compare_tensor(initial["parameter"], observed["input_before"], initial["parameter"], label + ":input-before")
        compare_tensor(final["parameter"], observed["input_after"], final["parameter"], label + ":input-after")
        s.need(final["parameter"]["physical_hex"] == observed["external_input_after_hex"],
               "every final physical parameter byte matches actual external Torch backing storage")
    run.call([(78, optimizer)], label + ":release-optimizer")
    run.call([(72, optimizer)], label + ":stale-optimizer", status=1)
    handles = dict(parameter=parameter)
    if momentum:
        handles["momentum_buffer"] = momentum
    survivors = ad.states(run, handles, label + ":retained-state-survives-optimizer")
    s.need(all(signature(value) == signature(final[name]) for name, value in survivors.items()),
           "independent retained parameter/momentum values survive optimizer destruction")
    run.call([(41, handle) for handle in handles.values()], label + ":release-final-public-tensors")
    ad.empty(run, label + ":all-owners-reclaimed")
    run.call([ad.command(parameter, row["action"], row["diagonal"])],
             label + ":stale-parameter", status=1)
    ad.empty(run, label + ":after-stale-all-owners-reclaimed")
    s.need(len(attempts) == 4 and acknowledgments == [1] * 9, "exact original mode0 native call population")
    return dict(id=label, recipe_sha256=cases.digest(row), initial=initial, initial_none=initial_none,
                backward=attempts, final=final, native_step_acknowledgments=acknowledgments,
                native_mode0_python_none_return_qualified=False, parameter_gradient_injected=False,
                counts=dict(cases=1, backward_calls=4, parameter_updates=4, none_gradient_steps=5,
                    optimizer_calls=9, zero_grad_calls=4, step_prefix_rollbacks=4,
                    zero_grad_prefix_rollbacks=4, stale_optimizer_refusals=1,
                    stale_parameter_refusals=1), all_tensor_optimizer_owners_reclaimed=True)


def producer_paths():
    paths = ad.producer_paths()
    paths += [HERE / name for name in
              ("native.py", "replay.py", "observer.py", "cases.py", "reference.py", "reference_rows.py",
               "observe.py", "observed_rows.py")]
    return list(dict.fromkeys(paths))


def summed(results):
    counts = {name: sum(item["counts"][name] for item in results) for name in COUNTS}
    s.need(counts == COUNTS, "all fixed48 trajectory denominators recomputed from complete outcomes")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference", type=Path)
    mode.add_argument("--capture-only", action="store_true")
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "use unoptimized Python -I -S -B")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, build_report)
    recipes = cases.cases()
    observations, reference = (None, None) if args.capture_only else reader.read(args.reference, recipes)
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = s.sha(raw)
    report = dict(schema="heptatorch.triangle-owned-training.native.v1", status="RUNNING",
        build=build, reference=reference, sources=sources, population_sha256=cases.digest(recipes),
        coverage=cases.coverage(recipes), planned_cases=48, cases=0, native_executed=False,
        actual_torch_tensor_state_comparison=not args.capture_only, torch_executed_by_this_process=False,
        native_optimizer_abi="kind0 mode0 u64 acknowledgment one",
        native_mode0_python_none_return_qualified=False, gradient_injected_by_test=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False, sessions=[])
    run = None
    results = []
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for start in range(0, len(recipes), 8):
                label = f"batch-{start // 8:04d}"
                directory = args.output / label
                directory.mkdir()
                run = Runner(binary, directory, owner_cas=True)
                report["native_executed"] = True
                for index in range(start, min(start + 8, len(recipes))):
                    report["current_case"] = recipes[index]["id"]
                    item = execute(run, recipes[index], None if observations is None else observations[index])
                    item["session"] = label
                    stream.write(reader.canonical(item) + "\n")
                    stream.flush()
                    results.append(item)
                    report["cases"] += 1
                run.finish()
                report["sessions"].append(dict(directory=label, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks,
                    owner_storage=run.cas.report()))
                run = None
                print(reader.canonical(dict(completed=report["cases"], planned=48)), flush=True)
        report["counts"] = summed(results)
        report["post_execution_build"] = bind(binary, build_report)
        s.need(report["post_execution_build"] == build, "all complete source/build products unchanged")
        s.need(all(s.sha((ROOT / name).read_bytes()) == digest for name, digest in sources.items()),
               "all complete original producer bytes unchanged during native execution")
        if observations is not None:
            s.need(reader.read(args.reference, recipes)[1] == reference, "all complete actual reference bytes unchanged")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(item[key] for item in report["sessions"])
        s.need(report["rollback_frames"] == 480, "all four kinds of complete native refusal transactions")
        report.update(status="PASS_NATIVE_TRIANGLE_OWNED_TRAINING_CAPTURE_ONLY" if args.capture_only else
                      "PASS_NATIVE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL")
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_NATIVE_TRIANGLE_OWNED_TRAINING", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None:
            try:
                run.finish()
            except BaseException:
                pass
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(reader.canonical({key: report[key] for key in
          ("status", "cases", "counts", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
