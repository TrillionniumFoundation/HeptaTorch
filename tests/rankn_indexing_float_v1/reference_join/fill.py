#!/usr/bin/env python3
"""Join every frozen fill snapshot used by physical replay to actual Torch."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADAPTER = HERE.parent / "adapters.py"
spec = importlib.util.spec_from_file_location("fill_literal_actual_join_adapter", ADAPTER)
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
FIELDS = {"dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
          "physical_hex", "logical_hex", "version", "is_view"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("execution-root", "reference", "build-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    own = a.read(Path(__file__))
    a.need(a.sha(a.read(ADAPTER)) == "4b4d1d9809b42a97a63f604396a6225eded350252fda4674204a46941c16879d",
           "original complete1646 adapter bytes")
    before = a.source_inventory()
    root, execution = args.execution_root, args.execution_root / "fill/native"
    native_raw, inputs_raw = a.read(execution / "report.json"), a.read(execution / "inputs.json")
    replay_raw = a.read(root / "fill/replay.json")
    native, inputs, replay = map(json.loads, (native_raw, inputs_raw, replay_raw))
    sidecar = json.loads(a.read(root / "fill/replay.adapter.json"))
    aux = json.loads(a.read(root / "fill/native-adapter/inputs.json"))
    bound = a.binder().bind_build(args.build_report, args.build_report.parent / "heptatorch")
    a.need(native["build"] == inputs["build"] == sidecar["build"] == aux["build"] == bound,
           "same complete actual build for native, physical replay and literal join")
    a.need(aux["sources"] == sidecar["sources"] == before, "unchanged exact original native/replay inputs")
    a.need(replay["status"] == "PASS_DIRECT_RANKN_FILL_ORDINARY_PURE_REPLAY"
           and replay["execution_report_sha256"] == a.sha(native_raw)
           and replay["reader_sha256"] == "d5929e5467fc79287fe180a705f902402009e0867c2ab59333dcf569ee72cf60"
           and replay["frames"] == 2195 and replay["owner_observations"] == 2184
           and replay["all_physical_owner_bytes_verified"] is True,
           "complete original physical replay binds every original native phase")
    a.need(sidecar["original_replay_sha256"] == a.sha(replay_raw)
           and sidecar["original_native_report_sha256"] == a.sha(native_raw)
           and sidecar["numerical_predicates_changed"] is False,
           "literal prior replay and unchanged predicate receipt")
    process_inputs = {}
    for phase in ("native", "replay"):
        path = root / ("fill-" + phase + ".process.json")
        raw = a.read(path); record = json.loads(raw)
        a.need(record["name"] == "fill-" + phase and record["exit_code"] == 0
               and record["stdout_EOF"] is record["stderr_EOF"] is True,
               "actual complete original native/replay child")
        a.need(record["command"][:8] == ["/usr/bin/python3", "-I", "-S", "-B",
               str(a.ROOT / "tests/rankn_indexing_float_v1/run.py"), phase, "--family", "fill"],
               "actual selected original full fill command")
        for stream in ("stdout", "stderr"):
            data = a.read(root / ("fill-" + phase + "." + stream))
            a.need(len(data) == record[stream]["bytes"] and a.sha(data) == record[stream]["sha256"],
                   "complete recorded child stream")
            if stream == "stderr":
                a.need(data == b"", "successful empty child stderr")
        process_inputs[path.name] = dict(bytes=len(raw), sha256=a.sha(raw))
    audit = a.audit_reference("fill", args.reference)
    fixtures = a.module("tests/rankn_fill/cases.py", "unchanged_fill_literal_cases")
    samples = fixtures.cases()
    a.need(fixtures.digest(samples) == inputs["fixed_inputs_sha256"] == audit["input_population_sha256"],
           "entire fixed native/reference input population")
    with gzip.open(args.reference / "observations.jsonl.gz", "rt") as stream:
        observations = [json.loads(line) for line in stream]
    a.need(len(observations) == len(samples) == 168, "all actual reference rows")
    count, joined = 0, []
    for row, sample in zip(observations, samples):
        a.need(row["input"] == sample["input"], "exact case order and original input")
        stages = sample["stages"]
        expected = {"initial": stages[0]["tensors"], "fill-1": stages[1]["tensors"],
                    "view-a": {"a": sample["view_snapshots"]["a"]},
                    "view-b": {"b": sample["view_snapshots"]["b"]},
                    "fill-2": stages[2]["tensors"],
                    "parents-released": {"b": stages[2]["tensors"]["b"]},
                    "fill-3": stages[3]["tensors"], "fill-4": stages[4]["tensors"], "reclaimed": {}}
        a.need([phase["name"] for phase in row["phases"]] == list(expected), "entire ordered lifetime")
        for phase in row["phases"]:
            wanted = expected[phase["name"]]
            a.need(set(phase["tensors"]) == set(wanted), "exact visible public tensors")
            for name, literal in wanted.items():
                actual = phase["tensors"][name]["snapshot"]
                a.need(set(actual) == set(literal) == FIELDS and actual == literal,
                       ("actual Torch equals every literal consumed by native physical replay",
                        row["input"]["id"], phase["name"], name))
                joined.append(dict(id=row["input"]["id"], phase=phase["name"], tensor=name, snapshot=actual))
                count += 1
    a.need(count == 1680, "all ten public snapshots per case")
    a.need(before == a.source_inventory() and own == a.read(Path(__file__)), "all join inputs unchanged")
    a.reference_inventory("fill", args.reference)
    result = dict(schema="heptatorch.complete1646-fill-literal-actual-join.v1",
                  status="PASS_ALL_1680_FILL_SNAPSHOTS_LITERAL_ACTUAL_JOIN",
                  cases=168, snapshots=count, fields_per_snapshot=11, field_checks=count * 11,
                  fills=672, views=336, source_sha256=a.SOURCE_SHA256, native_sha256=a.IMAGE_SHA256,
                  native_report_sha256=a.sha(native_raw), native_inputs_sha256=a.sha(inputs_raw),
                  physical_replay_sha256=a.sha(replay_raw),
                  original_reference_audit=audit, original_process_records=process_inputs,
                  joined_snapshots_sha256=a.sha(json.dumps(joined, sort_keys=True, separators=(",", ":")).encode()),
                  sources=before, join_reader_sha256=a.sha(own),
                  relation="The complete physical replay proves actual native snapshots equal these frozen literals; every identical literal is now compared field-for-field to actual Torch.",
                  original_predicates_changed=False, new_native_executed=False, torch_executed=False,
                  full_pytorch_rewrite_complete=False)
    a.save(args.output, result)
    print(json.dumps(dict(status=result["status"], snapshots=count, field_checks=count * 11,
          report_sha256=a.sha(a.read(args.output))), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
