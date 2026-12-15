#!/usr/bin/env python3
"""Compare native true-view construction with 216 complete actual Torch states."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name, expected=None):
    import hashlib
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete fixed inherited source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if path.read_bytes() != raw:
        raise ValueError("inherited source unchanged during loading")
    return module


write = load(HERE.parent / "rankn_triangle_write_v1/native.py", "strided_original_write_helpers",
    "156ecbf4413db76e8e3ad26273a924fbefef70b918d8ee6bf96463c484e2c8bd")
s, cases, reader, observer = write.s, write.cases, write.reader, write.observer
Runner = write.Runner
OPCODE = 60014
BATCH = 24
EXPECTED_NATIVE = "0fc22cbd83caa927ac38bf68eb82d3e012b5ef5d01847af8ec4ec6e4136e9840"
EXPECTED_SOURCE = "6888d5222a0a430a0a68a7aef3b3ba2f32dadaa2fac44406f593348cb0a7d545"
POPULATION = "bf45d63a6d34a23c38a039164742020b5d5ed6fe6fc02a033305933d7e6a480a"


def command(source, row):
    raw = write.geometry(row)
    return (OPCODE, 1, 1, source, s.wire.Payload(raw), len(raw), 0, 0)


def population():
    all_rows = cases.cases()
    selected = [row for row in all_rows if row["alias"] in ("partial-alias", "transpose-alias")]
    s.need(len(all_rows) == 6660 and len(selected) == 216 and cases.digest(selected) == POPULATION,
           "every original cross-alias recipe, with no exclusions or changed input")
    s.need(all(not row["source_retained_view"] for row in selected), "exact original public-root recipes")
    return all_rows, selected


def bind(binary, report_path):
    checker = ROOT / "tools/current_runtime/rankn_strided_view_v1/recheck.py"
    with tempfile.TemporaryDirectory(prefix="strided-view-complete-build-") as directory:
        output = Path(directory) / "recheck.json"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(checker),
            "--build-report", str(report_path), "--native-sha256", EXPECTED_NATIVE, "--output", str(output)],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=1800, check=False)
        s.need(process.returncode == 0 and not process.stderr,
               ("whole parent inverse and two complete builds", process.stdout.decode(), process.stderr.decode()))
        proof = json.loads(output.read_bytes())
    top = json.loads(report_path.read_bytes())
    first = Path(top["builds"]["native-first"]["path"])
    s.need(binary.resolve() == (first / "heptatorch").resolve()
           and reader.identity(binary)["sha256"] == proof["native_sha256"] == EXPECTED_NATIVE
           and proof["source_sha256"] == EXPECTED_SOURCE,
           "exact whole first cold native image and authored HIA source")
    return dict(functions=top["functions"], native_sha256=proof["native_sha256"],
        source_sha256=proof["source_sha256"], paired_build_report=reader.identity(report_path),
        complete_build_proof=proof)


def check_view(run, handle, source, expected, owned, public, label):
    memory = run.memory(label + ":owner")
    memory.population(owned, public)
    replies = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label + ":read")
    actual = s.check_tensor(memory, handle, expected, replies[0], replies[1], source)
    root = memory.tensor(source, require_public=source in public)
    s.need(actual["storage"] == root["storage"] and actual["version_handle"] == root["version_handle"]
           and actual["physical_hex"] == root["physical_hex"] == expected["physical_hex"],
           "all physical Storage bytes and shared Version identity unchanged")
    return memory, actual


def execute(run, row, observed):
    label = row["id"]
    s.need(observed["recipe"] == row and observed["actual_torch_executed"] is True,
           "unmodified actual recorded construction and recipe")
    source = run.call([s.create(row["input"])], label + ":source")[0]["value"]
    before = run.memory(label + ":source-live")
    before.population([source], [source])
    root = before.tensor(source)
    good = command(source, row["destination"])
    run.call([good, (OPCODE, 2, 1, 0, 0, 0, 0, 0)], label + ":creation-prefix-rollback", status=7)
    replies = run.call([good, (147, 1, 2, s.wire.reference(1)),
                       (147, 1, 3, s.wire.reference(1))], label + ":construct")
    destination = replies[0]["value"]
    s.need(destination != source and replies[0]["payload"] == b"", "fresh canonical public Tensor handle")
    memory = run.memory(label + ":construction-state")
    current = memory.state(source, destination, [source, destination], [source, destination])
    write.check_wire(current["destination"], destination, replies[1], replies[2])
    differences = observer.compare_state(current, observed["before"], "constructed")
    s.need(not differences, (label, "complete actual Torch before-state", differences))
    expected = observed["before"]["destination"]
    s.need(memory.tensor(source)["version"] == root["version"]
           and memory.tensor(destination)["version"] == root["version"]
           and memory.tensor(destination)["base_handle"] == source,
           "creation preserves Version and establishes actual root edge")
    chained = run.call([command(destination, row["destination"]),
        command(s.wire.reference(1), row["destination"])], label + ":same-frame-view-chain")
    intermediate, child = [reply["value"] for reply in chained]
    s.need(len({source, destination, intermediate, child}) == 4, "distinct canonical chain Tensor handles")
    check_view(run, child, source, expected,
        [source, destination, intermediate, child], [source, destination, intermediate, child],
        label + ":flattened-chain")
    run.call([(147, 1, 5, destination), (147, 1, 5, intermediate), (147, 1, 5, source)],
             label + ":release-all-public-parents")
    surviving, survivor = check_view(run, child, source, expected, [source, child], [child],
                                    label + ":surviving-child")
    s.need(surviving.tensor(source, require_public=False)["public_count"] == 0
           and survivor["base_handle"] == source, "root retained solely by native view edge")
    run.call([command(source, row["destination"])], label + ":released-root", status=1)
    run.call([(204, 1, 2, child, 2, 9, 0, 0), command(child, row["destination"]),
              (OPCODE, 2, 1, 0, 0, 0, 0, 0)], label + ":mutation-and-retain-prefix-rollback", status=7)
    run.call([(204, 1, 2, child, 2, 9, 0, 0)], label + ":mutate-survivor")
    mutated = run.memory(label + ":mutated-survivor")
    mutated.population([source, child], [child])
    changed = mutated.tensor(child)
    s.need(changed["version"] == root["version"] + 1
           and mutated.tensor(source, require_public=False)["version"] == changed["version"]
           and changed["logical_hex"] == (s.fixed.scalar9(changed["dtype"]) * changed["numel"]).hex(),
           "native mutation reaches all view values and shared root Version")
    run.call([(147, 1, 5, child)], label + ":release-last-child")
    run.memory(label + ":fully-reclaimed").population([], [])
    run.call([command(child, row["destination"])], label + ":released-child", status=1)
    return dict(id=label, recipe_sha256=cases.digest(row), actual_reference_sha256=cases.digest(observed),
        status="PASS_ACTUAL_STRIDED_CONSTRUCTION_AND_NATIVE_LIFETIME", constructed=current,
        actual_torch_construction_differences=differences, chain_root_flattened=True,
        root_survives_public_release=True, shared_version_mutation=True, all_owners_reclaimed=True,
        complete_prefix_rollbacks=2, stale_refusals=2,
        actual_torch_construction_compared=True, subsequent_lifetime_actual_torch_compared=False,
        triangular_write_executed=False)


def controls(run):
    row = s.fixed.source(0, [2, 3], [3, 1], 0, 6)
    source = run.call([s.create(row)], "controls:create")[0]["value"]
    good = command(source, row)
    bad = [
        ("version-priority", (OPCODE, 2, 1, 0, 0, 0, 0, 0), 7),
        ("action0-priority", (OPCODE, 1, 0, 0, 0, 0, 0, 0), 7),
        ("action2-priority", (OPCODE, 1, 2, 0, 0, 0, 0, 0), 7),
        ("reserved48", (*good[:6], 1, 0), 7),
        ("reserved56", (*good[:7], 1), 7),
        ("missing", command(0, row), 1),
        ("unresolved-relative", command(s.wire.reference(1), row), 1),
        ("short-geometry", (OPCODE, 1, 1, source, s.wire.Payload(b""), 0, 0, 0), 7),
        ("unaligned", (OPCODE, 1, 1, source, 97, 64, 0, 0), 7),
        ("inside-command-table", (OPCODE, 1, 1, source, 32, 64, 0, 0), 7),
        ("outside-request", (OPCODE, 1, 1, source, 104, 64, 0, 0), 7),
        ("wrapped-offset", (OPCODE, 1, 1, source, (1 << 64) - 8, 64, 0, 0), 7),
    ]
    for label, value, status in bad:
        run.call([value], "controls:" + label, status=status)
    changes = [
        ("private-dtype", dict(dtype=3), 7),
        ("dtype-mismatch", dict(dtype=1), 7),
        ("offset-past-storage", dict(offset=1), 2),
        ("negative-offset", dict(offset=(1 << 64) - 1), 2),
        ("storage-length-mismatch", dict(storage_elements=7), 2),
        ("negative-stride", dict(strides=[(1 << 64) - 1, 1]), 2),
        ("negative-size", dict(shape=[(1 << 64) - 1, 3]), 2),
        ("rank65", dict(shape=[1] * 65, strides=[1] * 65), 2),
    ]
    for label, fields, status in changes:
        run.call([command(source, {**row, **fields})], "controls:" + label, status=status)
    run.call([(147, 1, 5, source)], "controls:release")
    run.memory("controls:reclaimed").population([], [])
    geometry_cases = 0
    for dtype in (0, 1, 2, 4, 5, 6):
        shapes = [([1] * rank, [1] * rank, 1, 2) for rank in (0, 1, 4, 5, 64)]
        shapes += [([2, 3], [0, 0], 0, 1), ([0, 3], [3, 1], 17, 3)]
        for index, (shape, strides, offset, storage) in enumerate(shapes):
            label = f"geometry:{dtype}:{index}"
            fixture = s.fixed.source(dtype, shape, strides, offset, storage)
            root = run.call([s.create(fixture)], label + ":root")[0]["value"]
            baseline = run.memory(label + ":root-live")
            baseline.population([root], [root])
            expected = baseline.tensor(root)
            view = run.call([command(root, fixture)], label + ":view")[0]["value"]
            check_view(run, view, root, expected, [root, view], [root, view], label + ":check")
            run.call([(147, 1, 5, root)], label + ":release-root")
            check_view(run, view, root, expected, [root, view], [view], label + ":survivor")
            run.call([(147, 1, 5, view)], label + ":release-child")
            run.memory(label + ":reclaimed").population([], [])
            geometry_cases += 1
    ad_refusals = 0
    for dtype in (0, 4, 5, 6):
        for rank in (1, 5, 64):
            label = f"ad:{dtype}:{rank}"
            fixture = s.fixed.source(dtype, [1] * rank, [1] * rank, 0, 1)
            leaf = run.call([s.create(fixture), (202, 1, 1, s.wire.reference(1))], label + ":leaf")[0]["value"]
            run.call([command(leaf, fixture)], label + ":refused", status=7)
            run.call([(202, 1, 4, leaf)], label + ":release")
            run.memory(label + ":reclaimed").population([], [])
            ad_refusals += 1
    s.need(geometry_cases == 42 and ad_refusals == 12, "all frozen geometry and explicit AD cases")
    return dict(header_handle_range_refusals=len(bad), geometry_refusals=len(changes),
                native_geometry_lifetime_cases=geometry_cases, explicit_ad_refusals=ad_refusals,
                native_out_of_memory_executed=False)


def producer_paths():
    paths = set(write.producer_paths())
    paths.update(HERE / name for name in ("native.py", "replay.py"))
    paths.update(ROOT / "tools/current_runtime/rankn_strided_view_v1" / name for name in
                 ("compose.py", "kernels.hepta", "build.py", "build-edits.json", "recheck.py"))
    return sorted(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run unoptimized Python -I -S -B")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, build_report)
    all_rows, recipes = population()
    observed, reference = reader.read(args.reference.resolve(strict=True), all_rows)
    by_id = {row["id"]: row for row in observed}
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        sources[relative] = s.sha(raw)
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    active = None
    completed, sessions = [], []
    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name, frames=active.calls,
            owner_observations=active.owners, rollback_frames=active.rollbacks,
            exit_code=active.session.exit_code, stdout_EOF=True, stderr_EOF=True,
            owner_storage=active.cas.report()))
        active = None
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for row in recipes:
                if active is None:
                    directory = args.output / f"batch-{len(sessions):04d}"
                    directory.mkdir()
                    active = Runner(binary, directory, owner_cas=True)
                result = execute(active, row, by_id[row["id"]])
                result["session"] = active.output.name
                records.write(cases.canonical(result) + "\n")
                records.flush()
                completed.append(result)
                if len(completed) % BATCH == 0 or len(completed) == len(recipes):
                    finish()
                    print(cases.canonical(dict(completed=len(completed), planned=len(recipes))), flush=True)
        directory = args.output / "controls"
        directory.mkdir()
        active = Runner(binary, directory, owner_cas=True)
        control_result = controls(active)
        finish()
        post = bind(binary, build_report)
        s.need(post == build, "entire source and both builds unchanged after native execution")
        s.need(reader.read(args.reference, all_rows)[1] == reference, "all 6660 actual observations unchanged")
        s.need(all(s.sha((ROOT / name).read_bytes()) == digest for name, digest in sources.items()),
               "all complete producer source inputs unchanged")
        report = dict(schema="heptatorch.rankn-strided-view.native.v1",
            status="PASS_NATIVE_STRIDED_CONSTRUCTION216_AND_LIFETIME", cases=len(completed),
            population_sha256=POPULATION, full_actual_reference_population=6660,
            build=build, post_execution_build=post, sources=sources, reference=reference,
            controls=control_result, sessions=sessions,
            frames=sum(row["frames"] for row in sessions),
            owner_observations=sum(row["owner_observations"] for row in sessions),
            rollback_frames=sum(row["rollback_frames"] for row in sessions),
            native_executed=True, actual_torch_construction_comparison=True,
            actual_torch_executed_this_run=False, triangular_write_executed=False,
            complete_write_population_parity_closed=False, native_out_of_memory_executed=False,
            full_original_regression_executed=False, full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(cases.canonical({key: report[key] for key in
            ("status", "cases", "frames", "owner_observations", "rollback_frames", "controls")}))
    except BaseException:
        if active is not None:
            active.session.close_input()
            active.frames.close()
            active.witnesses.close()
        (args.output / "failure.json").write_text(json.dumps(dict(completed=len(completed),
            traceback=traceback.format_exc()), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
