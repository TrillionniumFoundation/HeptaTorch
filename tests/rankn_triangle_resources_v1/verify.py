#!/usr/bin/env python3
"""Actual bounded-memory triangular execution and complete pure resource replay."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


replay = load(HERE.parent / "rankn_triangle_v1/replay.py", "triangle_resource_replay")
native = replay.native
s = native.s
storage = load(HERE.parent / "rankn_views/owner_cas.py", "triangle_resource_cas")
LIMIT = 20 << 20
DTYPES = {0: (4, 0x3f800000), 1: (1, 255), 2: (8, 1),
          4: (8, 0x3ff0000000000000), 5: (2, 0x3c00), 6: (2, 0x3f80)}


def recipes():
    return [dict(id=f"d{dtype}-a{action}", dtype=dtype, action=action,
                 address_limit=LIMIT, rank=64, large_side=4096, recovery_side=64,
                 diagonal=(1 << 63) - 1 if action == 1 else -(1 << 63))
            for dtype in DTYPES for action in (1, 2)]


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def verify_limit(raw):
    line = next(line for line in raw.decode().splitlines() if line.startswith("Max address space"))
    s.need(line.split()[-3:-1] == [str(LIMIT)] * 2, "actual soft/hard child address limit")


class LimitedRunner(s.Runner):
    """Reuse original transport/Owner predicates with an actual child rlimit."""
    def __init__(self, runtime, output):
        self.output = output
        self.session = s.wire.Session(runtime, directory=output / "transport", address_limit=LIMIT)
        self.witnesses = (output / "owner-witnesses.jsonl").open("x")
        self.frames = (output / "frames.jsonl").open("x")
        self.calls = self.rollbacks = self.owners = 0
        self.cas = storage.Writer(output / "owner-cas")
        path = ROOT / "tests/rankn_views/owner_cas.py"
        self.cas_source = dict(bytes=path.stat().st_size, sha256=s.sha(path.read_bytes()))
        self.call([], "initialize")
        limits = Path(f"/proc/{self.session.pid}/limits").read_bytes()
        (output / "child-limits.txt").write_bytes(limits)
        verify_limit(limits)
        (output / "child-status-start.txt").write_bytes(
            Path(f"/proc/{self.session.pid}/status").read_bytes())


def execute(run, row):
    dtype, action = row["dtype"], row["action"]
    width, word = DTYPES[dtype]
    scalar = word.to_bytes(width, "little")
    shapes = [[1] * 62 + [row["large_side"]] * 2,
              [1] * 62 + [row["recovery_side"]] * 2]
    inputs = [dict(dtype=dtype, shape=shape, strides=[0] * 64, offset=0,
                   storage_elements=1, physical_hex=scalar.hex()) for shape in shapes]
    large, small = [r["value"] for r in run.call([s.create(v) for v in inputs], "create-sources")]
    before = run.memory("sources-before")
    witnesses = {h: s.observer.source_witness(before, h) for h in (large, small)}
    s.need(set(before.owned_tokens()) == {large, small}, "exact source Tensor population")
    for original in witnesses.values():
        s.need(original["node"][0] == 64 and original["node"][72] == dtype
               and original["physical"] == scalar, "actual rank64 single-word source")
    fail = native.command(large, action, row["diagonal"])
    recover = native.command(small, action, row["diagonal"])
    run.call([fail], "actual-allocation-refusal", status=3)
    run.call([recover, fail], "allocated-prefix-then-allocation-refusal", status=3)
    run.call([(204, 1, 2, small, 2, 9, 0, 0), fail],
             "mutated-prefix-then-allocation-refusal", status=3)
    replies = run.call([recover, (147, 1, 2, s.wire.reference(1)),
                        (147, 1, 3, s.wire.reference(1))], "same-process-recovery")
    output = replies[0]["value"]
    memory = run.memory("recovery-output")
    s.need(output not in (large, small) and replies[0]["payload"] == b""
           and set(memory.owned_tokens()) == {large, small, output}, "no leaked prefix Tensor")
    expected_word = (1 if dtype == 1 else word).to_bytes(width, "little")
    shape, strides, count = shapes[1], [], 1
    for length in reversed(shape):
        strides.append(count)
        count *= length
    expected = dict(dtype=dtype, shape=shape, strides=list(reversed(strides)), offset=0,
        numel=count, width=width, storage_bytes=count * width, version=0,
        physical_hex=(expected_word * count).hex(), logical_hex=(expected_word * count).hex())
    # Extreme diagonals retain the whole input. General mask correctness is
    # independently exercised by the unchanged actual-Torch population.
    value = native.check_output(memory, output, expected, replies[1], replies[2])
    for field, index in (("storage", 27), ("version_handle", 28), ("geometry_hold", 13)):
        s.need(value[field] not in {w["node"][index] for w in witnesses.values()},
               "independent recovered " + field)
    for handle, original in witnesses.items():
        s.need(s.observer.source_witness(memory, handle) == original,
               "complete source bytes, metadata, counts and Version unchanged")
    run.call([(147, 1, 5, h) for h in (large, small, output)], "release-all")
    run.memory("all-reclaimed").population([], [])
    run.call([fail], "stale-source-after-recovery", status=1)
    return dict(id=row["id"], status="PASS", actual_allocation_failures=3,
        successful_prefix_rollbacks=1, mutating_prefix_rollbacks=1,
        same_process_recoveries=1, stale_handle_refusals=1,
        recovered_elements=count, recovered_bytes=count * width, all_tensor_owners_reclaimed=True)


def producers():
    return sorted(set(native.producer_paths()) | {Path(__file__).resolve()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run Python -I -S -B with assertions enabled")
    binary, build_path = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build, rows = native.bind(binary, build_path), recipes()
    source_paths = {str(path.relative_to(ROOT)): path for path in producers()}
    args.output.mkdir(parents=True, exist_ok=False)
    if args.mode == "replay":
        s.need(args.native is not None, "original native evidence required")
        root = args.native.resolve(strict=True)
        original = (root / "report.json").read_bytes()
        report = json.loads(original)
        s.need(report["status"] == "PASS_NATIVE_TRIANGLE_ALLOCATION_RECOVERY"
               and report["native_executed"] is True and report["build"] == build
               and report["cases"] == len(rows) == 12, "complete selected actual native run")
        s.need(json.loads((root / "population.json").read_text()) == rows
               and s.sha(encode(rows)) == report["population_sha256"], "entire frozen population")
        s.need(set(report["sources"]) == set(source_paths), "complete source census")
        for relative, digest in report["sources"].items():
            raw = (root / "producer" / relative).read_bytes()
            s.need(s.sha(raw) == digest and raw == source_paths[relative].read_bytes(),
                   "unchanged original resource predicates and dependencies")
        s.need([r["directory"] for r in report["sessions"]] == [r["id"] for r in rows],
               "all original resource sessions in order")
        sessions, outcomes = [], []
        for row, expected in zip(rows, report["sessions"]):
            directory = root / row["id"]
            limits = (directory / "child-limits.txt").read_bytes()
            verify_limit(limits)
            s.need(s.sha(limits) == expected["limits_sha256"], "original full resource limits")
            run = replay.Replay(directory, build)
            outcomes.append(execute(run, row))
            sessions.append(run.finish(expected))
        s.need(outcomes == report["outcomes"], "all original resource outcomes replay")
        counted = {key: sum(row[key] for row in outcomes) for key in
                   ("actual_allocation_failures", "successful_prefix_rollbacks",
                    "mutating_prefix_rollbacks", "same_process_recoveries", "stale_handle_refusals")}
        s.need(counted == report["counts"] == dict(actual_allocation_failures=36,
               successful_prefix_rollbacks=12, mutating_prefix_rollbacks=12,
               same_process_recoveries=12, stale_handle_refusals=12),
               "every reported resource count equals complete replayed outcomes and frozen totals")
        for key in ("frames", "owner_observations", "rollback_frames"):
            s.need(sum(r[key] for r in sessions) == report[key], "complete original " + key)
        inventory = []
        for path in sorted(root.rglob("*")):
            s.need(not path.is_symlink(), "ordinary complete original evidence")
            if path.is_file():
                raw = path.read_bytes()
                inventory.append(dict(path=str(path.relative_to(root)), bytes=len(raw), sha256=s.sha(raw)))
        s.need((root / "report.json").read_bytes() == original, "unchanged original report")
        raw = encode(inventory)
        (args.output / "input-inventory.json").write_bytes(raw)
        result = dict(schema="heptatorch.triangle.resources.replay.v1",
            status="PASS_COMPLETE_TRIANGLE_RESOURCE_REPLAY", build=build, cases=len(rows),
            counts=report["counts"], original_report_sha256=s.sha(original),
            population_sha256=report["population_sha256"], sessions=sessions,
            frames=report["frames"], owner_observations=report["owner_observations"],
            rollback_frames=report["rollback_frames"], complete_files_read=len(inventory),
            complete_owner_bytes_read=sum(r["complete_owner_bytes_read"] for r in sessions),
            input_inventory_sha256=s.sha(raw), native_executed=False, torch_executed=False,
            full_pytorch_rewrite_complete=False)
    else:
        sources = {}
        for relative, path in source_paths.items():
            raw = path.read_bytes()
            target = args.output / "producer" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            sources[relative] = s.sha(raw)
        (args.output / "population.json").write_bytes(encode(rows))
        sessions, outcomes, active = [], [], None
        try:
            for row in rows:
                directory = args.output / row["id"]
                directory.mkdir()
                active = LimitedRunner(binary, directory)
                outcomes.append(execute(active, row))
                (directory / "child-status-end.txt").write_bytes(
                    Path(f"/proc/{active.session.pid}/status").read_bytes())
                active.finish()
                sessions.append(dict(directory=directory.name, frames=active.calls,
                    owner_observations=active.owners, rollback_frames=active.rollbacks,
                    exit_code=active.session.exit_code, owner_storage=active.cas.report(),
                    limits_sha256=s.sha((directory / "child-limits.txt").read_bytes())))
                active = None
            s.need(native.bind(binary, build_path) == build, "whole source and ELF unchanged")
            s.need(all(s.sha(source_paths[p].read_bytes()) == digest for p, digest in sources.items()),
                   "all complete producer inputs unchanged")
            counts = {key: sum(r[key] for r in outcomes) for key in
                      ("actual_allocation_failures", "successful_prefix_rollbacks",
                       "mutating_prefix_rollbacks", "same_process_recoveries", "stale_handle_refusals")}
            s.need(counts == dict(actual_allocation_failures=36, successful_prefix_rollbacks=12,
                   mutating_prefix_rollbacks=12, same_process_recoveries=12, stale_handle_refusals=12),
                   "complete frozen six-dtype two-action resource population")
            result = dict(schema="heptatorch.triangle.resources.native.v1",
                status="PASS_NATIVE_TRIANGLE_ALLOCATION_RECOVERY", build=build, cases=len(rows),
                population_sha256=s.sha(encode(rows)), counts=counts, sources=sources,
                outcomes=outcomes, sessions=sessions,
                frames=sum(r["frames"] for r in sessions),
                owner_observations=sum(r["owner_observations"] for r in sessions),
                rollback_frames=sum(r["rollback_frames"] for r in sessions),
                native_executed=True, actual_child_address_limit_bytes=LIMIT,
                torch_executed=False, independent_torch_numerical_comparison=False,
                full_pytorch_rewrite_complete=False)
        except BaseException:
            if active is not None:
                active.session.close_input()
            (args.output / "failure.json").write_text(json.dumps(dict(traceback=traceback.format_exc()),
                                                                  indent=2, sort_keys=True) + "\n")
            raise
    (args.output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("sources", "outcomes", "sessions")}, sort_keys=True))


if __name__ == "__main__":
    main()
