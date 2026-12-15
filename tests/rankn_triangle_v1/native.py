#!/usr/bin/env python3
"""Actual native tril/triu differential, ownership and transaction checks."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load(HERE.parent / "rankn_expand_v1/run.py", "triangle_owner_support")
cases = load(HERE / "cases.py", "triangle_frozen_cases")
reader = load(HERE / "reference_rows.py", "triangle_reference_reader")
MASK = (1 << 64) - 1
OPCODE = 60010
VALUE_FIELDS = ("dtype", "shape", "strides", "offset", "numel", "width",
                "storage_bytes", "physical_hex", "logical_hex", "version")


def command(source, action, diagonal):
    return (OPCODE, 1, action, source, diagonal & MASK, 0, 0, 0)


def bind(binary, report_path):
    report = json.loads(report_path.read_text())
    source = (report_path.parent / "runtime.hepta").read_bytes()
    s.need(report["status"] == "PASS_NATIVE_BUILD_ONLY"
           and report["functions"] > 2269
           and report["objects_reused"] is False
           and report["all_inputs_unchanged"] is True,
           "complete fresh application build")
    s.need(report["native_sha256"] == s.sha(binary.read_bytes())
           and report["source_sha256"] == s.sha(source),
           "actual complete source and ELF match the build")
    s.need(b"rankn_triangle60010_" in source, "native triangular implementation present")
    return {key: report[key] for key in
            ("functions", "native_sha256", "source_sha256", "units_planned")}


def check_output(memory, handle, expected, query, read):
    actual = memory.tensor(handle)
    for key in VALUE_FIELDS:
        s.need(actual[key] == expected[key],
               ("complete actual Torch output", key, actual[key], expected[key]))
    s.need(actual["requires_grad"] is False and actual["is_view"] is False
           and actual["base_handle"] == actual["base_node"] == actual["base_incarnation"] == 0,
           "out-of-place Tensor has no view/base edge or AD state")
    words = (1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
             actual["storage_bytes"] // actual["width"], actual["storage"],
             actual["version_handle"], actual["version"], 0, 0, 0,
             actual["geometry_hold"], actual["geometry_bytes"],
             *actual["shape"], *actual["strides"])
    s.need(s.query_words(query) == words
           and query["value"] == read["value"] == handle,
           "every public metadata word agrees with independent physical decoding")
    s.need(read["payload"].hex() == expected["logical_hex"],
           "entire public logical payload matches actual Torch")
    return actual


def execute(run, row, observed):
    label = row["id"]
    root = run.call([s.create(row["input"])], label + ":create")[0]["value"]
    source = root
    if row.get("retained_view", False):
        source = run.call([s.expand(root, [-1] * len(row["input"]["shape"]))],
                          label + ":alias")[0]["value"]
        run.call([(147, 1, 5, root)], label + ":release-root")
    owned = [root] if source == root else [root, source]
    before = run.memory(label + ":before")
    before.population(owned, [source])
    original = before.tensor(source)
    witness = s.observer.source_witness(before, source)
    outcome = observed["outcome"]
    op = command(source, row["action"], row["diagonal"])
    if outcome["status"] == "error":
        s.need(len(row["input"]["shape"]) < 2,
               "only actual rank argument failures are admitted in this population")
        run.call([op], label + ":rank-error", status=2)
        run.call([(147, 1, 5, source)], label + ":release")
        run.memory(label + ":reclaimed").population([], [])
        return dict(id=label, status="PASS", outcome="error", complete_owner_rollback=True)
    s.need(outcome["status"] == "success", "literal actual-reference outcome")
    expected = outcome["result"]
    replies = run.call([op, (147, 1, 2, s.wire.reference(1)),
                       (147, 1, 3, s.wire.reference(1))], label + ":triangle")
    result = replies[0]["value"]
    s.need(result not in owned and replies[0]["payload"] == b"",
           "new public Tensor result")
    output_memory = run.memory(label + ":output")
    output_memory.population(owned + [result], [source, result])
    value = check_output(output_memory, result, expected, replies[1], replies[2])
    s.need(value["storage"] != original["storage"]
           and value["version_handle"] != original["version_handle"],
           "fresh independent Storage and Version identities including empty tensors")
    s.observer.unchanged_source(witness,
        s.observer.source_witness(output_memory, source), added_views=0)
    if value["rank"] > 4:
        s.need(value["geometry_hold"] != original["geometry_hold"],
               "new output geometry does not alias input geometry")
    run.call([(204, 1, 2, source, 2, 9, 0, 0)], label + ":mutate-input")
    mutated = run.memory(label + ":after-input-mutation")
    mutated.population(owned + [result], [source, result])
    s.need(mutated.tensor(result) == value,
           "all output metadata, identities, bytes and Version survive input mutation")
    changed = mutated.tensor(source)
    s.need(changed["version"] == original["version"] + 1,
           "actual input mutation increments its independent Version")
    s.need(changed["logical_hex"] ==
           (s.fixed.scalar9(changed["dtype"]) * changed["numel"]).hex(),
           "input mutation really executed")
    run.call([(147, 1, 5, source)], label + ":release-source")
    remaining = run.memory(label + ":surviving-output")
    remaining.population([result], [result])
    queries = run.call([(147, 1, 2, result), (147, 1, 3, result)],
                       label + ":read-survivor")
    check_output(remaining, result, expected, queries[0], queries[1])
    run.call([command(source, row["action"], row["diagonal"])],
             label + ":released-input", status=1)
    run.call([(147, 1, 5, result)], label + ":release-output")
    run.memory(label + ":reclaimed").population([], [])
    return dict(id=label, status="PASS", outcome="success", independent_storage=True,
                input_unchanged_by_triangle=True, survives_input_mutation_and_release=True,
                complete_released_handle_rollback=True, all_owners_reclaimed=True)


def controls(run):
    source_row = s.fixed.source(0, [2, 3], [3, 1], 0, 6)
    root = run.call([s.create(source_row)], "control:create")[0]["value"]
    valid = command(root, 1, 0)
    bad = [
        ("version", (OPCODE, 2, 1, root, 0, 0, 0, 0), 7),
        ("action0", (OPCODE, 1, 0, root, 0, 0, 0, 0), 7),
        ("action3", (OPCODE, 1, 3, root, 0, 0, 0, 0), 7),
        ("reserved40", (*valid[:5], 1, 0, 0), 7),
        ("reserved48", (*valid[:6], 1, 0), 7),
        ("reserved56", (*valid[:7], 1), 7),
        ("null-handle", command(0, 1, 0), 1),
        ("unresolved-relative", command(s.wire.reference(1), 1, 0), 1),
    ]
    for name, request, status in bad:
        run.call([request], "control:" + name, status=status)
    run.call([valid, (OPCODE, 1, 3, s.wire.reference(1), 0, 0, 0, 0)],
             "control:successful-prefix-rollback", status=7)
    run.call([(204, 1, 2, root, 2, 9, 0, 0),
              (OPCODE, 1, 3, root, 0, 0, 0, 0)],
             "control:mutating-prefix-rollback", status=7)
    # Both diagonal extremes are actual no-mask copies. This also verifies
    # request-local result references and coexistence with the existing reader.
    prior = run.memory("control:prior")
    original = prior.tensor(root)
    replies = run.call([command(root, 2, -(1 << 63)),
                       command(s.wire.reference(1), 1, (1 << 63) - 1),
                       (147, 1, 3, s.wire.reference(2))],
                      "control:composed-extremes")
    first, second = replies[0]["value"], replies[1]["value"]
    live = run.memory("control:composed-live")
    live.population([root, first, second], [root, first, second])
    s.need(replies[2]["payload"].hex() == original["logical_hex"],
           "both full signed-diagonal copy extremes preserve every input bit")
    s.need(len({live.tensor(h)["storage"] for h in (root, first, second)}) == 3,
           "two independent results in one transaction")
    run.call([(147, 1, 5, h) for h in (root, first, second)], "control:release")
    run.memory("control:reclaimed").population([], [])
    ad_refusals = 0
    for dtype in (0, 4, 5, 6):
        for rank in (2, 5, 64):
            shape = [1] * rank
            leaf = run.call([s.create(s.fixed.source(dtype, shape, [1] * rank, 0, 1)),
                             (202, 1, 1, s.wire.reference(1))],
                            f"control:ad:{dtype}:{rank}:create")[0]["value"]
            for action in (1, 2):
                run.call([command(leaf, action, 0)],
                         f"control:ad:{dtype}:{rank}:{action}:refusal", status=7)
                ad_refusals += 1
            run.call([(202, 1, 4, leaf)], f"control:ad:{dtype}:{rank}:release")
            run.memory(f"control:ad:{dtype}:{rank}:reclaimed").population([], [])
    return dict(protocol_refusals=len(bad), successful_prefix_rollbacks=1,
                mutating_prefix_rollbacks=1, same_frame_copy_extremes=2,
                explicit_autograd_refusals=ad_refusals)


def producer_paths():
    relative = [
        "tests/rankn_triangle_v1/native.py", "tests/rankn_triangle_v1/replay.py",
        "tests/rankn_triangle_v1/cases.py", "tests/rankn_triangle_v1/reference.py",
        "tests/rankn_triangle_v1/reference_rows.py",
        "tests/rankn_expand_v1/run.py", "tests/rankn_expand_v1/fixed_cases.py",
        "tests/rankn_views/observer.py", "tests/rankn_views/owner_cas.py",
        "tests/rankn_tensor/observer.py",
        "tests/differentiable_view_native_review/protocol.py",
        "tests/differentiable_view_native_review/owner_client.py",
    ]
    return [ROOT / name for name in relative]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__, "verification assertions enabled")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, build_report)
    recipes = cases.cases()
    observed, reference = reader.read(args.reference.resolve(strict=True), recipes)
    s.need(len(observed) == len(recipes), "one complete actual reference per frozen case")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = str(path.relative_to(ROOT))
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
                             owner_observations=active.owners,
                             rollback_frames=active.rollbacks,
                             exit_code=active.session.exit_code, stdout_EOF=True,
                             stderr_EOF=True, owner_storage=active.cas.report()))
        active = None

    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for row, expected in zip(recipes, observed):
                if active is None:
                    output = args.output / f"batch-{len(sessions):04d}"
                    output.mkdir()
                    active = s.Runner(binary, output, owner_cas=True)
                result = execute(active, row, expected)
                result["session"] = active.output.name
                records.write(json.dumps(result, sort_keys=True) + "\n")
                records.flush()
                completed.append(result)
                if len(completed) % 32 == 0 or len(completed) == len(recipes):
                    finish()
        output = args.output / "controls"
        output.mkdir()
        active = s.Runner(binary, output, owner_cas=True)
        control_result = controls(active)
        finish()
        s.need(bind(binary, build_report) == build, "selected source/ELF unchanged after all execution")
        s.need(all(s.sha((ROOT / path).read_bytes()) == digest
                   for path, digest in sources.items()), "complete comparison producers unchanged")
        report = dict(schema="heptatorch.rankn-triangle.native.v1",
                      status="PASS_NATIVE_TRIANGLE_ACTUAL_DIFFERENTIAL",
                      build=build, sources=sources, reference=reference,
                      cases=len(completed),
                      successes=sum(r["outcome"] == "success" for r in completed),
                      argument_refusals=sum(r["outcome"] == "error" for r in completed),
                      population_sha256=cases.digest(recipes),
                      controls=control_result, sessions=sessions,
                      frames=sum(x["frames"] for x in sessions),
                      owner_observations=sum(x["owner_observations"] for x in sessions),
                      rollback_frames=sum(x["rollback_frames"] for x in sessions),
                      native_executed=True, actual_torch_comparison=True,
                      full_original_regression_executed=False, native_oom_recovery_executed=False,
                      full_pytorch_rewrite_complete=False, runtime_qualified=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({k: v for k, v in report.items() if k not in ("sources", "sessions")},
                         sort_keys=True))
    except BaseException:
        if active is not None:
            active.session.close_input()
            active.frames.close()
            active.witnesses.close()
        (args.output / "failure.json").write_text(json.dumps(
            dict(completed=len(completed), traceback=traceback.format_exc()), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
