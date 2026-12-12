#!/usr/bin/env python3
"""Pure reader for the frozen 180,510-call Torch reference archive.

No Torch or native runtime is imported. This binds original process streams,
source/package pins, every frozen request, and every raw byte/alias observation.
It does not infer the semantics of a view whose input was already a view: this
population deliberately constructed detached leaf inputs.
"""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

OBSERVATIONS_SHA = "e5304ad70144f79f3184e405863251a3ef1455eda56972eac9d7579ddac4eba5"
PRODUCERS = {
    'rankn_index_views/cases.py': '685fbeb782bbe3c8f501714dc52a745c2c8c677b5aeacdde20f4c3952f2425c8',
    'rankn_index_views/reference.py': '2a98390be5cc0095bda11905d09d81424862aed61e03b9e2f9fdbb9818bd4733',
    'rankn_index_views/collect_reference.py': '18174737f0c7b70fd14827322403be0ed9e6be1d23748136d15f2796ca5175bc',
    'rankn_index_views/reference_identity.py': '695c0770309030d1604f6f550a4eec485508d2452c634c3e88e0a142f816e4c3',
    'rankn_tensor/cases.py': '9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432',
    'rankn_views/cases.py': '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1',
}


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


def snapshot_check(snapshot, dtype_name, width):
    need(set(snapshot) == {"shape", "strides", "offset", "numel", "dtype", "width", "logical_hex", "storage_bytes", "physical_hex"},
         "unexpected snapshot fields")
    shape, strides = snapshot["shape"], snapshot["strides"]
    need(isinstance(shape, list) and isinstance(strides, list) and len(shape) == len(strides) <= 64, "snapshot rank")
    need(all(type(value) is int and value >= 0 for value in shape + strides + [snapshot["offset"]]), "snapshot geometry integers")
    need(snapshot["numel"] == math.prod(shape), "snapshot numel")
    need(snapshot["dtype"] == "torch." + dtype_name and snapshot["width"] == width, "snapshot dtype/width")
    physical = bytes.fromhex(snapshot["physical_hex"])
    need(len(physical) == snapshot["storage_bytes"] and len(physical) % width == 0, "snapshot Storage size")
    logical = bytearray()
    if snapshot["numel"]:
        for coordinates in itertools.product(*(range(size) for size in shape)):
            offset = width * (snapshot["offset"] + sum(i * stride for i, stride in zip(coordinates, strides)))
            need(0 <= offset and offset + width <= len(physical), "snapshot logical address beyond Storage")
            logical.extend(physical[offset:offset + width])
    need(logical.hex() == snapshot["logical_hex"] and len(logical) == snapshot["numel"] * width, "snapshot logical bytes")


def anomalous_snapshot_check(snapshot, dtype_name, width):
    """Preserve malformed upstream observations without admitting them as tensors."""
    need(set(snapshot) == {"shape", "strides", "offset", "numel", "dtype", "width", "logical_hex", "storage_bytes", "physical_hex"},
         "complete anomalous observation fields")
    shape, strides = snapshot["shape"], snapshot["strides"]
    need(isinstance(shape, list) and isinstance(strides, list) and 0 < len(shape) == len(strides) <= 64,
         "anomalous observation rank")
    need(all(type(n) is int and n >= -1 for n in shape) and shape.count(-1) == 1 and 0 in shape,
         "exact frozen negative-dimension anomaly class")
    need(all(type(n) is int and 0 <= n <= (1 << 63) - 1 for n in strides + [snapshot["offset"]]),
         "all other anomalous metadata stays in the original signed range")
    need(snapshot["numel"] == math.prod(shape) == 0 and snapshot["logical_hex"] == "",
         "the original malformed result was empty; no addresses are admitted")
    need(snapshot["dtype"] == "torch." + dtype_name and snapshot["width"] == width,
         "anomalous observation dtype/width")
    physical = bytes.fromhex(snapshot["physical_hex"])
    need(len(physical) == snapshot["storage_bytes"] and len(physical) % width == 0,
         "complete original Storage bytes for malformed observation")


def identity_check(identity):
    need(identity["device"] == "cpu" and identity["layout"] == "torch.strided", "identity device/layout")
    need(identity["requires_grad"] is False and identity["grad_fn"] is None and identity["is_leaf"] is True,
         "unexpected autograd state")
    need(identity["is_conj"] is False and identity["is_neg"] is False, "unexpected lazy value flags")
    for key in ("tensor_impl", "storage_impl"):
        need(type(identity[key]) is int and identity[key] > 0, "invalid TensorImpl/Storage identity")
    for key in ("storage_data_ptr", "tensor_data_ptr", "version"):
        need(type(identity[key]) is int and identity[key] >= 0, "invalid pointer/Version")


def verify(reference, sources):
    for name, expected in PRODUCERS.items():
        need(sha(sources / name) == expected, "frozen producer differs: " + name)
    spec = importlib.util.spec_from_file_location("views_archive_identity", sources / "rankn_index_views/reference_identity.py")
    pin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pin)
    inputs, frozen = pin.load_cases()
    report = json.loads((reference / "report.json").read_text())
    process = json.loads((reference / "process.json").read_text())
    need(report["status"] == "PASS_RANKN_INDEX_VIEWS_PINNED_TORCH_REFERENCE", "reference status")
    need(report["cases"] == 1732 and report["calls"] == 180510 and report["cases_sha256"] == pin.POPULATION_SHA, "reference census pin")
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
    need(process["command"][3] == report["source_files_before"]["rankn_index_views/reference.py"]["path"], "executed reference source path")
    for name in ("stdout", "stderr"):
        path = reference / ("process." + name)
        need(path.stat().st_size == process[name + "_bytes"] and sha(path) == process[name + "_sha256"], "child stream differs")
    need(process["stderr_bytes"] == 0, "reference child stderr was not empty")
    need(json.loads((reference / "process.stdout").read_bytes().splitlines()[-1]) == report, "last actual stdout report differs")
    observations = reference / "observations.jsonl.gz"
    need(sha(observations) == report["observations_sha256"] == report["observations"]["sha256"] == OBSERVATIONS_SHA, "frozen observations pin")
    need(observations.stat().st_size == report["observations"]["bytes"], "observation byte length")
    actions = {key: dict(calls=0, successes=0, errors=0) for key in (1, 2, 3)}
    census, errors = collections.Counter(), collections.Counter()
    completed = physical_bytes = logical_bytes = 0
    with gzip.open(observations, "rt") as stream:
        for number, line in enumerate(stream):
            need(number < len(frozen), "extra reference row")
            row = json.loads(line)
            request, recipe = frozen[number], frozen[number]["input"]
            need(row["input"] == recipe and row["operations"] == request["operations"], "frozen input/request order differs")
            need(len(row["results"]) == len(request["operations"]), "operation output count")
            dtype_name, width = inputs.DTYPES[recipe["dtype"]]
            source, identity = row["source"], row["source_identity"]
            snapshot_check(source, dtype_name, width)
            identity_check(identity)
            need(all(source[key] == recipe[key] for key in ("shape", "strides", "offset", "width", "physical_hex")), "input fixture bytes/geometry")
            need(source["storage_bytes"] == recipe["storage_elements"] * width, "input Storage length")
            need(row["source_sha256"] == digest(source) and row["source_identity_sha256"] == digest(identity), "source digests")
            need(identity["is_view"] is False and identity["base_identity"] is None and identity["base_tensor_impl"] is None,
                 "fixture was not the declared detached leaf")
            need(identity["base_is_same_input"] is False and identity["base_impl_is_same_input"] is False, "fixture base identity")
            census["detached_input_fixtures"] += 1
            for operation, result in zip(request["operations"], row["results"]):
                action = operation["action"]
                need(result["action"] == action and result["dims"] == operation["dims"] and result["name"] == {1: "select.int", 2: "narrow", 3: "slice.Tensor"}[action],
                     "observed result request binding")
                actions[action]["calls"] += 1
                need(result["input_after"] == dict(snapshot_sha256=row["source_sha256"], identity_sha256=row["source_identity_sha256"],
                                                   version=identity["version"], storage_impl=identity["storage_impl"]), "input changed or result detached from input identity")
                census["input_unchanged_checks"] += 1
                if result["status"] == "error":
                    need(result["exception_type"] in {"RuntimeError", "IndexError", "ValueError", "TypeError", "OverflowError"}, "unexpected recorded exception")
                    need(result["exception_module"] == "builtins" and isinstance(result["message"], str) and result["message"]
                         and result["traceback"].startswith("Traceback (most recent call last):")
                         and result["traceback"].rstrip().endswith(result["message"]), "incomplete exception record")
                    need(result["exception_repr"].startswith(result["exception_type"] + "("), "exception repr")
                    actions[action]["errors"] += 1
                    errors[str(action) + ":" + result["exception_type"]] += 1
                    continue
                need(result["status"] == "success", "unknown operation status")
                observed, output_identity = result["result"], result["result_identity"]
                if any(size < 0 for size in observed["shape"]):
                    need(action == 3, "only frozen slice observations contain malformed dimensions")
                    anomalous_snapshot_check(observed, dtype_name, width)
                    census["upstream_negative_dimension_results"] += 1
                else:
                    snapshot_check(observed, dtype_name, width)
                    census["valid_geometry_successes"] += 1
                identity_check(output_identity)
                alias = dict(same_storage=output_identity["storage_impl"] == identity["storage_impl"],
                             same_storage_data_ptr=output_identity["storage_data_ptr"] == identity["storage_data_ptr"],
                             same_tensor_data_ptr=output_identity["tensor_data_ptr"] == identity["tensor_data_ptr"],
                             same_version=output_identity["version"] == identity["version"],
                             same_offset=observed["offset"] == source["offset"],
                             same_physical_bytes=observed["physical_hex"] == source["physical_hex"])
                need(result["alias"] == alias and all(alias[key] for key in ("same_storage", "same_storage_data_ptr", "same_version", "same_physical_bytes")), "recorded alias differs from actual identities/bytes")
                need(output_identity["is_view"] is True and output_identity["base_tensor_impl"] == identity["tensor_impl"]
                     and output_identity["base_is_same_input"] is True and output_identity["base_impl_is_same_input"] is True, "genuine view/base identity")
                base = output_identity["base_identity"]
                for key in ("tensor_impl", "storage_impl", "storage_data_ptr", "tensor_data_ptr", "version", "device",
                            "requires_grad", "grad_fn", "is_leaf", "is_view", "base_tensor_impl"):
                    need(base[key] == identity[key], "base does not describe the original input identity")
                for key in ("shape", "strides", "offset", "numel", "dtype", "storage_bytes"):
                    need(base[key] == source[key], "base does not describe original input geometry")
                rank = len(recipe["shape"])
                census["genuine_views_with_input_base"] += 1
                if not source["numel"]:
                    census["empty_successes"] += 1
                if not rank:
                    census["scalar_successes"] += 1
                if action == 1:
                    census["rank_reducing_select_results"] += 1
                if not observed["numel"]:
                    census["empty_output_results"] += 1
                physical_bytes += observed["storage_bytes"]
                logical_bytes += len(bytes.fromhex(observed["logical_hex"]))
                actions[action]["successes"] += 1
            completed = number + 1
    need(completed == len(frozen) == 1732, "missing reference input rows")
    need(actions == {1: dict(calls=51378, successes=24276, errors=27102), 2: dict(calls=61800, successes=29476, errors=32324), 3: dict(calls=67332, successes=45055, errors=22277)},
         "actual call census changed")
    need({str(key): value for key, value in actions.items()} == report["action_counts"], "reported action census")
    need(sum(row["successes"] for row in actions.values()) == report["successes"] == report["alias_checks"] == 98807, "success census")
    need(sum(row["errors"] for row in actions.values()) == report["errors"] == 81703, "error census")
    need(census["input_unchanged_checks"] == report["input_unchanged_checks"] == 180510, "input unchanged census")
    need(census["upstream_negative_dimension_results"] == 48 and census["valid_geometry_successes"] == 98759,
         "frozen malformed/valid result partition changed")
    return dict(status="PASS_INDEX_REFERENCE_ARCHIVE_WITH_RETAINED_UPSTREAM_ANOMALIES",
                admitted_geometry_results=98759, malformed_upstream_results=48,
                complete_valid_tensor_reference=False, cases=completed, calls=180510, action_counts=actions,
                observed_census=dict(census), exception_counts=dict(errors), observed_physical_bytes=physical_bytes,
                observed_logical_bytes=logical_bytes, observations_sha256=OBSERVATIONS_SHA,
                report_sha256=sha(reference / "report.json"), process_sha256=sha(reference / "process.json"),
                producer_sha256=PRODUCERS, reader_sha256=sha(__file__), torch_executed=False, native_executed=False,
                scope="all original calls retained; 48 malformed upstream results outside admitted geometry; no full API qualification")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    sources = args.sources or args.reference.parent / "tests"
    report = verify(args.reference.resolve(), sources.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
