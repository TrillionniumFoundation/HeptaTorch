#!/usr/bin/env python3
"""Independently read all F64 Torch observations and original custody.

Every output word is recomputed with integer IEEE rounding. No Torch or HIA is
run. Wheel and loaded-core binding does not certify all installed dependencies.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import zipfile

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


q = module(HERE / "independent.py", "f64_independent_integer_reader")
SOURCE_PINS = {
    "cases.py": "9d61a32342452c5f7d5f3e6c991c26d070f1f2a56c874807699c0340b72e4cd8",
    "collect_reference.py": "86fb09a811978054f82e407ae170db0ad04c77f675070e3537696951a1d90d71",
    "oracle.py": "98c143ce249dc41fb00dcb6611cb7863d81f0b1c7d94bb5dcbf8afbe46c66aec",
    "reference.py": "8d4fa3881e3605f34f48551d5ce67ed8bbcad9ca191fae00731c2d6f370dbfd1",
    "reference_identity.py": "9ea483e3cc88981aecce3d81c148932b766383308ee8d6c77284e753823a9949"
}
POPULATION_SHA = "742a5ff88b5cb31354c45b8cb523a2d50ecc05be8c1aee2b14b6b7b8b206f5a2"
WHEEL_BYTES = 209530490
WHEEL_SHA = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
MEMBERS = {
    "torch/__init__.py": (133486, "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
    "torch/_C.cpython-312-x86_64-linux-gnu.so": (10721, "b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"),
    "torch/lib/libtorch_cpu.so": (440280512, "afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"),
}
IDENTITY_KEYS = {"tensor_impl", "python_object_id", "storage_impl", "storage_data_ptr", "tensor_data_ptr",
                 "version", "dtype", "device", "layout", "requires_grad", "grad_fn", "is_leaf", "is_view",
                 "is_conj", "is_neg"}


def samples():
    for name, digest in SOURCE_PINS.items():
        q.need(q.sha(q.read(HERE / name)) == digest, (name, "unchanged frozen producer source"))
    fixture = module(HERE / "cases.py", "f64_frozen_reference_recipe_generator")
    rows = fixture.cases()
    q.need(len(rows) == 512 and q.digest(rows) == POPULATION_SHA, "entire immutable512 input population")
    return rows


def check_identity(value, *, dtype="torch.float64"):
    q.need(set(value) == IDENTITY_KEYS, "entire Tensor identity record")
    for name in ("tensor_impl", "python_object_id", "storage_impl"):
        q.natural(value[name], (name, "positive actual identity"), positive=True)
    for name in ("storage_data_ptr", "tensor_data_ptr"):
        q.natural(value[name], (name, "actual pointer word"))
    expected = dict(version=0, dtype=dtype, device="cpu", layout="torch.strided", requires_grad=False,
                    grad_fn=None, is_leaf=True, is_view=False, is_conj=False, is_neg=False)
    for key, wanted in expected.items():
        q.need(value[key] == wanted and type(value[key]) is type(wanted), (key, "detached ordinary Tensor identity"))


def check_case(row, sample, *, dtype="torch.float64", width=8):
    keys = {"input", "input_sha256", "initial", "calls", "after_inputs_released", "weak_alive_after_inputs",
            "final_weak_alive", "collected_callbacks", "complete_lifetime", "actual_binary_calls", "inputs_unchanged"}
    q.need(set(row) == keys and row["input"] == sample and row["input_sha256"] == q.digest(sample),
           (sample["id"], "complete exact input and observation envelope"))
    q.need(set(row["initial"]) == {"left", "right"}, "two original input observations")
    for side in ("left", "right"):
        item = row["initial"][side]
        q.need(set(item) == {"snapshot", "identity"}, "complete original input witness")
        prediction = q.input_snapshot(sample[side], dtype=dtype, width=width)
        q.validate_snapshot(item["snapshot"], prediction, output=False)
        check_identity(item["identity"], dtype=dtype)
    left, right = (row["initial"][name]["identity"] for name in ("left", "right"))
    q.need(type(sample["same_handle"]) is bool, "literal same-handle input relation")
    if sample["same_handle"]:
        q.need(row["initial"]["left"] == row["initial"]["right"], "entire same-handle input identity")
    else:
        q.need(all(left[key] != right[key] for key in ("tensor_impl", "storage_impl", "python_object_id")),
               "separate input Tensor and Storage identities")
    q.need(len(row["calls"]) == 3, "all three actual binary operations")
    previous, words = [left, right], 0
    for action, operation, call in zip((1, 2, 3), ("add", "sub", "mul"), row["calls"]):
        q.need(set(call) == {"action", "operation", "snapshot", "identity", "expected_sha256", "inputs_after"}
               and type(call["action"]) is int and call["action"] == action and call["operation"] == operation,
               "all actual calls in frozen operation order")
        q.need(call["inputs_after"] == row["initial"], "entire input snapshots and identities unchanged after this actual call")
        prediction = q.expected(sample, action, dtype=dtype, width=width)
        q.need(sample["expected"][str(action)] == prediction,
               (sample["id"], operation, "producer prediction independently recomputed with integer IEEE rounding"))
        q.need(call["expected_sha256"] == q.digest(prediction), "original prediction commitment")
        words += q.validate_snapshot(call["snapshot"], prediction)
        actual = call["identity"]
        check_identity(actual, dtype=dtype)
        q.need(all(actual[key] != old[key] for old in previous
                   for key in ("tensor_impl", "storage_impl", "python_object_id")),
               "outputs have distinct live Tensor and Storage identities")
        q.need(row["after_inputs_released"].get("out_" + operation)
               == {key: call[key] for key in ("snapshot", "identity")},
               "complete output bytes/geometry/identity survive input release")
        previous.append(actual)
    outputs = {"out_add", "out_sub", "out_mul"}
    inputs = {"left", "left_backing"} | (set() if sample["same_handle"] else {"right", "right_backing"})
    q.need(set(row["after_inputs_released"]) == outputs, "complete output lifetime observations")
    q.need(row["weak_alive_after_inputs"] == {name: name in outputs for name in inputs | outputs}
           and all(type(value) is bool for value in row["weak_alive_after_inputs"].values()),
           "all inputs/backings dead and all outputs live after input release")
    q.need(row["final_weak_alive"] == {name: False for name in inputs | outputs}
           and all(value is False for value in row["final_weak_alive"].values()), "complete final reclamation")
    q.need(Counter(row["collected_callbacks"]) == Counter(inputs | outputs), "exactly one callback per observed object")
    q.need(row["complete_lifetime"] is True and row["inputs_unchanged"] is True
           and type(row["actual_binary_calls"]) is int and row["actual_binary_calls"] == 3,
           "complete original successful producer observations")
    return words


def file_metadata(value, *, length, digest, suffix):
    q.need(set(value) == {"bytes", "sha256", "path", "device", "inode", "mode", "mtime_ns"},
           "complete original file metadata")
    q.need(value["bytes"] == length and value["sha256"] == digest and Path(value["path"]).is_absolute()
           and value["path"].endswith(suffix), "original exact byte identity and path")
    for key in ("bytes", "device", "inode", "mode", "mtime_ns"):
        q.natural(value[key], (key, "integer file identity"))
    q.need(value["inode"] > 0 and value["mode"] < 4096, "actual inode and POSIX permission bits")


def stream_digest(stream):
    hasher, length = hashlib.sha256(), 0
    for block in iter(lambda: stream.read(1 << 20), b""):
        hasher.update(block)
        length += len(block)
    return length, hasher.hexdigest()


def wheel_identity(path):
    path = Path(path)
    before = path.lstat()
    q.need(stat.S_ISREG(before.st_mode), "regular retained official wheel")
    with path.open("rb") as source:
        q.need(stream_digest(source) == (WHEEL_BYTES, WHEEL_SHA), "entire official Torch wheel bytes")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        for name, wanted in MEMBERS.items():
            q.need(names.count(name) == 1, (name, "one official wheel member"))
            with archive.open(name) as stream:
                q.need(stream_digest(stream) == wanted, (name, "entire pinned core member"))
    after = path.lstat()
    q.need(all(getattr(before, key) == getattr(after, key)
               for key in ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")),
           "wheel stable throughout complete independent read")
    return dict(bytes=WHEEL_BYTES, sha256=WHEEL_SHA,
                members={name: dict(bytes=size, sha256=digest) for name, (size, digest) in MEMBERS.items()})


def check_maps(raw, package):
    mapped, previous = {}, 0
    for line in raw.decode("utf-8").splitlines():
        fields = line.split(None, 5)
        q.need(len(fields) >= 5, "complete proc-map line")
        start, end = (int(value, 16) for value in fields[0].split("-"))
        q.need(previous <= start < end, "ordered nonoverlapping process mappings")
        previous = end
        if len(fields) < 6:
            continue
        mapped.setdefault(fields[5], []).append(fields)
    for name, item in package.items():
        if name.endswith(".py"):
            continue
        records = mapped.get(item["path"], [])
        q.need(records and any("x" in record[1] for record in records), (name, "actual executable library mapping"))
        for fields in records:
            major, minor = (int(value, 16) for value in fields[3].split(":"))
            q.need(int(fields[4]) == item["inode"]
                   and (major, minor) == (os.major(item["device"]), os.minor(item["device"])),
                   (name, "recorded loaded file device/inode matches mapping"))


def check_process(report, process, stdout, stderr):
    q.need(type(process["exit_code"]) is int and process["exit_code"] == 0
           and process["stdout_EOF"] is True and process["stderr_EOF"] is True and stderr == b"",
           "actual successful child and complete two-stream EOF")
    for name, raw in (("stdout", stdout), ("stderr", stderr)):
        q.need(process[name + "_bytes"] == len(raw) and process[name + "_sha256"] == q.sha(raw),
               (name, "complete original process stream"))
    q.need(type(process["child_process_id"]) is int and process["child_process_id"] > 0
           and process["child_process_id"] == report["process_id"] and process["host"] == report["host"],
           "report belongs to the captured actual child")
    q.need(process["ended_epoch"] >= process["started_epoch"] > 0, "actual process interval")
    q.need(stdout.endswith(b"\n"), "complete final reference stdout line")
    printed = [q.document(line) for line in stdout.splitlines()]
    q.need(printed[-1] == report, "original final stdout exactly equals report")
    expected = [dict(stage="actual-torch-f64-binary", completed=n, calls=3 * n) for n in range(28, 513, 28)]
    q.need(printed[:-1] == expected, "complete original reference progress sequence")


def verify(reference, wheel):
    reference = Path(reference)
    names = ("report.json", "process.json", "process.stdout", "process.stderr", "maps-before.txt",
             "maps-after.txt", "observations.jsonl.gz")
    q.need({path.name for path in reference.iterdir()} == set(names), "exact seven-file successful reference collection")
    raw = {name: q.read(reference / name, 32 << 20) for name in names}
    report, process = (q.document(raw[name]) for name in ("report.json", "process.json"))
    q.need(report["status"] == "PASS_DIRECT_RANKN_F64_BINARY_PINNED_TORCH_REFERENCE"
           and report["cases"] == report["lifetime_cases"] == 512 and report["calls"] == 1536
           and report["cases_sha256"] == POPULATION_SHA, "complete frozen reference scope")
    q.need(report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["python_version"].startswith("3.12.") and report["cpu_capability"] == "AVX2"
           and report["threads"] == report["interop_threads"] == 1
           and report["native_executed"] is False and report["full_pytorch_rewrite_complete"] is False,
           "exact CPU oracle profile and bounded claims")
    check_process(report, process, raw["process.stdout"], raw["process.stderr"])
    cases = samples()
    sources = report["source_files_before"]
    q.need(sources == report["source_files_after"] == process["source_files_before"] == process["source_files_after"]
           and set(sources) == {"rankn_f64_binary_v1/" + name for name in SOURCE_PINS}, "complete stable original producer source set")
    for name, digest in SOURCE_PINS.items():
        file_metadata(sources["rankn_f64_binary_v1/" + name], length=len(q.read(HERE / name)), digest=digest,
                      suffix="/rankn_f64_binary_v1/" + name)
    local = False
    q.need("schema" not in report, "fixed F64 reference producer schema")
    script = sources["rankn_f64_binary_v1/reference.py"]["path"]
    lock = report["lock"]
    q.need(set(lock) == {"path", "device", "inode", "flock", "held_before_torch_import"}
           and lock["flock"] == "LOCK_EX|LOCK_NB" and lock["held_before_torch_import"] is True,
           "original exclusive shared oracle lock observation")
    q.natural(lock["device"], "lock device")
    q.natural(lock["inode"], "lock inode", positive=True)
    q.need(Path(lock["path"]).is_absolute(), "absolute actual oracle lock")
    if not local:
        q.need(Path(lock["path"]) == Path(script).parents[2] / "build/strict-oracle.lock",
               "recorded fixed collector workspace lock identity")
    command = [report["executable"], "-I", "-B", script] + (["--child"] if local else [])
    command += ["--output", str(Path(report["observations"]["path"]).parent),
                "--wheel", report["wheel_before"]["wheel"]["path"], "--lock", lock["path"]]
    q.need(process["command"] == command, "exact original isolated child command")
    actual_wheel = wheel_identity(wheel)
    before = report["wheel_before"]
    q.need(before == report["wheel_after"] and set(before) == {"wheel", "members"}, "stable complete wheel record")
    file_metadata(before["wheel"], length=WHEEL_BYTES, digest=WHEEL_SHA, suffix=".whl")
    q.need(before["members"] == actual_wheel["members"], "every recorded core member matches actual official wheel")
    package = report["package_files_before"]
    q.need(package == report["package_files_after"] and set(package) == set(MEMBERS), "all three stable loaded core files")
    root = str(Path(package["torch/__init__.py"]["path"]).parent.parent)
    for name, (size, digest) in MEMBERS.items():
        file_metadata(package[name], length=size, digest=digest, suffix="/" + name)
        q.need(package[name]["path"] == root + "/" + name, "all loaded files in the same exact Torch package")
    for phase in ("before", "after"):
        check_maps(raw["maps-" + phase + ".txt"], package)
        if local:
            q.need(report["maps_" + phase + "_sha256"] == q.sha(raw["maps-" + phase + ".txt"]), "captured map bytes")
    scope = "pinned official wheel and three exact loaded members; not all installed dependencies"
    q.need(report["package_identity_scope"] == scope, "retain original limited package provenance scope")
    observations = raw["observations.jsonl.gz"]
    file_metadata(report["observations"], length=len(observations), digest=q.sha(observations), suffix="/observations.jsonl.gz")
    q.need(report["observations_sha256"] == q.sha(observations), "whole original observation archive")
    rows = q.gzip_lines(observations)
    q.need(len(rows) == len(cases), "every original reference record exactly once")
    words = sum(check_case(row, sample) for row, sample in zip(rows, cases))
    q.need(all(q.read(reference / name) == contents for name, contents in raw.items()), "all seven original files stable")
    result = dict(schema="heptatorch.rankn-f64-binary-independent-reference.v1",
                  status="PASS_DIRECT_RANKN_F64_BINARY_INDEPENDENT_REFERENCE",
                  cases=512, calls=1536, logical_words=words, lifetime_cases=512,
                  input_population_sha256=POPULATION_SHA, integer_ieee_rounding=True,
                  all_physical_output_bytes_verified=True, all_output_lifetimes_verified=True,
                  reference_origin="fresh portable process" if local else "fresh fixed F64 collector",
                  original_files={name: dict(bytes=len(contents), sha256=q.sha(contents)) for name, contents in raw.items()},
                  official_wheel=actual_wheel, package_identity_scope=scope,
                  input_immutability_scope="complete initial and per-call after snapshots and identities independently equal",
                  native_executed=False, torch_executed=False, actual_native_torch_comparison=False,
                  full_pytorch_rewrite_complete=False,
                  reader_sources={name: q.sha(q.read(HERE / name)) for name in ("read_reference.py", "independent.py")})
    return result, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reference", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    q.need(__debug__ and not args.output.exists(), "assertions enabled and fresh result path")
    result, unused = verify(args.reference, args.wheel)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
