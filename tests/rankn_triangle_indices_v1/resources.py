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


replay = load(HERE / "replay.py", "triangle_resource_replay")
native = replay.native
s = native.s
storage = load(HERE.parent / "rankn_views/owner_cas.py", "triangle_resource_cas")
LIMIT = 20 << 20
def recipes():
    return [dict(id=f"a{action}", action=action, address_limit=LIMIT,
                 diagonal=(1 << 63) - 1 if action == 1 else -(1 << 63))
            for action in (1, 2)]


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
    seed_row=dict(id="seed",action=row["action"],rows=3,columns=4,diagonal=0)
    small_row=dict(id="recovery",action=row["action"],rows=4,columns=5,diagonal=0)
    large_row=dict(action=row["action"],rows=1,columns=8388608,diagonal=row["diagonal"])
    seed=run.call([native.verify.command(seed_row)],"seed")[0]["value"]
    original=run.memory("seed-before").tensor(seed)
    fail=native.verify.command(large_row)
    recover=native.verify.command(small_row)
    run.call([fail],"actual-allocation-refusal",status=3)
    run.call([recover,fail],"allocated-prefix-refusal",status=3)
    run.call([(204,1,2,seed,2,9,0,0),fail],"mutated-prefix-refusal",status=3)
    replies=run.call([recover,(147,1,2,s.wire.reference(1)),
                      (147,1,3,s.wire.reference(1))],"same-process-recovery")
    result=replies[0]["value"]
    memory=run.memory("recovery-output")
    memory.population([seed,result],[seed,result])
    expected=native.cases.expected(small_row)["result"]
    actual=native.verify.native.check_output(memory,result,expected,replies[1],replies[2])
    s.need(memory.tensor(seed)==original and result!=seed,
           "complete seed bytes, metadata, Version and identity survive failures")
    s.need(actual["storage"]!=original["storage"]
           and actual["version_handle"]!=original["version_handle"],
           "recovered factory output owns independent Storage and Version")
    run.call([(147,1,5,seed),(147,1,5,result)],"release-all")
    run.memory("reclaimed").population([],[])
    run.call([(147,1,2,result)],"stale-after-recovery",status=1)
    return dict(id=row["id"],status="PASS",actual_allocation_failures=3,
        successful_prefix_rollbacks=1,mutating_prefix_rollbacks=1,
        same_process_recoveries=1,stale_handle_refusals=1,
        recovered_elements=actual["numel"],recovered_bytes=actual["storage_bytes"],
        all_tensor_owners_reclaimed=True)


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
        s.need(report["status"] == "PASS_NATIVE_TRIANGLE_INDICES_ALLOCATION_RECOVERY"
               and report["native_executed"] is True and report["build"] == build
               and report["cases"] == len(rows) == 2, "complete selected actual native run")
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
        s.need(counted == report["counts"] == dict(actual_allocation_failures=6,
               successful_prefix_rollbacks=2, mutating_prefix_rollbacks=2,
               same_process_recoveries=2, stale_handle_refusals=2),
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
        result = dict(schema="heptatorch.triangle-indices.resources.replay.v1",
            status="PASS_COMPLETE_TRIANGLE_INDICES_RESOURCE_REPLAY", build=build, cases=len(rows),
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
            s.need(counts == dict(actual_allocation_failures=6, successful_prefix_rollbacks=2,
                   mutating_prefix_rollbacks=2, same_process_recoveries=2, stale_handle_refusals=2),
                   "complete frozen Int64 two-action resource population")
            result = dict(schema="heptatorch.triangle-indices.resources.native.v1",
                status="PASS_NATIVE_TRIANGLE_INDICES_ALLOCATION_RECOVERY", build=build, cases=len(rows),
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
