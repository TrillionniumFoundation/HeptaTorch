#!/usr/bin/env python3
"""Pure reader of actual root-flattened view chains; never imports Torch."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

# Filled only after an actual completed collector. Staging is not evidence.
OBSERVATIONS_SHA = "d6bedd3d4faf9421e67ea225f629ed80e02b57094cafd8faa7d1a8ae312d2544"
POPULATION_SHA = "ed1f7aa54217afd52f76c3e1ec2dcef18b3eeec81adcab1f8de9587cf47dbe60"
PRODUCERS = {'rankn_views/cases.py': '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1', 'rankn_views/reference.py': '4eee98a5af944408ecbfc31c866d908d8304c11c69bdc5307b8ba522fa42015e', 'rankn_views/reference_identity.py': 'df7c32d2fd12d515c479ae0d44988b96ea8385e9d5c6e12d20cb0ef6da75577a', 'rankn_views/collect_reference.py': 'b750fe0edc63a38d18266a9d45bdd605f8a2ba2e02d0fba95344acdb834c3947', 'rankn_tensor/cases.py': '9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432', 'rankn_views/chain_cases.py': 'f4f9511b8dca07f4b8e6a7cf136579ddc6bd162db8b6a449ff0a645a87ec4c7f', 'rankn_views/chain_reference.py': 'bb6b65d2494655d9094ee3f239a18d4bd70cb266651ba9a75b4efea229b5dea7', 'rankn_views/collect_chain_reference.py': '4f49036360561a06a1992ce8d506b96c6597c64b984a4f807625d33b06b398fb'}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load_reference(reference, sources=None):
    reference = Path(reference).resolve()
    sources = Path(sources).resolve() if sources else reference.parent / "tests"
    need(type(OBSERVATIONS_SHA) is str and len(OBSERVATIONS_SHA) == 64, "actual observation pin not yet admitted")
    for name, expected in PRODUCERS.items():
        need(sha(sources / name) == expected, "frozen producer differs: " + name)
    spec = importlib.util.spec_from_file_location("views_archive_identity", sources / "rankn_views/reference_identity.py")
    pin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pin)
    spec = importlib.util.spec_from_file_location("chain_frozen_cases", sources / "rankn_views/chain_cases.py")
    cases = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cases)
    frozen = cases.cases()
    need(len(frozen) == 208 and cases.digest(frozen) == POPULATION_SHA, "complete208 chain input population")
    report = json.loads((reference / "report.json").read_text())
    process = json.loads((reference / "process.json").read_text())
    need(report["status"] == "PASS_RANKN_VIEWS_CHAIN_PINNED_TORCH_REFERENCE", "reference status")
    need(report["cases"] == report["counts"]["complete_lifetimes"] == 208 and report["counts"]["view_calls"] == 1040 and report["counts"]["fill_calls"] == 208 and report["cases_sha256"] == POPULATION_SHA, "reference census pin")
    need(report["torch_version"] == pin.TORCH_VERSION and report["torch_git"] == pin.TORCH_GIT, "Torch version/git")
    need(report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1, "CPU configuration")
    need(report["native_executed"] is False, "unexpected native execution")
    need(report["lock"]["path"] == pin.LOCK_PATH and report["lock"]["flock"] == "LOCK_EX|LOCK_NB"
         and report["lock"]["held_before_torch_import"] is True, "shared oracle lock record")
    need(report["source_files_before"] == report["source_files_after"] == process["source_files_before"] == process["source_files_after"],
         "source identities differ between process and report")
    need(set(report["source_files_before"]) == set(PRODUCERS), "source member set")
    for name, expected in PRODUCERS.items():
        identity = report["source_files_before"][name]
        need(identity["sha256"] == expected and identity["bytes"] == (sources / name).stat().st_size, "reported producer hash/size")
    need(report["wheel_before"] == report["wheel_after"] and report["package_files_before"] == report["package_files_after"],
         "package or wheel changed")
    wheel = report["wheel_before"]
    need(wheel["wheel"]["sha256"] == pin.WHEEL_SHA and wheel["wheel"]["bytes"] == pin.WHEEL_BYTES, "wheel hash/size")
    need(set(wheel["members"]) == set(report["package_files_before"]) == set(pin.MEMBERS), "package member set")
    for name, (size, expected) in pin.MEMBERS.items():
        for identity in (wheel["members"][name], report["package_files_before"][name]):
            need(identity["bytes"] == size and identity["sha256"] == expected, "loaded member differs from wheel pin")
    for phase in ("before", "after"):
        need(report["package_files_" + phase]["torch/lib/libtorch_cpu.so"]["path"] in (reference / ("maps-" + phase + ".txt")).read_text(),
             "loaded package path missing from retained process maps")
    need(process["exit_code"] == 0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True, "reference child incomplete")
    need(process["child_process_id"] == report["process_id"], "child PID mismatch")
    need(process["command"][0] == report["executable"] and process["command"][1:3] == ["-I", "-B"], "isolated child command")
    need(process["command"][3] == report["source_files_before"]["rankn_views/chain_reference.py"]["path"], "executed reference source path")
    for name in ("stdout", "stderr"):
        path = reference / ("process." + name)
        need(path.stat().st_size == process[name + "_bytes"] and sha(path) == process[name + "_sha256"], "child stream differs")
    need(process["stderr_bytes"] == 0, "reference child stderr was not empty")
    need(json.loads((reference / "process.stdout").read_bytes().splitlines()[-1]) == report, "last actual stdout report differs")
    observations = reference / "observations.jsonl.gz"
    need(sha(observations) == report["observations"]["sha256"] == OBSERVATIONS_SHA, "frozen observations pin")
    need(observations.stat().st_size == report["observations"]["bytes"], "observation byte length")
    with gzip.open(observations, "rt") as stream:
        rows = [json.loads(line) for line in stream]
    need(len(rows) == len(frozen) == 208, "complete actual reference rows")
    for expected, row in zip(frozen, rows):
        validate_row(expected, row)
    audit = dict(status="PASS_RANKN_VIEW_CHAIN_FROZEN_REFERENCE_AUDIT", cases=208,
                 actual_view_calls=1040, actual_fill_calls=208, complete_lifetimes=208,
                 observations_sha256=OBSERVATIONS_SHA, report_sha256=sha(reference / "report.json"),
                 process_sha256=sha(reference / "process.json"), reader_sha256=sha(__file__),
                 producer_sha256=PRODUCERS, native_executed=False, torch_executed=False)
    return rows, audit


def validate_row(expected, row):
    need(row["case"] == expected and row["mutation_returned_self"] is True and row["final_root_version"] == 1,
         "exact input, requests and actual shared mutation")
    stages = row["stages"]
    names = ["root-created", "views-created", "shared-version-incremented",
             "root-and-transpose-python-parents-released", "new-view-after-parent-release",
             "all-intermediate-python-parents-released", "all-python-references-released"]
    inventories = [("root",), ("root", "transposed", "permuted", "identity", "descendant"),
                   ("root", "transposed", "permuted", "identity", "descendant"),
                   ("permuted", "identity", "descendant"), ("permuted", "identity", "descendant", "survivor"),
                   ("descendant", "survivor"), ()]
    need([stage["name"] for stage in stages] == names, "complete actual lifetime phase order")
    root = stages[0]["tensors"]["root"]
    need(root["snapshot"] == row["original_root_snapshot"] and root["identity"] == row["original_root_identity"],
         "original actual root snapshot and identity")
    recipe, identity = expected["input"], root["identity"]
    for key in ("shape", "strides", "offset", "width", "physical_hex"):
        need(root["snapshot"][key] == recipe[key], "actual root consumes original literal fixture")
    operations = row["operations"]
    need([value["request"] for value in operations] == expected["operations"], "all five actual view requests")
    for operation in operations:
        need(operation["parent_before"] == operation["parent_after"], "actual operation leaves its parent unchanged")
        need(operation["result"]["identity"]["is_view"] is True, "actual output was not detached or copied")
    seen = {"root": identity}
    for number, stage in enumerate(stages[:-1]):
        need(set(stage["tensors"]) == set(inventories[number]), "exact live Python Tensor names")
        version = int(number >= 2)
        root_snapshot = stages[2]["tensors"]["root"]["snapshot"] if version else root["snapshot"]
        for label, value in stage["tensors"].items():
            actual, snapshot = value["identity"], value["snapshot"]
            need(actual["dtype"] == snapshot["dtype"] == "torch." + recipe["dtype_name"]
                 and actual["device"] == "cpu" and actual["layout"] == "torch.strided"
                 and actual["requires_grad"] is False and actual["grad_fn"] is None
                 and actual["is_leaf"] is True and actual["is_conj"] is False and actual["is_neg"] is False,
                 "actual CPU noAD Tensor metadata")
            need(actual["version"] == version and all(actual[key] == identity[key] for key in
                 ("storage_impl", "storage_data_ptr", "tensor_data_ptr")), "one actual Storage and shared Version")
            need(snapshot["physical_hex"] == root_snapshot["physical_hex"]
                 and snapshot["offset"] == root_snapshot["offset"]
                 and snapshot["storage_bytes"] == root_snapshot["storage_bytes"], "complete shared physical bytes")
            if label in seen:
                need(all(actual[key] == seen[label][key] for key in ("tensor_impl", "python_object_id")),
                     "stable actual Tensor identity across stages")
            else:
                need(all(actual["tensor_impl"] != other["identity"]["tensor_impl"]
                         for other_name, other in stage["tensors"].items() if other_name != label),
                     "fresh Tensor identity among simultaneously live actual objects")
                seen[label] = actual
            if label == "root":
                need(actual["is_view"] is False and value["base_identity"] is None and value["base_snapshot"] is None
                     and snapshot == root_snapshot, "actual detached leaf fixture remains the original root")
            else:
                base = value["base_identity"]
                need(actual["is_view"] is True and base is not None and base["is_view"] is False
                     and base["tensor_impl"] == identity["tensor_impl"] and base["python_object_id"] == identity["python_object_id"]
                     and base["version"] == version and base["storage_impl"] == identity["storage_impl"]
                     and value["base_snapshot"] == root_snapshot and value["base_is_original_python_object"] is True,
                     "each actual view base is exactly the original retained root")
        need(stage["weak_alive"]["backing"] is True and stage["weak_alive"]["root"] is True,
             "Storage and flattened root remain retained")
        if number >= 3:
            need(stage["weak_alive"]["transposed"] is False, "intermediate transpose released")
        if number == 5:
            need(stage["weak_alive"]["permuted"] is stage["weak_alive"]["identity"] is False,
                 "intermediate permutes released")
    for index, operation in enumerate(operations):
        request = operation["request"]
        phase = stages[1 if index < 4 else 4]["tensors"]
        need(operation["result"] == phase[request["name"]]
             and operation["parent_before"] == phase[request["parent"]],
             "actual operation snapshots bind the later complete lifetime state")
    labels = ["backing", "root", "transposed", "permuted", "identity", "descendant", "retained_root", "survivor"]
    final = stages[-1]
    need(row["registered_weak_references"] == labels and final["tensors"] == {}
         and final["weak_alive"] == {name: False for name in labels}
         and collections.Counter(final["collected_callbacks"]) == collections.Counter(labels),
         "all eight registered Tensor/root/buffer weak references collected exactly once")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    rows, audit = load_reference(args.reference, args.sources)
    args.output.write_text(json.dumps(audit, sort_keys=True, indent=2) + "\n")
    print(json.dumps(audit, sort_keys=True))


if __name__ == "__main__":
    main()

