#!/usr/bin/env python3
"""Read the complete ordinary gather Torch record without importing Torch."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name):
    path = HERE / (name + ".py")
    raw = path.read_bytes()
    need((len(raw), sha(raw)) == tuple(SOURCE_PINS[path.name]), "frozen reference source " + name)
    spec = importlib.util.spec_from_file_location("gather_reference_audit_" + name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def json_file(path):
    return json.loads(path.read_text())


def expected_input(recipe):
    raw, width = bytes.fromhex(recipe["physical_hex"]), recipe["width"]
    logical = bytearray()
    for point in itertools.product(*(range(size) for size in recipe["shape"])):
        index = recipe["offset"] + sum(i * step for i, step in zip(point, recipe["strides"]))
        need(0 <= index < recipe["storage_elements"], "fixed legal source address")
        logical.extend(raw[index*width:(index+1)*width])
    return dict(dtype="torch." + recipe["dtype_name"], width=width, shape=recipe["shape"],
                strides=recipe["strides"], offset=recipe["offset"], numel=math.prod(recipe["shape"]),
                physical_hex=raw.hex(), logical_hex=logical.hex(), storage_bytes=len(raw))


def detached_identity(identity):
    need(identity["device"] == "cpu" and identity["layout"] == "torch.strided"
         and identity["requires_grad"] is False and identity["grad_fn"] is None
         and identity["is_leaf"] is True and identity["is_view"] is False
         and identity["version"] == 0 and identity["base_tensor_impl"] is None
         and identity["base_identity"] is None and identity["is_conj"] is False
         and identity["is_neg"] is False and identity["base_is_same_input"] is False
         and identity["base_impl_is_same_input"] is False,
         "actual CPU detached nonview identity")
    need(type(identity["tensor_impl"]) is int and identity["tensor_impl"] > 0
         and type(identity["storage_impl"]) is int and identity["storage_impl"] > 0,
         "actual Tensor and Storage implementation identities")


SOURCE_PINS = {
    "cases.py": [
        6593,
        "1d89f8dcdf185a6557f991379d5550127e2f17a72234e8bc95ce395dd264f96f"
    ],
    "reference.py": [
        14000,
        "391475f6722aaf099cb673112a456a3508eeac02f788ebad90481ff225d09944"
    ],
    "reference_identity.py": [
        5050,
        "cbca373ad86a89fc6c4ff599705951ae9c13d18d383d218d30bf5838821b5b96"
    ],
    "collect_reference.py": [
        3495,
        "a01fda2b57988425192a28f22cb358af217703c3d97bf692877cda1b74a37a38"
    ]
}

def verify(reference):
    pin, cases = load("reference_identity"), load("cases")
    rows = cases.population()
    need(len(rows) == 4710 and cases.digest(rows) == pin.POPULATION_SHA,
         "fixed complete ordinary input population")
    report = json_file(reference / "report.json")
    process = json_file(reference / "process.json")
    need(report["status"] == "PASS_RANKN_GATHER_PINNED_TORCH_REFERENCE"
         and report["cases"] == report["calls"] == report["successes"] == 4710
         and report["errors"] == 0 and report["native_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False, "complete actual reference scope")
    need(report["cases_sha256"] == pin.POPULATION_SHA and report["literal_sha256"] == pin.LITERAL_SHA,
         "input and independent coordinate identities")
    need(report["source_files_before"] == report["source_files_after"]
         == process["source_files_before"] == process["source_files_after"], "source identities stable across child")
    originals = report["source_files_before"]
    need(set(originals) == {"rankn_gather/" + name for name in SOURCE_PINS}, "complete original producer population")
    for name, expected in SOURCE_PINS.items():
        raw = (HERE / name).read_bytes()
        need((len(raw), sha(raw)) == tuple(expected), "current frozen producer " + name)
        recorded = originals["rankn_gather/" + name]
        need((recorded["bytes"], recorded["sha256"]) == tuple(expected), "executed producer " + name)
    stdout, stderr = [(reference / ("process." + name)).read_bytes() for name in ("stdout", "stderr")]
    need(process["exit_code"] == 0 and process["stdout_EOF"] is process["stderr_EOF"] is True
         and stderr == b"", "original reference process exit and full EOF")
    for name, raw in (("stdout", stdout), ("stderr", stderr)):
        need(process[name + "_bytes"] == len(raw) and process[name + "_sha256"] == sha(raw),
             "entire original process " + name)
    need(json.loads(stdout.splitlines()[-1]) == report, "actual child stdout/report binding")
    need(report["process_id"] == process["child_process_id"] > 0
         and process["wrapper_process_id"] > 0 and process["command"][0] == report["executable"],
         "actual child and wrapper process identity")
    need(report["torch_version"] == pin.TORCH_VERSION and report["torch_git"] == pin.TORCH_GIT
         and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1
         and report["python_version"].startswith("3.12."), "exact Torch execution environment")
    lock = report["lock"]
    need(lock["path"] == pin.LOCK_PATH and lock["flock"] == "LOCK_EX|LOCK_NB"
         and lock["held_before_torch_import"] is True and lock["inode"] > 0 and lock["device"] > 0,
         "canonical nonblocking oracle lock recorded")
    wheel = report["wheel_before"]
    need(wheel == report["wheel_after"]
         and (wheel["wheel"]["bytes"], wheel["wheel"]["sha256"]) == (pin.WHEEL_BYTES, pin.WHEEL_SHA),
         "exact stable official CPU wheel")
    package = report["package_files_before"]
    need(package == report["package_files_after"] and set(package) == set(wheel["members"]) == set(pin.MEMBERS),
         "complete three-member loaded package identity")
    torch_root = Path(package["torch/__init__.py"]["path"]).parent
    for member, expected in pin.MEMBERS.items():
        need((wheel["members"][member]["bytes"], wheel["members"][member]["sha256"]) == expected,
             "exact wheel member " + member)
        loaded = package[member]
        need((loaded["bytes"], loaded["sha256"]) == expected and Path(loaded["path"]) == torch_root.parent / member,
             "exact loaded member " + member)
    for name in ("maps-before.txt", "maps-after.txt"):
        need(package["torch/lib/libtorch_cpu.so"]["path"] in (reference / name).read_text(),
             "loaded pinned CPU library in original process maps")
    observations = reference / "observations.jsonl.gz"
    raw = observations.read_bytes()
    need(sha(raw) == report["observations_sha256"] == report["observations"]["sha256"]
         and len(raw) == report["observations"]["bytes"], "complete original observation stream")
    output_rows = []
    count = 0
    with gzip.open(observations, "rt") as stream:
        for number, line in enumerate(stream):
            need(number < len(rows), "no extra actual gather call")
            record, row = json.loads(line), rows[number]
            need(record["case"] == row and record["status"] == "success", "exact normal reference request order")
            source, index = record["source"], record["indices"]
            need(source == expected_input(row["source"]) and index == expected_input(row["indices"]),
                 "actual input snapshots match fixed recipes")
            need(source == record["source_after"] and index == record["indices_after"]
                 and record["source_identity"] == record["source_identity_after"]
                 and record["indices_identity"] == record["indices_identity_after"]
                 and record["inputs_unchanged"] is True, "both actual inputs and Versions unchanged")
            source_id, index_id, result_id = [record[key] for key in ("source_identity", "indices_identity", "result_identity")]
            for identity in (source_id, index_id, result_id):
                detached_identity(identity)
            need(result_id["contiguous"] is True and record["output_tensor_and_storage_fresh"] is True
                 and len({source_id["tensor_impl"], index_id["tensor_impl"], result_id["tensor_impl"]}) == 3
                 and len({source_id["storage_impl"], index_id["storage_impl"], result_id["storage_impl"]}) == 3,
                 "actual fresh output Tensor and Storage")
            actual, expected = record["result"], cases.literal(row)
            keys = ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex")
            need(all(actual[key] == expected[key] for key in keys)
                 and actual["dtype"] == "torch." + expected["dtype_name"]
                 and record["coordinate_expectation_matches"] is True,
                 "actual output bytes and metadata match independent coordinates")
            normalized = {key: actual[key] for key in keys}
            normalized.update(dtype=row["source"]["dtype"], version=result_id["version"],
                              is_view=result_id["is_view"], base_present=result_id["base_tensor_impl"] is not None)
            output_rows.append(dict(id=row["id"], result=normalized))
            count = number + 1
    need(count == 4710 and report["input_unchanged_checks"] == 9420 and report["fresh_output_checks"] == 4710,
         "all actual normal calls and identity checks")
    return dict(status="PASS_RANKN_GATHER_REFERENCE_ARCHIVE_AUDIT", cases=count, actual_torch_calls=count,
                physical_output_population_sha256=cases.digest(output_rows),
                population_sha256=pin.POPULATION_SHA, literal_sha256=pin.LITERAL_SHA,
                reference_report_sha256=sha((reference / "report.json").read_bytes()),
                reference_process_sha256=sha((reference / "process.json").read_bytes()),
                observations_sha256=sha(raw), source_files=SOURCE_PINS,
                native_executed=False, torch_executed=False, original_reference_executed_torch=True,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--native-pure", type=Path)
    args = parser.parse_args()
    need(__debug__, "archive audit requires assertions enabled")
    result = verify(args.reference.resolve())
    if args.native_pure is not None:
        raw = args.native_pure.read_bytes()
        native = json.loads(raw)
        need(native["status"] == "PASS_RANKN_GATHER_ORDINARY_PURE_REPLAY"
             and native["cases"] == native["gather_calls"] == 4710
             and native["frames"] == 23624 and native["owner_observations"] == 28260
             and native["all_requests_reconstructed"] is native["all_owner_bytes_verified"]
             is native["all_lifetimes_reclaimed"] is True, "complete prior independent native replay")
        need(native["source_sha256"] == "26692fff33637c5adaf44337db73203de78fe0287d46ecbfd3bf6e17f919c264"
             and native["native_sha256"] == "beb107c7c7f35e52137bbd062d878e71c43b0684570fb4f3132cf9787b7e7aa0"
             and native["reader_sha256"] == "e7dfcdb3edeaef8a6287d9cf1033bf0efd06dee80eb95190ee92fc3d344efb3b",
             "exact previously audited gather core and reader")
        for key in ("physical_output_population_sha256", "population_sha256", "literal_sha256"):
            need(native[key] == result[key], "all native physical results equal actual Torch: " + key)
        result.update(status="PASS_RANKN_GATHER_NATIVE_AND_ACTUAL_TORCH_AGREEMENT",
                      native_pure_report_sha256=sha(raw),
                      native_execution_report_sha256=native["execution_report_sha256"],
                      native_source_sha256=native["source_sha256"], native_image_sha256=native["native_sha256"],
                      actual_torch_reference_compared=True, compared_native_outputs=4710)
    else:
        result["actual_torch_reference_compared"] = False
    result["reader_sha256"] = sha(Path(__file__).read_bytes())
    need(not args.output.exists(), "fresh archive audit report")
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
