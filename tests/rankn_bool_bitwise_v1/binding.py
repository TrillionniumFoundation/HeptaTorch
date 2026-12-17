"""Bind the actual2704 cold image and every original2699/2678/2671 artifact."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/current_runtime/rankn_bool_bitwise_v1"
PARENT_SOURCE_SHA256 = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
SOURCE_SHA256 = "615260cf726ae4f5eeec77e890006b0e25efc4f1292a83867c83a374926746ee"
NATIVE_SHA256 = "7c0b6d9a830e59e873661ebaf7726f0d81c827c827a76f89c512e22796d40125"
READER = ROOT / "tests/rankn_join_promotion_v1/binding.py"
PARENT = ROOT / "tests/unified_retained_leaf_layout_v1/binding.py"
PINS = {str(READER.relative_to(ROOT)): "945832037ba19637db0d78342f77c521c50b1b980a1f78892d95ecd20288a3ce",
        str(PARENT.relative_to(ROOT)): "5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf"}
CONFIG = None


def need(ok, message):
    if not ok: raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    if str(path.relative_to(ROOT)) in PINS:
        need(sha(path.read_bytes()) == PINS[str(path.relative_to(ROOT))], "complete inherited admission source")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


reader = load(READER, "bool_bitwise_complete_native_artifact_reader")
parent = load(PARENT, "bool_bitwise_whole_original2699_admission")
composer = load(PACKAGE / "compose.py", "bool_bitwise_whole_source_composition")


def configure(values):
    global CONFIG
    need(set(values) == {"parent_build_report", "base_build_report", "common_build_report", "donor_parent_source"},
         "all explicit complete ancestor inputs")
    CONFIG = {name: Path(path).resolve(strict=True) for name, path in values.items()}


def source_paths():
    own = [HERE / name for name in ("binding.py", "cases.py", "derive.py", "coordinator.py", "native.py",
        "reference.py", "collect_reference.py", "controls.py", "domain.py", "run.py", "replay.py",
        "inputs-lock.json", "execution-lock.json", "resource.py")]
    return sorted(set(own + parent.source_paths() + composer.source_paths() + [READER,
        ROOT / "tests/rankn_minmax_v1/run.py", ROOT / "tests/rankn_views/controls_replay.py",
        ROOT / "tests/current_runtime_process.py", ROOT / "tools/ci/common2699_original_groups_v1/resource.py"]))


def identity(path):
    raw = reader.read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def bind(report_path, binary, source_sha256, parent_source):
    need(CONFIG is not None, "explicit actual three-build ancestry configured")
    need(source_sha256 == SOURCE_SHA256, "exact tested2704 source, no automatic qualification transfer")
    observed = json.loads(reader.read(HERE / "execution-lock.json"))
    need(observed["status"] == "OBSERVED_COMPLETE_COLD_BUILD" and observed["source_sha256"] == SOURCE_SHA256
         and observed["native_sha256"] == NATIVE_SHA256 and observed["functions"] == 2704,
         "actual cold build observation")
    report_path, binary, parent_source = Path(report_path).resolve(), Path(binary).resolve(), Path(parent_source).resolve()
    parent_root = CONFIG["parent_build_report"].parent.parent
    parent_outer_raw = reader.read(parent_root / "build.json")
    parent_outer = json.loads(parent_outer_raw)
    need(Path(parent_outer["native_build"]["path"]).resolve() == CONFIG["parent_build_report"]
         and reader.read(Path(parent_outer["source"]["path"])) == reader.read(parent_source)
         and identity(parent_source)["sha256"] == PARENT_SOURCE_SHA256, "whole actual2699 source is the new parent")
    parent_bound = parent.bind(CONFIG["parent_build_report"], Path(parent_outer["native"]["path"]),
        PARENT_SOURCE_SHA256, Path(parent_outer["parent"]["path"]), CONFIG["donor_parent_source"],
        CONFIG["base_build_report"], CONFIG["common_build_report"])
    bound = reader.bind(report_path, binary, source_sha256)
    need(bound["native_sha256"] == NATIVE_SHA256 and bound["functions"] == 2704
         and bound["objects"] == observed["units"], "entire actual2704 ELF and every compiled unit")
    source, admission = composer.compose(parent_source, PARENT_SOURCE_SHA256)
    root = report_path.parent.parent
    need(source == reader.read(root / "aggregate.hepta") == reader.read(report_path.parent / "runtime.hepta")
         and composer.inverse(source) == reader.read(parent_source), "complete native source and complete original parent inverse")
    need(admission == json.loads(reader.read(root / "source-admission.json")), "every recomposed source-admission field")
    outer_raw = reader.read(root / "build.json"); outer = json.loads(outer_raw)
    need(outer["schema"] == "heptatorch.rankn-bool-bitwise.build.v1" and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and outer["functions"] == 2704 and outer["units"] == observed["units"]
         and outer["runtime_qualified"] is False and outer["full_pytorch_rewrite_complete"] is False,
         "complete cold-build-only report, no numerical inheritance")
    for key in ("builder", "original_build_driver", "parent", "source", "source_admission", "native_build", "native"):
        pin = outer[key]
        need(identity(pin["path"]) == {name: pin[name] for name in ("bytes", "sha256")}, "whole actual build input/output: " + key)
    need(Path(outer["native_build"]["path"]).resolve() == report_path
         and Path(outer["native"]["path"]).resolve() == binary
         and reader.read(outer["parent"]["path"]) == reader.read(parent_source), "same actual compiler source and execution image")
    builder = load(PACKAGE / "build.py", "bool_bitwise_full_original_builder_inverse")
    unused, driver = builder.derive()
    need(driver == outer["whole_build_driver_derivation"], "all original cold-driver predicates preserved")
    native_raw = reader.read(report_path); native = json.loads(native_raw)
    inputs = {path: identity(path) for path in native["inputs"]}
    need(inputs == native["inputs"] and len(inputs) == observed["portable_inputs"]
         and len(native["processes"]) == observed["processes"], "every actual original portable input and compiler/linker stream")
    for row in outer["processes"]:
        need(row["exit_code"] == 0 and row["stdout_EOF"] is row["stderr_EOF"] is True
             and row["timed_out"] is False and row["stderr"]["bytes"] == 0, "complete outer process success")
        for channel in ("stdout", "stderr"):
            pin = row[channel]
            need(identity(pin["path"]) == {name: pin[name] for name in ("bytes", "sha256")}, "entire original outer stream")
    need([row["name"] for row in outer["processes"]] == ["partition", "native"], "both complete actual cold stages")
    need(reader.read(root / "build.json") == outer_raw and reader.read(report_path) == native_raw
         and reader.read(parent_root / "build.json") == parent_outer_raw, "all complete actual reports unchanged")
    bound.update(source_admission=admission, complete_original2699_admission=parent_bound,
        complete_child_build=dict(outer=identity(root / "build.json"), native_inputs=inputs,
            complete_outer_processes=outer["processes"], whole_build_driver_inverse=driver),
        ancestry={name: dict(path=str(path), **identity(path)) for name, path in CONFIG.items()},
        all_original_2699_2678_2671_admission_predicates_preserved=True,
        parent_numerical_qualification_transferred=False, native_qualification_granted=False)
    return bound
