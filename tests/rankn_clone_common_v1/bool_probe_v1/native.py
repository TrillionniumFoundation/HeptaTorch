#!/usr/bin/env python3
"""Run the actual HIA arithmetic image and check all physical Torch snapshots."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


s = module(REPO / "tests/rankn_index_views/support.py", "compare_native_transport")
fixtures = module(HERE / "cases.py", "compare_fixed_inputs")


def reference_rows(path):
    manifest_path = HERE / "reference-manifest.json"
    manifest = json.loads(manifest_path.read_text())
    s.need(manifest["schema"] == "heptatorch.rankn-clone-common-bool-probe.reference-manifest.v1",
           "explicit fixed half-reference manifest")
    s.need(set(manifest["files"]) == {"report.json", "observations.jsonl.gz", "copied-environment-manifest.json",
           "private-installation-before.json", "private-installation-after.json"}, "complete reference file inventory")
    for filename, identity in manifest["files"].items():
        raw_file = (path / filename).read_bytes()
        s.need(len(raw_file) == identity["bytes"] and s.sha(raw_file) == identity["sha256"],
               "exact fixed Torch reference file: " + filename)
    report = json.loads((path / "report.json").read_text())
    raw = (path / "observations.jsonl.gz").read_bytes()
    samples = fixtures.cases()
    s.need(report["status"] == "PASS_PINNED_TORCH_RANKN_CLONE_COMMON_BOOL_PROBE" and report["cases"] == len(samples)
           and report["population_sha256"] == fixtures.digest(samples)
           and report["observations"]["sha256"] == s.sha(raw), "complete reference population and bytes")
    identity_path = REPO / "tests/rankn_f64_binary_v1/reference_identity.py"
    s.need(s.sha(identity_path.read_bytes()) == "9ea483e3cc88981aecce3d81c148932b766383308ee8d6c77284e753823a9949",
           "unchanged original wheel and loaded-member identity predicates")
    pin = module(identity_path, "half_reference_custody_reader")
    s.need(report["schema"] == "heptatorch.rankn-clone-common-bool-probe.reference.v1"
           and report["calls"] == len(samples) and report["native_executed"] is False
           and report["full_pytorch_rewrite_complete"] is False
           and report["population_sha256"] == manifest["population_sha256"]
           and report["coverage"] == fixtures.coverage(samples), "whole declared half reference scope")
    s.need(report["torch_version"] == pin.TORCH_VERSION and report["torch_git"] == pin.TORCH_GIT
           and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
           "fixed actual CPU Torch execution identity")
    wheel = report["wheel"]
    s.need(wheel["wheel"]["bytes"] == pin.WHEEL_BYTES and wheel["wheel"]["sha256"] == pin.WHEEL_SHA,
           "complete fixed official wheel")
    whole = report["environment_before"]
    s.need(whole == report["environment_after"] and report["complete_environment_unchanged"] is True
           and whole["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
           and whole["wheel_members"] == 12567 and whole["wheel_member_bytes"] == 751277549
           and whole["public_installation_not_reused"] is True
           and whole["all_regular_files"] is True and whole["all_single_link"] is True
           and whole["all_private_inodes_unique"] is True
           and whole["complete_wheel_member_bytes_and_modes_verified"] is True
           and whole["original_immutable_member_and_installed_mode_predicates_used"] is True
           and whole["original_custodian_sha256"] == "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
           "entire independently copied installation checked before and after actual calls")
    s.need(report["value_results"] == sum(v["numel"] for sample in samples for v in sample["expected"].values()), "complete actual clone value census")
    prefix = Path(whole["prefix"])
    inventory_path = REPO / "tests/rankn_half_arithmetic_v1/private_inventory.py"
    inventory_sha = "290d06277f4139a8da883596a1627ea4cc652517f3aba6978aa9dec431da0772"
    s.need(s.sha(inventory_path.read_bytes()) == report["private_inventory_verifier_sha256"] == inventory_sha,
           "fixed independent complete-set inventory reader")
    inventory = module(inventory_path, "half_private_inventory_readback")
    saved = {}
    s.need(set(report["private_inventory_files"]) == {"copied-environment-manifest.json",
           "private-installation-before.json", "private-installation-after.json"}, "all three complete custody files")
    for name, identity in report["private_inventory_files"].items():
        saved[name] = (path / name).read_bytes()
        s.need(s.sha(saved[name]) == identity["sha256"] and len(saved[name]) == identity["bytes"],
               "entire actual private inventory observation")
    before = inventory.document(saved["private-installation-before.json"])
    after = inventory.document(saved["private-installation-after.json"])
    s.need(before == after, "every original private file identity, byte hash and mode unchanged")
    inventory.validate(before, saved["copied-environment-manifest.json"], whole, REPO)
    inventory.validate(after, saved["copied-environment-manifest.json"], report["environment_after"], REPO)
    s.need(s.sha(saved["copied-environment-manifest.json"]) == report["copied_manifest"]["sha256"],
           "complete original copied source inventory retained")
    s.need(report["executable"] == str(prefix / "bin/python3.12")
           and report["private_interpreter_verified"] is True and report["interpreter_prefix"] == str(prefix)
           and report["torch_package_path"] == str(prefix / "lib/python3.12/site-packages/torch/__init__.py")
           and report["lock"]["path"] == str(prefix / "strict-oracle.lock")
           and report["lock"]["flock"] == "LOCK_EX|LOCK_NB"
           and report["lock"]["held_before_torch_import"] is True, "single actual private oracle lock")
    s.need(set(report["package"]) == set(wheel["members"]) == set(pin.MEMBERS), "complete loaded core member set")
    for member, (size, digest) in pin.MEMBERS.items():
        s.need(wheel["members"][member] == dict(bytes=size, sha256=digest)
               and report["package"][member]["bytes"] == size and report["package"][member]["sha256"] == digest
               and Path(report["package"][member]["path"]).is_relative_to(prefix),
               "actual loaded core member equals fixed wheel: " + member)
    expected_sources = {"tests/rankn_clone_common_v1/bool_probe_v1/reference.py", "tests/rankn_clone_common_v1/bool_probe_v1/cases.py",
        "tests/rankn_clone_common_v1/inputs.py", "tests/rankn_f64_binary_v1/reference_identity.py",
        "tests/rankn_float_copysign_v1/reference_environment.py", "tests/pinned_reference_custody.py",
        "tests/rankn_half_arithmetic_v1/private_inventory.py", "compatibility/pytorch-official-wheel-members.json"}
    s.need(set(report["sources"]) == expected_sources, "complete reference producer source inventory")
    for relative, identity in report["sources"].items():
        s.need(pin.file_identity(REPO / relative) == identity, "unchanged actual reference producer: " + relative)
    s.need(report["environment_verifier_sha256"] == "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
           == report["sources"]["tests/rankn_float_copysign_v1/reference_environment.py"]["sha256"],
           "frozen full-member environment verifier")
    s.need(report["copied_manifest"]["sha256"] == whole["copied_manifest_sha256"],
           "complete private installation copy provenance")
    rows = [json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
    s.need(len(rows) == len(samples), "one complete reference record per fixed case")
    for sample, reference in zip(samples, rows):
        s.need(reference["input"] == sample and reference["input_sha256"] == fixtures.digest(sample),
               "complete exact reference input recipe")
        s.need(reference["inputs"] == [fixtures.base.snapshot(sample["input"])]
               and reference["inputs_unchanged"] is True and reference["output_storages_distinct"] is True,
               "both entire actual inputs and independent output ownership")
        s.need(set(reference["outputs"]) == {str(a) for a in fixtures.ACTIONS}, "all four arithmetic references")
        for action in fixtures.ACTIONS:
            observed = reference["outputs"][str(action)]
            s.need(set(observed) == {"dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
                   "physical_hex", "logical_hex", "version", "is_view"}
                   and observed["version"] == observed["offset"] == 0 and observed["is_view"] is False
                   and observed["storage_bytes"] == observed["width"] * observed["numel"]
                   and len(bytes.fromhex(observed["physical_hex"])) == observed["storage_bytes"],
                   "all eleven physical output fields and fresh half ownership")
            s.need(all(reference["outputs"][str(action)][key] == value
                       for key, value in sample["expected"][str(action)].items()),
                   "independent shapes and dtypes agree with literal Torch observations")
    return samples, rows, report


def execute(run, sample, reference, number):
    label = sample["id"]
    commands = [s.create(run.wire, sample["input"]),
                (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))]
    records = run.call(commands, label=label + "/create")
    source = records[0]["value"]
    inputs = [source]
    memory = run.observer.Memory(run.owner(label + "/created")["bytes"])
    memory.population(inputs, inputs)
    s.observed_tensor(memory, source, reference["inputs"][0], records[1], records[2],
                      is_view=False, base_handle=0)
    witnesses = {h: run.observer.source_witness(memory, h) for h in inputs}
    storages = {memory.tensor(h)["storage"] for h in inputs}
    versions = {memory.tensor(h)["version_handle"] for h in inputs}
    outputs, snapshots = [], {}
    for action in fixtures.ACTIONS:
        records = run.call([(fixtures.OPCODES[sample["dtype"]], 1, action, source, 0, 0, 0, 0),
                            (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                           label=label + "/unary-" + str(action))
        handle = records[0]["value"]
        s.need(records[0]["payload"] == b"" and handle not in inputs + outputs, "fresh unary Tensor handle")
        after = run.observer.Memory(run.owner(label + "/computed-" + str(action))["bytes"])
        expected = reference["outputs"][str(action)]
        actual = s.observed_tensor(after, handle, expected, records[1], records[2], is_view=False, base_handle=0)
        s.need(actual["dtype"] == sample["dtype"] and actual["width"] == fixtures.base.DTYPES[sample["dtype"]][0] and actual["offset"] == actual["version"] == 0
               and actual["storage_bytes"] == actual["width"] * actual["numel"] and not actual["requires_grad"],
               "fresh original-dtype storage, zero offset and no autograd state")
        s.need(actual["storage"] not in storages and actual["version_handle"] not in versions,
               "independent output Storage and Version")
        for old in inputs + outputs:
            s.need(run.observer.source_witness(after, old) == run.observer.source_witness(memory, old),
                   "all complete live input and previous output regions unchanged")
        storages.add(actual["storage"])
        versions.add(actual["version_handle"])
        outputs.append(handle)
        snapshots[str(action)] = {key: actual[key] for key in ("shape", "strides", "numel", "physical_hex", "logical_hex")}
        after.population(inputs + outputs, inputs + outputs)
        memory = after
    s.need(all(run.observer.source_witness(memory, handle) == witnesses[handle] for handle in inputs),
           "entire input witness unchanged after the clone operations")
    run.call([(147, 1, 5, handle) for handle in inputs], label=label + "/release-inputs")
    memory = run.observer.Memory(run.owner(label + "/inputs-released")["bytes"])
    memory.population(outputs, outputs)
    records = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                       label=label + "/outputs-survive")
    after = run.observer.Memory(run.owner(label + "/surviving-outputs")["bytes"])
    s.need(after.raw == memory.raw, "complete Owner bytes unchanged by successful public queries")
    for index, (action, handle) in enumerate(zip(fixtures.ACTIONS, outputs)):
        s.observed_tensor(after, handle, reference["outputs"][str(action)], records[2 * index], records[2 * index + 1],
                          is_view=False, base_handle=0)
    run.call([(147, 1, 5, handle) for handle in outputs], label=label + "/release-outputs")
    final = run.observer.Memory(run.owner(label + "/reclaimed")["bytes"])
    final.population([], [])
    return dict(index=number, id=label, input_sha256=fixtures.digest(sample), inputs=inputs, outputs=outputs,
                observations=snapshots, unary_calls=len(fixtures.ACTIONS), inputs_unchanged=True, outputs_survive_inputs=True,
                all_owners_reclaimed=True, end_frame=run.session.frames, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    binder = module(HERE / "check_build.py", "unary_actual_cold_build")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "unary_wire")
    observer = s.load("tests/rankn_views/observer.py", "unary_physical_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "unary_whole_owner_store")
    samples, references, reference = reference_rows(args.reference.resolve())
    s.need(args.limit is None or 1 <= args.limit <= len(samples), "valid optional finite smoke limit")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    inventory = set(s.PINS) | {"tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"}
    inventory |= {str(path.relative_to(REPO)) for path in HERE.glob("*.py")}
    inventory |= {str(fixtures.BASE_PATH.relative_to(REPO)), "tests/rankn_f64_binary_v1/reference_identity.py",
                  "tests/rankn_f64_binary_v1/reference.py", "tests/rankn_f64_binary_v1/native_replay.py",
                  "tests/rankn_f64_division_v1/controls_replay.py",
                  "tests/rankn_float_copysign_v1/reference_environment.py"}
    inventory |= {"tests/rankn_clone_common_v1/bool_probe_v1/reference-manifest.json", "tests/rankn_half_arithmetic_v1/private_inventory.py", "compatibility/pytorch-official-wheel-members.json", "tests/pinned_reference_custody.py"}
    inventory |= {"tools/current_runtime/rankn_clone_common_v1/check_build.py", "tools/current_runtime/rankn_clone_common_v1/profile.json"}
    for relative in sorted(inventory):
        raw = (REPO / relative).read_bytes()
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, reference_path=str(args.reference.resolve()),
        reference_sha256=s.sha((args.reference / "observations.jsonl.gz").read_bytes()), sources=sources,
        population_sha256=fixtures.digest(samples), batch_cases=16, limit=args.limit))
    cas = storage.Writer(args.output / "owner-cas")
    active, completed, sessions = None, 0, []
    started = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for number, (sample, reference_row) in enumerate(zip(samples, references)):
                if args.limit is not None and completed >= args.limit:
                    break
                if active is None:
                    active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                result = execute(active, sample, reference_row, number)
                result["session"] = active.path.name
                stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                stream.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name))
                    active = None
                    print(json.dumps(dict(stage="native-clone-common", cases=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        s.need(completed == (len(samples) if args.limit is None else args.limit), "every selected original case")
        frames, owners = sum(x["frames"] for x in sessions), sum(x["owner_observations"] for x in sessions)
        s.need(frames == (4 + len(fixtures.ACTIONS)) * completed + len(sessions) and owners == (4 + len(fixtures.ACTIONS)) * completed, "entire frame and Owner census")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "complete unchanged cold build")
        s.need(all(s.sha((REPO / path).read_bytes()) == digest for path, digest in sources.items()), "producer unchanged")
        report = dict(schema="heptatorch.rankn-clone-common-bool-probe.native.v1",
            status="PASS_NATIVE_RANKN_CLONE_COMMON_BOOL_PROBE" if args.limit is None else "PASS_NATIVE_RANKN_CLONE_COMMON_BOOL_PROBE_SMOKE",
            cases=completed, calls=len(fixtures.ACTIONS) * completed, frames=frames, owner_observations=owners, sessions=sessions,
            value_results=sum(sample["expected"]["1"]["numel"] for sample in samples[:completed]),
            coverage=fixtures.coverage(samples) if args.limit is None else None,
            build=bound, owner_cas=cas.report(), complete_fixed_population=args.limit is None,
            actual_torch_comparison=True, native_executed=True, torch_executed=False,
            full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic() - started)
        s.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "frames", "owner_observations")}), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(cases_completed=completed, traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
