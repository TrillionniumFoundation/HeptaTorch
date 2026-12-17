"""Full original base289 and float238 readers against their actual fresh H physical files."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fresh_inplace_complete_source", HERE / "source.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
c = s.c
_CONTEXT = None


def configure(args, runtime_root=None):
    global _CONTEXT
    value = c.read(args.reference_lock)
    c.need(value["schema"] == "heptatorch.inplace-fresh-reference.fixed-execution.v1",
           "explicit distinct fresh H reference execution lock")
    config = value["config"]
    c.need(str(Path(args.reference).absolute()) == config["base_reference"]
           and str(Path(args.reference_control).absolute()) == config["base_control"]
           and str(Path(args.float_reference).absolute()) == config["float_reference"],
           "all actual reference CLI roots, no projected or substituted checkpoint")
    _CONTEXT = (Path(args.reference_lock).absolute(), value)
    return _CONTEXT


def source_paths():
    result = set(s.source_paths())
    if _CONTEXT is not None:
        path, value = _CONTEXT
        config = value["config"]
        result.update(Path(name) for name in value["source_inputs"])
        result.update((path, path.parent / value["base_lock"]["file"],
            Path(config["installation_proof"]), Path(config["physical_readback"]),
            Path(config["source_preflight"]), Path(config["source_root"]) / "derivation.json",
            Path(config["coordinator_report"])))
    return sorted(result)


def full_inventory(root):
    return c.inventory(Path(root).absolute())


def fixed_reports(config):
    lock = s.lock()
    files = {
        "base_report": Path(config["base_reference"]) / "report.json",
        "float_report": Path(config["float_reference"]) / "report.json",
        "coordinator_report": Path(config["coordinator_report"]),
        "installation_proof": Path(config["installation_proof"]),
        "physical_readback": Path(config["physical_readback"]),
    }
    for name, path in files.items():
        c.need(c.identity(path) == lock["fixed_actual_H_reports"][name],
               (name, "full originally published actual H report bytes"))
    return {name: dict(path=str(path), **c.identity(path)) for name, path in files.items()}


def physical_members(report, reference, installation):
    loaded = report["loaded_members_before"]
    c.need(loaded == report["loaded_members_after"] and len(loaded) == 3,
           "all three complete actually loaded members before and after")
    original = installation["loaded_members_before"]
    c.need(original == installation["loaded_members_after"] and len(original) == 3,
           "whole original successful installation's three physical loaded members")
    expected = {row["path"]: row for row in original.values()}
    c.need(set(loaded) == set(expected), "fresh captures use the exact originally installed three files")
    actual = {}
    for name, pin in loaded.items():
        path = Path(name)
        c.need(c.identity(path) == pin, "every byte of each actual loaded library remains available")
        st = path.stat()
        now = dict(path=str(path), **pin, device=st.st_dev, inode=st.st_ino,
                   mode=stat.S_IMODE(st.st_mode), mtime_ns=st.st_mtime_ns)
        c.need(now == expected[name], (name, "entire original installation identity including device and inode"))
        if path.suffix == ".so":
            for maps in ("maps-before.txt", "maps-after.txt"):
                rows = [line.split(None, 5) for line in (reference / maps).read_text().splitlines()]
                chosen = [row for row in rows if len(row) == 6 and row[5] == name]
                c.need(chosen and any("x" in row[1] for row in chosen), "actual executable loaded maps")
                for row in chosen:
                    major, minor = (int(part, 16) for part in row[3].split(":"))
                    c.need(os.makedev(major, minor) == st.st_dev and int(row[4]) == st.st_ino,
                           "every recorded mapping still refers to the same actual complete physical library")
        actual[name] = now
    return actual


def floating_process(config, report):
    control = Path(config["float_control"])
    producer = Path(config["source_root"]) / "tests/rankn_inplace_logical_float_discovery_v1/producer.py"
    wrapper = producer.parent / "resource.py"
    process, request = c.read(control / "process.json"), c.read(control / "request.json")
    argv = [report["interpreter"], "-I", "-B", str(producer), "--output",
            config["float_reference"], "--oracle-lock", config["oracle_lock"]]
    c.need(process["argv"] == request["argv"] == argv,
           "complete real interpreter/collector/output/lock argv, not rewritten provenance")
    c.need(request["source_sha256"] == "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
           and request["wrapper_sha256"] == c.identity(wrapper)["sha256"]
           == "2cf8f7297ad70cfe2ee69091e2d76efe162214ace0171374e45269f1d5930538",
           "actual complete path-only wrapper and original exact-PID supervisor")
    c.need(process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
           and process["exit_code"] == process["stderr_bytes"] == 0 and process["forced_cleanup"] is False
           and process["cleanup_errors"] == process["running_descendants_after_cleanup"] == []
           and not process.get("resource_violation") and not process.get("timed_out")
           and process["timeout_seconds"] == 300 and 0 < process["elapsed_seconds"] < 300
           and any(row["pid"] == process["pid"] and row["start_ticks"] > 0 for row in process["tracked_processes"]),
           "all original real PID lifetime, timeout, cleanup and both stream EOF predicates")
    for name in ("stdout", "stderr"):
        c.need(c.identity(control / "process" / ("runner." + name)) ==
               dict(bytes=process[name + "_bytes"], sha256=process[name + "_sha256"]),
               "complete original collector streams")
    terminal = json.loads((control / "process/runner.stdout").read_text())
    c.need(terminal == {key: report[key] for key in ("status", "cases", "noad_cases", "observation_rows",
           "actual_inplace_Torch_calls", "successful_calls", "failed_calls")},
           "whole actual terminal joins the complete reference report")
    return process


def read(reference, control, lock_path):
    c.need(_CONTEXT is not None and _CONTEXT[0] == Path(lock_path).absolute(),
           "configure the complete actual reference lock before any read")
    _, value = _CONTEXT
    config = value["config"]
    c.need(str(Path(reference).absolute()) == config["base_reference"]
           and str(Path(control).absolute()) == config["base_control"], "exact actual base roots")
    before = {name: full_inventory(config[name]) for name in
              ("base_reference", "base_control", "float_reference", "float_control")}
    c.need(before == value["complete_reference_and_control_inventories"],
           "all actual reference/control files, bytes and modes; no omitted or added member")
    c.need({path: c.identity(path) for path in value["source_inputs"]} == value["source_inputs"],
           "all complete native-reader and captured-source inputs unchanged")
    reports = fixed_reports(config)
    installation = c.read(config["installation_proof"])
    c.need(installation["status"] == "PASS_COMPLETE_FIXED_ORACLE_INSTALLATION"
           and installation["fresh_install"] is True and installation["copied_old_environment"] is False
           and installation["full_wheel_crc_verified"] is True
           and installation["full_wheel_member_count"] == 13337 and installation["immutable_installed_members"] == 12567,
           "entire original fixed Oracle installation predicates, without a projected report")
    independent = c.read(config["physical_readback"])
    c.need(independent["status"] == "PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY"
           and independent["complete_installed_members"] == 12567 and independent["original_wheel_members"] == 13337
           and independent["all_inputs_unchanged"] is True and independent["installed_files_modified"] is False
           and len(independent["original_eleven_checks"]) == 11
           and all(independent["original_eleven_checks"].values())
           and independent["interpreter"] == installation["actual_process"]["interpreter"]["path"],
           "full independent physical and original eleven-check proof remains separately bound")
    source_proof = s.complete_fresh_sources(config)
    base_lock = Path(lock_path).absolute().parent / value["base_lock"]["file"]
    c.need(c.identity(base_lock) == {key: value["base_lock"][key] for key in ("bytes", "sha256")},
           "complete separately frozen input for the unchanged original base reader")
    base = c.load(s.OLD / "reference.py", "fresh_original_base289_reader_unchanged")
    old_rows, old_proof = base.read(reference, control, base_lock)
    c.need(len(old_rows) == 578 and old_proof["status"] == "PASS_COMPLETE_289_RECIPES_1156_ACTUAL_CALLS_AND_PHYSICAL_REFERENCE",
           "whole original base289 numerical, process, all fields and physical readback passed")
    model, inverse = s.float_model(config, source_proof)
    rows, model_proof = model.main()
    c.need(len(rows) == 238 and model_proof["status"] == "PASS_COMPLETE_ACTUAL_REFERENCE_AND_SCALAR_RAW_MODEL",
           "entire original 238-row/476-call raw-bit, graph, alias and physical model passed")
    report = c.read(Path(config["float_reference"]) / "report.json")
    base_report = c.read(Path(config["base_reference"]) / "report.json")
    actual_members = physical_members(report, Path(config["float_reference"]), installation)
    c.need(actual_members == physical_members(base_report, Path(config["base_reference"]), installation),
           "both full fresh populations use the same original physical installed files")
    process = floating_process(config, report)
    selected = [row for row in rows if row["original_recipe"]["mode"] == "noad"]
    excluded = [row for row in rows if row["original_recipe"]["mode"] != "noad"]
    c.need(len(selected) == 206 and len(excluded) == 32
           and sum(len(row["events"]) for row in selected) == 412
           and sum(e["status"] == "success" for row in selected for e in row["events"]) == 372
           and sum(e["status"] == "error" for row in selected for e in row["events"]) == 40
           and all(e["status"] == "success" for row in excluded for e in row["events"]),
           "all noAD rows and every excluded successful AD row remain present and fully checked")
    c.need(before == {name: full_inventory(config[name]) for name in before}
           and {path: c.identity(path) for path in value["source_inputs"]} == value["source_inputs"]
           and fixed_reports(config) == reports and s.complete_fresh_sources(config) == source_proof
           and not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
           "all original sources/references/physical reports unchanged; this reader never executes Torch")
    proof = dict(schema="heptatorch.inplace-fresh-reference.complete-union.v1",
        status="PASS_COMPLETE_FRESH_H_REFERENCE_AND_ORIGINAL_PHYSICAL_PREDICATES",
        physical_reference_admission="PASS", runtime_qualified=False,
        actual_Torch_executed_here=False, native_executed_here=False,
        complete_original_bool_I64_reference=old_proof,
        complete_original_float_model=model_proof, complete_float_model_inverse=inverse,
        complete_original_source_preparation=source_proof, complete_actual_float_process=process,
        complete_original_H_reports=reports, current_loaded_members=actual_members,
        all_original_reference_and_control_files=before,
        selected_rows=784, original_bool_I64_rows=578, selected_float_noad_rows=206,
        excluded_float_AD_rows=32, excluded_float_AD_rows_fully_model_checked=True,
        excluded_float_AD_row_digests=[dict(id=row["id"], operator=row["operator"],
            sha256=c.sha(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())) for row in excluded],
        source_lock=dict(path=str(Path(lock_path).absolute()), **c.identity(lock_path)),
        historical_blocked_capture_qualification_changed=False,
        no_original_literal_numeric_alias_Version_storage_process_or_physical_predicate_removed=True)
    return old_rows + selected, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("reference", "reference_control", "float_reference", "reference_lock", "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "complete isolated ordinary reader")
    configure(args)
    rows, proof = read(args.reference, args.reference_control, args.reference_lock)
    c.save(args.output, proof)
    print(json.dumps(dict(status=proof["status"], selected_rows=len(rows), physical_reference_admission="PASS"), sort_keys=True))


if __name__ == "__main__":
    main()
