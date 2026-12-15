#!/usr/bin/env python3
"""Execute all original expand predicates plus the full Int32 and mixed-target populations."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


triangle = module(HERE / "native.py", "retained_expand_full_current_admission")
s, scope = triangle.s, triangle.scope
review = module(HERE / "expand_review.py", "retained_expand_entire_reference_reader")
fixtures = module(HERE / "expand_reference.py", "retained_expand_frozen_actual_recipes")


def read_reference(directory):
    directory = Path(directory).resolve(strict=True)
    report_bytes = (directory / "report.json").read_bytes()
    observations_bytes = (directory / "cases.jsonl").read_bytes()
    proof = review.review(directory / "cases.jsonl")
    rows = [json.loads(line) for line in observations_bytes.splitlines() if line.strip()]
    recipes = fixtures.cases()
    actual_recipes = [{key: row[key] for key in
                      ("id", "input", "action", "other" if row["action"] == 2 else "sizes")}
                     for row in rows]
    s.need(actual_recipes == recipes and len(rows) == 3836
           and proof["counts"] == scope.EXPAND_REFERENCE_COUNTS,
           "all exact actual3836 recipes, original order and geometry outcomes")
    s.need((directory / "report.json").read_bytes() == report_bytes
           and (directory / "cases.jsonl").read_bytes() == observations_bytes,
           "entire actual reference unchanged throughout independent physical review")
    return rows, dict(review=proof,
        report=dict(bytes=len(report_bytes), sha256=s.sha(report_bytes)),
        observations=dict(bytes=len(observations_bytes), sha256=s.sha(observations_bytes)),
        population_sha256=fixtures.digest(recipes), actual_Torch_reference_cases=3836)


def rows(reference):
    observed, proof = read_reference(reference)
    fixed = s.fixed.cases()
    planned = fixed + observed
    s.need(len(fixed) == 161 and len(planned) == 3997
           and len({row["id"] for row in planned}) == len(planned),
           "complete161 mathematical plus3836 actual-reference input population")
    return planned, proof


def fill(handle, dtype):
    return ((163, 1, 1, handle, 9, 0, 0, 0) if dtype == 7
            else (204, 1, 2, handle, 2, 9, 0, 0))


def mixed_controls(run):
    old_controls = s.protocol_controls(run)
    s.need(old_controls == dict(protocol_refusals=12, late_error_rollbacks=1,
        explicit_ad_refusals=24, source_ad_refusals=12, expand_as_other_ad_refusals=12),
        "all original unchanged225 protocol and AD controls")
    complete = []
    for dtype in (0, 1, 2, 4, 5, 6):
        for rank in (0, 5, 64):
            for source_dtype, target_dtype in ((7, dtype), (dtype, 7)):
                label = f"mixed:s{source_dtype}:t{target_dtype}:r{rank}"
                shape = [1] * rank
                if rank:
                    shape[-1] = 3
                target_shape = list(shape)
                if rank:
                    target_shape[0] = 2
                stride = [3] * max(0, rank - 1) + ([1] if rank else [])
                source_row = s.fixed.source(source_dtype, shape, stride, 1, 5)
                target_row = s.fixed.source(target_dtype, target_shape, [0] * rank, 1, 3)
                source, target = [reply["value"] for reply in run.call(
                    [s.create(source_row), s.create(target_row)], label + ":create")]
                before = run.memory(label + ":created")
                before.population([source, target], [source, target])
                root = before.tensor(source)
                target_value = before.tensor(target)
                good = (225, 1, 2, source, target, 0, 0, 0)
                bad = (225, 1, 3, s.wire.reference(1), 0, 0, 0, 0)
                run.call([good, bad], label + ":late-created-view-rollback", status=7)
                run.call([good, fill(s.wire.reference(1), source_dtype), bad],
                         label + ":late-mutated-view-rollback", status=7)
                replies = run.call([good, (147, 1, 2, s.wire.reference(1)),
                                   (147, 1, 3, s.wire.reference(1))], label + ":success")
                view = replies[0]["value"]
                live = run.memory(label + ":view")
                live.population([source, target, view], [source, target, view])
                value = live.tensor(view)
                s.need(view not in (source, target) and replies[0]["payload"] == b""
                       and value["dtype"] == source_dtype and value["shape"] == target_shape
                       and value["is_view"] and value["base_handle"] == source
                       and value["storage"] == root["storage"] != target_value["storage"]
                       and value["version_handle"] == root["version_handle"] != target_value["version_handle"]
                       and value["physical_hex"] == root["physical_hex"],
                       "true225 view keeps actual source dtype/root/Storage/Version and target geometry")
                expected = {key: value[key] for key in
                    ("dtype", "shape", "strides", "offset", "numel", "width",
                     "storage_bytes", "logical_hex", "version")}
                s.check_tensor(live, view, expected, replies[1], replies[2], source)
                s.need(live.tensor(target) == target_value, "every target byte and identity remains unchanged")
                run.call([(147, 1, 5, target)], label + ":release-target")
                run.call([good], label + ":stale-target-rollback", status=1)
                target_gone = run.memory(label + ":view-without-target")
                target_gone.population([source, view], [source, view])
                s.need(target_gone.tensor(view) == value,
                       "the target Tensor is not retained and its release preserves the view")
                children = run.call([s.expand(view, [-1] * rank), s.expand(view, [-1] * rank)],
                                    label + ":nested-siblings")
                child, sibling = [reply["value"] for reply in children]
                run.call([(147, 1, 5, view), (147, 1, 5, source)], label + ":release-public-parents")
                retained = run.memory(label + ":only-children-public")
                retained.population([source, child, sibling], [child, sibling])
                for token in (child, sibling):
                    item = retained.tensor(token)
                    s.need(item["is_view"] and item["base_handle"] == source
                           and item["storage"] == root["storage"]
                           and item["version_handle"] == root["version_handle"]
                           and item["physical_hex"] == root["physical_hex"],
                           "both nested siblings retain the same ultimate actual root")
                run.call([fill(child, source_dtype)], label + ":mutate-retained-child")
                changed = run.memory(label + ":shared-mutation")
                changed.population([source, child, sibling], [child, sibling])
                for token in (child, sibling):
                    item = changed.tensor(token)
                    s.need(item["version"] == root["version"] + 1
                           and item["logical_hex"] ==
                               (s.fixed.scalar9(source_dtype) * item["numel"]).hex(),
                           "successful actual fill reaches both live true views through shared Version")
                run.call([(147, 1, 5, child)], label + ":release-first-sibling")
                survivor = run.memory(label + ":last-sibling")
                survivor.population([source, sibling], [sibling])
                last = survivor.tensor(sibling)
                reads = run.call([(147, 1, 2, sibling), (147, 1, 3, sibling)], label + ":read-last")
                last_expected = {key: last[key] for key in expected}
                s.check_tensor(survivor, sibling, last_expected, reads[0], reads[1], source)
                run.call([(147, 1, 2, source)], label + ":stale-public-root", status=1)
                run.call([(147, 1, 5, sibling)], label + ":release-last")
                run.memory(label + ":reclaimed").population([], [])
                complete.append(dict(source_dtype=source_dtype, target_dtype=target_dtype, rank=rank,
                    late_prefix_rollbacks=2, stale_target_rollback=True, stale_public_root_rollback=True,
                    target_not_retained=True, nested_sibling_root_retained=True,
                    actual_shared_fill=True, all_owners_reclaimed=True))
    grad_refusals = 0
    for dtype in (0, 4, 5, 6):
        for rank in (1, 5, 64):
            label = f"mixed-ad:{dtype}:{rank}"
            shape = [1] * rank
            leaf, _, integer = [reply["value"] for reply in run.call(
                [s.create(s.fixed.source(dtype, shape, [1] * rank, 0, 1)),
                 (202, 1, 1, s.wire.reference(1)),
                 s.create(s.fixed.source(7, shape, [1] * rank, 0, 1))], label + ":create")]
            for source, target in ((leaf, integer), (integer, leaf)):
                run.call([(225, 1, 2, source, target, 0, 0, 0)],
                         label + f":refuse-{source}-{target}", status=7)
                grad_refusals += 1
            run.call([(202, 1, 4, leaf), (147, 1, 5, integer)], label + ":release")
            run.memory(label + ":reclaimed").population([], [])
    s.need(len(complete) == 36 and grad_refusals == 24, "all36 mixed lifecycles and24 mixed-AD refusals")
    return dict(original=old_controls, mixed_lifecycles=complete,
        successful_mixed_lifecycles=36, late_prefix_rollbacks=72,
        stale_target_rollbacks=36, stale_root_rollbacks=36, mixed_AD_refusals=24)


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "unoptimized native driver Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    binary, candidate = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = triangle.bind(binary, candidate)
    planned, reference = rows(args.reference)
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in triangle.producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        sources[relative] = s.sha(raw)
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    completed, sessions, active = [], [], None
    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name, frames=active.calls,
            owner_observations=active.owners, rollback_frames=active.rollbacks,
            exit_code=active.session.exit_code, stdout_EOF=True, stderr_EOF=True,
            owner_storage=active.cas.report()))
        active = None
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for row in planned:
                if active is None:
                    output = args.output / f"batch-{len(sessions):04d}"
                    output.mkdir()
                    active = s.Runner(binary, output, owner_cas=True)
                result = s.execute(active, row)
                result["session"] = active.output.name
                stream.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
                stream.flush()
                completed.append(result)
                if len(completed) % 32 == 0 or len(completed) == len(planned):
                    finish()
                if len(completed) % 256 == 0:
                    print(json.dumps(dict(completed=len(completed), planned=3997)), flush=True)
        output = args.output / "controls"
        output.mkdir()
        active = s.Runner(binary, output, owner_cas=True)
        controls = mixed_controls(active)
        finish()
        s.need(len(completed) == 3997 and len(sessions) == 126
               and sum(row["outcome"] == "success" for row in completed) == 3772
               and sum(row["outcome"] == "error" for row in completed) == 225,
               "entire mathematical/actual success and refusal population")
        s.need(triangle.bind(binary, candidate) == build
               and read_reference(args.reference)[1] == reference,
               "complete native source/cold pair and actual reference unchanged")
        s.need(all(s.sha((ROOT / path).read_bytes()) == digest for path, digest in sources.items()),
               "every complete original and new comparison producer unchanged")
        report = dict(schema="heptatorch.int32-retained-expand.native.v1",
            status="PASS_COMPLETE_EXPAND3997_AND_MIXED_TRUE_VIEW_LIFECYCLES",
            build=build, sources=sources, reference=reference, cases=3997,
            original_cases=2814, actual_reference_cases=3836, mathematical_cases=161,
            Int32_reference_cases=446, Int32_fixed_cases=23,
            Int32_source_old_target_cases=119, old_source_Int32_target_cases=714,
            successes=3772, argument_refusals=225,
            controls=controls, sessions=sessions, frames=sum(r["frames"] for r in sessions),
            owner_observations=sum(r["owner_observations"] for r in sessions),
            rollback_frames=sum(r["rollback_frames"] for r in sessions),
            native_executed=True, actual_Torch_executed_by_this_driver=False,
            actual_Torch_reference_compared=True, true_opcode225_views_used=True,
            original_expand_execute_predicates_preserved=True,
            original_4944_and_resource12_still_required=True,
            runtime_qualified=False, full_pytorch_rewrite_complete=False)
        dump(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "successes",
            "argument_refusals", "frames", "owner_observations", "rollback_frames")}, sort_keys=True))
    except BaseException:
        if active is not None:
            active.session.close_input()
            active.frames.close()
            active.witnesses.close()
        dump(args.output / "failure.json", dict(status="FAIL_RETAINED_EXPAND_NATIVE",
            completed=len(completed), planned=3997, traceback=traceback.format_exc(),
            active_session=active.output.name if active is not None else None,
            build=build))
        raise


if __name__ == "__main__":
    main()
