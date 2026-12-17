"""Reexecute every literal numeric/84-word/8-table predicate from all raw bytes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_replay_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def normalized(value):
    return json.loads(json.dumps(value, sort_keys=True))


class ReplayRun:
    def __init__(self, path, bound, modules, cas, terminal):
        self.path, self.observer = path, modules["observer"]
        self.inner = modules["pure"].Session(path, bound, self.observer, cas, terminal)
        self.session = types.SimpleNamespace(pid=self.inner.pid, frames=0)
        self.wire = types.SimpleNamespace(Payload=modules["pure"].Payload, packet=modules["pure"].packet,
                                         reference=modules["pure"].ref)

    def call(self, commands, *, label, error=0, readonly=False):
        values = self.inner.call(commands, label, error, readonly)
        self.session.frames = self.inner.at
        return values

    def owner(self, label):
        row, raw = self.inner.owner(label)
        return dict(pointer=row["pointer"], length=row["length"], live=row["live"], bytes=raw)

    def finish(self):
        self.inner.finish()


def execute(args, binding):
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated pure reader with every assertion enabled")
    args.execution = args.execution.absolute()
    before_files = c.inventory(args.execution)
    report = c.read(args.execution / "report.json")
    c.need(report["schema"] == "heptatorch.inplace-not.full-native.v1"
           and report["status"] == "PASS_ALL289_ACTUAL_RECIPES_INPLACE_ALIASES_AND_COMPLETE_OWNER_CONTROLS"
           and report["pure_owner_replay_completed"] is False, "original full native gate terminal, not a claimed prior replay")
    recorded_files = c.read(args.execution / "native-files.json")
    c.need(recorded_files == {name: pin for name, pin in before_files.items() if name not in ("report.json", "native-files.json")}
           and len(recorded_files) == report["complete_native_files"]
           and sum(row["bytes"] for row in recorded_files.values()) == report["complete_native_bytes"]
           and c.identity(args.execution / "native-files.json") == report["native_file_inventory"],
           "complete original raw file census, all bytes/modes and no extra or missing records")
    c.recheck(report["source_files"], args.execution / "producer")
    for name in ("reference-original", "reference-control-original"):
        c.recheck(c.read(args.execution / (name + "-map.json")), args.execution / name)
    binding.configure(args)
    bound = binding.bind(args)
    build_before = c.read(args.execution / "complete-build-before.json")
    build_after = c.read(args.execution / "complete-build-after.json")
    c.need(bound == report["complete_build"] == build_before == build_after, "actual complete nine-build admission equals both original native phases")
    reference = c.load(HERE / "reference.py", "inplace_pure_complete_reference")
    rows, ref = reference.read(args.reference, args.reference_control, args.reference_lock)
    c.need(ref == report["complete_reference"] == c.read(args.execution / "complete-reference-before.json")
           == c.read(args.execution / "complete-reference-after.json"), "all original actual reference fields and physical files match again")
    for label in ("complete_build_before", "complete_build_after", "complete_reference_before", "complete_reference_after"):
        c.need(c.identity(args.execution / (label.replace("_", "-") + ".json")) == report[label], "every original complete phase bytes/SHA")
    modules = c.helpers()
    native = c.load(HERE / "native.py", "inplace_pure_identical_numeric_owner_predicates")
    controls = c.load(HERE / "controls.py", "inplace_pure_identical_controls")
    allocator = controls.allocator_domain(Path(args.build_report).parent.parent / "aggregate.hepta")
    c.need(allocator == report["complete_allocator_domain"] == c.read(args.execution / "allocator-domain.json"),
           "all complete original allocator bodies and actual supported count proof re-bound")
    planned = native.population(rows)
    original_results = [json.loads(line) for line in (args.execution / "cases.jsonl").read_text().splitlines()]
    c.need(original_results == report["literal_results"] and len(original_results) == len(planned) == 630,
           "complete original case rows and original final qualifier agree")
    sessions = c.read(args.execution / "sessions.json")
    c.need(sessions == report["sessions"] and len(sessions) == 633 and len({s["name"] for s in sessions}) == 633,
           "all original child sessions, no duplicates or omitted controls")
    c.need({p.name for p in (args.execution / "sessions").iterdir()} == {s["name"] for s in sessions}, "every actual raw session consumed")
    by_name = {row["name"]: row for row in sessions}
    cas = modules["cas"].Reader(args.execution / "owner-cas")
    replayed, instances = [], []

    def create(name):
        instance = ReplayRun(args.execution / "sessions" / name, bound, modules, cas, by_name[name])
        instances.append(instance)
        return instance

    for index, (row, kind) in enumerate(planned):
        run = create(f"case-{index:04d}")
        result = normalized(dict(native.execute(run, row, source_kind=kind), session=run.path.name))
        run.finish()
        c.need(result == original_results[index], (index, "every whole original result field derived again from actual request/response/Owner bytes"))
        replayed.append(result)
    run = create("protocol")
    protocol = normalized(controls.protocol(run, rows))
    run.finish()
    replay_controls = {"protocol": protocol}
    c.need(protocol == c.read(run.path / "result.json"), "entire protocol and all transaction rollback result fields")
    for action in (1, 2):
        run = create(f"oom-action-{action}")
        value = normalized(controls.resource_case(run, rows, action, modules["pure"], replay=True))
        run.finish()
        c.need(value == c.read(run.path / "result.json"), "complete actual resource records, limits, failure and smaller recovery")
        replay_controls[f"oom_action_{action}"] = value
    c.need(replay_controls == report["controls"] == c.read(args.execution / "controls.json"), "every original control survives complete pure replay")
    c.need(len(cas.used_owners) == len(list((cas.root / "owners").iterdir())) == report["owner_cas"]["unique_owners"]
           and len(cas.used_blocks) == len(list((cas.root / "blocks").iterdir())) == report["owner_cas"]["unique_blocks"],
           "all original physical CAS owners and blocks consumed, no unused evidence")
    c.need({p.name for p in (cas.root / "owners").iterdir()} == {key + ".json" for key in cas.used_owners}
           and {p.name for p in (cas.root / "blocks").iterdir()} == {key + ".gz" for key in cas.used_blocks},
           "exact complete CAS filenames, compressed data CRC and whole Owner digests")
    counts = dict(cases=len(replayed), frames=sum(run.inner.at for run in instances),
        owners=sum(run.inner.owner_at for run in instances), logical_owner_bytes=sum(run.inner.observed_bytes for run in instances),
        rollback_bytes=sum(run.inner.rollback for run in instances), readonly_bytes=sum(run.inner.readonly for run in instances),
        transaction_refusals=sum(run.inner.refusals for run in instances), sessions=len(instances),
        actual_matching_calls=sum(len(row["events"]) for row in replayed))
    c.need(counts["frames"] == report["complete_frames"] and counts["owners"] == report["complete_owner_observations"]
           and counts["logical_owner_bytes"] == report["owner_cas"]["cumulative_raw_bytes"]
           and counts["rollback_bytes"] == report["complete_rollback_bytes"] and counts["readonly_bytes"] == report["complete_readonly_bytes"]
           and counts["actual_matching_calls"] == 1260, "all original full frame/Owner/byte/rollback populations")
    after = binding.bind(args)
    _, reference_after = reference.read(args.reference, args.reference_control, args.reference_lock)
    c.need(after == bound and reference_after == ref, "entire source/native/reference admission remains unchanged through pure readback")
    c.recheck(report["source_files"], args.execution / "producer")
    c.need(c.inventory(args.execution) == before_files, "pure reader does not modify any original raw byte or mode")
    result = dict(schema="heptatorch.inplace-not.complete-pure-replay.v1",
        status="PASS_ALL1260_LITERAL_CALLS_EVERY_OWNER_FIELD_AND_ALL_ORIGINAL_CONTROLS",
        counts=counts, complete_build=bound, source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
        original_native_report=c.identity(args.execution / "report.json"), complete_original_native_files=len(before_files),
        complete_original_native_bytes=sum(row["bytes"] for row in before_files.values()), original_native_inventory=before_files,
        all_original_numeric_and_84_word_and_8_table_predicates_reexecuted=True,
        every_original_frame_owner_CAS_block_and_resource_observation_consumed=True,
        all_original_raw_bytes_modes_and_producers_unchanged=True,
        actual_Torch_executed_by_reader=False, native_executed_by_reader=False, full_pytorch_rewrite_complete=False)
    c.save(args.output, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--execution", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--reference-control", type=Path, required=True)
    parser.add_argument("--reference-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    binding = c.load(HERE / "binding.py", "inplace_pure_complete_binding")
    binding.arguments(parser)
    args = parser.parse_args()
    result = execute(args, binding)
    print(json.dumps(dict(status=result["status"], counts=result["counts"]), sort_keys=True))


if __name__ == "__main__":
    main()
