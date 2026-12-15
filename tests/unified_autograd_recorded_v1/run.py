#!/usr/bin/env python3
"""Run all original2077 native cases against a new, separately bound native ELF.

Original qualification sources and numerical/Owner predicates are unchanged.
Historical real-Torch records are fixed inputs; this is not a new Torch run or
the original2077 artifact-admission result.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import re
import resource
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
FIXTURE_LOCK_SHA = "7f80169a01741df61150139f66b557e82a42e86796e036e37f896209550d180a"

SOURCE_MANIFEST_SHA = "93cb78902995a9bd15c3f67760cac8f310385b6f73c10bae7e268bd10d299e64"
REFERENCE_PINS = {
    "report.json": (4868, "56967ff2850d9681a78c0465e5d599f0884639505badcb9870e541943a848bd5"),
    "reference/report.json": (1746, "f6304560c661de27a19ca1dd2b211f05363111bb2bebd7ab967a6a162cc7c709"),
    "reference/observer-report.json": (10506, "521208e9d2120e5ae174264397b914c4776aba0a7d72136b69fe0aae9c9e3002"),
    "reference/observations.jsonl": (1352589, "4779d441a1e21d23f2a27d3641814262f525d2fd7a710386406f2a250b561a09"),
}
COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def bind_fixture(inputs, root):
    raw = inputs.read(HERE / "fixture-lock.json")
    need(sha(raw) == FIXTURE_LOCK_SHA, "entire fixed recorded fixture lock")
    lock = json.loads(raw)
    files = lock["files"]
    need(lock["file_count"] == len(files) == 23
         and lock["total_bytes"] == sum(pin["bytes"] for pin in files.values()),
         "complete historical fixture denominator")
    found = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    need(found == set(files), "complete historical fixture file census")
    for name, pin in files.items():
        body = inputs.read(root / name, pin)
        git_blob = hashlib.sha1(b"blob " + str(len(body)).encode("ascii") + b"\0" + body).hexdigest()
        need(git_blob == pin["git_blob_sha1"], "historical fixture Git blob: " + name)
    return dict(lock=identity(raw), file_count=len(files), total_bytes=lock["total_bytes"],
                historical_reference=lock["historical_reference"],
                qualification_source=lock["qualification_source"])


def bind_build(inputs, binary, source_sha, binary_sha):
    root = binary.parent
    elf = inputs.read(binary)
    need(sha(elf) == binary_sha and elf.startswith(b"\x7fELF"), "whole actual new ELF identity")
    source = inputs.read(root / "runtime.hepta")
    need(sha(source) == source_sha, "whole actual new source identity")
    functions = len(re.findall(rb"^fn ", source, re.M))
    report = inputs.json(root / "build.json")
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["source_sha256"] == source_sha
         and report["native_sha256"] == binary_sha and report["native_bytes"] == len(elf)
         and report["functions"] == functions and report["complete_core_bodies_matched"] == functions
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True,
         "actual fresh build report, without ancestor identity substitution")
    need(report["compiler_sha256"] == COMPILER_SHA and report["linker_sha256"] == LINKER_SHA,
         "fixed native compiler and linker")
    need(sha(inputs.read(root / "toolchain/stack-module-compiler")) == COMPILER_SHA
         and sha(inputs.read(root / "toolchain/stack-linker-session")) == LINKER_SHA,
         "actual tool bodies")
    need(sha(inputs.read(root / "manifest.json")) == report["manifest_sha256"], "whole build manifest")
    for path, pin in report["inputs"].items():
        inputs.read(Path(path), pin)
    units = report["units"]
    processes = report["processes"]
    need(len(units) == report["units_planned"] and len(processes) == len(units) + 1
         and all(p["exit_code"] == 0 and p["started"] and p["stdout_EOF"] and p["stderr_EOF"] for p in processes),
         "all actual compile/link processes")
    for unit, process in zip(units, processes):
        name = unit["name"]
        body = inputs.read(root / (name + ".hepta"))
        obj = inputs.read(root / (name + ".o"))
        err = inputs.read(root / (name + ".stderr"))
        need(unit["compiler_exit"] == 0 and sha(body) == unit["source_sha256"] == process["input_sha256"]
             and len(body) == process["input_bytes"] and sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"]
             and len(err) == unit["compiler_stderr_bytes"] == process["stderr_bytes"]
             and sha(err) == process["stderr_sha256"], "whole source/object/stderr triple: " + name)
    request = inputs.read(root / "link.request.bin")
    err = inputs.read(root / "link.stderr")
    process = processes[-1]
    need(len(request) == process["input_bytes"] and sha(request) == process["input_sha256"]
         and len(elf) == process["stdout_bytes"] and sha(elf) == process["stdout_sha256"]
         and len(err) == process["stderr_bytes"] and sha(err) == process["stderr_sha256"], "whole link request and streams")
    return dict(source=identity(source), native=identity(elf), functions=functions,
                units=len(units), compiler_linker_processes=len(processes),
                old2077_artifact_admission_executed=False, new_complete_build_binding=True)


def reference_rows(inputs, root, package, original_reader):
    raw = {name: inputs.read(root / name, dict(bytes=pin[0], sha256=pin[1])) for name, pin in REFERENCE_PINS.items()}
    custody = json.loads(raw["report.json"])
    report = json.loads(raw["reference/report.json"])
    observer = json.loads(raw["reference/observer-report.json"])
    need(custody["reference"] == report and custody["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
         and report["status"] == "PASS_REFERENCE_CAPTURE_COMPLETE30" and report["torch_version"] == "2.15.0+cpu",
         "fixed historical real-Torch capture identities")
    need(report["observations"] == identity(raw["reference/observations.jsonl"])
         and report["observer_report"] == identity(raw["reference/observer-report.json"]), "whole original capture ledger")
    source_inventory = {}
    for name, (size, digest) in original_reader.SOURCES.items():
        expected = dict(bytes=size, sha256=digest)
        here = inputs.read(package / "reference" / name, expected)
        staged = inputs.read(root / "producer" / name, expected)
        need(here == staged, "complete actually staged frozen reference producer")
        source_inventory[name] = identity(staged)
    need(source_inventory == report["source_inventory"] == custody["source_files"], "entire producer census")
    for label in original_reader.STAGES:
        receipt, streams = original_reader.process(root, label, inputs)
        need(receipt["exit_code"] == 0, "clean original capture process")
    plan = inputs.json(package / "reference/fixed-inputs.json")
    lines = raw["reference/observations.jsonl"].splitlines(keepends=True)
    need(len(lines) == len(observer["rows"]) == len(plan["cases"]) == 30, "all thirty historical records")
    rows = []
    counts = dict(cases=30, lifetimes=30, supported_inputs=26, domain_observations=4,
                  success=0, errors=0, checkpoints=0, snapshots=0, fields=0, successful_backward_calls=0)
    for line, ledger, recipe in zip(lines, observer["rows"], plan["cases"]):
        row = json.loads(line)
        need(line.endswith(b"\n") and identity(line) == {k: ledger[k] for k in ("bytes", "sha256")},
             "entire original line matched to observer ledger")
        need(row["recipe"] == recipe and row["case_id"] == recipe["case_id"] == ledger["case_id"]
             and row["domain"] == recipe["domain"] == ledger["domain"]
             and row["status"] == ledger["status"] == "ok" and row["candidate_executed"] is False
             and row["no_model_expectation_used"] is True and row["automatic_backward"] is True,
             "original observed outcome and complete unchanged recipe")
        timeline = row["timeline"]
        need([item["label"] for item in timeline] == original_reader.checkpoint_labels(recipe),
             "all historical checkpoints in order")
        snapshots = 0
        for item in timeline:
            need(set(item["snapshots"]) == set(item["identities"]), "actual snapshot and identity role census")
            for snapshot in item["snapshots"].values():
                original_reader.validate_snapshot(snapshot)
            for pair, value in item["relations"].items():
                a, b = pair.split("--")
                ia, ib = item["identities"][a], item["identities"][b]
                need(value == dict(same_tensor=ia["python_id"] == ib["python_id"],
                                   same_storage=ia["storage_impl"] == ib["storage_impl"],
                                   left_version=item["snapshots"][a]["version"],
                                   right_version=item["snapshots"][b]["version"]), "actual alias and Version relations")
            need(len(item["relations"]) == len(item["snapshots"]) * (len(item["snapshots"]) - 1) // 2,
                 "all pairwise relationships")
            snapshots += len(item["snapshots"])
        need(snapshots == row["snapshots"] == ledger["snapshots"] and len(timeline) == ledger["checkpoints"],
             "every original seventeen-field snapshot")
        counts["success"] += 1
        counts["checkpoints"] += len(timeline)
        counts["snapshots"] += snapshots
        counts["successful_backward_calls"] += row["successful_backward_calls"]
        rows.append(row)
    counts["fields"] = 17 * counts["snapshots"]
    need(counts == report["counts"], "entire original reference population and field denominator")
    return rows, plan, dict(capture=identity(raw["reference/observations.jsonl"]), counts=counts,
                           reference_kind="fixed historical actual Torch observations",
                           actual_torch_executed_now=False, current_private_installation_reverified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--qualification-source", type=Path,
                        default=REPOSITORY / "tools/ci/typed_view_chain218_2077_add_v1")
    parser.add_argument("--reference-root", type=Path, default=HERE / "recorded_reference")
    parser.add_argument("--expected-source-sha", required=True)
    parser.add_argument("--expected-native-sha", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated native coordinator")
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    resource.setrlimit(resource.RLIMIT_CPU, (900, 900))
    package = args.qualification_source.resolve(strict=True)
    manifest_path = package / "source-manifest.json"
    manifest_raw = manifest_path.read_bytes()
    need(sha(manifest_raw) == SOURCE_MANIFEST_SHA, "entire fixed historical qualification manifest")
    for name, pin in json.loads(manifest_raw)["files"].items():
        body = (package / name).read_bytes()
        need(identity(body) == {k: pin[k] for k in ("bytes", "sha256")}, "whole original source before import: " + name)
    sys.path.insert(0, str(package / "native"))
    reader = load(package / "native/reader_support.py", "reader_support")
    inputs = reader.Inputs()
    admit = load(package / "native/admit.py", "admit")
    manifest = admit.source_tree(inputs, manifest_path)
    fixture = bind_fixture(inputs, args.reference_root.resolve(strict=True))
    binding = bind_build(inputs, args.binary.resolve(strict=True), args.expected_source_sha, args.expected_native_sha)
    core = load(package / "native/native_core.py", "native_core")
    controls = load(package / "native/native_controls.py", "native_controls")
    qualify = load(package / "native/qualify.py", "qualify")
    refs = load(package / "native/reference_records.py", "reference_records")
    original, plan, reference = reference_rows(inputs, args.reference_root.resolve(strict=True), package, refs)
    selected = qualify.expected_cases(plan, controls)
    by_id = {row["case_id"]: row for row in original}
    need(len(selected) == 44 and sum(kind == "supported" for _, kind in selected) == 26, "unchanged44 actual child population")
    parts = core.framework()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.unified-autograd.chain2077-regression.v1", status="RUNNING",
                  binding=binding, reference=reference, fixture=fixture,
                  source_manifest=identity(inputs.read(manifest_path)),
                  qualification_sources=manifest["files"], cases=[], actual_torch_executed=False,
                  historical2077_artifact_admission_reused=False, general_autograd_qualified=False,
                  full_pytorch_rewrite_complete=False)
    current = None
    try:
        for row, kind in selected:
            current = dict(case_id=row["case_id"], kind=kind)
            case, value = qualify.execute_case(core, controls, parts, args.binary.resolve(strict=True),
                                              output / row["case_id"], row, kind, by_id.get(row["case_id"]))
            dump(case.run.path / "case-report.json", value)
            report["cases"].append(dict(case_id=row["case_id"], kind=kind, result=value))
            print(json.dumps(dict(case_id=row["case_id"], kind=kind, status=value["status"],
                                  frames=value["frames"], owners=value["owners"], child_exit=value["child_exit"]), sort_keys=True), flush=True)
        report.update(status="PASS_NEW_NATIVE_44_AGAINST_RECORDED_TORCH30", children=44, supported_lifetimes=26,
                      native_domain_refusal_children=4, native_control_children=14,
                      frames=sum(r["result"]["frames"] for r in report["cases"]),
                      owners=sum(r["result"]["owners"] for r in report["cases"]),
                      snapshots=sum(len(r["result"]["snapshots"]) for r in report["cases"]),
                      complete_inputs=inputs.recheck())
    except BaseException as error:
        report.update(status="FAIL_NEW_NATIVE_CHAIN2077", current=current, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "children", "supported_lifetimes", "frames", "owners", "snapshots")}, sort_keys=True))


if __name__ == "__main__":
    main()

