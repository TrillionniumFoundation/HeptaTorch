"""Read all 1,156 captured actual calls; no Torch import or result model."""
import argparse
import gzip
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_reference_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
PRODUCER = "1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd"
RESOURCE = "7c47b7eb43230451f1caeab37241bc33684f8d27e973c4525c81dd84507d92e7"
OPERATORS = ("logical_not_", "bitwise_not_")
SNAPSHOT_KEYS = {"shape", "strides", "offset", "numel", "element_bytes", "dtype", "physical_hex",
                 "logical_words", "version", "requires_grad", "grad_fn"}
IDENTITY_KEYS = {"tensor_impl", "storage_impl", "data_pointer", "storage_pointer"}


def snapshot(row, recipe):
    c.need(set(row) == SNAPSHOT_KEYS, "complete actual snapshot field population")
    width = {1: 1, 2: 8}[recipe["dtype"]]
    c.need(row["shape"] == recipe["shape"] and row["strides"] == recipe["strides"]
           and row["offset"] == recipe["offset"] and row["numel"] == math.prod(recipe["shape"])
           and row["element_bytes"] == width and row["dtype"] == {1: "torch.bool", 2: "torch.int64"}[recipe["dtype"]]
           and row["requires_grad"] is False and row["grad_fn"] is None, "all actual geometry/dtype/AD fields")
    raw = bytes.fromhex(row["physical_hex"])
    c.need(len(raw) == len(bytes.fromhex(recipe["physical_hex"])) and len(raw) % width == 0, "complete original Storage extent")
    words = []
    for coordinates in itertools.product(*(range(size) for size in recipe["shape"])):
        address = width * (recipe["offset"] + sum(i * stride for i, stride in zip(coordinates, recipe["strides"])))
        c.need(0 <= address <= len(raw) - width, "every actual logical element lies in the full Storage")
        words.append(raw[address:address + width].hex())
    c.need(row["logical_words"] == words, "all literal logical bytes agree with complete actual Storage")
    c.need(type(row["version"]) is int and row["version"] >= 0, "actual Version counter")
    return row


def record(row, recipe, operator):
    keys = {"id", "operator", "original_recipe", "initial", "initial_identity", "alias_identity", "base_identity",
            "events", "alias_before_parent_release", "alias_after_parent_release"}
    c.need(set(row) == keys and row["id"] == recipe["id"] and row["operator"] == operator
           and row["original_recipe"] == recipe, "every complete actual record and ordered recipe identity")
    initial = snapshot(row["initial"], recipe)
    c.need(initial["physical_hex"] == recipe["physical_hex"] and initial["version"] == 0, "literal initial whole Storage/version")
    for name in ("initial_identity", "alias_identity", "base_identity"):
        value = row[name]
        c.need(set(value) == IDENTITY_KEYS and all(type(v) is int and v >= 0 for v in value.values())
               and all(value[k] > 0 for k in ("tensor_impl", "storage_impl", "storage_pointer")), "all recorded actual pointer identities")
    original, alias, base = (row[name] for name in ("initial_identity", "alias_identity", "base_identity"))
    c.need(len({original["tensor_impl"], alias["tensor_impl"], base["tensor_impl"]}) == 3,
           "actual TensorImpl identities are separate, not Python weakref identities")
    c.need(original["storage_impl"] == alias["storage_impl"] == base["storage_impl"]
           and original["storage_pointer"] == alias["storage_pointer"] == base["storage_pointer"]
           and original["data_pointer"] == alias["data_pointer"], "all actual aliases share the full backing Storage")
    if initial["numel"]:
        c.need(original["data_pointer"] == original["storage_pointer"] + recipe["offset"] * initial["element_bytes"],
               "actual nonempty data pointer and byte offset")
    else:
        c.need(original["data_pointer"] == 0, "actual empty Tensor data pointer")
    c.need(len(row["events"]) == 2, "both original actual invocations retained")
    previous, successes, failures = initial, 0, 0
    addressed = set()
    width = initial["element_bytes"]
    for coordinates in itertools.product(*(range(size) for size in recipe["shape"])):
        first = width * (recipe["offset"] + sum(i * stride for i, stride in zip(coordinates, recipe["strides"])))
        addressed.update(range(first, first + width))
    for iteration, event in enumerate(row["events"], 1):
        base_keys = {"iteration", "status", "before", "after", "alias_before", "alias_after", "same_input_identity", "same_alias_identity", "same_base_identity"}
        extras = {"result", "return_is_self", "result_identity"} if event["status"] == "success" else {"error_type", "message"}
        c.need(set(event) == base_keys | extras and event["iteration"] == iteration, "complete ordered actual event fields")
        c.need(all(event[key] is True for key in ("same_input_identity", "same_alias_identity", "same_base_identity")),
               "original input, alias and base physical identities remain identical")
        for name in ("before", "after", "alias_before", "alias_after"):
            snapshot(event[name], recipe)
        c.need(event["before"] == event["alias_before"] == previous and event["after"] == event["alias_after"],
               "every actual alias sees the same complete data and Version")
        expanded = initial["numel"] != 0 and any(size > 1 and stride == 0 for size, stride in zip(recipe["shape"], recipe["strides"]))
        if event["status"] == "success":
            successes += 1
            c.need(not expanded and event["return_is_self"] is True and event["result_identity"] == original
                   and snapshot(event["result"], recipe) == event["after"]
                   and event["after"]["version"] == previous["version"] + 1,
                   "actual successful operation returns itself and increments shared Version once, including empty")
            before, after = bytes.fromhex(previous["physical_hex"]), bytes.fromhex(event["after"]["physical_hex"])
            c.need(all(a == b for i, (a, b) in enumerate(zip(before, after)) if i not in addressed),
                   "all actual bytes outside written logical addresses remain unchanged")
        else:
            failures += 1
            c.need(event["status"] == "error" and expanded and event["error_type"] == "RuntimeError"
                   and event["message"] == "unsupported operation: more than one element of the written-to tensor refers to a single memory location. Please clone() the tensor before performing the operation."
                   and event["after"] == previous, "complete actual zero-stride failure and unchanged Storage/version")
        previous = event["after"]
    c.need(snapshot(row["alias_before_parent_release"], recipe) == snapshot(row["alias_after_parent_release"], recipe) == previous,
           "complete alias survives release of original Tensor, base and backing object")
    return successes, failures


def read(reference, control, lock_path):
    reference, control, lock_path = Path(reference).absolute(), Path(control).absolute(), Path(lock_path).absolute()
    lock = c.read(lock_path)
    c.need(lock["schema"] == "heptatorch.inplace-not.fixed-actual-reference.v1"
           and lock["producer_sha256"] == PRODUCER, "explicit fixed whole actual reference lock")
    before = dict(reference=c.inventory(reference), control=c.inventory(control))
    for root, name in ((reference, "reference"), (control, "control")):
        actual = {relative: {k: row[k] for k in ("bytes", "sha256")} for relative, row in c.inventory(root).items()}
        c.need(actual == lock[name], (name, "every complete original file and no substituted or omitted members"))
    c.need(lock["complete_original_modes"] == {group: {name: row["mode"] for name, row in files.items()}
           for group, files in before.items()}, "all original raw reference and process file modes match the frozen execution")
    c.need({path: c.identity(path) for path in lock["current_lock_producers"]} == lock["current_lock_producers"],
           "all complete original freezer and reference-reader sources remain present and unchanged")
    producer = HERE / "discover_reference.py"
    c.need(c.identity(producer)["sha256"] == PRODUCER and producer.read_bytes() == (reference / "producer.py").read_bytes(),
           "complete fixed actual collector source")
    original = c.load(producer, "inplace_fixed_original_recipe_generator")
    recipes = c.read(reference / "cases.json")
    c.need(recipes == original.cases() and len(recipes) == 289, "all 289 complete original recipes, no filtering")
    with gzip.open(reference / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    c.need(len(rows) == 578, "all complete gzip records and CRC/EOF")
    successes = failures = 0
    for number, (recipe, operator) in enumerate(itertools.product(recipes, OPERATORS)):
        success, failure = record(rows[number], recipe, operator)
        successes += success
        failures += failure
    report = c.read(reference / "report.json")
    c.need(report["schema"] == "heptatorch.inplace-not.actual-discovery.v1"
           and report["status"] == "PASS_COMPLETE_ACTUAL_DISCOVERY_CAPTURE"
           and report["cases"] == len(recipes) == 289 and report["observation_rows"] == len(rows) == 578
           and report["actual_Torch_calls"] == successes + failures == 1156
           and report["successful_calls"] == successes == 1140 and report["failed_calls"] == failures == 16,
           "entire actual call population, including all failures")
    errors = [dict(id=row["id"], operator=row["operator"], events=[event for event in row["events"] if event["status"] == "error"])
              for row in rows if any(event["status"] == "error" for event in row["events"])]
    c.need(report["errors"] == errors and len(errors) == 8, "all original error records retained, not relabeled")
    c.need(report["torch_version"] == original.TORCH_VERSION and report["torch_git"] == original.TORCH_GIT
           and report["cpu_capability"] == "AVX2" and report["python"].startswith("3.12.")
           and report["native_executed"] is report["numerical_native_qualification"] is report["full_pytorch_rewrite_complete"] is False,
           "actual fixed Torch identity and honest original qualification scope")
    c.need(report["outputs"] == {k: v for k, v in lock["reference"].items() if k != "report.json"}, "complete original output inventory")
    loaded = report["loaded_members_before"]
    c.need(loaded == report["loaded_members_after"] and len(loaded) == 3, "all three actual loaded Torch members before/after")
    c.need({Path(p).name for p in loaded} == {"__init__.py", "_C.cpython-312-x86_64-linux-gnu.so", "libtorch_cpu.so"},
           "complete originally recorded library population")
    current = {}
    for path, expected in loaded.items():
        c.need(c.identity(path) == expected, (path, "every byte of the actual loaded member remains available and unchanged"))
        st = Path(path).stat()
        current[path] = dict(expected, device=st.st_dev, inode=st.st_ino, mode=st.st_mode & 0o7777,
                             mtime_ns=st.st_mtime_ns)
        if Path(path).suffix == ".so":
            for name in ("maps-before.txt", "maps-after.txt"):
                mappings = [line.split(None, 5) for line in (reference / name).read_text().splitlines()]
                selected = [line for line in mappings if len(line) == 6 and line[5] == path]
                c.need(selected and any("x" in line[1] for line in selected), (path, name, "actual executable loaded mapping"))
                for line in selected:
                    major, minor = (int(part, 16) for part in line[3].split(":"))
                    c.need(os.makedev(major, minor) == st.st_dev and int(line[4]) == st.st_ino,
                           (path, name, "current complete file retains the recorded physical mapping identity"))
    installation = lock["installation_proof"]
    c.need(c.identity(installation["path"]) == {k: installation[k] for k in ("bytes", "sha256")}, "complete original installation proof")
    install = c.read(installation["path"])
    c.need(install["status"] == "PASS_COMPLETE_FIXED_ORACLE_INSTALLATION" and install["fresh_install"] is True
           and install["copied_old_environment"] is False and install["full_wheel_crc_verified"] is True
           and install["full_wheel_member_count"] == 13337 and install["immutable_installed_members"] == 12567,
           "prior complete fixed-wheel installation proof, not a new installation assertion")
    process = c.read(control / "process.json")
    request = c.read(control / "request.json")
    argv = [report["interpreter"], "-I", "-B", request["argv"][3], "--output", lock["recorded_reference_root"], "--oracle-lock", request["argv"][-1]]
    c.need(process["argv"] == request["argv"] == argv and str(reference) == lock["recorded_reference_root"]
           and str(control) == lock["recorded_control_root"] and c.identity(argv[3])["sha256"] == PRODUCER,
           "real original executable/collector argv and physical output paths, no rewritten process record")
    c.need(request["source_sha256"] == "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
           and request["wrapper_sha256"] == RESOURCE and c.identity(HERE / "discovery_resource.py")["sha256"] == RESOURCE,
           "complete original resource/PID/EOF supervisor source identities")
    c.need(process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
           and process["exit_code"] == process["stderr_bytes"] == 0 and process["forced_cleanup"] is False
           and process["cleanup_errors"] == process["running_descendants_after_cleanup"] == []
           and not process.get("resource_violation") and not process.get("timed_out")
           and process["timeout_seconds"] == 300 and 0 < process["elapsed_seconds"] < 300
           and any(row["pid"] == process["pid"] and row["start_ticks"] > 0 for row in process["tracked_processes"]),
           "complete real process lifetime, both EOF streams and original timeout")
    for name in ("stdout", "stderr"):
        c.need(c.identity(control / "process" / ("runner." + name)) == dict(bytes=process[name + "_bytes"], sha256=process[name + "_sha256"]),
               (name, "full real process stream"))
    terminal = json.loads((control / "process/runner.stdout").read_text())
    c.need(terminal == {key: report[key] for key in ("status", "cases", "observation_rows", "actual_Torch_calls", "successful_calls", "failed_calls")},
           "actual original stdout terminal joins all captured calls")
    resources = c.read(control / "process/resource-report.json")
    c.need(resources["actual_process_resource_violation"] is resources["final_resource_violation"] is None
           and resources["profile"] == request["profile"] and resources["sample_count"] > 0, "original bounded discovery resource evidence")
    c.need(c.inventory(reference) == before["reference"] and c.inventory(control) == before["control"], "all original reference/control bytes and modes unchanged")
    proof = dict(schema="heptatorch.inplace-not.complete-actual-reference-reader.v1",
        status="PASS_COMPLETE_289_RECIPES_1156_ACTUAL_CALLS_AND_PHYSICAL_REFERENCE", cases=289, records=578,
        actual_calls=1156, successes=1140, expected_errors=16, all_original_error_records_retained=True,
        original_reference=before, complete_report=c.identity(reference / "report.json"),
        current_loaded_members=current, historical_installation_proof=installation, actual_process=process,
        current_reader_source=c.identity(Path(__file__)), original_producer=c.identity(producer),
        source_lock=dict(path=str(lock_path), **c.identity(lock_path)), actual_Torch_executed_by_reader=False,
        native_executed_by_reader=False, prior_discovery_reused_without_changing_any_observation=True)
    return rows, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--reference-control", type=Path, required=True)
    parser.add_argument("--reference-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated ordinary reader with all assertions")
    _, proof = read(args.reference, args.reference_control, args.reference_lock)
    c.save(args.output, proof)
    print(json.dumps({k: proof[k] for k in ("status", "cases", "records", "actual_calls")}, sort_keys=True))


if __name__ == "__main__":
    main()
