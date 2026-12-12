#!/usr/bin/env python3
"""Pure independent reading of the fixed ordinary fill_ Torch observations."""
import argparse
from collections import Counter
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import traceback

SOURCES = {
    "cases.py": "e7191d3403e04fb01248809ff728f233f1356882e03a6db2e4b84895154efdc1",
    "reference.py": "f9ce9cb6825ca09f4cc08c7f02f6801f52d8a841fe3d2ce742eb7d8966bd4747",
    "reference_identity.py": "550f4d862d5edf3f3696d13840bc5983d1b47d02beb19d10f26c9324954eed21",
    "collect_reference.py": "2cd49659a29d7b3bbdd1fda6818e9d680dd6c33f850e72fd47f575e2ffe733db",
}
POPULATION = "1db4e3c681d447ecffb7ab3e7a1baebbc411041f7f697cd802cb4dbf5809e795"
REPORT = "5f523515a31ab8b2d64094cd42802129d2f48c2e8a5656d214e988a6a118b1f3"
PROCESS = "978a33f11d0288427e8f5877e14167a683e895095918ebdb9e1cdba4d57f4b3a"
OBSERVATIONS = (67886, "b402b2e9348473098fc688f50ee0a934c2411c9ad7f889c5ea15be7837ef127c")
MEMBERS = {
    "torch/__init__.py": (133486, "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
    "torch/_C.cpython-312-x86_64-linux-gnu.so": (10721, "b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"),
    "torch/lib/libtorch_cpu.so": (440280512, "afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"),
}
WHEEL = (209530490, "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
LOCK = "/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock"
DTYPES = {0: ("torch.float32", 4), 1: ("torch.bool", 1), 2: ("torch.int64", 8),
          4: ("torch.float64", 8), 5: ("torch.float16", 2), 6: ("torch.bfloat16", 2)}
FILES = {"report.json", "process.json", "process.stdout", "process.stderr", "observations.jsonl.gz",
         "maps-before.txt", "maps-after.txt"}
IDENTITY_KEYS = {"tensor_impl", "python_object_id", "storage_impl", "storage_data_ptr", "tensor_data_ptr", "version",
                 "dtype", "device", "layout", "requires_grad", "grad_fn", "is_leaf", "is_view", "is_conj", "is_neg"}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def address_list(recipe):
    shape, steps = recipe["shape"], recipe["strides"]
    need(len(shape) == len(steps) <= 64 and all(type(x) is int and 0 <= x < 128 for x in shape + steps),
         "ordinary bounded nonnegative geometry")
    return [recipe["offset"] + sum(a * b for a, b in zip(coordinate, steps))
            for coordinate in itertools.product(*(range(n) for n in shape))]


def expected_snapshot(recipe, physical, version, view):
    dtype, width = DTYPES[recipe["dtype"]]
    locations = address_list(recipe)
    need(all(0 <= at < len(physical) // width for at in locations), "every ordinary element inside Storage")
    return dict(dtype=dtype, shape=recipe["shape"], strides=recipe["strides"], offset=recipe["offset"],
                numel=math.prod(recipe["shape"]), width=width, storage_bytes=len(physical),
                physical_hex=physical.hex(), logical_hex=b"".join(physical[p * width:(p + 1) * width] for p in locations).hex(),
                version=version, is_view=view)


def child_geometries(sample):
    root = sample["input"]
    a = dict(root, shape=list(root["shape"]), strides=list(root["strides"]))
    operation = sample["operation_a"]
    if root["shape"]:
        dim = max(range(len(root["shape"])), key=lambda i: root["shape"][i])
        start = int(root["shape"][dim] >= 2)
        need(operation == dict(opcode=160, action=2, dims=[dim, start, root["shape"][dim] - start]),
             "independent fixed narrow operation")
        a["shape"][dim] -= start
        a["offset"] += start * a["strides"][dim]
    else:
        need(operation == dict(opcode=161, action=1, dims=[0]), "independent scalar unsqueeze operation")
        a.update(shape=[1], strides=[1])
    b = dict(a, shape=list(a["shape"]), strides=list(a["strides"]))
    need(sample["operation_b"] == dict(opcode=159, action=1, dims=[0, len(a["shape"]) - 1]),
         "independent ordinary transpose operation")
    b["shape"][0], b["shape"][-1] = b["shape"][-1], b["shape"][0]
    b["strides"][0], b["strides"][-1] = b["strides"][-1], b["strides"][0]
    return {"root": root, "a": a, "b": b}


def verify_case(row, sample):
    need(set(row) == {"input", "input_sha256", "scalar_words", "operation_a", "operation_b", "initial_identity",
                      "phases", "mutations", "complete_lifetime", "actual_fill_calls", "actual_view_calls"},
         "complete actual observation schema")
    need(row["input"] == sample["input"] and row["input_sha256"] == sha(canonical(sample))
         and all(row[key] == sample[key] for key in ("scalar_words", "operation_a", "operation_b")),
         "exact ordinary input and original request words")
    need(row["complete_lifetime"] is True and row["actual_fill_calls"] == 4 and row["actual_view_calls"] == 2,
         "all actual operations and lifetime completed")
    recipes = child_geometries(sample)
    physical = bytes.fromhex(sample["input"]["physical_hex"])
    width = DTYPES[sample["input"]["dtype"]][1]
    expected = [("initial", 0, ("root",), physical)]
    for index, target in enumerate(("root", "a", "b", "b")):
        word = sample["scalar_words"][index]
        need(type(word) is int and 0 <= word < 1 << (width * 8), "exact destination-dtype scalar word")
        raw = bytearray(physical)
        for at in address_list(recipes[target]):
            raw[at * width:(at + 1) * width] = word.to_bytes(width, "little")
        physical = bytes(raw)
        expected.append(("fill-" + str(index + 1), index + 1,
                         ("root",) if index == 0 else ("root", "a", "b") if index == 1 else ("b",), physical))
        if index == 0:
            expected.extend([("view-a", 1, ("a",), physical), ("view-b", 1, ("b",), physical)])
        elif index == 1:
            expected.append(("parents-released", 2, ("b",), physical))
    expected.append(("reclaimed", 4, (), physical))
    need(len(row["phases"]) == len(expected) == 9 and len(row["mutations"]) == 4, "exact phase and mutation census")
    original, identities, phase_map, callbacks = row["initial_identity"], {}, {}, []

    def identity(actual, recipe, version, is_view):
        need(set(actual) == IDENTITY_KEYS and all(type(actual[k]) is int and actual[k] > 0
             for k in ("tensor_impl", "python_object_id", "storage_impl", "storage_data_ptr")), "actual Tensor/Storage identities")
        need(actual["version"] == version and type(actual["version"]) is int
             and actual["storage_impl"] == original["storage_impl"]
             and actual["storage_data_ptr"] == original["storage_data_ptr"]
             and actual["dtype"] == DTYPES[recipe["dtype"]][0] and actual["device"] == "cpu"
             and actual["layout"] == "torch.strided" and actual["requires_grad"] is False
             and actual["grad_fn"] is None and actual["is_leaf"] is True and actual["is_view"] is is_view
             and actual["is_conj"] is False and actual["is_neg"] is False, "shared Storage/Version and noAD identity")
        pointer = 0 if math.prod(recipe["shape"]) == 0 else original["storage_data_ptr"] + recipe["offset"] * width
        need(type(actual["tensor_data_ptr"]) is int and actual["tensor_data_ptr"] == pointer, "actual Tensor address and offset")

    for record, (name, version, visible, raw) in zip(row["phases"], expected):
        need(set(record) == {"name", "tensors", "weak_alive", "collected_callbacks"}
             and record["name"] == name and set(record["tensors"]) == set(visible), "exact ordered phase and visible objects")
        phase_map[name] = record
        for key in visible:
            item = record["tensors"][key]
            need(set(item) == {"snapshot", "identity", "base_identity", "base_snapshot", "base_is_original_object"},
                 "whole actual snapshot record")
            need(item["snapshot"] == expected_snapshot(recipes[key], raw, version, key != "root"),
                 "independent complete logical and physical bytes, geometry and Version: " + name + "/" + key)
            actual = item["identity"]
            identity(actual, recipes[key], version, key != "root")
            pair = (actual["tensor_impl"], actual["python_object_id"])
            if key in identities:
                need(pair == identities[key], "stable exact Tensor and Python objects")
            else:
                need(all(pair[0] != p[0] and pair[1] != p[1] for p in identities.values()), "distinct actual root and views")
                identities[key] = pair
            if key == "root":
                need(item["base_identity"] is None and item["base_snapshot"] is None
                     and item["base_is_original_object"] is False, "root is an actual detached nonview")
            else:
                base = item["base_identity"]
                identity(base, recipes["root"], version, False)
                need((base["tensor_impl"], base["python_object_id"]) == identities["root"]
                     and item["base_is_original_object"] is True
                     and item["base_snapshot"] == expected_snapshot(recipes["root"], raw, version, False),
                     "actual view base flattens to the retained original root with shared Version")
        alive = {"backing": True, "root": True}
        if name not in ("initial", "fill-1"):
            alive["a"] = name not in ("parents-released", "fill-3", "fill-4", "reclaimed")
        if name not in ("initial", "fill-1", "view-a"):
            alive["b"] = True
        if name == "reclaimed":
            alive = {key: False for key in ("backing", "root", "a", "b")}
        need(record["weak_alive"] == alive and all(type(v) is bool for v in record["weak_alive"].values()),
             "precise root/intermediate/backing Python lifetimes")
        current = record["collected_callbacks"]
        need(current[:len(callbacks)] == callbacks and Counter(current) == Counter(k for k, v in alive.items() if not v),
             "each collected object callback occurs once and its history is preserved")
        callbacks = current
    need(original == phase_map["initial"]["tensors"]["root"]["identity"], "initial identity agrees with actual snapshot")
    for index, (mutation, target, before_phase) in enumerate(zip(row["mutations"], ("root", "a", "b", "b"),
            ("initial", "view-a", "parents-released", "fill-3"))):
        need(set(mutation) == {"target", "scalar_word", "returned_self", "before_identity", "after_identity"},
             "actual mutation record schema")
        before = phase_map[before_phase]["tensors"][target]["identity"]
        after = phase_map["fill-" + str(index + 1)]["tensors"][target]["identity"]
        need(mutation["target"] == target and mutation["scalar_word"] == sample["scalar_words"][index]
             and mutation["returned_self"] is True and mutation["before_identity"] == before
             and mutation["after_identity"] == after and after == dict(before, version=before["version"] + 1),
             "actual fill_ returns the same object and only increments its shared Version identity")
    return dict(id=sample["input"]["id"], phases=9, fills=4, views=2, lifetime=True)


def verify(reference, test_root):
    reference, test_root = Path(reference), Path(test_root)
    inputs = {}

    def read(path, expected=None):
        path = Path(path)
        before = path.stat(follow_symlinks=False)
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary immutable input: " + str(path))
        raw = path.read_bytes()
        after = path.stat(follow_symlinks=False)
        need(all(getattr(before, key) == getattr(after, key) for key in
                 ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns")), "input changed while read")
        digest = sha(raw)
        need(len(raw) == before.st_size and (expected is None or digest == expected), "complete fixed input bytes")
        inputs[str(path)] = dict(bytes=len(raw), sha256=digest)
        return raw

    need({p.name for p in reference.iterdir()} == FILES, "all seven original reference artifacts with no omission")
    raw_sources = {name: read(test_root / "rankn_fill" / name, digest) for name, digest in SOURCES.items()}
    source_path = test_root / "rankn_fill/cases.py"
    spec = importlib.util.spec_from_file_location("independent_fill_frozen_cases", source_path)
    fixtures = importlib.util.module_from_spec(spec)
    exec(compile(raw_sources["cases.py"], str(source_path), "exec", dont_inherit=True, optimize=0), fixtures.__dict__)
    cases = fixtures.cases()
    need(len(cases) == 168 and sha(canonical(cases)) == POPULATION, "whole fixed ordinary 168-case population")
    report = json.loads(read(reference / "report.json", REPORT))
    process = json.loads(read(reference / "process.json", PROCESS))
    stdout, stderr = read(reference / "process.stdout"), read(reference / "process.stderr")
    need(report["status"] == "PASS_DIRECT_RANKN_FILL_PINNED_TORCH_REFERENCE"
         and report["cases"] == report["lifetime_cases"] == 168 and report["calls"] == 672
         and report["view_calls"] == 336 and report["cases_sha256"] == POPULATION
         and report["native_executed"] is False and report["full_pytorch_rewrite_complete"] is False,
         "complete finite actual reference census and scope")
    need(process["exit_code"] == 0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["stdout_bytes"] == len(stdout) and process["stderr_bytes"] == len(stderr) == 0
         and process["stdout_sha256"] == sha(stdout) and process["stderr_sha256"] == sha(stderr),
         "actual successful child, exact complete streams and EOF")
    need(type(process["child_process_id"]) is int and process["child_process_id"] > 0
         and type(process["wrapper_process_id"]) is int and process["wrapper_process_id"] > 0
         and process["child_process_id"] != process["wrapper_process_id"]
         and process["child_process_id"] == report["process_id"] and process["host"] == report["host"]
         and bool(report["host"]) and process["ended_epoch"] >= process["started_epoch"]
         and 0 <= report["elapsed_seconds"] <= process["ended_epoch"] - process["started_epoch"] + 1,
         "actual parent/child identities and completion intervals")
    lines = [json.loads(line) for line in stdout.splitlines()]
    expected_progress = [dict(stage="actual-torch-fill", completed=n, calls=4 * n) for n in range(28, 169, 28)]
    need(len(lines) == 7 and lines[:-1] == expected_progress and lines[-1] == report,
         "entire actual stdout progress and final report")
    sources = report["source_files_before"]
    need(sources == report["source_files_after"] == process["source_files_before"] == process["source_files_after"]
         and set(sources) == {"rankn_fill/" + name for name in SOURCES}, "all four producer identities before and after")
    command = process["command"]
    need(len(command) == 10 and command[1:3] == ["-I", "-B"] and command[4] == "--output"
         and command[6] == "--wheel" and command[8] == "--lock" and command[9] == LOCK,
         "original isolated actual Torch argv")
    for name, digest in SOURCES.items():
        item = sources["rankn_fill/" + name]
        need((item["bytes"], item["sha256"]) == (len(raw_sources[name]), digest)
             and item["path"] == str(PurePosixPath(command[3]).with_name(name))
             and all(type(item[key]) is int and item[key] >= 0 for key in ("device", "inode", "mode", "mtime_ns"))
             and item["inode"] > 0, "full exact producer source and file identity")
    need(command[3] == sources["rankn_fill/reference.py"]["path"] and command[0] == report["executable"]
         and PurePosixPath(command[0]).is_absolute()
         and PurePosixPath(report["executable"]).is_absolute() and report["python_version"].startswith("3.12."),
         "pinned source entry and Python 3.12 executable")
    lock = report["lock"]
    need(lock["path"] == LOCK and lock["flock"] == "LOCK_EX|LOCK_NB"
         and lock["held_before_torch_import"] is True and type(lock["device"]) is int and lock["device"] >= 0
         and type(lock["inode"]) is int and lock["inode"] > 0, "original canonical shared-lock custody")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
         "exact actual Torch version and deterministic CPU configuration")
    wheel, package = report["wheel_before"], report["package_files_before"]
    need(wheel == report["wheel_after"] and package == report["package_files_after"]
         and set(wheel) == {"wheel", "members"} and set(wheel["members"]) == set(package) == set(MEMBERS)
         and (wheel["wheel"]["bytes"], wheel["wheel"]["sha256"]) == WHEEL
         and wheel["wheel"]["path"] == command[7], "fixed official wheel and all three exact loaded members")
    package_root = PurePosixPath(package["torch/__init__.py"]["path"]).parent.parent
    for member, expected in MEMBERS.items():
        need((wheel["members"][member]["bytes"], wheel["members"][member]["sha256"]) == expected
             and (package[member]["bytes"], package[member]["sha256"]) == expected
             and package[member]["path"] == str(package_root / member), "actual loaded member equals official wheel bytes")
    for name in ("maps-before.txt", "maps-after.txt"):
        maps = read(reference / name).decode()
        for member in ("torch/_C.cpython-312-x86_64-linux-gnu.so", "torch/lib/libtorch_cpu.so"):
            identity = package[member]
            mappings = [line.split(None, 5) for line in maps.splitlines()]
            selected = [fields for fields in mappings if len(fields) == 6 and fields[5] == identity["path"]]
            need(selected and any(fields[1] == "r-xp" for fields in selected), "exact loaded library present in process maps")
            for fields in selected:
                device = tuple(int(x, 16) for x in fields[3].split(":"))
                need(int(fields[4]) == identity["inode"]
                     and device == (os.major(identity["device"]), os.minor(identity["device"])),
                     "actual mapped library device/inode matches the loaded member")
    compressed = read(reference / "observations.jsonl.gz", report["observations_sha256"])
    need((len(compressed), sha(compressed)) == OBSERVATIONS and report["observations"]["sha256"] == sha(compressed)
         and report["observations"]["bytes"] == len(compressed)
         and report["observations"]["path"] == str(PurePosixPath(command[5]) / "observations.jsonl.gz"),
         "exact original compressed observation archive")
    raw = gzip.decompress(compressed)
    need(raw.endswith(b"\n"), "complete final observation line")
    observed = [json.loads(line) for line in raw.splitlines()]
    need(len(observed) == len(cases), "all 168 actual observations with no extra or omitted row")
    results = [verify_case(row, sample) for row, sample in zip(observed, cases)]
    for path, expected in inputs.items():
        current = Path(path).read_bytes()
        need(len(current) == expected["bytes"] and sha(current) == expected["sha256"], "all reference and source bytes unchanged")
    return dict(schema="heptatorch.rankn-fill.actual-reference-pure-reader.v1",
                status="PASS_ALL_168_DIRECT_RANKN_FILL_TORCH_OBSERVATIONS", cases=168, fill_calls=672,
                true_view_calls=336, lifetime_cases=168, phases=1512, input_population_sha256=POPULATION,
                original_process_id=report["process_id"], original_reference_sha256=sha((reference / "report.json").read_bytes()),
                original_observations_sha256=sha(compressed), observations_uncompressed_bytes=len(raw),
                observations_uncompressed_sha256=sha(raw), official_wheel_sha256=WHEEL[1], loaded_members=MEMBERS,
                actual_observation_ids=[item["id"] for item in results], inputs=inputs, all_inputs_unchanged=True,
                reader_sha256=sha(Path(__file__).read_bytes()), native_executed=False, torch_executed=False,
                reference_scope="168 fixed ordinary CPU/noAD cases; six dtypes; four fills and two genuine views per case",
                package_identity_scope="official wheel and three loaded members, not every installed dependency",
                full_pytorch_rewrite_complete=False, whole_original35_qualified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--test-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh pure reader report")
    try:
        result = verify(args.reference, args.test_root)
        code = 0
    except BaseException as error:
        result = dict(status="FAIL", native_executed=False, torch_executed=False,
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        code = 1
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], report_sha256=sha(args.output.read_bytes())), sort_keys=True), flush=True)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
