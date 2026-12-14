#!/usr/bin/env python3
"""Pure reader for the frozen 159,598-call Torch reference archive.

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

OBSERVATIONS_SHA = "43ae762929d478364853844f82ef9c7bcba44e4bda10725495e939a5b7cf3593"
PRODUCERS = {'rankn_shape_views/cases.py': '4773eedf20dcec661f4340af6d0acc769d9973d76f1706d010cc8d9b6451e384', 'rankn_shape_views/reference.py': '5ec8c96ca3f712233c488ee3c97cc19820ee75f10e47a09488d5ab753bd50d01', 'rankn_shape_views/collect_reference.py': '5da5a5002c7bcc3ca63e3c11070b696f561a9f0b99d5290ef53242b4d37a8705', 'rankn_shape_views/reference_identity.py': 'a2074547c49695ff584331dc5a1ddcec7b93069ff23780cf6c8945f47ff53be2', 'rankn_tensor/cases.py': '9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432', 'rankn_views/cases.py': '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1'}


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
    spec = importlib.util.spec_from_file_location("views_archive_identity", sources / "rankn_shape_views/reference_identity.py")
    pin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pin)
    inputs, frozen = pin.load_cases()
    report = json.loads((reference / "report.json").read_text())
    process = json.loads((reference / "process.json").read_text())
    need(report["status"] == "PASS_RANKN_SHAPE_VIEWS_PINNED_TORCH_REFERENCE", "reference status")
    need(report["cases"] == 1642 and report["calls"] == 159598 and report["cases_sha256"] == pin.POPULATION_SHA, "reference census pin")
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
    need(process["command"][3] == report["source_files_before"]["rankn_shape_views/reference.py"]["path"], "executed reference source path")
    for name in ("stdout", "stderr"):
        path = reference / ("process." + name)
        need(path.stat().st_size == process[name + "_bytes"] and sha(path) == process[name + "_sha256"], "child stream differs")
    need(process["stderr_bytes"] == 0, "reference child stderr was not empty")
    need(json.loads((reference / "process.stdout").read_bytes().splitlines()[-1]) == report, "last actual stdout report differs")
    observations = reference / "observations.jsonl.gz"
    need(sha(observations) == report["observations_sha256"] == report["observations"]["sha256"] == OBSERVATIONS_SHA, "frozen observations pin")
    need(observations.stat().st_size == report["observations"]["bytes"], "observation byte length")
    actions = {key: dict(calls=0, successes=0, errors=0) for key in (1, 2, 3, 4)}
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
                need(result["action"] == action and result["dims"] == operation["dims"] and result["name"] == {1: "unsqueeze", 2: "squeeze", 3: "squeeze.dim", 4: "squeeze.dims"}[action],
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
                snapshot_check(observed, dtype_name, width)
                need(observed["offset"] == source["offset"] and observed["numel"] == source["numel"]
                     and observed["logical_hex"] == source["logical_hex"], "singleton axes preserve offset, count and logical bytes")
                census["valid_geometry_successes"] += 1
                identity_check(output_identity)
                alias = dict(same_storage=output_identity["storage_impl"] == identity["storage_impl"],
                             same_storage_data_ptr=output_identity["storage_data_ptr"] == identity["storage_data_ptr"],
                             same_tensor_data_ptr=output_identity["tensor_data_ptr"] == identity["tensor_data_ptr"],
                             same_version=output_identity["version"] == identity["version"],
                             same_offset=observed["offset"] == source["offset"],
                             same_physical_bytes=observed["physical_hex"] == source["physical_hex"])
                need(result["alias"] == alias and all(alias[key] for key in ("same_storage", "same_storage_data_ptr", "same_tensor_data_ptr", "same_version", "same_offset", "same_physical_bytes")), "recorded alias differs from actual identities/bytes")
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
                    census["unsqueeze_results"] += 1
                if not observed["numel"]:
                    census["empty_output_results"] += 1
                physical_bytes += observed["storage_bytes"]
                logical_bytes += len(bytes.fromhex(observed["logical_hex"]))
                actions[action]["successes"] += 1
            completed = number + 1
    need(completed == len(frozen) == 1642, "missing reference input rows")
    need(actions == {1: dict(calls=58838, successes=55618, errors=3220), 2: dict(calls=1642, successes=1642, errors=0), 3: dict(calls=59400, successes=56116, errors=3284), 4: dict(calls=39718, successes=23590, errors=16128)},
         "actual call census changed")
    need({str(key): value for key, value in actions.items()} == report["action_counts"], "reported action census")
    need(sum(row["successes"] for row in actions.values()) == report["successes"] == report["alias_checks"] == 136966, "success census")
    need(sum(row["errors"] for row in actions.values()) == report["errors"] == 22632, "error census")
    need(census["input_unchanged_checks"] == report["input_unchanged_checks"] == 159598, "input unchanged census")
    need(census["valid_geometry_successes"] == 136966, "every ordinary output has valid nonnegative geometry")
    return dict(status="PASS_SHAPE_REFERENCE_ARCHIVE",
                admitted_geometry_results=136966, malformed_upstream_results=0,
                complete_valid_tensor_reference=True, cases=completed, calls=159598, action_counts=actions,
                observed_census=dict(census), exception_counts=dict(errors), observed_physical_bytes=physical_bytes,
                observed_logical_bytes=logical_bytes, observations_sha256=OBSERVATIONS_SHA,
                report_sha256=sha(reference / "report.json"), process_sha256=sha(reference / "process.json"),
                producer_sha256=PRODUCERS, reader_sha256=sha(__file__), torch_executed=False, native_executed=False,
                scope="ordinary bounded CPU/noAD singleton-axis views; no overflow or malformed geometry probes; no full API qualification")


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
