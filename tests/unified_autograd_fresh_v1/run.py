#!/usr/bin/env python3
"""Bind a fresh finite Torch30 capture to all unchanged original2077 native44 predicates."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import resource
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE_PATH = ROOT / "tests/unified_autograd_recorded_v1/run.py"
BASE_SHA = "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest() == BASE_SHA
base = load(BASE_PATH, "fresh30_recorded_admission")
capture = load(HERE / "reference.py", "fresh30_capture_contract")
need, identity, dump = base.need, base.identity, base.dump


def fresh_rows(inputs, root, historical, original_reader):
    report = inputs.json(root / "report.json")
    need(report["schema"] == "heptatorch.fresh-frozen30.finite-reference.v1"
         and report["status"] == "PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE"
         and report["actual_torch_executed"] is True and report["native_executed"] is False
         and report["complete_private_reference_custody"] is False
         and report["original_private_collector_executed"] is False,
         "actual fresh finite reference with honest custody scope")
    need(report["cases"] == 30 and report["supported_inputs"] == 26
         and report["domain_observations"] == 4 and report["immutable_installed_members"] == 12567
         and report["immutable_wheel_members_verified_before_and_after"] is True,
         "complete fresh reference denominator and immutable Torch bytes")
    need(report["runtime"]["torch_version"] == "2.15.0+cpu"
         and report["runtime"]["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["runtime"]["cpu_capability"] == "AVX2", "fixed actual CPU reference identity")
    need(report["producer"] == identity(inputs.read(HERE / "reference.py")), "whole current fresh producer")
    need(report["helper"] == identity(inputs.read(ROOT / "tests/rankn_expand_v1/reference.py"))
         and report["helper"]["sha256"] == capture.HELPER_SHA, "whole original installed-member reader")
    anchor = inputs.json(ROOT / "compatibility/pytorch-official-wheel-members.json")
    need(report["anchor"] == identity(inputs.read(ROOT / "compatibility/pytorch-official-wheel-members.json"))
         and report["anchor"]["sha256"] == original_reader.ANCHOR_SHA,
         "fixed complete official wheel member anchor")
    need(report["wheel_before"] == dict(bytes=209530490, sha256=original_reader.WHEEL_SHA),
         "exact official wheel observed in the actual reference process")
    for name, (size, digest) in original_reader.SOURCES.items():
        pin = dict(bytes=size, sha256=digest)
        need(report["frozen_sources"][name] == pin, "whole frozen producer: " + name)
        inputs.read(root / "producer" / name, pin)
    for name, pin in report["artifacts"].items():
        inputs.read(root / name, pin)
    before = inputs.json(root / "installed-before.json")
    need(before == inputs.json(root / "installed-after.json") and len(before["members"]) == 12567,
         "complete immutable installed member inventories agree")
    rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
    expected = {name: {key: row[key] for key in ("bytes", "sha256")}
                for name, row in anchor["members"].items() if row["kind"] == "file" and name != rewritten}
    need(before["members"] == expected, "every installed immutable member matches the official wheel")
    receipt = inputs.json(root / "capture-process.json")
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["argv"] == report["runtime"]["argv"], "actual fresh child process through EOF")
    for name in ("stdout", "stderr"):
        need(identity(inputs.read(root / ("capture." + name))) == receipt[name], "whole actual capture " + name)
    raw = inputs.read(root / "reference/observations.jsonl")
    observer = inputs.json(root / "reference/observer-report.json")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == len(observer["rows"]) == len(historical) == 30, "all fresh actual30 rows")
    rows = []
    for line, ledger, old in zip(lines, observer["rows"], historical):
        row = json.loads(line)
        need(line.endswith(b"\n") and identity(line) == {key: ledger[key] for key in ("bytes", "sha256")},
             "entire fresh observation and independent ledger")
        need(row["case_id"] == ledger["case_id"] == old["case_id"] and row["status"] == "ok",
             "complete actual successful frozen input")
        need(capture.normalize(row) == capture.normalize(old),
             (row["case_id"], "all historical/fresh fields and alias classes agree"))
        need([x["label"] for x in row["timeline"]] == original_reader.checkpoint_labels(row["recipe"]),
             "complete frozen checkpoint order")
        for checkpoint in row["timeline"]:
            need(set(checkpoint["snapshots"]) == set(checkpoint["identities"]), "complete identity role census")
            for snapshot in checkpoint["snapshots"].values():
                original_reader.validate_snapshot(snapshot)
            need(len(checkpoint["relations"]) == len(list(itertools.combinations(checkpoint["snapshots"], 2))),
                 "all observed alias pairs")
            for pair, relation in checkpoint["relations"].items():
                left, right = pair.split("--")
                a, b = checkpoint["identities"][left], checkpoint["identities"][right]
                need(relation == dict(same_tensor=a["python_id"] == b["python_id"],
                     same_storage=a["storage_impl"] == b["storage_impl"],
                     left_version=checkpoint["snapshots"][left]["version"],
                     right_version=checkpoint["snapshots"][right]["version"]), "actual alias identity relations")
        rows.append(row)
    return rows, dict(report=identity(inputs.read(root / "report.json")), observations=identity(raw),
                      actual_counts=report["actual_counts"], actual_torch_executed=True,
                      immutable_wheel_members_verified_before_and_after=True,
                      complete_private_reference_custody=False, historical_observed_fields_equal=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha", required=True)
    parser.add_argument("--expected-native-sha", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated native coordinator")
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    resource.setrlimit(resource.RLIMIT_CPU, (900, 900))
    package = ROOT / "tools/ci/typed_view_chain218_2077_add_v1"
    manifest_path = package / "source-manifest.json"
    raw = manifest_path.read_bytes()
    need(base.sha(raw) == base.SOURCE_MANIFEST_SHA, "entire unchanged qualification source manifest")
    for name, pin in json.loads(raw)["files"].items():
        need(identity((package / name).read_bytes()) == {k: pin[k] for k in ("bytes", "sha256")},
             "whole original qualification source: " + name)
    sys.path.insert(0, str(package / "native"))
    reader = base.load(package / "native/reader_support.py", "reader_support")
    inputs = reader.Inputs()
    inputs.read(BASE_PATH, dict(bytes=BASE_PATH.stat().st_size, sha256=BASE_SHA))
    inputs.read(HERE / "run.py")
    admit = base.load(package / "native/admit.py", "admit")
    manifest = admit.source_tree(inputs, manifest_path)
    fixture_root = ROOT / "tests/unified_autograd_recorded_v1/recorded_reference"
    fixture = base.bind_fixture(inputs, fixture_root)
    binary = args.binary.resolve(strict=True)
    binding = base.bind_build(inputs, binary, args.expected_source_sha, args.expected_native_sha)
    core = base.load(package / "native/native_core.py", "native_core")
    controls = base.load(package / "native/native_controls.py", "native_controls")
    qualify = base.load(package / "native/qualify.py", "qualify")
    refs = base.load(package / "native/reference_records.py", "reference_records")
    historical, plan, recorded = base.reference_rows(inputs, fixture_root, package, refs)
    fresh, reference = fresh_rows(inputs, args.reference.resolve(strict=True), historical, refs)
    by_id = {row["case_id"]: row for row in fresh}
    selected = qualify.expected_cases(plan, controls)
    need(len(selected) == 44, "whole unchanged original native44 population")
    parts = core.framework()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.unified-autograd.fresh30-native44.v1", status="RUNNING",
                  binding=binding, reference=reference, historical_fixture=fixture,
                  recorded_comparison=recorded, qualification_sources=manifest["files"], cases=[],
                  actual_torch_comparison=True, torch_launched_by_this_coordinator=False,
                  original_private_reference_qualification_replayed=False,
                  general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    current = None
    try:
        for row, kind in selected:
            current = dict(case_id=row["case_id"], kind=kind)
            case, value = qualify.execute_case(core, controls, parts, binary,
                output / row["case_id"], row, kind, by_id.get(row["case_id"]))
            dump(case.run.path / "case-report.json", value)
            report["cases"].append(dict(case_id=row["case_id"], kind=kind, result=value))
            print(json.dumps(dict(case_id=row["case_id"], kind=kind, status=value["status"]), sort_keys=True), flush=True)
        report.update(status="PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30", children=44,
                      supported_lifetimes=26, native_domain_refusal_children=4, native_control_children=14,
                      frames=sum(r["result"]["frames"] for r in report["cases"]),
                      owners=sum(r["result"]["owners"] for r in report["cases"]),
                      snapshots=sum(len(r["result"]["snapshots"]) for r in report["cases"]),
                      complete_inputs=inputs.recheck())
    except BaseException as error:
        report.update(status="FAIL_FRESH30_NATIVE44", current=current, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "children", "frames", "owners", "snapshots")}, sort_keys=True))


if __name__ == "__main__":
    main()
