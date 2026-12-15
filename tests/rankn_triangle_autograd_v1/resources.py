#!/usr/bin/env python3
"""Real child address limits, forward/backward allocation rollback, and pure replay."""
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


replay = load(HERE / "replay.py", "triangle_ad_resource_replay")
native, s = replay.native, replay.s
storage = load(HERE.parent / "rankn_views/owner_cas.py", "triangle_ad_resource_cas")
LOW, HIGH = 20 << 20, 128 << 20
WORD = bytes.fromhex("0000803f")


def recipes():
    return [dict(id=f"rank{rank}-a{action}-{profile}", rank=rank, action=action,
                 profile=profile, address_limit=LOW if profile == "limited" else HIGH,
                 forward_side=512, backward_side=128, recovery_side=32,
                 diagonal=(1 << 63) - 1 if action == 1 else -(1 << 63))
            for rank in (2, 3, 4) for action in (1, 2) for profile in ("limited", "capacity")]


def encode(value):
    return (native.reader.canonical(value) + "\n").encode()


def verify_limit(raw, limit):
    line = next(line for line in raw.decode().splitlines() if line.startswith("Max address space"))
    s.need(line.split()[-3:-1] == [str(limit)] * 2, "actual child soft and hard address-space limits")


class LimitedRunner(native.Runner):
    def __init__(self, binary, output, limit):
        self.output = output
        self.session = s.wire.Session(binary, directory=output / "transport", address_limit=limit)
        self.witnesses = (output / "owner-witnesses.jsonl").open("x")
        self.frames = (output / "frames.jsonl").open("x")
        self.calls = self.rollbacks = self.owners = 0
        self.cas = storage.Writer(output / "owner-cas")
        path = ROOT / "tests/rankn_views/owner_cas.py"
        self.cas_source = native.reader.identity(path)
        self.call([], "initialize")
        limits = Path(f"/proc/{self.session.pid}/limits").read_bytes()
        (output / "child-limits.txt").write_bytes(limits)
        verify_limit(limits, limit)
        (output / "child-status-start.txt").write_bytes(Path(f"/proc/{self.session.pid}/status").read_bytes())


def operand(rank, side):
    return dict(dtype=0, shape=[1] * (rank - 2) + [side, side], strides=[0] * rank,
                offset=0, storage_elements=1, width=4, physical_hex=WORD.hex())


def leaf(run, rank, side, label):
    replies = run.call([s.create(operand(rank, side)), (202, 1, 1, s.wire.reference(1))], label)
    return replies[0]["value"]


def inspect(run, handle, label):
    actual = run.memory(label + ":owner").tensor(handle)
    query = run.call([(13, handle)], label + ":query")[0]
    chunks = []
    for start in range(0, actual["numel"], 32768):
        amount = min(32768, actual["numel"] - start)
        reply = run.call([(39, handle, start, amount)], label + f":read-{start}")[0]
        s.need(reply["value"] == amount and len(reply["payload"]) == amount * 4, "complete chunked public F32 read")
        chunks.append(reply["payload"])
    native.check_wire(actual, query, dict(value=actual["numel"], payload=b"".join(chunks)))
    return actual


def ones(actual, rank, side, label):
    count = side * side
    s.need(actual["dtype"] == 0 and actual["shape"] == [1] * (rank - 2) + [side, side]
           and actual["numel"] == count and actual["offset"] == 0
           and actual["storage_bytes"] == count * 4
           and bytes.fromhex(actual["logical_hex"]) == WORD * count
           and bytes.fromhex(actual["physical_hex"]) == WORD * count,
           (label, "actual full-mask output/gradient copies every one-valued seed element"))


def execute(run, row):
    rank, action, diagonal = row["rank"], row["action"], row["diagonal"]
    if row["profile"] == "capacity":
        for stage, side in (("forward-capacity", row["forward_side"]), ("backward-capacity", row["backward_side"])):
            x = leaf(run, rank, side, stage + ":leaf")
            seed = run.call([s.create(operand(rank, side))], stage + ":seed")[0]["value"]
            y = run.call([native.command(x, action, diagonal)], stage + ":triangle")[0]["value"]
            ones(inspect(run, y, stage + ":output"), rank, side, stage)
            run.call([(57, y, seed, 0)], stage + ":backward")
            grad = run.call([(91, x)], stage + ":export-grad")[0]["value"]
            s.need(grad != 0, "same source geometry has an actual gradient at the larger admitted memory limit")
            ones(inspect(run, grad, stage + ":gradient"), rank, side, stage)
            run.call([(41, grad), (41, y), (41, seed), (41, x)], stage + ":release")
            native.empty(run, stage + ":empty")
        return dict(id=row["id"], status="PASS", forward_oom=0, backward_oom=0,
                    forward_prefix_rollbacks=0, gradient_prefix_rollbacks=0,
                    same_process_recoveries=0, larger_budget_forward_successes=2,
                    larger_budget_backward_successes=2, stale_refusals=0)

    large = leaf(run, rank, row["forward_side"], "large-leaf")
    medium = leaf(run, rank, row["backward_side"], "medium-leaf")
    small = leaf(run, rank, row["recovery_side"], "small-leaf")
    seeds = run.call([s.create(operand(rank, row["backward_side"])),
                      s.create(operand(rank, row["recovery_side"]))], "seeds")
    medium_seed, small_seed = seeds[0]["value"], seeds[1]["value"]
    fail_forward = native.command(large, action, diagonal)
    recover = native.command(small, action, diagonal)
    run.call([fail_forward], "actual-forward-allocation-refusal", status=3)
    run.call([recover, fail_forward], "graph-prefix-then-forward-refusal", status=3)
    middle = run.call([native.command(medium, action, diagonal)], "prepare-backward-graph")[0]["value"]
    fail_backward = (57, middle, medium_seed, 0)
    run.call([fail_backward], "actual-backward-allocation-refusal", status=3)
    run.call([recover, (57, s.wire.reference(1), small_seed, 0), fail_backward],
             "gradient-prefix-then-backward-refusal", status=3)
    present = run.call([(59, h) for h in (large, medium, small)], "no-partial-gradients")
    s.need([row["value"] for row in present] == [0, 0, 0], "failed graph and backward prefixes publish no .grad")
    recovered = run.call([recover, (93, s.wire.reference(1)),
                          (57, s.wire.reference(1), small_seed, 0)], "same-process-recovery")[0]["value"]
    ones(inspect(run, recovered, "recovered-output"), rank, row["recovery_side"], "recovered output")
    grads = run.call([(91, small), (91, recovered)], "recovered-gradients")
    for index, reply in enumerate(grads):
        s.need(reply["value"] != 0, "both leaf and retained nonleaf gradients exist after recovery")
        ones(inspect(run, reply["value"], f"recovered-gradient-{index}"),
             rank, row["recovery_side"], "recovered gradient")
    run.call([(41, reply["value"]) for reply in grads], "release-gradient-exports")
    run.call([fail_backward], "backward-refusal-after-recovery", status=3)
    run.call([(41, h) for h in (recovered, middle, small_seed, medium_seed, small, medium, large)],
             "release-all")
    native.empty(run, "all-reclaimed")
    run.call([fail_backward], "stale-graph", status=1)
    return dict(id=row["id"], status="PASS", forward_oom=2, backward_oom=3,
                forward_prefix_rollbacks=1, gradient_prefix_rollbacks=1,
                same_process_recoveries=1, larger_budget_forward_successes=0,
                larger_budget_backward_successes=0, stale_refusals=1)


FIELDS = ("forward_oom", "backward_oom", "forward_prefix_rollbacks", "gradient_prefix_rollbacks",
          "same_process_recoveries", "larger_budget_forward_successes",
          "larger_budget_backward_successes", "stale_refusals")
TOTALS = dict(forward_oom=12, backward_oom=18, forward_prefix_rollbacks=6, gradient_prefix_rollbacks=6,
              same_process_recoveries=6, larger_budget_forward_successes=12,
              larger_budget_backward_successes=12, stale_refusals=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "use Python -I -S -B")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build, rows = native.bind(binary, build_report), recipes()
    producers = set(native.producer_paths()) | {Path(__file__).resolve()}
    producer_sources = {path.relative_to(ROOT).as_posix(): path for path in producers}
    args.output.mkdir(parents=True, exist_ok=False)
    active = None
    try:
        if args.mode == "native":
            sources = {}
            for name, path in producer_sources.items():
                raw = path.read_bytes()
                copied = args.output / "producer" / name
                copied.parent.mkdir(parents=True, exist_ok=True)
                copied.write_bytes(raw)
                sources[name] = s.sha(raw)
            (args.output / "population.json").write_bytes(encode(rows))
            outcomes, sessions = [], []
            for row in rows:
                directory = args.output / row["id"]
                directory.mkdir()
                active = LimitedRunner(binary, directory, row["address_limit"])
                outcomes.append(execute(active, row))
                (directory / "child-status-end.txt").write_bytes(
                    Path(f"/proc/{active.session.pid}/status").read_bytes())
                active.finish()
                sessions.append(dict(directory=row["id"], frames=active.calls, owner_observations=active.owners,
                    rollback_frames=active.rollbacks, owner_storage=active.cas.report(),
                    child_limits=native.reader.identity(directory / "child-limits.txt")))
                active = None
                print(native.reader.canonical(dict(completed=len(outcomes), planned=len(rows))), flush=True)
            counts = {key: sum(row[key] for row in outcomes) for key in FIELDS}
            s.need(counts == TOTALS, "all frozen resource population totals")
            s.need(all(s.sha(path.read_bytes()) == sources[name] for name, path in producer_sources.items()),
                   "all resource producers unchanged after actual execution")
            result = dict(schema="heptatorch.triangle-autograd.resources.native.v1",
                status="PASS_NATIVE_TRIANGLE_AUTOGRAD_ALLOCATION_RECOVERY", cases=len(rows), counts=counts,
                build=build, sources=sources, population_sha256=s.sha(encode(rows)), outcomes=outcomes, sessions=sessions,
                native_executed=True, torch_executed=False, independent_torch_numerical_comparison=False,
                actual_low_address_limit=LOW, actual_higher_address_limit=HIGH, full_pytorch_rewrite_complete=False)
            for key in ("frames", "owner_observations", "rollback_frames"):
                result[key] = sum(row[key] for row in sessions)
        else:
            s.need(args.native is not None, "complete original native resource evidence")
            original = args.native.resolve(strict=True)
            before = replay.inventory(original)
            old = json.loads((original / "report.json").read_bytes())
            s.need(old["status"] == "PASS_NATIVE_TRIANGLE_AUTOGRAD_ALLOCATION_RECOVERY"
                   and old["native_executed"] and old["build"] == build and old["cases"] == len(rows) == 12,
                   "same complete actual resource execution")
            s.need(json.loads((original / "population.json").read_bytes()) == rows
                   and old["population_sha256"] == s.sha(encode(rows)), "complete frozen resource recipes")
            s.need(set(old["sources"]) == set(producer_sources), "exact original resource producer census")
            for name, path in producer_sources.items():
                raw = (original / "producer" / name).read_bytes()
                s.need(s.sha(raw) == old["sources"][name] and raw == path.read_bytes(),
                       "every original resource producer unchanged")
            s.need([item["directory"] for item in old["sessions"]] == [row["id"] for row in rows],
                   "exact ordered original resource sessions")
            outcomes, sessions = [], []
            for row, session in zip(rows, old["sessions"]):
                directory = original / row["id"]
                verify_limit((directory / "child-limits.txt").read_bytes(), row["address_limit"])
                s.need(native.reader.identity(directory / "child-limits.txt") == session["child_limits"],
                       "complete original actual resource limits")
                run = replay.Replay(directory, build)
                outcomes.append(execute(run, row))
                sessions.append(run.finish(session))
            counts = {key: sum(row[key] for row in outcomes) for key in FIELDS}
            s.need(outcomes == old["outcomes"] and counts == old["counts"] == TOTALS,
                   "every actual resource outcome and all frozen totals rederived")
            for key in ("frames", "owner_observations", "rollback_frames"):
                s.need(sum(row[key] for row in sessions) == old[key], "all original " + key)
            s.need(replay.inventory(original) == before, "all original bytes and exact file census unchanged")
            result = dict(schema="heptatorch.triangle-autograd.resources.replay.v1",
                status="PASS_COMPLETE_TRIANGLE_AUTOGRAD_RESOURCE_REPLAY", cases=len(rows), counts=counts,
                build=build, original_report=native.reader.identity(original / "report.json"), sessions=sessions,
                complete_original_files=len(before), complete_original_bytes=sum(row["bytes"] for row in before.values()),
                original_inventory=before, complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in sessions),
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
        s.need(native.bind(binary, build_report) == build, "all complete original build inputs and products unchanged")
        (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
        print(native.reader.canonical({k: v for k, v in result.items() if k not in
                                      ("sources", "sessions", "outcomes", "original_inventory")}))
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        if active is not None:
            active.finish()


if __name__ == "__main__":
    main()
