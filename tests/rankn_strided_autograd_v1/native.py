#!/usr/bin/env python3
"""Execute the entire frozen rank-N direct-leaf graph population in native HIA."""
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
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if path.read_bytes() != raw:
        raise ValueError("complete dependency unchanged through import")
    return module


s = load(HERE.parent / "rankn_expand_v1/run.py", "strided60015_whole_transport")
cases = load(HERE / "cases.py", "strided60015_frozen_cases")
reader = load(HERE / "reference_rows.py", "strided60015_actual_reader")
observer = load(HERE / "observer.py", "strided60015_whole_owner_decoder")
POPULATION = "0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a"
BATCH = 16
OPCODE = 60015
BAD_HEADER = (OPCODE, 2, 0, 0, 0, 0, 0, 0)


class Runner(s.Runner):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


def command(action, first=0, second=0, third=0):
    return (OPCODE, 1, action, first, second, third, 0, 0)


def view_command(leaf, geometry):
    words = [geometry["dtype"], len(geometry["shape"]), geometry["offset"], geometry["storage_elements"],
             *geometry["shape"], *geometry["strides"]]
    raw = struct.pack("<" + "Q" * len(words), *words)
    return command(1, leaf, s.wire.Payload(raw), len(raw))


def bind(binary, build_report, source_sha256, native_sha256):
    checker = ROOT / "tools/current_runtime/rankn_strided_autograd_v1/recheck.py"
    with tempfile.TemporaryDirectory(prefix="strided60015-build-readback-") as directory:
        output = Path(directory) / "proof.json"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(checker),
            "--build-report", str(build_report), "--source-sha256", source_sha256,
            "--native-sha256", native_sha256, "--output", str(output)], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800, check=False)
        s.need(process.returncode == 0 and not process.stderr,
               ("whole original source inverse and paired cold products", process.stdout.decode(), process.stderr.decode()))
        proof = json.loads(output.read_bytes())
    top = json.loads(build_report.read_bytes())
    first = Path(top["builds"]["native-first"]["path"])
    s.need(binary.resolve() == (first / "heptatorch").resolve()
           and reader.identity(binary)["sha256"] == proof["native_sha256"] == native_sha256
           and proof["source_sha256"] == source_sha256
           and proof["status"] == "PASS_COMPLETE_STRIDED_AUTOGRAD_BUILD_RECORD_RECHECK",
           "selected complete new native image and source")
    s.need(proof["counts"] == dict(native_products=272, native_processes=88,
        coordinator_processes=4 if top["parent_mode"] == "provided_exact_2350" else 5),
        "all 43 native units and complete coordinator process census")
    return dict(functions=top["functions"], source_sha256=source_sha256, native_sha256=native_sha256,
        paired_build_report=reader.identity(build_report), complete_build_proof=proof)


def check_wire(value, handle, query, data):
    meta = value["native_identity"]
    words = (1, value["dtype"], len(value["shape"]), value["numel"], value["offset"], value["storage_bytes"] // 4,
        value["identity"]["storage_impl"], meta["version_handle"], value["version"],
        int(value["identity"]["requires_grad"]), int(value["identity"]["is_view"]),
        int(value["identity"]["is_view"]), meta["geometry_hold"], meta["geometry_bytes"],
        *value["shape"], *value["strides"])
    s.need(s.query_words(query) == words and query["value"] == data["value"] == 0
           and data["payload"].hex() == value["logical_hex"],
           ("every new public metadata word and entire logical payload matches independent Owner bytes", handle))


def checked_state(run, row, expected, leaf, view, seed, owned, public, label):
    value = run.memory(label + ":owner").state(leaf, view, seed, owned, public)
    differences = observer.compare_state(value, expected, label)
    s.need(not differences, (row["id"], "complete actual Torch state differential", differences))
    return value


def identity_continuity(previous, current, expected_previous, expected_current, label):
    for name in ("leaf", "view", "leaf_gradient", "seed"):
        left, right = previous[name], current[name]
        a, b = expected_previous[name], expected_current[name]
        if left is None or right is None or a is None or b is None:
            continue
        for key in ("tensor_impl", "storage_impl", "base_tensor_impl"):
            s.need((left["identity"][key] == right["identity"][key]) == (a["identity"][key] == b["identity"][key]),
                   (label, name, key, "live identity relationship equals actual Torch"))
        if name == "leaf_gradient":
            s.need(left["native_identity"]["incarnation"] == right["native_identity"]["incarnation"],
                   "accumulation preserves the actual existing gradient descriptor generation")


def execute(run, row, observed):
    label = row["id"]
    s.need(observed["recipe"] == row and observed["actual_torch_executed"] is True,
           "exact frozen actual recipe without a host gradient model")
    leaf = run.call([s.create(row["leaf"]), (202, 1, 1, s.wire.reference(1))], label + ":leaf")[0]["value"]
    seeds = [reply["value"] for reply in run.call([s.create(seed) for seed in row["seeds"]], label + ":seeds")]
    owned = [leaf, *seeds]
    initial = checked_state(run, row, observed["initial"], leaf, None, None, owned, owned, label + ":initial")
    initial_memory = run.memory(label + ":seeds-before")
    initial_memory.population(owned, owned)
    seeds_before = [initial_memory.snapshot(seed, leaf) for seed in seeds]
    for value, expected in zip(seeds_before, observed["seeds_before"]):
        for key in observer.VALUES:
            s.need(value[key] == expected[key], (label, "complete original seed", key))
    create = view_command(leaf, row["view"])
    run.call([create, BAD_HEADER], label + ":construct-prefix-rollback", status=7)
    replies = run.call([create, command(5, s.wire.reference(1)), command(6, s.wire.reference(1))], label + ":construct")
    view = replies[0]["value"]
    s.need(view not in owned and replies[0]["payload"] == b"", "fresh canonical differentiable view handle")
    owned.append(view)
    result = observed["outcome"]
    s.need(result["status"] == "success", "every literal actual construction result checked")
    constructed = checked_state(run, row, result["after_construct"], leaf, view, None, owned, owned, label + ":constructed")
    check_wire(constructed["view"], view, replies[1], replies[2])
    backward, previous, previous_actual = [], constructed, result["after_construct"]
    for index, (seed, actual_step) in enumerate(zip(seeds, result["backward"])):
        step, previous, previous_actual = execute_step(run, row, actual_step, index, leaf, view, seed,
                                                     owned, previous, previous_actual)
        backward.append(step)
    final = checked_state(run, row, observed["final"], leaf, view, None, owned, owned, label + ":final")
    final_memory = run.memory(label + ":seeds-after")
    final_memory.population(owned, owned, include_gradients=True)
    seeds_after = [final_memory.snapshot(seed, leaf) for seed in seeds]
    s.need(seeds_before == seeds_after, "all four entire seed Tensor/Storage/Version/geometry observations unchanged")
    run.call([command(4, leaf), command(7, view), command(7, leaf), *[(147, 1, 5, seed) for seed in seeds]], label + ":release-all")
    run.memory(label + ":reclaimed").population([], [])
    run.call([command(5, view)], label + ":stale-view", status=1)
    return dict(id=label, recipe_sha256=cases.digest(row), actual_reference_sha256=cases.digest(observed),
        status="PASS_NATIVE_ACTUAL_DIRECT_LEAF_STRIDED_AUTOGRAD", initial=initial, after_construct=constructed,
        backward=backward, final=final, seeds_before=seeds_before, seeds_after=seeds_after,
        backward_calls=4, clear_calls=1, complete_prefix_rollbacks=6, stale_refusals=5,
        actual_differences=[], all_owners_reclaimed=True, native_executed=True, actual_torch_executed_this_run=False)


def execute_step(run, row, actual_step, index, leaf, view, seed, owned, previous, previous_actual):
    event = row["id"] + ":backward-" + str(index)
    before = checked_state(run, row, actual_step["before"], leaf, view, seed, owned, owned, event + ":before")
    identity_continuity({**previous, "seed": None}, {**before, "seed": None},
                        {**previous_actual, "seed": None}, {**actual_step["before"], "seed": None}, event)
    op = command(2, view, seed, int(row["retain_graph"][index]))
    run.call([op, BAD_HEADER], event + ":complete-prefix-rollback", status=7)
    response = run.call([op], event + ":execute")[0]
    s.need(response["value"] == 1 and response["payload"] == b"" and actual_step["status"] == "success",
           "actual successful native graph backward and unchanged original Torch outcome")
    after = checked_state(run, row, actual_step["after"], leaf, view, seed, owned, owned, event + ":after")
    identity_continuity(before, after, actual_step["before"], actual_step["after"], event + ":live-identities")
    acquired = run.call([command(3, leaf), command(5, s.wire.reference(1)), command(6, s.wire.reference(1))], event + ":gradient-public-read")
    gradient = acquired[0]["value"]
    s.need(gradient and acquired[0]["payload"] == b"", "native leaf grad getter publishes its actually bound Tensor")
    check_wire(after["leaf_gradient"], gradient, acquired[1], acquired[2])
    public_memory = run.memory(event + ":public-gradient-owner")
    public_memory.population([*owned, gradient], [*owned, gradient], include_gradients=True)
    public_gradient = public_memory.tensor(gradient)
    s.need(public_gradient["node"] == after["leaf_gradient"]["identity"]["tensor_impl"]
           and public_gradient["incarnation"] == after["leaf_gradient"]["native_identity"]["incarnation"],
           "getter exposes the graph-produced gradient without computing or replacing it")
    run.call([command(7, gradient)], event + ":release-public-gradient")
    run.call([command(5, gradient)], event + ":stale-gradient", status=1)
    step = dict(index=index, retain_graph=row["retain_graph"][index], create_graph=False,
                before=before, after=after, native_status=0, public_gradient=gradient)
    previous, previous_actual = after, actual_step["after"]
    if index == row["clear_gradient_after_backward"]:
        run.call([command(4, leaf), BAD_HEADER], event + ":clear-prefix-rollback", status=7)
        clear = run.call([command(4, leaf)], event + ":clear")[0]
        s.need(clear["value"] == 1 and clear["payload"] == b"", "native leaf gradient ownership cleared")
        cleared = checked_state(run, row, actual_step["clear_gradient"]["after"], leaf, view, seed,
                                owned, owned, event + ":cleared")
        step["clear_gradient"] = dict(native_status=0, after=cleared)
        previous, previous_actual = cleared, actual_step["clear_gradient"]["after"]
    return step, previous, previous_actual


def controls(run):
    row = cases.cases()[0]
    leaf = run.call([s.create(row["leaf"]), (202, 1, 1, s.wire.reference(1))], "controls:leaf")[0]["value"]
    seed = run.call([s.create(row["seeds"][0])], "controls:seed")[0]["value"]
    create = view_command(leaf, row["view"])
    refusals = [
        ("version-before-handle", BAD_HEADER, 7),
        ("action0-before-handle", command(0), 7),
        ("action8-before-handle", command(8), 7),
        ("reserved48-before-handle", (OPCODE, 1, 1, 0, 0, 0, 1, 0), 7),
        ("reserved56-before-handle", (OPCODE, 1, 2, 0, 0, 0, 0, 1), 7),
        ("retain-flag-before-handle", command(2, 0, 0, 2), 7),
        ("unary-reserved-before-handle", command(3, 0, 1), 7),
        ("missing-leaf", view_command(0, row["view"]), 1),
        ("unresolved-relative", view_command(s.wire.reference(1), row["view"]), 1),
        ("short-geometry", command(1, leaf, s.wire.Payload(b""), 0), 7),
        ("unaligned-payload", command(1, leaf, 97, 112), 7),
        ("payload-in-command-table", command(1, leaf, 32, 112), 7),
        ("wrapped-payload", command(1, leaf, (1 << 64) - 8, 112), 7),
        ("noAD-parent", view_command(seed, row["view"]), 7),
        ("different-dtype", view_command(leaf, {**row["view"], "dtype": 4}), 7),
        ("rank4-outside-contract", view_command(leaf, {**row["view"], "shape": [1,1,2,3], "strides": [6,6,3,1]}), 7),
        ("rank65", view_command(leaf, {**row["view"], "shape": [1]*63+[2,3], "strides": [6]*63+[3,1]}), 7),
        ("negative-stride", view_command(leaf, {**row["view"], "strides": [0,0,0,3,(1 << 64)-1]}), 2),
        ("count-bound", view_command(leaf, {**row["view"], "shape": [1,1,1,65,65], "strides": [0]*5}), 2),
    ]
    for label, op, status in refusals:
        run.call([op], "controls:" + label, status=status)
    view = run.call([create], "controls:view")[0]["value"]
    run.call([view_command(view, row["view"])], "controls:chain-explicit-refusal", status=7)
    run.call([command(2, view, leaf, 1)], "controls:AD-seed-explicit-refusal", status=2)
    run.call([command(3, view)], "controls:nonleaf-grad-get-refusal", status=7)
    nonfinite = dict(row["seeds"][0], physical_hex="0000807f" + row["seeds"][0]["physical_hex"][8:])
    bad_seed = run.call([s.create(nonfinite)], "controls:nonfinite-seed")[0]["value"]
    run.call([command(2, view, bad_seed, 1)], "controls:nonfinite-seed-refusal", status=7)
    run.call([(147, 1, 5, bad_seed)], "controls:release-nonfinite-seed")
    run.call([command(2, view, seed, 1)], "controls:backward")
    grad = run.call([command(3, leaf)], "controls:first-public-gradient")[0]["value"]
    same = run.call([command(3, leaf)], "controls:second-public-gradient")[0]["value"]
    s.need(same == grad, "two grad getters retain the same actual canonical Tensor")
    held = run.memory("controls:double-public-owner")
    held.population([leaf, seed, view, grad], [leaf, seed, view, grad], include_gradients=True)
    original_grad = held.tensor(grad)
    s.need(original_grad["public_count"] == 2 and original_grad["gradient_references"] == 1,
           "two public owners and the distinct native leaf binding")
    run.call([command(4, leaf)], "controls:clear-with-public-gradient")
    cleared = run.memory("controls:cleared-public-gradient-owner")
    cleared.population([leaf, seed, view, grad], [leaf, seed, view, grad])
    s.need(cleared.tensor(grad)["gradient_references"] == 0
           and cleared.tensor(grad)["physical_hex"] == original_grad["physical_hex"]
           and cleared.tensor(grad)["public_count"] == 2, "public gradient survives leaf.grad=None without value changes")
    run.call([command(7, grad)], "controls:first-public-gradient-release")
    single = run.memory("controls:single-public-gradient-owner")
    single.population([leaf, seed, view, grad], [leaf, seed, view, grad])
    s.need(single.tensor(grad)["public_count"] == 1, "first release preserves the second public owner")
    run.call([command(7, grad)], "controls:last-public-gradient-release")
    run.call([command(5, grad)], "controls:released-gradient", status=1)
    run.call([command(7, leaf)], "controls:release-public-leaf")
    hidden = run.memory("controls:privately-retained-leaf")
    hidden.population([leaf, seed, view], [seed, view])
    s.need(hidden.tensor(leaf, require_public=False)["public_count"] == 0, "root survives only through native view and graph edges")
    run.call([command(2, view, seed, 0)], "controls:backward-after-public-root-release")
    after = run.memory("controls:private-leaf-gradient")
    after.population([leaf, seed, view], [seed, view], include_gradients=True)
    s.need(after.tensor(leaf, require_public=False)["bound_gradient_node"] != 0,
           "native graph backward finds and binds the retained leaf without its public handle")
    run.call([command(3, leaf)], "controls:private-leaf-is-not-public", status=1)
    run.call([command(7, view), (147, 1, 5, seed)], "controls:release-final-view-and-seed")
    run.memory("controls:reclaimed").population([], [])
    return dict(protocol_and_scope_refusals=len(refusals)+4, stale_refusals=2,
        doubled_public_gradient_retention=True, public_gradient_survives_clear=True,
        root_survives_public_release=True, backward_after_public_root_release=True,
        all_owners_reclaimed=True, actual_torch_control_execution=False,
        conservative_version_mutation_refusal_executed=False, native_out_of_memory_executed=False)


def producer_paths():
    paths = {HERE / name for name in ("native.py", "observer.py", "cases.py", "reference.py", "reference_rows.py",
                                    "observe.py", "observed_rows.py")}
    paths.update(ROOT / name for name in reader.SOURCE_NAMES)
    paths.update(ROOT / name for name in ("tests/rankn_expand_v1/run.py", "tests/rankn_expand_v1/fixed_cases.py",
        "tests/differentiable_view_native_review/protocol.py", "tests/rankn_views/observer.py",
        "tests/rankn_views/owner_cas.py", "tests/rankn_tensor/observer.py",
        "tools/current_runtime/rankn_strided_autograd_v1/recheck.py"))
    return sorted(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("source-sha256", "native-sha256"):
        parser.add_argument("--" + name, required=True)
    options = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run native harness with Python -I -S -B and assertions enabled")
    binary, build_report, reference_dir = (p.resolve(strict=True) for p in
        (options.runtime, options.build_report, options.reference))
    build = bind(binary, build_report, options.source_sha256, options.native_sha256)
    recipes = cases.cases()
    s.need(len(recipes) == 2088 and cases.digest(recipes) == POPULATION, "entire original 2088-case population")
    observed, reference = reader.read(reference_dir, recipes)
    options.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes(); relative = path.relative_to(ROOT).as_posix()
        sources[relative] = dict(bytes=len(raw), sha256=s.sha(raw))
        target = options.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    active, sessions, completed = None, [], 0
    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name, frames=active.calls, owner_observations=active.owners,
            rollback_frames=active.rollbacks, exit_code=active.session.exit_code,
            stdout_EOF=True, stderr_EOF=True, owner_storage=active.cas.report()))
        active = None
    try:
        directory = options.output / "controls"; directory.mkdir()
        active = Runner(binary, directory, owner_cas=True)
        control_result = controls(active)
        finish()
        with gzip.open(options.output / "cases.jsonl.gz", "xb", compresslevel=3) as records:
            for row, actual in zip(recipes, observed):
                if active is None:
                    directory = options.output / f"batch-{completed // BATCH:04d}"
                    directory.mkdir()
                    active = Runner(binary, directory, owner_cas=True)
                result = execute(active, row, actual)
                result["session"] = active.output.name
                records.write(cases.canonical(result) + b"\n")
                records.flush()
                completed += 1
                if completed % BATCH == 0 or completed == len(recipes):
                    finish()
                    print(json.dumps(dict(completed=completed, planned=len(recipes))), flush=True)
        post = bind(binary, build_report, options.source_sha256, options.native_sha256)
        s.need(post == build, "all complete source/build/provenance inputs remain equal after native execution")
        s.need(reader.read(reference_dir, recipes)[1] == reference, "every complete actual Torch reference byte unchanged")
        for name, expected in sources.items():
            raw = (ROOT / name).read_bytes()
            s.need(expected == dict(bytes=len(raw), sha256=s.sha(raw)), "complete producer source unchanged: " + name)
        counts = dict(cases=completed, forward_success=completed, backward_success=4*completed,
                      gradient_clear=completed, prefix_rollbacks=6*completed, stale_refusals=5*completed,
                      actual_mismatches=0)
        report = dict(schema="heptatorch.rankn-strided-autograd.native.v1",
            status="PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088", counts=counts, population_sha256=POPULATION,
            build=build, post_execution_build=post, reference=reference, sources=sources, controls=control_result,
            sessions=sessions, frames=sum(v["frames"] for v in sessions),
            owner_observations=sum(v["owner_observations"] for v in sessions),
            rollback_frames=sum(v["rollback_frames"] for v in sessions),
            complete_cases=reader.identity(options.output / "cases.jsonl.gz"),
            native_executed=True, actual_torch_differential=True, actual_torch_executed_this_run=False,
            direct_contiguous_leaf_only=True, dtype_ids=[0], ranks=[5,64], graph_backward=True,
            chained_view_backward=False, create_graph=False, retained_nonleaf_gradient=False,
            native_out_of_memory_executed=False, original_2350_regression_executed=False,
            parent_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        (options.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "counts", "frames", "owner_observations", "rollback_frames")}))
    except BaseException as failure:
        failure_cleanup = None
        if active is not None:
            try:
                active.owner("unexpected-failure-full-owner")
                finish()
            except BaseException as cleanup:
                failure_cleanup = repr(cleanup)
        (options.output / "failure.json").write_text(json.dumps(dict(status="FAIL_NATIVE_STRIDED_AUTOGRAD",
            completed=completed, planned=len(recipes), population_sha256=POPULATION, build=build,
            sources=sources, reference=reference, sessions=sessions, error=repr(failure),
            traceback=traceback.format_exc(), cleanup_error=failure_cleanup), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
