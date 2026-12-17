#!/usr/bin/env python3
"""Execute actual F32 triangle graphs and retain complete transport/Owner evidence."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent.parent / "rankn_triangle_autograd_v1"
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load(HERE.parent / "rankn_expand_v1/run.py", "triangle_ad_complete_transport")
cases = load(HERE / "cases.py", "triangle_ad_exact_recipes")
reader = load(HERE / "reference_rows.py", "triangle_ad_actual_reference_reader")
observer = load(HERE / "observer.py", "triangle_ad_complete_owner_decoder")
OPCODE = 60011
MASK = (1 << 64) - 1
VALUES = ("dtype", "shape", "strides", "offset", "numel", "width",
          "storage_bytes", "physical_hex", "logical_hex", "version")


def command(source, action, diagonal):
    return (OPCODE, 1, action, source, diagonal & MASK, 0, 0, 0)


class Runner(s.Runner):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


def empty(run, label):
    s.observer.Memory(run.owner(label)["bytes"]).population([], [])


def bind(binary, build_report):
    receiving = load(Path(__file__).resolve().parent / "build_binding.py",
                     "scoped_complete2487_training48_complete_four_cold_and_source_reader")
    return receiving.bind(binary, build_report)


def compare(actual, expected, label):
    for key in VALUES:
        s.need(actual[key] == expected[key], (label, "actual Torch observation", key, actual[key], expected[key]))
    for key in ("requires_grad", "is_leaf", "is_view"):
        s.need(actual["identity"][key] == expected["identity"][key], (label, "actual graph identity", key))


def check_wire(actual, query, data):
    meta = s.wire.meta(query)
    rank = actual["rank"]
    expected = dict(rank=rank, numel=actual["numel"],
        requires_grad=int(actual["identity"]["requires_grad"]),
        shape=actual["shape"] + [0] * (4 - rank), strides=actual["strides"] + [0] * (4 - rank),
        storage_id=actual["identity"]["storage_handle"],
        version_id=actual["identity"]["version_handle"], version=actual["version"],
        storage_offset=actual["offset"] * 4, storage_bytes=actual["storage_bytes"])
    s.need(meta == expected and data["value"] == actual["numel"]
           and data["payload"].hex() == actual["logical_hex"],
           "all public metadata and logical bytes agree with the full raw Owner decoder")


def states(run, handles, label):
    unique = list(dict.fromkeys(handles.values()))
    initial = run.memory(label + ":owner")
    decoded = {handle: initial.tensor(handle) for handle in unique}
    requests = []
    for handle in unique:
        requests.extend(((13, handle), (39, handle, 0, decoded[handle]["numel"])))
    replies = run.call(requests, label + ":public-read")
    for index, handle in enumerate(unique):
        check_wire(decoded[handle], *replies[index * 2:index * 2 + 2])
    return {name: decoded[handle] for name, handle in handles.items()}


def gradients(run, handles, label):
    unique = list(dict.fromkeys(handles.values()))
    requests = []
    for handle in unique:
        requests.extend(((59, handle), (91, handle)))
    replies = run.call(requests, label + ":get")
    by_source, exported = {}, []
    for index, handle in enumerate(unique):
        present, grad = replies[index * 2:index * 2 + 2]
        s.need(present["value"] in (0, 1) and bool(present["value"]) == bool(grad["value"]),
               "grad-presence and actual .grad object export agree")
        by_source[handle] = grad["value"]
        if grad["value"]:
            exported.append(grad["value"])
    decoded = states(run, {str(h): h for h in exported}, label + ":values") if exported else {}
    result = {name: None if not by_source[handle] else decoded[str(by_source[handle])]
              for name, handle in handles.items()}
    if exported:
        # Every 91 creates one public reference, including an already exported object.
        run.call([(41, handle) for handle in exported], label + ":release-exports")
    return result


def execute(run, row, observed=None):
    label = row["id"]
    replies = run.call([s.create(row["input"]), (202, 1, 1, s.wire.reference(1)),
                        s.create(row["seed"])], label + ":create")
    root, seed = replies[0]["value"], replies[2]["value"]
    source = root
    if row["category"] == "transpose":
        rank = len(row["input"]["shape"])
        source = run.call([(6, root, rank - 2, rank - 1)], label + ":transpose")[0]["value"]
    tensors = dict(root=root, source=source)
    y = run.call([command(source, row["action"], row["diagonal"])], label + ":triangle")[0]["value"]
    tensors["y"] = y
    if row["category"] == "chain":
        result = run.call([command(y, 3 - row["action"], row["second_diagonal"])],
                          label + ":chain")[0]["value"]
    elif row["category"] == "branch":
        other = run.call([command(source, 3 - row["action"], row["second_diagonal"])],
                         label + ":other")[0]["value"]
        tensors["other"] = other
        result = run.call([(2, 1, y, other)], label + ":add")[0]["value"]
    else:
        result = y
    tensors["result"] = result
    unique = list(dict.fromkeys(tensors.values()))
    run.call([(93, handle) for handle in unique if handle != root], label + ":retain-grad")
    forward = states(run, tensors, label + ":forward")
    seed_before = states(run, dict(seed=seed), label + ":seed")["seed"]
    s.need(all(forward["root"][key] == row["input"][key] for key in
               ("dtype", "shape", "strides", "offset", "width", "physical_hex")),
           "actual created AD leaf equals the complete raw input recipe")
    s.need(all(seed_before[key] == row["seed"][key] for key in
               ("dtype", "shape", "strides", "offset", "width", "physical_hex")),
           "actual created seed equals the complete raw input recipe")
    aliases = {name: next(candidate for candidate, token in tensors.items() if token == handle)
               for name, handle in tensors.items()}
    s.need(forward["y"]["identity"]["storage_handle"] != forward["source"]["identity"]["storage_handle"]
           and forward["y"]["identity"]["version_handle"] != forward["source"]["identity"]["version_handle"],
           "triangle output owns an independent Storage and Version, including empty tensors")
    expected = None if observed is None else observed["outcome"]
    if expected is not None:
        s.need(expected["status"] == "success" and expected["aliases"] == aliases,
               "actual Torch graph succeeds with the same aliases")
        for name in tensors:
            compare(forward[name], expected["tensors"][name], label + ":" + name)
        compare(seed_before, observed["seed_before"], label + ":seed")
    initial_gradients = gradients(run, tensors, label + ":initial-gradients")
    s.need(all(value is None for value in initial_gradients.values()), "all actual initial gradients are None")
    attempts = []
    for index, retain in enumerate((True, True, False, False)):
        step_label = label + f":backward-{index}"
        # This fixed population has no value-saving operation. An unexpected
        # actual reference exception remains a blocker, not a remapped status.
        if expected is not None:
            s.need(expected["backward"][index]["status"] == "success",
                   "actual reference backward succeeded; no guessed native error mapping")
        run.call([(57, result, seed, int(retain))], step_label)
        actual_gradients = gradients(run, tensors, step_label + ":gradients")
        after = states(run, tensors, step_label + ":forward")
        after_seed = states(run, dict(seed=seed), step_label + ":seed")["seed"]
        s.need({name: observer.stable(value) for name, value in after.items()} ==
               {name: observer.stable(value) for name, value in forward.items()}
               and observer.stable(after_seed) == observer.stable(seed_before),
               "actual backward preserves all forward and seed values, public identity, geometry and Version")
        if expected is not None:
            target = expected["backward"][index]["gradients"]
            for name, actual in actual_gradients.items():
                s.need((actual is None) == (target[name] is None), (label, index, name, "actual .grad None state"))
                if actual is not None:
                    compare(actual, target[name], label + f":backward-{index}:" + name)
        attempts.append(dict(index=index, retain_graph=retain, status="success", gradients=actual_gradients))
    run.call([(41, handle) for handle in reversed(unique)] + [(41, seed)], label + ":release-all")
    empty(run, label + ":reclaimed")
    run.call([command(root, row["action"], row["diagonal"])], label + ":stale-root", status=1)
    return dict(id=label, recipe_sha256=cases.digest(row), status="PASS", native_executed=True,
                actual_torch_comparison=observed is not None, aliases=aliases,
                forward=forward, seed=seed_before, backward=attempts,
                full_public_metadata_checked=True, full_raw_owner_retained=True,
                all_tensor_owners_reclaimed=True, stale_handle_full_rollback=True)


def controls(run):
    root = run.call([s.create(cases.recipe([2, 3], "contiguous")),
                     (202, 1, 1, s.wire.reference(1))], "control:create")[0]["value"]
    valid = command(root, 1, 0)
    bad = [("version", (OPCODE, 2, 1, 0), 7), ("action0", (OPCODE, 1, 0, 0), 7),
           ("action3", (OPCODE, 1, 3, 0), 7),
           ("reserved40", (*valid[:5], 1, 0, 0), 7),
           ("reserved48", (*valid[:6], 1, 0), 7),
           ("reserved56", (*valid[:7], 1), 7),
           ("missing", command(0, 1, 0), 1),
           ("relative", command(s.wire.reference(1), 1, 0), 1)]
    for name, request, code in bad:
        run.call([request], "control:" + name, status=code)
    run.call([valid, (OPCODE, 1, 3, s.wire.reference(1))], "control:late-error", status=7)
    run.call([(41, root)], "control:release")
    empty(run, "control:empty")
    refusals = 0
    for dtype in (1, 2, 4, 5, 6):
        row = s.fixed.source(dtype, [2, 3], [3, 1], 0, 6)
        handle = run.call([s.create(row)], f"control:dtype{dtype}:create")[0]["value"]
        run.call([command(handle, 1, 0)], f"control:dtype{dtype}:reject", status=5)
        run.call([(147, 1, 5, handle)], f"control:dtype{dtype}:release")
        empty(run, f"control:dtype{dtype}:empty")
        refusals += 1
    for rank in (0, 1, 5, 64):
        handle = run.call([s.create(s.fixed.source(0, [1] * rank, [1] * rank, 0, 1))],
                          f"control:rank{rank}:create")[0]["value"]
        run.call([command(handle, 1, 0)], f"control:rank{rank}:reject", status=2 if rank < 2 else 7)
        run.call([(147, 1, 5, handle)], f"control:rank{rank}:release")
        empty(run, f"control:rank{rank}:empty")
        refusals += 1
    return dict(protocol_refusals=len(bad), successful_prefix_rollbacks=1,
                unsupported_dtype_or_rank_refusals=refusals)


def producer_paths():
    relative = [
        "tests/rankn_triangle_autograd_v1/" + name for name in
        ("native.py", "replay.py", "observer.py", "cases.py", "reference.py", "reference_rows.py")]
    relative += ["tests/rankn_triangle_v1/cases.py", "tests/rankn_expand_v1/reference.py",
        "tests/rankn_expand_v1/run.py", "tests/rankn_expand_v1/fixed_cases.py",
        "tests/rankn_views/observer.py", "tests/rankn_views/owner_cas.py", "tests/rankn_tensor/observer.py",
        "tests/differentiable_view_native_review/protocol.py", "tests/differentiable_view_native_review/owner_client.py",
        "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py"]
    integrated = ["tests/triangle_integrated_autograd_v1/" + name for name in
                  ("derive.py", "edits.json", "native.py", "replay.py", "resources.py", "negative.py")]
    integrated += ["tests/rankn_triangle_autograd_v1/resources.py",
                   "tests/rankn_triangle_autograd_v1/negative.py",
                   "tools/current_runtime/triangle_integrated_v1/recheck.py"]
    receiving = [
        "tests/canonical_leaf2483_training48_v1/" + name for name in
        ("ad_native.py", "native.py", "replay.py", "negative.py", "build_binding.py",
         "sources.py", "source-edits.json", "workflow-edits.json", "README.md")]
    receiving += ["tests/canonical_leaf2483_training_public48_v1/run.py", "tests/canonical_leaf2483_training_public48_v1/negative.py",
        "tests/triangle_owned_training_v1/negative.py",
        "tests/triangle_owned_training_v1/reference_custody.py",
        "tests/triangle_owned_training_public_v1/run.py",
        "tests/triangle_owned_training_public_v1/negative.py",
        "tools/current_runtime/f32_owned_sgd_pytorch_v1/client.py",
        "tests/canonical_leaf2483_binary_v1/binding.py",
        ".github/workflows/hia-triangle-integrated.yml",
        ".github/workflows/hia-canonical-leaf2483-training48.yml"]
    receiving += [
        "tests/legacy_autograd_session_training48_v1/" + name for name in
        ("ad_native.py", "native.py", "replay.py", "negative.py", "build_binding.py",
         "sources.py", "source-edits.json", "workflow-edits.json", "README.md")]
    receiving += ["tests/legacy_autograd_session_training_public48_v1/run.py",
        "tests/legacy_autograd_session_training_public48_v1/negative.py",
        ".github/workflows/hia-legacy-autograd-session-training48.yml",
        "tests/legacy_autograd_session_backward422_v1/native_binding.py",
        "reports/legacy_autograd_session_v1/original2483.hepta",
        "reports/legacy_autograd_session_v1/candidate2487.hepta"]
    receiving += ["tools/current_runtime/legacy_autograd_session_v1/" + name for name in
        ("build.py", "compose.py", "source-edits.json", "gateways.hepta", "contract.json", "README.md")]
    receiving += [
        "tests/scoped_complete2487_training48_v1/" + name for name in
        ("ad_native.py", "native.py", "replay.py", "negative.py", "build_binding.py",
         "sources.py", "source-edits.json", "workflow-edits.json", "README.md")]
    receiving += ["tests/scoped_complete2487_training_public48_v1/run.py",
        "tests/scoped_complete2487_training_public48_v1/negative.py",
        ".github/workflows/hia-scoped-complete2487-training48.yml",
        "tests/scoped_complete2487_v1/admission.py",
        "tests/scoped_complete2487_v1/admission-edits.json",
        "tests/scoped_complete2487_v1/native_admission.py",
        "tests/scoped_complete2487_v1/native-admission-edits.json",
        "reports/scoped_complete2487_v1/original2487.hepta",
        "reports/scoped_complete2487_v1/parent2487.hepta",
        "reports/scoped_complete2487_v1/candidate2487.hepta"]
    receiving += ["tools/current_runtime/scoped_complete2487_v1/" + name for name in
        ("build.py", "build-edits.json", "compose.py", "constructor-edits.json",
         "source-edits.json", "gateways.hepta", "README.md")]
    return list(dict.fromkeys([ROOT / name for name in [*relative, *integrated, *receiving]]))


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
        relative = str(path.relative_to(ROOT))
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = s.sha(raw)
    report = dict(schema="heptatorch.rankn-triangle-autograd.native.v1", status="RUNNING",
        build=build, reference=reference, sources=sources, population_sha256=cases.digest(recipes),
        coverage=cases.coverage(recipes), planned_cases=len(recipes), cases=0, native_executed=False,
        actual_torch_comparison=not args.capture_only, torch_executed_by_this_process=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False, sessions=[])
    run = None
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for start in range(0, len(recipes), 32):
                label = f"batch-{start // 32:04d}"
                directory = args.output / label
                directory.mkdir()
                run = Runner(binary, directory, owner_cas=True)
                report["native_executed"] = True
                for index in range(start, min(start + 32, len(recipes))):
                    report["current_case"] = recipes[index]["id"]
                    item = execute(run, recipes[index], None if observations is None else observations[index])
                    item["session"] = label
                    stream.write(reader.canonical(item) + "\n")
                    stream.flush()
                    report["cases"] += 1
                run.finish()
                report["sessions"].append(dict(directory=label, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks,
                    owner_storage=run.cas.report()))
                run = None
                print(reader.canonical(dict(completed=report["cases"], planned=len(recipes))), flush=True)
        directory = args.output / "controls"
        directory.mkdir()
        run = Runner(binary, directory, owner_cas=True)
        report["controls"] = controls(run)
        run.finish()
        report["sessions"].append(dict(directory="controls", frames=run.calls,
            owner_observations=run.owners, rollback_frames=run.rollbacks,
            owner_storage=run.cas.report()))
        run = None
        report["post_execution_build"] = bind(binary, build_report)
        s.need(report["post_execution_build"] == build, "all original source/build inputs and products unchanged")
        s.need(all(s.sha((ROOT / name).read_bytes()) == value for name, value in sources.items()),
               "every complete producer byte remains unchanged")
        if observations is not None:
            s.need(reader.read(args.reference, recipes)[1] == reference, "complete actual reference unchanged")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(item[key] for item in report["sessions"])
        report.update(status="PASS_NATIVE_TRIANGLE_AUTOGRAD_CAPTURE_ONLY" if args.capture_only else
                      "PASS_NATIVE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL", backward_successes=4 * len(recipes))
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_NATIVE_TRIANGLE_AUTOGRAD", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None:
            try:
                run.finish()
            except BaseException as exc:
                report["finish_error"] = repr(exc)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(reader.canonical({key: report[key] for key in
        ("status", "cases", "backward_successes", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
