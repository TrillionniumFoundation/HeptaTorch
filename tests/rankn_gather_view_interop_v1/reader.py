"""Pure full-observation reader for the actual genuine-view Torch reference."""
import argparse
import collections
import gzip
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gather_view_reference_reader_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
fixtures = c.load_path(HERE / "cases.py", "gather_view_reader_cases")


def rows(path):
    with gzip.open(path / "observations.jsonl.gz", "rt") as stream:
        for line in stream:
            yield json.loads(line)


def verify_case(sample, actual):
    c.need(actual["id"] == sample["id"] and actual["input_sha256"] == fixtures.digest(sample)
           and actual["actual_gather_calls"] == 4 and actual["actual_fill_calls"] == 6
           and actual["actual_view_calls"] == sum(e["op"] == "view" for e in sample["events"])
           and actual["complete_lifetime"] and actual["shared_input_root"] is sample["shared_root"],
           "whole declared actual case")
    expected = fixtures.stages(sample)
    c.need(len(actual["phases"]) == len(expected), "every event observed once")
    identities, previous_callbacks, previous, outputs = {}, [], None, []
    snapshot_count = 0
    for stage, phase in zip(expected, actual["phases"]):
        c.need(phase["name"] == stage["name"] and phase["public"] == stage["public"]
               and phase["owned"] == stage["owned"] and set(phase["tensors"]) == set(stage["owned"])
               and phase["weak_alive"] == stage["weak_alive"], "complete actual phase and weak lifetime census")
        callbacks = phase["collected_callbacks"]
        c.need(callbacks[:len(previous_callbacks)] == previous_callbacks and
               collections.Counter(callbacks) == collections.Counter(k for k, v in stage["weak_alive"].items() if not v),
               "one actual destructor callback per dead object and monotonic history")
        previous_callbacks = callbacks
        for name in stage["owned"]:
            record = phase["tensors"][name]
            wanted, meta = stage["snapshots"][name], stage["metadata"][name]
            c.need(set(record["snapshot"]) == set(fixtures.SNAPSHOT_KEYS) and record["snapshot"] == wanted,
                   (sample["id"], stage["name"], name, "literal actual 11-field snapshot"))
            snapshot_count += 1
            identity = record["identity"]
            c.need(identity["version"] == wanted["version"] and identity["dtype"] == wanted["dtype"]
                   and identity["is_view"] is wanted["is_view"] and identity["device"] == "cpu"
                   and identity["layout"] == "torch.strided" and identity["is_leaf"] is True
                   and identity["requires_grad"] is False and identity["grad_fn"] is None
                   and identity["is_conj"] is False and identity["is_neg"] is False,
                   "actual noAD identity and current shared Version")
            for key in ("tensor_impl", "python_object_id", "storage_impl"):
                c.need(type(identity[key]) is int and identity[key] > 0, "observed actual implementation identity")
            if name not in identities:
                identities[name] = identity
            for key in identity:
                if key != "version":
                    c.need(identity[key] == identities[name][key], "stable actual Tensor/Storage identity")
            root = meta["root"]
            if root is None:
                c.need(record["base_identity"] is None and record["base_snapshot"] is None
                       and record["base_is_original_object"] is False, "actual nonview has no base")
            else:
                c.need(record["base_is_original_object"] is True
                       and record["base_identity"] == phase["tensors"][root]["identity"]
                       and record["base_snapshot"] == stage["snapshots"][root],
                       "actual flattened real-root identity and all bytes/metadata")
            group_identity = phase["tensors"][meta["group"]]["identity"] if meta["group"] in stage["owned"] else identities[meta["group"]]
            c.need(identity["storage_impl"] == group_identity["storage_impl"]
                   and identity["storage_data_ptr"] == group_identity["storage_data_ptr"], "actual aliases share original complete Storage")
        c.need(len({phase["tensors"][name]["identity"]["tensor_impl"] for name in stage["owned"]}) == len(stage["owned"]),
               "distinct simultaneously live Tensor identities")
        groups = {stage["metadata"][name]["group"] for name in stage["owned"]}
        c.need(len({identities[group]["storage_impl"] for group in groups}) == len(groups),
               "different live data groups have independent Storage")
        event = stage["event"]
        if event["op"] == "fill":
            name = event["name"]
            c.need(phase["mutation"] == dict(target=name, scalar_word=event["word"], returned_self=True,
                   before=previous["tensors"][name]["identity"], after=phase["tensors"][name]["identity"]),
                   "actual fill self-return and full before/after identity receipt")
        else:
            c.need(phase["mutation"] is None, "no invented mutation")
        if event["op"] == "gather":
            outputs.append(dict(id=sample["id"], name=event["name"], snapshot=phase["tensors"][event["name"]]["snapshot"]))
        previous = phase
    c.need(not any(actual["phases"][-1]["weak_alive"].values()), "complete actual input/output reclamation")
    return dict(snapshots=snapshot_count, outputs=outputs)


def verify(path):
    path = Path(path)
    report = json.loads(c.read(path / "report.json"))
    inputs = json.loads(c.read(path / "inputs.json"))
    process = json.loads(c.read(path.parent / "process.json"))
    c.need(report["status"] == "PASS_GENUINE_VIEW_GATHER_FIXED_TORCH"
           and report["schema"] == "heptatorch.gather-view-reference.v1"
           and report["complete_fixed_population"] is True and report["full_input_output_lifetime_observed"] is True
           and report["native_executed"] is False and report["torch_executed"] is True
           and report["sharing_only_no_autograd"] is True and report["full_pytorch_rewrite_complete"] is False,
           "finite actual reference claims")
    c.verify_retained(path / "producer", report["source_files"])
    c.need(inputs["sources"] == process["sources"] == report["source_files"], "same entire executed collector inventory")
    argv = [str(c.PYTHON), "-I", "-B", str(HERE / "reference.py"), "--output", str(path)]
    c.need(process["argv"] == argv and process["cwd"] == str(c.ROOT)
           and process["pid"] == report["process_id"] > 0 and process["exit_code"] == 0
           and process["stdin"] == "DEVNULL" and process["stdout_eof"] is process["stderr_eof"] is True
           and process["start_unix_ns"] < process["end_unix_ns"]
           and report["argv"] == inputs["argv"] == argv[3:]
           and report["executable"] == inputs["executable"] == argv[0], "actual interpreter argv/PID/exit/EOF")
    for name in ("stdout", "stderr"):
        c.need(c.file_identity(path.parent / ("process." + name)) == process[name], "whole actual process stream")
    c.need(process["stderr"]["bytes"] == 0, "reference child has no diagnostics")
    lines = [json.loads(line) for line in c.read(path.parent / "process.stdout").splitlines()]
    expected_lines = [dict(stage="actual-Torch-view-gather", cases=n) for n in range(32, 1313, 32)]
    expected_lines.append(dict(status=report["status"], cases=1312, gather_calls=5248, fill_calls=7872,
                               observations_sha256=report["observations"]["sha256"]))
    c.need(lines == expected_lines, "every complete actual reference progress/terminal line")
    c.need(report["torch_version"] == "2.15.0+cpu" and
           report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["threads"] == report["interop_threads"] == 1 and report["cpu_capability"] == "AVX2",
           "fixed actual CPU reference execution")
    c.need(inputs["lock"] == report["lock"] and report["lock"]["path"] == str(c.LOCK)
           and report["lock"]["flock"] == "LOCK_EX|LOCK_NB" and report["lock"]["held_before_torch_import"] is True
           and report["lock"]["device"] > 0 and report["lock"]["inode"] > 0
           and inputs["copied_manifest"] == c.file_identity(c.COPY_MANIFEST),
           "actual private installation custody and same lock receipt")
    before = json.loads(c.read(path / "environment-before.json"))
    after = json.loads(c.read(path / "environment-after.json"))
    c.need(before == after and before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
           and before["prefix"] == str(c.PREFIX) and before["python"] == str(c.PYTHON)
           and before["wheel_member_inventory_sha256"] == c.IMMUTABLE_SHA
           and before["copied_manifest_sha256"] == c.COPY_MANIFEST_SHA
           and before["wheel_members"] == 12567 and before["wheel_member_bytes"] == 751277549
           and before["copied_dependency_and_python_files"] == 8399 and before["installation_files"] == 20967
           and before["public_installation_not_reused"] is True and before["all_regular_files"] is True
           and before["all_single_link"] is True and before["all_private_inodes_unique"] is True
           and before["complete_wheel_member_bytes_and_modes_verified"] is True
           and before["original_immutable_member_and_installed_mode_predicates_used"] is True,
           "whole fixed installation verified before and after actual calls")
    for field, filename in (("environment_before", "environment-before.json"), ("environment_after", "environment-after.json"),
                            ("maps_before", "maps-before.txt"), ("maps_after", "maps-after.txt"),
                            ("observations", "observations.jsonl.gz")):
        c.need(report[field] == c.file_identity(path / filename), ("entire retained reference input", filename))
    for filename in ("maps-before.txt", "maps-after.txt"):
        c.need(str(c.PREFIX / "lib/python3.12/site-packages/torch/lib/libtorch_cpu.so").encode() in c.read(path / filename),
               "actual mapped fixed Torch native library")
    samples = fixtures.population()
    expected_census = fixtures.census(samples)
    c.need(report["census"] == expected_census and report["cases"] == 1312 and report["gather_calls"] == 5248
           and report["fill_calls"] == 7872, "entire finite expected population")
    count = snapshots = 0
    outputs = []
    for sample, actual in itertools.zip_longest(samples, rows(path)):
        c.need(sample is not None and actual is not None, "complete observations exactly once")
        result = verify_case(sample, actual)
        outputs.extend(result["outputs"]); snapshots += result["snapshots"]; count += 1
    c.need(count == 1312 and len(outputs) == 5248, "all observed cases and gather calls")
    return dict(status="PASS_GENUINE_VIEW_GATHER_ACTUAL_REFERENCE_REPLAY", cases=count, gather_calls=5248, fill_calls=7872,
                snapshots=snapshots, snapshot_field_checks=snapshots * 11, census=expected_census,
                output_population_sha256=fixtures.digest(outputs), observations=c.file_identity(path / "observations.jsonl.gz"),
                report=c.file_identity(path / "report.json"), process=c.file_identity(path.parent / "process.json"),
                native_executed=False, torch_executed=False, original_reference_executed_torch=True,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.reference)
    c.save(args.output, result)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
