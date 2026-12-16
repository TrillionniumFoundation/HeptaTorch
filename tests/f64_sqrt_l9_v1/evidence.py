"""Read every immutable actual-reference byte and join all three private process records."""
import json
from pathlib import Path
import struct

import binding
import population

def recorded_inputs(value, inputs):
    for path, pin in value["inputs"].items():
        inputs.bind(path, pin["sha256"])
        binding.need(inputs.records[str(Path(path).absolute())] == pin, "entire original input identity")

def process(root, label, inputs):
    directory = root / "processes" / label
    row = json.loads(inputs.bind(directory / "process.json"))
    request = json.loads(inputs.bind(directory / "request.json"))
    binding.need(row == json.loads(inputs.bind(directory / "runner.json"))
        and row["argv"] == request["argv"], "complete same actual process and argument vector")
    for channel in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + channel), row[channel + "_sha256"])
        binding.need(len(raw) == row[channel + "_bytes"], "entire actual process stream")
    binding.need(row["started"] is True and row["exit_code"] == 0 and row["stdout_EOF"] is True
        and row["stderr_EOF"] is True and row["stderr_bytes"] == 0 and not row["forced_cleanup"]
        and not row.get("timed_out") and not row.get("execution_error") and not row.get("error")
        and not row["cleanup_errors"] and not row["running_descendants_after_cleanup"]
        and not row["terminated_process_groups"], "complete clean actual reference process")
    return row, request

def read_reference(bundle, repository, inputs):
    bundle, repository = Path(bundle).resolve(strict=True), Path(repository).resolve(strict=True)
    outer = json.loads(inputs.bind(bundle / "report.json"))
    binding.need(outer["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_F64_SQRT51_REFERENCE"
        and outer["Torch_executed"] is True and outer["native_executed"] is False
        and outer["private_before_after_equal"] is True and outer["all_inputs_unchanged"] is True
        and Path(outer["repository"]).resolve() == repository, "whole actual reference suite")
    recorded_inputs(outer, inputs)
    root = bundle / "reference"
    before = binding.census(root, inputs)
    binding.need(before == outer["reference_inventory"], "entire original reference file and mode inventory")
    raw = inputs.bind(root / "report.json", outer["reference_report"]["sha256"])
    binding.need(binding.identity(raw) == outer["reference_report"], "complete actual reference report")
    report = json.loads(raw)
    binding.need(report["schema"] == "heptatorch.f64-sqrt-runtime2475.actual-reference.v1"
        and report["status"] == "OBSERVED_COMPLETE_FIXED_TORCH_F64_SQRT51"
        and report["cases"] == len(report["rows"]) == 51 and not report["failures"]
        and report["Torch_executed"] is True and report["native_executed"] is False
        and report["host_expected_values_computed"] is False and report["all_inputs_unchanged"] is True
        and report["rng_unchanged"] is True and report["cpu_capability"] == "AVX2"
        and report["requested_cpu_capability"] == "avx2" and report["torch_threads"] == 1,
        "all fixed fresh actual Torch observations")
    provenance = report["oracle_provenance"]
    binding.need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
        and all(v is True for v in provenance["checks"].values()), "eleven original actual oracle checks")
    recorded_inputs(report, inputs)
    private = [json.loads(inputs.bind(bundle / ("private-" + phase + ".json"))) for phase in ("before", "after")]
    binding.need(private[0] == private[1] == outer["private_environment"] and private[0]["wheel_members"] == 12567
        and private[0]["installation_files"] == 17482
        and private[0]["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
        and private[0]["complete_wheel_member_bytes_and_modes_verified"] is True,
        "entire original wheel/private environment before and after")
    prefix = Path(outer["private_prefix"]).resolve(strict=True)
    python = prefix / "bin/python3.12"
    records = {}
    for label in ("private-before", "reference", "private-after"):
        row, request = process(bundle, label, inputs)
        binding.need(request["cwd"] == str(repository) and row["argv"][:3] == [str(python), "-I", "-B"],
                     "same actual isolated private interpreter for every stage")
        if label == "reference":
            collector = Path(report["actual_process"]["argv"][3]).resolve(strict=True)
            binding.need(collector.name == "reference.py" and binding.identity(inputs.bind(collector,
                "0a76881935c0f74a7d8f3293f2c3a8ea85f7f8ec629e65ecd5777e737dbde90d")) ==
                dict(bytes=6403, sha256="0a76881935c0f74a7d8f3293f2c3a8ea85f7f8ec629e65ecd5777e737dbde90d"),
                "entire fixed original actually executed collector")
            wanted = [str(python), "-I", "-B", str(collector), "--repository", str(repository),
                "--private-prefix", str(prefix), "--population", str(bundle / "population.json"), "--output", str(root)]
            binding.need(row["argv"] == wanted == report["actual_process"]["argv"]
                and row["pid"] == report["actual_process"]["pid"], "exact actually executed collector and PID")
        else:
            wanted = [str(python), "-I", "-B", str(repository / "tests/rankn_float_copysign_v1/reference_environment.py"),
                "--prefix", str(prefix), "--wheel", str(prefix / "pytorch-reference-wheel.whl"),
                "--copied-manifest", outer["copied_manifest"], "--output", str(bundle / (label + ".json"))]
            binding.need(row["argv"] == wanted, "complete original private custodian argv")
        records[label] = row
    binding.need(outer["stages"] == [dict(stage=label, receipt=records[label]) for label in ("private-before", "reference", "private-after")],
                 "whole original private process census")
    binding.need(report["actual_process"]["python"] == dict(path=str(python), **binding.identity(inputs.bind(python))),
                 "same actual interpreter entire bytes")
    generated = population.make()
    pop_raw = population.json_bytes(generated)
    binding.need(inputs.bind(root / "population.json", binding.POPULATION) == pop_raw
        == inputs.bind(bundle / "population.json", binding.POPULATION)
        and report["population"] == outer["population"] == population.summary(generated), "complete frozen population identity")
    blob_names = set()
    def blob(pin):
        binding.need(set(pin) == {"path", "bytes", "sha256"} and pin["path"] == "blobs/" + pin["sha256"] + ".bin",
                     "canonical whole actual observation blob")
        raw = inputs.bind(root / pin["path"], pin["sha256"])
        binding.need(len(raw) == pin["bytes"], "entire actual blob")
        blob_names.add(pin["path"])
        return raw
    for index, (spec, row) in enumerate(zip(generated["cases"], report["rows"])):
        binding.need(row == json.loads(inputs.bind(root / ("case-%04d.json" % index))) and row["spec"] == spec
            and row["index"] == index and all(row[k] is True for k in ("accepted", "input_unchanged", "rng_unchanged", "fresh_tensor", "fresh_storage")),
            "every complete frozen input and actually observed output")
        logical = struct.pack("<%dQ" % len(spec["logical_words"]), *spec["logical_words"])
        storage = struct.pack("<%dQ" % len(spec["storage_words"]), *spec["storage_words"])
        binding.need(blob(row["input"]["logical"]) == logical and blob(row["input"]["storage"]) == storage,
                     "literal input words including all physical padding")
        for field in ("logical", "storage"):
            blob(row["result"][field])
    wanted_files = {"report.json", "population.json", "maps-before.txt", "maps-after.txt", "rng-before.bin", "rng-after.bin"}
    wanted_files |= {"case-%04d.json" % i for i in range(51)} | blob_names
    binding.need(set(before) == wanted_files, "all and only complete actual reference files")
    binding.need(inputs.bind(root / "rng-before.bin") == inputs.bind(root / "rng-after.bin"), "whole actual RNG state unchanged")
    binding.need(binding.census(root, inputs) == before, "every actual reference file unchanged")
    return dict(report=report, blob=blob, report_identity=binding.identity(raw), root=root, suite=outer,
                complete_reference_inventory=before, original_processes=records)
