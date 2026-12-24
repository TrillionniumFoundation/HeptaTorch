"""One-method public clone derivation and finite SOURCE execution; no native process."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/bool_clone_rankn_public_v1/"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode()


def derive_client14(repository, input_value, original14=None):
    """Return (final14, complete SOURCE report) for the fixed expanded-truth14 basis."""
    repository = Path(repository).resolve(strict=True)
    need(input_value["schema"] == "heptatorch.rankn-bool-public-clone.input.v1",
         "fixed clone input schema")
    observed = {}
    def read(pin):
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["path"]) is str and type(pin["bytes"]) is int and pin["bytes"] >= 0,
             "exact complete file pin")
        relative = PurePosixPath(pin["path"])
        need(not relative.is_absolute() and str(relative) == pin["path"]
             and all(part not in ("", ".", "..") for part in relative.parts),
             "canonical repository input")
        path = repository / relative
        need(path.resolve(strict=True) == path, "fixed input without symlink")
        with path.open("rb") as source:
            before = os.fstat(source.fileno())
            need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"],
                 "complete regular file extent")
            raw = source.read(pin["bytes"] + 1)
            after = os.fstat(source.fileno())
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
             == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
             and identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "stable whole file and all three identities " + pin["path"])
        if pin["path"] in observed:
            need(observed[pin["path"]] == (pin, raw), "complete repeated input equality")
        observed[pin["path"]] = (pin, raw)
        return raw
    def module(pin, name):
        raw = read(pin)
        value = types.ModuleType(name)
        value.__file__ = str(repository / pin["path"])
        exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
        return value
    need(set(input_value["programs"]) == {"apply", "controls", "loader"},
         "three fixed executable programs")
    own_pin = input_value["programs"]["apply"]
    own_raw = read(own_pin)
    need(Path(__file__).resolve(strict=True) == repository / own_pin["path"]
         and own_raw == Path(__file__).read_bytes(), "executing whole fixed apply program")
    loader = module(input_value["programs"]["loader"], "hia_bool_clone_public_loader")
    controls = module(input_value["programs"]["controls"], "hia_bool_clone_public_controls")
    delta = json.loads(read(input_value["delta"]))
    basis = json.loads(read(input_value["source_basis"]))
    need(delta["schema"] == "heptatorch.rankn-bool-public-clone.literal-delta.v1"
         and delta["target"] == "heptatorch/_tensor.py"
         and basis["after"] == delta["before"]
         and set(input_value["original_client14"]) == set(delta["before"])
         == set(delta["after"]) == set(loader.AFTER), "exact complete source14 basis")
    before14 = {name: read(pin) for name, pin in input_value["original_client14"].items()}
    need(all(type(raw) is bytes and identity(raw) == delta["before"][name]
             for name, raw in before14.items()), "complete fixed original14")
    if original14 is not None:
        need(type(original14) is dict and original14 == before14
             and all(type(raw) is bytes for raw in original14.values()),
             "caller complete14 equal the fixed standalone source basis")
    final14 = dict(before14)
    final14["heptatorch/_tensor.py"] = read(input_value["candidate"])
    core = read(input_value["required_hia_function"])
    need(core.startswith(b"fn rankn_clone_common_store(") and core.endswith(b"end\n"),
         "complete required HIA source, not an execution claim")
    result = controls.verify_public_clone(before14, final14, loader, delta)
    need(result["whole_observation_total"] == 502
         and result["all_seven_mutations_rejected"] is True
         and result["actual_HIA"] is False and result["actual_Torch"] is False,
         "complete finite SOURCE result with unchanged qualification boundary")
    for pin, raw in tuple(observed.values()):
        need(read(pin) == raw, "all complete source inputs remain byte-identical")
    report = {"schema": "heptatorch.rankn-bool-public-clone.actual-source.v1",
              "status": "PASS_ACTUAL_HIGH_RANK_BOOL_PUBLIC_CLONE_SOURCE_ONLY",
              "complete_delta": {"pin": input_value["delta"], "value": delta},
              "complete_controls": result,
              "complete_input_files": {name: pair[0] for name, pair in sorted(observed.items())},
              "complete_before14": {name: identity(raw) for name, raw in before14.items()},
              "complete_after14": {name: identity(raw) for name, raw in final14.items()},
              "required_native_hia_function": input_value["required_hia_function"],
              "required_native_hia_function_executed_here": False,
              "whole_previous_expanded_truth_SOURCE_qualification_transferred": False,
              "actual_CPython_SOURCE": True,
              "actual_HIA": False, "actual_Torch": False, "actual_Owner_observed": False,
              "native_numeric_qualification": False, "public_clone_numeric_qualification": False,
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
         "fixed input and fresh output scope")
    output.mkdir(parents=True, exist_ok=False)
    try:
        input_raw = input_path.read_bytes()
        need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "whole caller-pinned input")
        final14, report = derive_client14(repository, json.loads(input_raw))
        complete = {}
        for name, raw in final14.items():
            path = output / "client14" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as target:
                target.write(raw)
            need(path.read_bytes() == raw, "whole emitted final14 readback")
            complete[name] = {"path": str(path), **identity(raw)}
        report.update(complete_client14=complete,
                      input={"path": str(input_path), **identity(input_raw)},
                      execution={"python": sys.version, "argv": list(sys.argv), "pid": os.getpid()})
        need(input_path.read_bytes() == input_raw, "unchanged complete input after SOURCE")
        report_raw = encoded(report)
        report_path = output / "REPORT.json"
        with report_path.open("xb") as target:
            target.write(report_raw)
        need(report_path.read_bytes() == report_raw, "complete actual SOURCE report readback")
        print(json.dumps({"status": report["status"],
                          "report": {"path": str(report_path), **identity(report_raw)},
                          "complete_client14": complete,
                          "source_before": 225, "source_candidate": 277,
                          "source_observations": 502, "targeted_mutations": 7,
                          "actual_CPython_SOURCE": True, "actual_HIA": False, "actual_Torch": False,
                          "native_numeric_qualification": False,
                          "public_clone_numeric_qualification": False,
                          "full_PyTorch_qualification": False}, sort_keys=True))
    except BaseException as error:
        failure = {"schema": "heptatorch.rankn-bool-public-clone.source-failure.v1",
                   "status": "FAIL_HIGH_RANK_BOOL_PUBLIC_CLONE_SOURCE",
                   "error_type": type(error).__name__, "error_message": str(error),
                   "traceback": traceback.format_exc(), "actual_HIA": False, "actual_Torch": False,
                   "native_numeric_qualification": False,
                   "public_clone_numeric_qualification": False,
                   "full_PyTorch_qualification": False}
        with (output / "FAILURE.json").open("xb") as target:
            target.write(encoded(failure))
        raise


if __name__ == "__main__":
    main()
