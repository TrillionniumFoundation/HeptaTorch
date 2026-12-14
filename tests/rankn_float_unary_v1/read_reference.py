"""Pure complete reader for the source-bound official unary Torch reference."""
import collections
import gzip
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), result.__dict__)
    return result


def read(directory):
    pin = module(HERE / "reference_identity.py", "unary_reference_read_identity")
    fixtures, samples = pin.load_cases()
    report = json.loads((directory / "report.json").read_bytes())
    process = json.loads((directory / "process.json").read_bytes())
    pin.need(report["schema"] == "heptatorch.rankn-float-unary.reference.v1"
             and report["status"] == "PASS_DIRECT_RANKN_FLOAT_UNARY_PINNED_TORCH_REFERENCE"
             and report["torch_executed"] is True and report["native_executed"] is False
             and report["full_pytorch_rewrite_complete"] is False, "bounded actual reference claims")
    pin.need(report["torch_version"] == pin.TORCH_VERSION and report["torch_git"] == pin.TORCH_GIT
             and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
             "fixed actual CPU reference identity and execution mode")
    pin.need(process["exit_code"] == 0 and process["stderr_bytes"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and process["child_process_id"] == report["process_id"], "exact reference process exit and EOF")
    for stream in ("stdout", "stderr"):
        observed = pin.file_identity(directory / ("process." + stream))
        pin.need(observed["sha256"] == process[stream + "_sha256"] and observed["bytes"] == process[stream + "_bytes"],
                 "whole original reference " + stream)
    pin.need(json.loads((directory / "process.stdout").read_bytes().splitlines()[-1]) == report, "report matches captured actual stdout")
    pin.need(report["source_files_before"] == report["source_files_after"]
             == process["source_files_before"] == process["source_files_after"], "all reference source snapshots stable")
    current = pin.source_identities()
    pin.need(set(current) == set(report["source_files_before"]), "complete collector source inventory")
    for path, identity in current.items():
        pin.need(all(identity[key] == report["source_files_before"][path][key] for key in ("bytes", "sha256")),
                 "complete source matches executed reference " + path)
    wheel, loaded = report["official_wheel_before"], report["loaded_members_before"]
    pin.need(wheel == report["official_wheel_after"] and loaded == report["loaded_members_after"], "whole reference/wheel observations stable")
    pin.need(wheel["wheel"]["sha256"] == pin.WHEEL_SHA and wheel["wheel"]["bytes"] == pin.WHEEL_BYTES,
             "actual complete fixed wheel identity")
    pin.need(set(wheel["members"]) == set(loaded) == set(pin.MEMBERS), "exact three loaded core members")
    for name, (size, digest) in pin.MEMBERS.items():
        for record in (wheel["members"][name], loaded[name]):
            pin.need(record["bytes"] == size and record["sha256"] == digest, "actual loaded bytes equal official member " + name)
    for suffix in ("before", "after"):
        mapping = directory / ("maps-" + suffix + ".txt")
        pin.need(pin.file_identity(mapping)["sha256"] == report["maps_" + suffix + "_sha256"]
                 and loaded["torch/lib/libtorch_cpu.so"]["path"] in mapping.read_text(), "exact executable mappings " + suffix)
    pin.need(report["lock"]["held_before_torch_import"] is True and report["lock"]["flock"] == "LOCK_EX|LOCK_NB",
             "shared lock held before import")
    path = directory / "observations.jsonl.gz"
    pin.need(pin.file_identity(path)["sha256"] == report["observations_sha256"], "complete observation archive hash")
    rows = [json.loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]
    pin.need(len(rows) == report["cases"] == 570 and report["calls"] == 1710
             and report["cases_sha256"] == pin.POPULATION_SHA == fixtures.digest(samples), "entire immutable population")
    for sample, row in zip(samples, rows):
        pin.need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample), "literal case identity")
        pin.need(row["initial"]["snapshot"] == fixtures.snapshot(sample["input"]), "every physical input byte")
        pin.need(row["actual_unary_calls"] == 3 and row["complete_lifetime"] is True
                 and row["inputs_unchanged"] is True and len(row["calls"]) == 3, "all operations/lifetimes recorded")
        for (action, operation), call in zip(fixtures.ACTIONS.items(), row["calls"]):
            pin.need(call["action"] == action and call["operation"] == operation
                     and call["expected_sha256"] == fixtures.digest(sample["expected"][str(action)]), "exact unary call")
            for field, expected in sample["expected"][str(action)].items():
                pin.need(call["snapshot"][field] == expected, "independent class prediction " + field)
            observed = call["snapshot"]
            physical = bytes.fromhex(observed["physical_hex"])
            pin.need(len(physical) == observed["storage_bytes"] == observed["numel"] * observed["width"]
                     and observed["offset"] == observed["version"] == 0 and observed["is_view"] is False,
                     "fresh dense physical output with zero offset/version")
            reconstructed = fixtures.snapshot(dict(dtype=sample["input"]["dtype"], width=observed["width"],
                                                   shape=observed["shape"], strides=observed["strides"], offset=0,
                                                   storage_elements=observed["numel"], physical_hex=physical.hex()))
            pin.need(reconstructed == observed, "entire logical output reconstructed independently from physical bytes")
            pin.need(call["input_after"] == row["initial"], "entire input unchanged after every operation")
            pin.need(row["after_input_released"]["out_" + operation]
                     == {key: call[key] for key in ("snapshot", "identity")}, "output bytes/identity survive input")
            identity = call["identity"]
            pin.need(identity["version"] == 0 and identity["requires_grad"] is False
                     and identity["is_leaf"] is True and identity["is_view"] is False
                     and identity["grad_fn"] is None and identity["device"] == "cpu"
                     and identity["layout"] == "torch.strided" and identity["is_conj"] is False
                     and identity["is_neg"] is False, "full noAD output identity")
            pin.need(identity["tensor_impl"] != row["initial"]["identity"]["tensor_impl"]
                     and identity["storage_impl"] != row["initial"]["identity"]["storage_impl"], "fresh output allocation")
        for field in ("tensor_impl", "storage_impl"):
            pin.need(len({call["identity"][field] for call in row["calls"]}) == 3, "three independent output " + field)
        names = {"input", "input_backing", "out_neg", "out_abs", "out_sign"}
        pin.need(set(row["final_weak_alive"]) == names and not any(row["final_weak_alive"].values())
                 and collections.Counter(row["collected_callbacks"]) == collections.Counter(names), "all original weak lifetimes complete")
        pin.need(row["weak_alive_after_input"] == {name: name.startswith("out_") for name in names},
                 "independent outputs retain no input ownership")
    return report, rows
