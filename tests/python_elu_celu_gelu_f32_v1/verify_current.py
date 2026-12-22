#!/usr/bin/env python3
"""Replay the current activation client and its checkpoint/NN/SGD integration."""
import argparse
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from qualify import child, pin, save, validate_frozen

ARCHIVE = {"bytes": 3284032, "sha256": "1d0efcf5ee6b38e1a098b8e9ef913716ddc0e6ae2cea4dce46dea1954748893e"}
INVENTORY = {"bytes": 4982299, "sha256": "b362f8ed1974b0edf790341fcdedff9d8328f476994a57d7163af3a5c5160e38"}
IMAGE = {"bytes": 14483456, "sha256": "ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7"}
FILES = 24016
CONTENT_BYTES = 357949710


def restore(path, output):
    raw = path.read_bytes()
    assert pin(raw) == ARCHIVE
    output.mkdir(parents=True, exist_ok=False)
    names, rows, total, inventory = set(), [], 0, None
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            assert member.isfile() and not name.is_absolute() and name.parts
            assert str(name) == member.name and ".." not in name.parts and "\\" not in member.name
            assert member.name not in names and inventory is None
            names.add(member.name)
            content = archive.extractfile(member).read()
            assert len(content) == member.size
            target = output / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                assert stream.write(content) == len(content)
            total += len(content)
            if member.name == "inventory.json":
                assert pin(content) == INVENTORY
                inventory = json.loads(content)
            else:
                rows.append({"path": member.name, **pin(content)})
    assert len(names) == FILES and total == CONTENT_BYTES
    assert inventory["schema"] == "heptatorch.gelu2944.current-records.v1"
    assert inventory["files"] == rows


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def verify_integration(root):
    def record(name):
        return json.loads((root / name).read_bytes())
    report = record("integration.json")
    assert report["status"] == "PASS" and report["native"] == IMAGE
    assert report["F64_L1_candidate_included"] and report["ELU_CELU_GELU_frontend_included"]
    manifest = record("source-manifest.json")
    assert manifest == report["source_inputs"] and len(manifest) == 19
    for name, expected in manifest.items():
        assert pin((root / name).read_bytes()) == expected, name
    assert pin((root / "run_final_integration.py").read_bytes()) == report["controller"]
    assert len(report["processes"]) == 6
    for process in report["processes"]:
        name = process["name"]
        assert process == record("processes/" + name + ".json") and process["exit_code"] == 0
        for stream in ("stdout", "stderr"):
            assert pin((root / "processes" / (name + "." + stream)).read_bytes()) == process[stream]
    observe = load_module("frozen_activation_checkpoint_observer", root / "tests/python_module_state_hooks_v1/observe.py")
    for label, reference, candidate, expected in (
            ("control", "reference/actual_reference.json", "control.json", 41),
            ("native", "reference/native_reference.json", "native.json", 14)):
        result = observe.compare(record(reference), record(candidate))
        assert result == record(label + "-comparison.json") and result["pass"] and result["passed"] == expected
    for label, count in (("nn", 16), ("optim", 25)):
        result = record(label + "/report.json")
        assert result["status"] == "PASS" and result["passed"] == result["total"] == count
    reader = load_module("frozen_activation_protocol_reader", root / "tests/native_python_nn_v1/run.py")
    actual = sorted(root.rglob("transport.json"))
    expected = {entry["path"]: entry for entry in report["traces"]}
    assert len(actual) == len(expected) == 56
    frames = 0
    for path in actual:
        name = path.parent.relative_to(root).as_posix()
        result = {"path": name, **reader.readback(path.parent, IMAGE)}
        assert result == expected[name]
        frames += result["frames"]
    assert frames == report["native_frames"] == 1648 and report["native_sessions"] == 56
    return {"control_cases": 41, "native_checkpoint_cases": 14, "nn_cases": 16,
            "sgd_cases": 25, "sessions": 56, "frames": frames}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE / "evidence/current-records.tar.xz")
    parser.add_argument("--frozen", type=Path, required=True,
                        help="The validated frozen directory restored by verify.py")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    frozen = args.frozen.resolve(strict=True)
    before = validate_frozen(frozen)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    restored = output / "restored"
    restore(args.archive, restored)
    record = restored / "current"
    report = json.loads((record / "report.json").read_bytes())
    profile = json.loads((record / "profile.json").read_bytes())
    assert report["status"] == "PASS" and report["modules"] == profile["modules"]
    assert report["products"] == profile["products"]
    assert pin((record / "qualify.py").read_bytes()) == pin((HERE / "qualify.py").read_bytes())
    assert {key: profile["products"]["image"][key] for key in ("bytes", "sha256")} == IMAGE
    assert len(profile["modules"]) == 12
    profile["bindings"] = str(record / "client/heptatorch")
    for name, expected in profile["modules"].items():
        assert pin((Path(profile["bindings"]) / name).read_bytes()) == expected
        assert pin((restored / "integration/bindings/python/heptatorch" / name).read_bytes()) == expected
    for name in ("build", "manifest"):
        assert pin((record / (name + ".json")).read_bytes()) == {
            key: profile["products"][name][key] for key in ("bytes", "sha256")}
    for label, terminal in report["terminals"].items():
        assert terminal == json.loads((record / "processes" / (label + "-terminal.json")).read_bytes())
        assert terminal["exit_code"] == 0 and not terminal["timed_out"]
        assert terminal["stdout_eof"] and terminal["stderr_eof"] and terminal["process_stopped"]
        for stream in ("stdout", "stderr"):
            assert pin((record / "processes" / (label + "-" + stream + ".bin")).read_bytes()) == terminal[stream]
    plan = json.loads((frozen / "source/frozen-plan.json").read_bytes())
    for case in plan["cases"]:
        transport = json.loads((record / "native/cases" / case["id"] / "trace/transport.json").read_bytes())
        assert transport["binary_before"] == transport["binary_after"] == IMAGE
        assert not transport["automatic_request_retry"]
    save(output / "profile.json", profile)
    command = [sys.executable, "-I", "-S", "-B"]
    replay_terminal = child(output, "replay", command + [str(frozen / "source/run.py"),
                            "--profile", str(output / "profile.json"), "--plan", str(frozen / "source/frozen-plan.json"),
                            "--observer", str(frozen / "source/observer.py"), "--replay", str(record / "native"),
                            "--output", str(output / "replay")], 300)
    assert replay_terminal["exit_code"] == 0 and not replay_terminal["timed_out"]
    assert replay_terminal["stderr"]["bytes"] == 0
    replay = json.loads((output / "replay/report.json").read_bytes())
    assert replay["cases"] == replay["sessions"] == 2944 and replay["frames"] == 270972
    assert not replay["native_executed"] and not replay["Torch_executed"]
    comparison_terminal = child(output, "compare", command + [str(frozen / "source/compare.py"),
                                "--reference", str(frozen / "reference/actual-v1"), "--native", str(output / "replay"),
                                "--plan", str(frozen / "source/frozen-plan.json"),
                                "--output", str(output / "comparison")], 120)
    assert comparison_terminal["exit_code"] == 0 and not comparison_terminal["timed_out"]
    assert comparison_terminal["stderr"]["bytes"] == 0
    comparison = json.loads((output / "comparison/report.json").read_bytes())
    assert comparison == report["comparison"] and comparison["passed"] == 2944
    assert comparison["compared_fields"] == 1403244
    integration = verify_integration(restored / "integration")
    assert validate_frozen(frozen) == before
    result = {"schema": "heptatorch.gelu2944.current-complete-replay.v1", "status": "PASS",
              "archive": ARCHIVE, "inventory": INVENTORY, "files": FILES, "content_bytes": CONTENT_BYTES,
              "image": IMAGE, "activation_cases": 2944, "activation_frames": 270972,
              "activation_comparison_fields": 1403244, "integration": integration,
              "sessions": 3000, "frames": 272620,
              "terminals": {"replay": replay_terminal, "compare": comparison_terminal},
              "new_native_execution": False, "new_torch_execution": False,
              "whole_pytorch_rewrite_complete": False, "default_changed": False}
    save(output / "report.json", result)
    print(json.dumps({"status": "PASS", "activation_cases": 2944, "integration": integration,
                      "sessions": 3000, "frames": 272620, "files": FILES,
                      "new_native_execution": False, "new_torch_execution": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
