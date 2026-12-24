"""Derive the dtype-only public client and execute finite SOURCE controls."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/dtype_to_public_v1/"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True,
                       allow_nan=False) + "\n").encode()


def derive_client14(repository, input_value, original14=None):
    """Return final14 and the complete SOURCE report; never launch a native process."""
    repository = Path(repository).resolve(strict=True)
    need(input_value["schema"] == "heptatorch.dtype-to.public-input.v1",
         "fixed dtype-only SOURCE input schema")
    observed = {}
    def read(pin):
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["path"]) is str and type(pin["bytes"]) is int and pin["bytes"] >= 0,
             "exact complete file pin")
        relative = PurePosixPath(pin["path"])
        need(not relative.is_absolute() and str(relative) == pin["path"]
             and all(part not in ("", ".", "..") for part in relative.parts),
             "canonical repository source path")
        path = repository / relative
        need(path.resolve(strict=True) == path, "fixed source without symlink")
        with path.open("rb") as source:
            before = os.fstat(source.fileno())
            need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"],
                 "complete regular source extent")
            raw = source.read(pin["bytes"] + 1)
            after = os.fstat(source.fileno())
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
             == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
             and identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "whole stable source with all three identities " + pin["path"])
        if pin["path"] in observed:
            need(observed[pin["path"]] == (pin, raw), "complete repeated input equality")
        observed[pin["path"]] = (pin, raw)
        return raw
    def module(pin, name):
        raw = read(pin)
        result = types.ModuleType(name)
        result.__file__ = str(repository / pin["path"])
        exec(compile(raw, result.__file__, "exec", dont_inherit=True, optimize=0), result.__dict__)
        return result

    need(set(input_value["programs"])
         == {"apply", "controls", "loader", "previous_apply", "previous_controls"},
         "five fixed whole executable programs")
    own = input_value["programs"]["apply"]
    need(Path(__file__).resolve(strict=True) == repository / own["path"]
         and read(own) == Path(__file__).read_bytes(), "executing fixed complete dtype apply")
    previous_input = json.loads(read(input_value["previous_input"]))
    need(previous_input["programs"]["apply"] == input_value["programs"]["previous_apply"]
         and previous_input["programs"]["controls"] == input_value["programs"]["previous_controls"]
         and previous_input["programs"]["loader"] == input_value["programs"]["loader"],
         "original complete clone input and all executable identities")
    previous = module(input_value["programs"]["previous_apply"], "hia_dtype_to_original_clone_apply")
    before14, original_report = previous.derive_client14(repository, previous_input)
    for pin in original_report["complete_input_files"].values():
        read(pin)
    need(original_report["actual_CPython_SOURCE"] is True
         and original_report["actual_HIA"] is False
         and original_report["actual_Torch"] is False
         and original_report["complete_controls"]["whole_observation_total"] == 502
         and original_report["complete_controls"]["all_seven_mutations_rejected"] is True,
         "same-execution original complete clone SOURCE, not imported numeric qualification")
    if original14 is not None:
        need(type(original14) is dict and original14 == before14
             and all(type(raw) is bytes for raw in original14.values()),
             "caller complete14 exactly equals the declared standalone basis")
    delta = json.loads(read(input_value["delta"]))
    need(delta["schema"] == "heptatorch.dtype-to.public-literal-delta.v1"
         and original_report["complete_after14"] == delta["before"],
         "exact previous final14 feeds this new delta")
    final14 = dict(before14)
    final14["heptatorch/_tensor.py"] = read(input_value["candidate"])

    kernel = json.loads(read(input_value["kernel_contract"]))
    need(kernel["schema"] == "heptatorch.dtype-to.original-hia-contract.v1"
         and kernel["command"]["opcode"] == 60018
         and kernel["command"]["version"] == kernel["command"]["action"] == 1
         and kernel["command"]["new_public_mode"] == 0,
         "existing complete original HIA command binding")
    ownership = json.loads(read(kernel["original_source_ownership"]))
    composition = json.loads(read(kernel["current_composition"]["input"]))
    read(kernel["current_composition"]["apply"])
    need(composition["changed_functions"] == kernel["current_composition"]["changed_functions"],
         "preserved fixed current composition")
    functions = kernel["functions"]
    need(type(functions) is list and len(functions) == 20
         and len({item["name"] for item in functions}) == 20,
         "twenty complete original dispatch/admission/layout/numeric functions")
    source_identities = {}
    for item in functions:
        need(set(item) == {"name", "unit", "utf8_offset", "blob_sha", "bytes", "sha256", "body"}
             and type(item["body"]) is str and type(item["utf8_offset"]) is int
             and item["utf8_offset"] >= 0, "exact function and UTF8 offset")
        raw = item["body"].encode()
        unit = read(item["unit"])
        start = item["utf8_offset"]
        unit_name = PurePosixPath(item["unit"]["path"]).stem
        need(identity(raw) == {key: item[key] for key in ("blob_sha", "bytes", "sha256")}
             and unit[start:start + len(raw)] == raw and unit.count(raw) == 1
             and raw.startswith(("fn " + item["name"] + "(").encode()) and raw.endswith(b"end\n")
             and ownership["ownership"][item["name"]] == unit_name
             and item["name"] not in composition["changed_functions"],
             "whole original function, unique exact unit substring, and disjoint current repairs")
        source_identities[item["name"]] = {
            "unit": item["unit"], "utf8_offset": start, **identity(raw)}
    layout = read(kernel["layout_function"])
    need(layout.startswith(b"fn rankn_clone_common_layout(") and layout.endswith(b"end\n"),
         "complete fixed inherited preserve-layout function")
    for role in ("tensor_conversions", "copy_kernel", "license"):
        read(kernel["upstream"][role])
    need(kernel["upstream"]["commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
         "fixed upstream semantic source, separate from an actual wheel identity")

    loader = module(input_value["programs"]["loader"], "hia_dtype_to_loader")
    controls = module(input_value["programs"]["controls"], "hia_dtype_to_controls")
    clone_controls = module(input_value["programs"]["previous_controls"], "hia_dtype_to_original_clone_controls")
    result = controls.verify_dtype_to(before14, final14, loader, delta, clone_controls, original_report)
    need(result["whole_observation_total"] == 1337
         and result["dtype_observations"] == 558
         and result["all_ten_mutations_rejected"] is True
         and result["actual_HIA"] is False and result["actual_Torch"] is False,
         "all original and new finite SOURCE observations; no numeric promotion")
    for pin, raw in tuple(observed.values()):
        need(read(pin) == raw, "all complete source inputs remain unchanged")
    report = {"schema": "heptatorch.dtype-to.public-actual-source.v1",
              "status": "PASS_ACTUAL_DTYPE_TO_PUBLIC_SOURCE_ONLY",
              "complete_delta": {"pin": input_value["delta"], "value": delta},
              "complete_controls": result,
              "complete_original_clone_source": original_report,
              "complete_input_files": {name: pair[0] for name, pair in sorted(observed.items())},
              "complete_before14": {name: identity(raw) for name, raw in before14.items()},
              "complete_after14": {name: identity(raw) for name, raw in final14.items()},
              "complete_original_hia_functions": source_identities,
              "complete_original_hia_contract": input_value["kernel_contract"],
              "complete_original_hia_source_executed_here": False,
              "current_hia_composition_changed": False,
              "same_dtype_Owner_bytes_unchanged_inferred_from_source": False,
              "actual_CPython_SOURCE": True, "actual_HIA": False, "actual_Torch": False,
              "actual_Owner_observed": False, "native_numeric_qualification": False,
              "full_PyTorch_qualification": False}
    return final14, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    repository = Path(args.repository).resolve(strict=True)
    input_path = Path(args.input).resolve(strict=True)
    output = Path(args.output).absolute()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.dont_write_bytecode is True,
         "actual isolated no-site no-bytecode CPython3.12")
    need(input_path == repository / (PREFIX + "input.json")
         and not output.exists() and not output.is_symlink(),
         "fixed source input and fresh output directory")
    output.mkdir(parents=True, exist_ok=False)
    try:
        input_raw = input_path.read_bytes()
        need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "whole caller-pinned input")
        final14, report = derive_client14(repository, json.loads(input_raw))
        complete = {}
        for name, raw in final14.items():
            path = output / "client14" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as destination:
                destination.write(raw)
            need(path.read_bytes() == raw, "whole emitted final14 readback")
            complete[name] = {"path": str(path), **identity(raw)}
        report.update(complete_client14=complete,
                      input={"path": str(input_path), **identity(input_raw)},
                      execution={"python": sys.version, "argv": list(sys.argv), "pid": os.getpid()})
        need(input_path.read_bytes() == input_raw, "unchanged source input after complete controls")
        report_raw = encoded(report)
        report_path = output / "REPORT.json"
        with report_path.open("xb") as destination:
            destination.write(report_raw)
        need(report_path.read_bytes() == report_raw, "complete actual SOURCE report readback")
        print(json.dumps({"status": report["status"],
                          "report": {"path": str(report_path), **identity(report_raw)},
                          "complete_client14": complete,
                          "original_clone_observations": 502, "original_clone_mutations": 7,
                          "preserved_clone_observations": 277, "dtype_observations": 558,
                          "whole_observation_total": 1337, "targeted_mutations": 10,
                          "actual_CPython_SOURCE": True, "actual_HIA": False, "actual_Torch": False,
                          "native_numeric_qualification": False,
                          "full_PyTorch_qualification": False}, sort_keys=True))
    except BaseException as error:
        failure = {"schema": "heptatorch.dtype-to.public-source-failure.v1",
                   "status": "FAIL_DTYPE_TO_PUBLIC_SOURCE",
                   "error_type": type(error).__name__, "error_message": str(error),
                   "traceback": traceback.format_exc(), "actual_HIA": False, "actual_Torch": False,
                   "native_numeric_qualification": False, "full_PyTorch_qualification": False}
        with (output / "FAILURE.json").open("xb") as destination:
            destination.write(encoded(failure))
        raise


if __name__ == "__main__":
    main()
