"""Admit the complete new cold build and rerun the entire2699 baseline proof."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/current_runtime/rankn_clone_leaf_overlap_v1"
PARENT = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
SOURCE = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
BASE = ROOT / "tests/unified_retained_leaf_layout_v1/binding.py"
BASE_SHA = "5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "entire dependency unchanged while imported")
    return value


need(sha(BASE.read_bytes()) == BASE_SHA, "entire original2699 build admission")
parent = load(BASE, "overlap_complete_parent2699_admission")
reader = parent.reader
composer = load(PACKAGE / "compose.py", "overlap_complete_source_composer")


def identity(path):
    raw = reader.read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def execution():
    value = json.loads(reader.read(HERE / "execution-lock.json"))
    need(value["status"] == "OBSERVED_COMPLETE_COLD_BUILD" and value["functions"] == 2711
         and value["source_sha256"] == SOURCE and isinstance(value["units"], int) and value["units"] > 0
         and isinstance(value["native_sha256"], str) and len(value["native_sha256"]) == 64,
         "only actually observed complete source/ELF/unit identities")
    return value


def source_paths():
    return sorted(set(parent.source_paths() + composer.source_paths() +
                      [HERE / "binding.py", HERE / "execution-lock.json", PACKAGE / "build.py"]))


def bind(report_path, binary, parent_source, parent_build_report,
         donor_parent_source, typed_build_report, common_build_report):
    observed = execution()
    parent_root = Path(parent_build_report).resolve().parent.parent
    parent_outer_raw = reader.read(parent_root / "build.json")
    parent_outer = json.loads(parent_outer_raw)
    need(Path(parent_outer["native_build"]["path"]).resolve() == Path(parent_build_report).resolve(),
         "explicit complete original2699 baseline build")
    baseline = parent.bind(parent_build_report, Path(parent_outer["native"]["path"]), PARENT,
                           Path(parent_outer["parent"]["path"]), donor_parent_source,
                           typed_build_report, common_build_report)
    need(reader.read(Path(parent_outer["source"]["path"])) == reader.read(parent_source)
         and identity(parent_source)["sha256"] == PARENT, "entire actual2699 source is the unchanged new parent")
    result = reader.bind(report_path, binary, SOURCE)
    need(result["native_sha256"] == observed["native_sha256"] and result["functions"] == 2711
         and result["objects"] == observed["units"], "every actual successor object and whole ELF")
    source, admission = composer.compose(parent_source, PARENT)
    root = Path(report_path).resolve().parent.parent
    need(source == reader.read(root / "aggregate.hepta")
         == reader.read(Path(report_path).resolve().parent / "runtime.hepta"),
         "all physical compiler source bytes equal fresh complete composition")
    need(json.loads(reader.read(root / "source-admission.json")) == admission, "whole exact source admission receipt")
    outer_raw = reader.read(root / "build.json")
    outer = json.loads(outer_raw)
    need(outer["schema"] == "heptatorch.common2711.build.v1"
         and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and outer["functions"] == 2711
         and outer["units"] == observed["units"] and outer["runtime_qualified"] is False
         and outer["full_pytorch_rewrite_complete"] is False, "actual complete build without numerical promotion")
    for key in ("builder", "original_build_driver", "parent", "source", "source_admission", "native_build", "native"):
        pin = outer[key]
        need(identity(pin["path"]) == {name: pin[name] for name in ("bytes", "sha256")}, "whole actual build artifact: " + key)
    need(Path(outer["native_build"]["path"]).resolve() == Path(report_path).resolve()
         and Path(outer["native"]["path"]).resolve() == Path(binary).resolve()
         and reader.read(Path(outer["parent"]["path"])) == reader.read(parent_source),
         "same actual parent, compiler source, build and executable")
    builder = load(PACKAGE / "build.py", "overlap_complete_native_driver_derivations")
    unused, driver = builder.derive()
    need(outer["whole_build_driver_derivation"] == driver, "whole2699 and original image16 driver inverses")
    native_raw = reader.read(report_path)
    native = json.loads(native_raw)
    inputs = {}
    for path, expected in native["inputs"].items():
        actual = identity(path)
        need(actual == expected, "every actual portable source/tool input: " + path)
        inputs[path] = actual
    need(len(inputs) == observed["portable_inputs"]
         and len(native["processes"]) == observed["units"] + 1, "entire observed cold input/process census")
    for process in outer["processes"]:
        need(process["exit_code"] == 0 and process["timed_out"] is False
             and process["stdout_EOF"] is process["stderr_EOF"] is True, "whole actual process and two EOFs")
        for channel in ("stdout", "stderr"):
            pin = process[channel]
            need(identity(pin["path"]) == {name: pin[name] for name in ("bytes", "sha256")}, "whole actual outer stream")
        need(process["stderr"]["bytes"] == 0, "entire empty cold-build stderr")
    need([process["name"] for process in outer["processes"]] == ["partition", "native"], "all original build phases")
    need(reader.read(root / "build.json") == outer_raw and reader.read(report_path) == native_raw
         and reader.read(parent_root / "build.json") == parent_outer_raw, "all original/current build receipts unchanged")
    result.update(source_admission=admission, complete_original_common2699_admission=baseline,
        complete_native_inputs=inputs, complete_outer_processes=outer["processes"], whole_build_driver_inverse=driver,
        parent_numerical_qualification_transferred=False, numerical_qualification_granted=False)
    return result
