#!/usr/bin/env python3
"""Run fixed chained AsStrided cases and private-ancestor lifetime checks in HIA."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import traceback


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name, expected=None):
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete fixed dependency: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if path.read_bytes() != raw:
        raise ValueError("complete dependency unchanged during import")
    return value


direct = load(HERE.parent / "rankn_strided_autograd_v1/native.py", "chain60016_original_native",
              "d494b1907cd50f4967483ba84f0d7cb1edae8842df0cbf7d94c7420facb81157")
s = direct.s
cases = load(HERE.parent / "rankn_strided_chained_autograd_v1/cases.py", "chain60016_fixed_cases",
             "9ca265839600b0743a2e9a84a85da5d50fa951b86d65368eb112e6839f10c4f2")
reader = load(HERE.parent / "rankn_strided_chained_autograd_v1/reference_rows.py", "chain60016_actual_reader")
observer = load(HERE / "observer.py", "chain60016_owner_decoder")
POPULATION = "6c91b6643fadc12adbddef41cf4d6b24b890d66f177bfa82b3e721dab603d729"
SOURCE = "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
BATCH = 16
OPCODE = 60016
BAD_HEADER = (OPCODE, 2, 0, 0, 0, 0, 0, 0)
LIFETIME_CASES = (
    "rank05-identity-v0",
    "deep8-rank64-transpose-v1",
    "deep8-rank05-empty-intermediate-v0",
)


class Runner(s.Runner):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


def command(action, first=0, second=0, third=0):
    return (OPCODE, 1, action, first, second, third, 0, 0)


def view_command(parent, geometry):
    words = [geometry["dtype"], len(geometry["shape"]), geometry["offset"], geometry["storage_elements"],
             *geometry["shape"], *geometry["strides"]]
    raw = struct.pack("<" + "Q" * len(words), *words)
    return command(1, parent, s.wire.Payload(raw), len(raw))


def bind(binary, build_report, source_sha256, native_sha256):
    s.need(source_sha256 == SOURCE, "fixed complete chain2414 source")
    checker = ROOT / "tools/current_runtime/rankn_strided_chained_autograd_fix_v1/recheck.py"
    with tempfile.TemporaryDirectory(prefix="chain2414-build-readback-") as directory:
        output = Path(directory) / "proof.json"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(checker),
            "--build-report", str(build_report), "--source-sha256", source_sha256,
            "--native-sha256", native_sha256, "--output", str(output)], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800, check=False)
        s.need(process.returncode == 0 and not process.stderr,
               ("complete original paired build reader", process.stdout.decode(), process.stderr.decode()))
        proof = json.loads(output.read_bytes())
    top = json.loads(build_report.read_bytes())
    first = Path(top["builds"]["native-first"]["path"])
    s.need(binary.resolve() == (first / "heptatorch").resolve()
           and reader.identity(binary)["sha256"] == proof["native_sha256"] == native_sha256
           and proof["source_sha256"] == source_sha256
           and proof["status"] == "PASS_COMPLETE_STRIDED_CHAINED_AUTOGRAD_FIX_BUILD_RECORD_RECHECK"
           and top["functions"] == 2414,
           "selected exact source and actual paired chain2414 executable")
    return dict(functions=2414, source_sha256=source_sha256, native_sha256=native_sha256,
                paired_build_report=reader.identity(build_report), complete_build_proof=proof)


def checked_state(run, recipe, expected, leaf, views, seed, owned, public, label):
    value = run.memory(label + ":owner").state(leaf, views, seed, owned, public)
    differences = observer.compare_state(value, expected, label)
    s.need(not differences, (recipe["id"], "complete actual Torch state differential", differences))
    return value


def continuity(previous, current, expected_previous, expected_current, label):
    s.need(len(previous["views"]) == len(current["views"]), "fixed live view population across backward")
    indices = range(len(previous["views"])) if previous["views"] else (None,)
    for index in indices:
        direct.identity_continuity(observer.direct_state(previous, index), observer.direct_state(current, index),
                                   observer.direct_state(expected_previous, index),
                                   observer.direct_state(expected_current, index), label + ":view:" + str(index))


def execute_step(run, row, actual, index, leaf, views, seed, owned, previous, previous_actual):
    label = row["id"] + ":backward-" + str(index)
    before = checked_state(run, row, actual["before"], leaf, views, seed, owned, owned, label + ":before")
    continuity({**previous, "seed": None}, {**before, "seed": None},
               {**previous_actual, "seed": None}, {**actual["before"], "seed": None}, label)
    op = command(2, views[-1], seed, int(row["retain_graph"][index]))
    run.call([op, BAD_HEADER], label + ":complete-prefix-rollback", status=7)
    reply = run.call([op], label + ":execute")[0]
    s.need(reply["value"] == 1 and reply["payload"] == b"" and actual["status"] == "success",
           "literal actual successful graph backward")
    after = checked_state(run, row, actual["after"], leaf, views, seed, owned, owned, label + ":after")
    continuity(before, after, actual["before"], actual["after"], label + ":identities")
    acquired = run.call([command(3, leaf), command(5, s.wire.reference(1)),
                         command(6, s.wire.reference(1))], label + ":gradient-public-read")
    gradient = acquired[0]["value"]
    s.need(gradient and acquired[0]["payload"] == b"", "native getter returns the actual bound leaf gradient")
    direct.check_wire(after["leaf_gradient"], gradient, acquired[1], acquired[2])
    held = run.memory(label + ":public-gradient-owner")
    held.population([*owned, gradient], [*owned, gradient], include_gradients=True)
    public_gradient = held.tensor(gradient)
    s.need(public_gradient["node"] == after["leaf_gradient"]["identity"]["tensor_impl"]
           and public_gradient["incarnation"] == after["leaf_gradient"]["native_identity"]["incarnation"],
           "public getter exposes the graph-produced Tensor identity and generation")
    run.call([command(7, gradient)], label + ":release-public-gradient")
    run.call([command(5, gradient)], label + ":stale-gradient", status=1)
    result = dict(index=index, retain_graph=row["retain_graph"][index], create_graph=False,
                  before=before, after=after, native_status=0, public_gradient=gradient)
    previous, previous_actual = after, actual["after"]
    if index == row["clear_gradient_after_backward"]:
        run.call([command(4, leaf), BAD_HEADER], label + ":clear-prefix-rollback", status=7)
        clear = run.call([command(4, leaf)], label + ":clear")[0]
        s.need(clear["value"] == 1 and clear["payload"] == b"", "native clear drops the actual gradient binding")
        cleared = checked_state(run, row, actual["clear_gradient"]["after"], leaf, views, seed,
                                owned, owned, label + ":cleared")
        result["clear_gradient"] = dict(native_status=0, after=cleared)
        previous, previous_actual = cleared, actual["clear_gradient"]["after"]
    return result, previous, previous_actual


def execute(run, row, actual):
    label = row["id"]
    s.need(actual["recipe"] == row and actual["actual_torch_executed"] is True,
           "exact original actual recipe without any host gradient model")
    leaf = run.call([s.create(row["leaf"]), (202, 1, 1, s.wire.reference(1))], label + ":leaf")[0]["value"]
    seeds = [reply["value"] for reply in run.call([s.create(seed) for seed in row["seeds"]], label + ":seeds")]
    owned, views = [leaf, *seeds], []
    initial = checked_state(run, row, actual["initial"], leaf, views, None, owned, owned, label + ":initial")
    memory = run.memory(label + ":seeds-before")
    memory.population(owned, owned)
    seeds_before = [memory.snapshot(seed, leaf) for seed in seeds]
    for value, expected in zip(seeds_before, actual["seeds_before"]):
        s.need(all(value[key] == expected[key] for key in observer.VALUES), "entire original seed bytes and geometry")
    outcome = actual["outcome"]
    s.need(outcome["status"] == "success" and len(outcome["constructions"]) == len(row["views"]),
           "every original chain construction succeeds in actual Torch")
    constructions = []
    for index, (geometry, observed) in enumerate(zip(row["views"], outcome["constructions"])):
        event = label + ":construct-" + str(index)
        before = checked_state(run, row, observed["before"], leaf, views, None, owned, owned, event + ":before")
        op = view_command(leaf if not views else views[-1], geometry)
        run.call([op, BAD_HEADER], event + ":prefix-rollback", status=7)
        replies = run.call([op, command(5, s.wire.reference(1)), command(6, s.wire.reference(1))], event + ":execute")
        view = replies[0]["value"]
        s.need(view not in owned and replies[0]["payload"] == b"" and observed["status"] == "success",
               "fresh actual differentiable view at every chain edge")
        views.append(view)
        owned.append(view)
        after = checked_state(run, row, observed["after"], leaf, views, None, owned, owned, event + ":after")
        direct.check_wire(after["views"][-1], view, replies[1], replies[2])
        constructions.append(dict(index=index, before=before, after=after, native_status=0))
    previous, previous_actual = constructions[-1]["after"], outcome["after_construct"]
    backward = []
    for index, (seed, step) in enumerate(zip(seeds, outcome["backward"])):
        result, previous, previous_actual = execute_step(run, row, step, index, leaf, views, seed,
                                                       owned, previous, previous_actual)
        backward.append(result)
    final = checked_state(run, row, actual["final"], leaf, views, None, owned, owned, label + ":final")
    memory = run.memory(label + ":seeds-after")
    memory.population(owned, owned, include_gradients=True)
    seeds_after = [memory.snapshot(seed, leaf) for seed in seeds]
    s.need(seeds_before == seeds_after, "all seed descriptors, logical/physical bytes, Storage and Version remain identical")
    run.call([command(4, leaf), *[command(7, view) for view in reversed(views)], command(7, leaf),
              *[(147, 1, 5, seed) for seed in seeds]], label + ":release-all")
    run.memory(label + ":reclaimed").population([], [])
    for index, handle in enumerate([leaf, *views]):
        run.call([command(5, handle)], label + ":stale-handle-" + str(index), status=1)
    return dict(id=label, recipe_sha256=cases.digest(row), actual_reference_sha256=cases.digest(actual),
                status="PASS_NATIVE_ACTUAL_CHAINED_STRIDED_AUTOGRAD", initial=initial,
                constructions=constructions, backward=backward, final=final,
                seeds_before=seeds_before, seeds_after=seeds_after,
                view_constructions=len(views), backward_calls=4, clear_calls=1,
                complete_prefix_rollbacks=len(views) + 5, stale_refusals=len(views) + 5,
                actual_differences=[], all_owners_reclaimed=True,
                native_executed=True, actual_torch_executed_this_run=False)


def lifetime(run, row, actual):
    """Retain only the final public view, then use its original actual first VJP."""
    label = "lifetime:" + row["id"]
    leaf = run.call([s.create(row["leaf"]), (202, 1, 1, s.wire.reference(1))], label + ":leaf")[0]["value"]
    seed = run.call([s.create(row["seeds"][0])], label + ":seed")[0]["value"]
    views = []
    for index, geometry in enumerate(row["views"]):
        views.append(run.call([view_command(leaf if not views else views[-1], geometry)],
                              label + ":construct-" + str(index))[0]["value"])
    owned = [leaf, seed, *views]
    run.memory(label + ":all-public").population(owned, owned)
    parents = [leaf, *views[:-1]]
    run.call([command(7, handle) for handle in parents], label + ":release-public-ancestors")
    public = [seed, views[-1]]
    before = checked_state(run, row, actual["outcome"]["backward"][0]["before"],
                           leaf, views, seed, owned, public, label + ":private-ancestors")
    for index, handle in enumerate(parents):
        run.call([command(5, handle)], label + ":stale-public-ancestor-" + str(index), status=1)
    op = command(2, views[-1], seed, 1)
    run.call([op, BAD_HEADER], label + ":backward-prefix-rollback", status=7)
    reply = run.call([op], label + ":backward")[0]
    s.need(reply["value"] == 1 and reply["payload"] == b"", "backward through privately retained graph ancestors")
    after = checked_state(run, row, actual["outcome"]["backward"][0]["after"],
                          leaf, views, seed, owned, public, label + ":private-root-gradient")
    run.call([command(3, leaf)], label + ":private-root-getter-refusal", status=1)
    run.call([command(7, views[-1]), (147, 1, 5, seed)], label + ":final-release")
    run.memory(label + ":all-reclaimed").population([], [])
    return dict(id=row["id"], chain_depth=len(views), before=before, after=after,
                released_public_ancestors=len(parents), backward_calls=1,
                all_owners_reclaimed=True, actual_reference_sha256=cases.digest(actual),
                actual_torch_lifetime_control_executed=False,
                numerical_comparison="Unchanged original actual first backward; native reachability control is additional.")


def producer_paths():
    paths = set(direct.producer_paths())
    paths.update(HERE / name for name in ("native.py", "observer.py", "replay.py"))
    paths.update(ROOT / name for name in reader.SOURCE_NAMES)
    paths.add(ROOT / "tools/current_runtime/rankn_strided_chained_autograd_fix_v1/recheck.py")
    return sorted(paths)


def selection(recipes, requested):
    if not requested:
        return list(range(len(recipes)))
    s.need(len(requested) == len(set(requested)), "each selected fixed case appears once")
    index = {row["id"]: i for i, row in enumerate(recipes)}
    s.need(all(name in index for name in requested), "only exact original case identifiers can be selected")
    return [index[name] for name in requested]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", default=SOURCE)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--case", action="append", dest="selected_cases",
                        help="Run an exact fixed case for diagnosis; omitted runs all 1032.")
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "use Python -I -S -B with assertions enabled")
    binary, build_report, reference_dir = (p.resolve(strict=True) for p in (args.runtime, args.build_report, args.reference))
    build = bind(binary, build_report, args.source_sha256, args.native_sha256)
    recipes = cases.cases()
    s.need(len(recipes) == 1032 and cases.digest(recipes) == POPULATION, "complete frozen original1032 population")
    observations, reference = reader.read(reference_dir, recipes)
    indices = selection(recipes, args.selected_cases)
    full = indices == list(range(len(recipes)))
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        sources[relative] = dict(bytes=len(raw), sha256=s.sha(raw))
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    active, sessions, completed = None, [], 0
    controls = []

    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name, frames=active.calls, owner_observations=active.owners,
                             rollback_frames=active.rollbacks, exit_code=active.session.exit_code,
                             stdout_EOF=True, stderr_EOF=True, owner_storage=active.cas.report()))
        active = None

    try:
        directory = args.output / "lifetime"
        directory.mkdir()
        active = Runner(binary, directory, owner_cas=True)
        for index in selection(recipes, LIFETIME_CASES):
            controls.append(lifetime(active, recipes[index], observations[index]))
        finish()
        counts = dict(cases=0, view_constructions=0, backward_success=0, gradient_clear=0,
                      prefix_rollbacks=0, stale_refusals=0, actual_mismatches=0)
        with gzip.open(args.output / "cases.jsonl.gz", "xb", compresslevel=3) as records:
            for index in indices:
                if active is None:
                    directory = args.output / f"batch-{completed // BATCH:04d}"
                    directory.mkdir()
                    active = Runner(binary, directory, owner_cas=True)
                result = execute(active, recipes[index], observations[index])
                result["session"] = active.output.name
                records.write(cases.canonical(result) + b"\n")
                records.flush()
                counts["cases"] += 1
                for key, source in (("view_constructions", "view_constructions"), ("backward_success", "backward_calls"),
                                    ("gradient_clear", "clear_calls"), ("prefix_rollbacks", "complete_prefix_rollbacks"),
                                    ("stale_refusals", "stale_refusals")):
                    counts[key] += result[source]
                completed += 1
                if completed % BATCH == 0 or completed == len(indices):
                    finish()
                    print(json.dumps(dict(completed=completed, planned=len(indices))), flush=True)
        post = bind(binary, build_report, args.source_sha256, args.native_sha256)
        s.need(post == build, "complete original source and paired product identities unchanged after execution")
        s.need(reader.read(reference_dir, recipes)[1] == reference, "complete actual reference remains unchanged")
        for name, expected in sources.items():
            s.need(reader.identity(ROOT / name) == expected, "complete native producer source unchanged: " + name)
        report = dict(schema="heptatorch.rankn-strided-chained-autograd.native.v1",
            status="PASS_NATIVE_ACTUAL_CHAINED_STRIDED_AUTOGRAD1032" if full else
                   "PASS_SELECTED_NATIVE_ACTUAL_CHAINED_STRIDED_AUTOGRAD",
            counts=counts, population_sha256=POPULATION, original_population_cases=1032,
            selected_case_ids=[recipes[index]["id"] for index in indices], full_population_executed=full,
            build=build, post_execution_build=post, reference=reference, sources=sources,
            observer_derivation=observer.DERIVATION, lifetime_controls=controls, sessions=sessions,
            frames=sum(value["frames"] for value in sessions),
            owner_observations=sum(value["owner_observations"] for value in sessions),
            rollback_frames=sum(value["rollback_frames"] for value in sessions),
            complete_cases=reader.identity(args.output / "cases.jsonl.gz"),
            native_executed=True, actual_torch_differential=True, actual_torch_executed_this_run=False,
            chained_view_backward=True, contiguous_intermediates_only=True, maximum_view_depth=8,
            dtype_ids=[0], ranks=[5, 64], create_graph=False, retained_nonleaf_gradient=False,
            native_out_of_memory_executed=False, inherited2260_executed=False,
            parent_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "counts", "frames", "owner_observations", "rollback_frames")}))
    except BaseException as error:
        cleanup_error = None
        if active is not None:
            try:
                active.owner("unexpected-failure-full-owner")
                finish()
            except BaseException as cleanup:
                cleanup_error = repr(cleanup)
        (args.output / "failure.json").write_text(json.dumps(dict(
            status="FAIL_NATIVE_CHAINED_STRIDED_AUTOGRAD", completed=completed, planned=len(indices),
            selected_case_ids=[recipes[index]["id"] for index in indices], population_sha256=POPULATION,
            build=build, sources=sources, reference=reference, sessions=sessions,
            lifetime_controls=controls, error=repr(error), traceback=traceback.format_exc(),
            cleanup_error=cleanup_error), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
