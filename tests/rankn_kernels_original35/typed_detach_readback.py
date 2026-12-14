#!/usr/bin/env python3
"""Pure reader of three actual legacy detach references; never imports Torch."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

# Filled only after an actual completed collector. Staging is not evidence.
OBSERVATIONS_SHA = "7491a15c18bd377d17195bea8cd6ecefc0738c1746d51655dd693f155f2c2488"
POPULATION_SHA = "fc4c1d3f91334ef7a21eac00e2dda68b53585d5d24e3f2e3e11905ff3725e469"
PRODUCERS = {'rankn_views/cases.py': '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1', 'rankn_views/reference.py': '4eee98a5af944408ecbfc31c866d908d8304c11c69bdc5307b8ba522fa42015e', 'rankn_views/reference_identity.py': 'df7c32d2fd12d515c479ae0d44988b96ea8385e9d5c6e12d20cb0ef6da75577a', 'rankn_views/collect_reference.py': 'b750fe0edc63a38d18266a9d45bdd605f8a2ba2e02d0fba95344acdb834c3947', 'rankn_tensor/cases.py': '9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432', 'rankn_kernels_original35/typed_detach_cases.py': 'f4d7ad52452281731cd8ca3dc243daccc88147c3089c2774a28a139a655bff71', 'rankn_kernels_original35/typed_detach_reference.py': 'bc7d10fbc5846d60e401144f99f7a2fdbc75d6dff48d44ebc03dfc68fb75a914', 'rankn_kernels_original35/typed_detach_collect.py': '36fa67c06fecfd72c89ceb2ba6fb8f36391fa97988c3cfb69d867dbdd15bb640'}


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
    spec = importlib.util.spec_from_file_location("typed_detach_frozen_cases", sources / "rankn_kernels_original35/typed_detach_cases.py")
    cases = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cases)
    frozen = cases.cases()
    need(len(frozen) == 3 and cases.digest(frozen) == POPULATION_SHA, "three exact old input requests")
    report = json.loads((reference / "report.json").read_text())
    process = json.loads((reference / "process.json").read_text())
    need(report["status"] == "PASS_TYPED_DETACH_PINNED_TORCH_REFERENCE", "reference status")
    need(report["cases"] == report["actual_detach_calls"] == report["complete_lifetimes"] == 3 and report["actual_fill_calls"] == 6 and report["cases_sha256"] == POPULATION_SHA, "reference census pin")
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
    need(process["command"][3] == report["source_files_before"]["rankn_kernels_original35/typed_detach_reference.py"]["path"], "executed reference source path")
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
    need(len(rows) == len(frozen) == 3, "complete actual reference rows")
    for expected, row in zip(frozen, rows):
        validate_row(expected, row)
    audit = dict(status="PASS_TYPED_DETACH_FROZEN_REFERENCE_AUDIT", cases=3,
                 actual_detach_calls=3, actual_fill_calls=6, complete_lifetimes=3,
                 observations_sha256=OBSERVATIONS_SHA, report_sha256=sha(reference / "report.json"),
                 process_sha256=sha(reference / "process.json"), reader_sha256=sha(__file__),
                 producer_sha256=PRODUCERS, native_executed=False, torch_executed=False)
    return {row["case"]["label"]: row for row in rows}, audit


def validate_row(expected, row):
    need(row["case"] == expected and row["actual_detach_calls"] == 1 and row["actual_fill_calls"] == 2,
         "exact original input/request and actual operation count")
    need(all(row[k] is True for k in ("source_unchanged_by_detach", "detached_alias_has_no_base",
                                    "root_collectible_while_alias_survives", "complete_weak_lifetime")),
         "complete detached alias lifetime predicates")
    stages = row["stages"]
    phases = ("root-created", "detached-alias-created", "alias-mutated-shared-version",
              "root-mutated-shared-version", "root-reference-released-alias-readable", "all-references-released")
    need([stage["name"] for stage in stages] == list(phases), "exact lifetime stage order")
    root = stages[0]["tensors"]["root"]
    alias = stages[1]["tensors"]["alias"]
    need(root["physical_hex"] == expected["physical_hex"] and stages[1]["tensors"]["root"] == root,
         "original bytes unchanged by actual detach")
    need(root["tensor_impl"] != alias["tensor_impl"] and root["python_object_id"] != alias["python_object_id"],
         "fresh detached Tensor identity")
    for ordinal, (stage, labels, version) in enumerate(zip(stages[:5],
            [("root",), ("root", "alias"), ("root", "alias"), ("root", "alias"), ("alias",)], [0, 0, 1, 2, 2])):
        need(set(stage["tensors"]) == set(labels), "exact stage tensor inventory")
        for label, value in stage["tensors"].items():
            need(value["dtype"] == "torch." + expected["dtype_name"] and value["width"] == expected["width"]
                 and value["shape"] == [2] and value["strides"] == [1] and value["offset"] == 0
                 and value["numel"] == 2 and value["storage_bytes"] == 2 * expected["width"], "literal dense-two geometry")
            need(value["logical_hex"] == value["physical_hex"]
                 and len(bytes.fromhex(value["physical_hex"])) == value["storage_bytes"], "complete actual raw bytes")
            need(value["device"] == "cpu" and value["layout"] == "torch.strided"
                 and value["requires_grad"] is False and value["grad_fn"] is None
                 and value["is_leaf"] is True and value["is_view"] is False and value["base_is_none"] is True
                 and value["is_conj"] is False and value["is_neg"] is False, "actual detached noAD state")
            identity = root if label == "root" else alias
            need(value["tensor_impl"] == identity["tensor_impl"] and value["python_object_id"] == identity["python_object_id"],
                 "stable actual Tensor identity")
            need(value["version"] == version and all(value[k] == root[k] for k in
                 ("storage_impl", "storage_data_ptr", "tensor_data_ptr")), "actual shared Storage/Version")
        if len(labels) == 2:
            need(stage["tensors"]["root"]["physical_hex"] == stage["tensors"]["alias"]["physical_hex"], "shared full bytes")
        if ordinal < 4:
            need(all(stage["weak_alive"].values()), "no early root/alias/buffer collection")
    need(stages[4]["tensors"]["alias"] == stages[3]["tensors"]["alias"]
         and stages[4]["weak_alive"] == dict(root=False, alias=True, backing=True), "source dead while alias remains readable")
    final = stages[-1]
    need(final["tensors"] == {} and final["weak_alive"] == dict(root=False, alias=False, backing=False)
         and collections.Counter(final["collected_callbacks"]) == collections.Counter(["root", "alias", "backing"]),
         "complete weak lifetime with each callback exactly once")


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
