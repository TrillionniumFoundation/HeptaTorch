#!/usr/bin/env python3
"""Compare all original actual Torch roll observations to a corrected real HIA ELF; no analytic expected Tensor values."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load(HERE.parent / "rankn_expand_v1/run.py", "roll_native_support")
cases = load(HERE.parent / "rankn_roll_v1/cases.py", "roll_frozen_4602_inputs")
MASK = (1 << 64) - 1


class Runner(s.Runner):
    def __init__(self, binary, output, address_limit=None):
        self.output = output
        kwargs = {} if address_limit is None else dict(address_limit=address_limit)
        self.session = s.wire.Session(binary, directory=output / "transport", **kwargs)
        self.witnesses = (output / "owner-witnesses.jsonl").open("x")
        self.frames = (output / "frames.jsonl").open("x")
        self.calls = self.rollbacks = self.owners = 0
        (output / "owner-bytes").mkdir()
        self.call([], "initialize")


def command(source, shifts, dims):
    words = [x & MASK for x in [*shifts, *dims]]
    payload = struct.pack("<" + "Q" * len(words), *words)
    return (228, 1, 1, source, s.wire.Payload(payload), len(shifts), len(dims), 0)


def bind(binary, build_report):
    report = json.loads(build_report.read_text())
    source = (build_report.parent / "runtime.hepta").read_bytes()
    s.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] >= 2130
           and not report["objects_reused"] and report["all_inputs_unchanged"], "complete fresh application build")
    s.need(report["source_sha256"] == s.sha(source) and report["native_sha256"] == s.sha(binary.read_bytes()),
           "actual complete source and ELF match build receipt")
    compiler = load(ROOT / "tools/current_runtime/rankn_roll_actual_v1/compose.py", "roll_actual_source_reader")
    functions = compiler.functions(source)
    original = load(ROOT / "tools/current_runtime/rankn_roll_v1/author.py", "roll_frozen_native_author")
    s.need(len(functions) == report["functions"] and all(functions[name] == body.encode()
           for name, body in original.FUNCTIONS.items()), "all nineteen frozen HIA bodies remain unchanged")
    author = load(ROOT / "tools/current_runtime/rankn_roll_actual_v1/author.py", "roll_actual_native_author")
    parent = dict(functions)
    parent["command"] = original.ROUTER.encode()
    correction, _ = author.generated(parent)
    s.need(len(correction) == 7 and all(functions[name] == body.encode() ==
           (ROOT / "tools/current_runtime/rankn_roll_actual_v1" / (name + ".hepta")).read_bytes()
           for name, body in correction.items()), "all complete corrected HIA bodies in selected image")
    for name, expected in report["inputs"].items():
        raw = Path(name).read_bytes()
        s.need(dict(bytes=len(raw), sha256=s.sha(raw)) == expected, "whole unchanged native build input: " + name)
    return dict(functions=report["functions"], units=report["units_planned"],
        source_sha256=s.sha(source), native_sha256=s.sha(binary.read_bytes()),
        build_report_sha256=s.sha(build_report.read_bytes()),
        actual_correction_functions=sorted(correction), original_roll_functions_unchanged=True)


def check(memory, handle, expected, query, read):
    actual = memory.tensor(handle)
    for key in ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
                "physical_hex", "logical_hex", "version", "is_view"):
        s.need(actual[key] == expected[key], (key, actual[key], expected[key]))
    base = actual["base_handle"]
    s.need(bool(base) == expected["is_view"] and not actual["requires_grad"], "exact root/view no-AD metadata")
    words = (1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
             actual["storage_bytes"] // actual["width"], actual["storage"], actual["version_handle"],
             actual["version"], 0, int(actual["is_view"]), base, actual["geometry_hold"], actual["geometry_bytes"],
             *actual["shape"], *actual["strides"])
    s.need(s.query_words(query) == words and query["value"] == read["value"] == handle
           and read["payload"].hex() == expected["logical_hex"], "complete public metadata and value bytes")
    if expected["is_view"]:
        root = memory.tensor(base, require_public=False)
        s.need(root["shape"] == expected["base_shape"] and root["strides"] == expected["base_strides"]
               and not root["is_view"] and root["offset"] == 0
               and root["storage"] == actual["storage"] and root["version_handle"] == actual["version_handle"]
               and root["physical_hex"] == actual["physical_hex"], "flatten view retains its independent rank1 root")
    return actual


def execute(run, row, expected):
    label = row["id"]
    root = run.call([s.create(row["input"])], label + ":create")[0]["value"]
    source = root
    if row["retained_view"]:
        source = run.call([s.expand(root, [-1] * len(row["input"]["shape"]))], label + ":input-view")[0]["value"]
        run.call([(147, 1, 5, root)], label + ":release-input-root")
    inputs = [root, source] if source != root else [source]
    before = run.memory(label + ":before")
    before.population(inputs, [source])
    original = before.tensor(source)
    witness = s.observer.source_witness(before, source)
    op = command(source, row["shifts"], row["dims"])
    if expected["outcome"]["status"] == "error":
        run.call([op], label + ":refused", status=7)
        after = run.memory(label + ":refusal-owner")
        s.need(s.observer.source_witness(after, source) == witness, "refusal preserves all source ownership and bytes")
        run.call([(147, 1, 5, source)], label + ":release-source")
        run.memory(label + ":reclaimed").population([], [])
        return dict(id=label, status="PASS", outcome="error", complete_owner_rollback=True)
    target = expected["outcome"]["result"]
    s.need(target["is_view"] is False and target["base_shape"] is None and target["base_strides"] is None,
           "original actual reference requires an independent root, including flatten")
    replies = run.call([op, (147, 1, 2, s.wire.reference(1)), (147, 1, 3, s.wire.reference(1))], label + ":roll")
    output = replies[0]["value"]
    s.need(output not in inputs and not replies[0]["payload"], "fresh independent public result")
    memory = run.memory(label + ":output")
    result = check(memory, output, target, replies[1], replies[2])
    own_base = result["base_handle"]
    outputs = [own_base, output] if own_base else [output]
    s.need(not set(outputs).intersection(inputs), "flatten root is independent of original input")
    memory.population(inputs + outputs, [source, output])
    s.need(result["storage"] != original["storage"] and result["version_handle"] != original["version_handle"],
           "copy owns independent Storage and Version")
    s.need(s.observer.source_witness(memory, source) == witness, "complete source unchanged by native copy")
    output_witness = s.observer.source_witness(memory, output)
    run.call([(204, 1, 2, source, 2, 9, 0, 0)], label + ":mutate-input")
    changed = run.memory(label + ":input-mutated")
    changed.population(inputs + outputs, [source, output])
    s.need(s.observer.source_witness(changed, output) == output_witness,
           "entire copied output is unchanged by source mutation")
    s.need(changed.tensor(source)["version"] == original["version"] + 1, "source mutation affects only source Version")
    if expected.get("input_mutation") is not None:
        observed = expected["input_mutation"]["input"]
        actual = changed.tensor(source)
        s.need(all(actual[k] == observed[k] for k in ("dtype", "shape", "strides", "offset", "numel",
               "width", "storage_bytes", "physical_hex", "logical_hex", "version")),
               "native input mutation equals independently observed Torch")
    run.call([(147, 1, 5, source)], label + ":release-source")
    survived = run.memory(label + ":source-reclaimed")
    survived.population(outputs, [output])
    queries = run.call([(147, 1, 2, output), (147, 1, 3, output)], label + ":surviving-copy")
    check(survived, output, target, queries[0], queries[1])
    run.call([command(source, [1], [])], label + ":stale-source", status=1)
    run.call([(204, 1, 2, output, 2, 9, 0, 0)], label + ":mutate-output")
    mutated = run.memory(label + ":output-mutated")
    mutated.population(outputs, [output])
    value = mutated.tensor(output)
    constant = s.fixed.scalar9(value["dtype"])
    s.need(value["version"] == 1 and value["physical_hex"] == value["logical_hex"] ==
           (constant * value["numel"]).hex(), "complete independent output mutation bytes and Version")
    if own_base:
        retained = mutated.tensor(own_base, require_public=False)
        s.need(retained["version"] == 1 and retained["physical_hex"] == value["physical_hex"],
               "flatten internal base shares its own result mutation")
    if expected.get("output_mutation") is not None:
        observed = expected["output_mutation"]["result"]
        s.need(all(value[k] == observed[k] for k in ("dtype", "shape", "strides", "offset", "numel",
               "width", "storage_bytes", "physical_hex", "logical_hex", "version")),
               "whole result mutation equals independently observed Torch")
    run.call([(147, 1, 5, output)], label + ":release-output")
    run.memory(label + ":reclaimed").population([], [])
    return dict(id=label, status="PASS", outcome="success", independent_storage_and_version=True,
        source_mutation_and_release_survived=True, complete_output_mutation_checked=True,
        independent_root_checked=not bool(own_base), temporary_flatten_root_reclaimed=not bool(own_base),
        all_owners_reclaimed=True)


def source_paths():
    module = ROOT / "tools/current_runtime/rankn_roll_actual_v1"
    original = ROOT / "tools/current_runtime/rankn_roll_v1"
    selected = [*HERE.glob("*.py"), *module.glob("*.py"), *module.glob("*.hepta"),
                *module.joinpath("upstream").glob("*"), *original.glob("*.py"), *original.glob("*.hepta"),
                *original.joinpath("upstream").glob("*"),
                HERE.parent / "rankn_roll_v1/cases.py", HERE.parent / "rankn_roll_v1/reference.py",
                module / "reports/symint-probe-stdout.jsonl", module / "reports/symint-probe-terminal.json"]
    selected += [ROOT / name for name in ("tests/rankn_expand_v1/run.py", "tests/rankn_expand_v1/fixed_cases.py",
        "tests/rankn_expand_v1/reference.py", "tests/rankn_views/observer.py",
        "tests/differentiable_view_native_review/protocol.py")]
    return sorted(set(selected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, build_report)
    population = cases.cases()
    reader = load(HERE / "reference_rows.py", "roll_actual_reference_reader")
    predictions, kinds, outcomes, reference, classifications = reader.read(
        args.reference.resolve(strict=True), population, s, load, HERE, cases)
    selected = len(population) if args.limit is None else args.limit
    s.need(0 < selected <= len(population), "nonempty bounded diagnostic prefix")
    args.output.mkdir(parents=True, exist_ok=False)
    paths = source_paths()
    sources = {str(path.relative_to(ROOT)): s.sha(path.read_bytes()) for path in paths}
    for path in paths:
        saved = args.output / "producer" / path.relative_to(ROOT)
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_bytes(path.read_bytes())
    (args.output / "input-recipes.jsonl").write_text("".join(cases.canonical(row) + "\n" for row in population))
    (args.output / "reference-classifications.jsonl").write_text(
        "".join(cases.canonical(row) + "\n" for row in classifications))
    completed, sessions, active = [], [], None
    controls_report, resource_reports = None, []

    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(name=active.output.name, frames=active.calls, owners=active.owners,
            rollbacks=active.rollbacks, exit_code=active.session.exit_code, stdout_EOF=True, stderr_EOF=True))
        active = None

    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for index, (row, prediction) in enumerate(zip(population[:selected], predictions[:selected])):
                if active is None:
                    folder = args.output / f"batch-{len(sessions):04d}"
                    folder.mkdir()
                    active = Runner(binary, folder)
                result = execute(active, row, prediction)
                result.update(session=active.output.name, expectation_kind=kinds[index], actual_torch_outcome=outcomes[index],
                    original_reference_profile=classifications[index]["original_profile"],
                    corrected_native_profile=classifications[index]["corrected_profile"])
                if prediction["outcome"]["status"] == "error":
                    result["actual_exception_type"] = prediction["outcome"]["exception_type"]
                    result["error_comparison_scope"] = "wire status7 and whole rollback; Python exception text is retained in original reference"
                stream.write(cases.canonical(result) + "\n")
                stream.flush()
                completed.append(result)
                if len(completed) % 32 == 0 or index + 1 == selected:
                    finish()
                    print(cases.canonical(dict(stage="native-roll-actual-correction", completed=len(completed))), flush=True)
        if args.limit is None:
            controls = load(HERE / "controls.py", "roll_native_controls")
            folder = args.output / "controls"
            folder.mkdir()
            active = Runner(binary, folder)
            controls_report = controls.execute(active, s, cases, command)
            boundary = load(HERE / "symint_boundary.py", "roll_actual_signed_boundary_controls")
            controls_report["actual_symint_boundary"] = boundary.execute(active, s, cases, command)
            finish()
            for dtype in cases.DTYPES:
                folder = args.output / f"resources-d{dtype}"
                folder.mkdir()
                active = Runner(binary, folder, address_limit=20 << 20)
                limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
                (folder / "child-limits.txt").write_bytes(limits)
                line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
                s.need(line.split()[-3:-1] == [str(20 << 20)] * 2, "actual same-child address-space bound")
                observed = controls.resources(active, s, cases, command, dtype)
                observed.update(dtype=dtype, pid=active.session.pid, limits_sha256=s.sha(limits))
                resource_reports.append(observed)
                finish()
        s.need(bind(binary, build_report) == build, "whole actual build unchanged after execution")
        s.need(all(s.sha((ROOT / name).read_bytes()) == digest for name, digest in sources.items()),
               "complete producer source population unchanged")
        actual = True
        status = "PASS_NATIVE_ROLL_ACTUAL_DIFFERENTIAL"
        if args.limit is not None:
            status = "PASS_NATIVE_ROLL_SMOKE"
        report = dict(schema="heptatorch.rankn-roll-actual.native.v1", status=status, cases=len(completed),
            planned_cases=len(population), smoke=args.limit is not None, population_sha256=cases.digest(population),
            successes=sum(r["outcome"] == "success" for r in completed),
            argument_refusals=sum(r["outcome"] == "error" and r["expectation_kind"] != "native_representation" for r in completed),
            population_representation_refusals=kinds[:selected].count("native_representation"),
            actual_accepted_domain_comparisons=kinds[:selected].count("actual_torch"),
            coverage=cases.coverage(population), build=build, sources=sources, reference=reference,
            controls=controls_report, resources=resource_reports, sessions=sessions,
            frames=sum(r["frames"] for r in sessions), owner_observations=sum(r["owners"] for r in sessions),
            rollback_frames=sum(r["rollbacks"] for r in sessions), native_executed=True,
            actual_torch_comparison=actual, analytic_tensor_oracle_used=False,
            independent_root_successes=sum(r.get("independent_root_checked", False) for r in completed),
            original_reference_profile_tags_unchanged=True,
            native_oom_recovery_executed=len(resource_reports) == 6,
            runtime_qualified=False, complete_original_regression_executed=False, full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(cases.canonical({k: v for k, v in report.items() if k not in ("sources", "sessions")}))
    except BaseException:
        if active is not None:
            active.session.close_input()
        (args.output / "failure.json").write_text(json.dumps(dict(completed=len(completed),
            traceback=traceback.format_exc()), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
