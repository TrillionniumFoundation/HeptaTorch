"""Admit the actual repaired image and the complete original2678/2671 builds."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/current_runtime/rankn_retained_leaf_layout_v1"
PARENT_SOURCE_SHA256 = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"
SOURCE_SHA256 = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
READER = ROOT / "tests/rankn_join_promotion_v1/binding.py"
READER_SHA256 = "945832037ba19637db0d78342f77c521c50b1b980a1f78892d95ecd20288a3ce"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


need(sha(READER.read_bytes()) == READER_SHA256, "entire original complete native artifact reader")
reader = load(READER, "retained_layout_complete_original_native_reader")
composer = load(PACKAGE / "compose.py", "retained_layout_fixed_complete_source_composer")


def execution():
    result = json.loads(reader.read(HERE / "execution-lock.json"))
    need(result["status"] == "OBSERVED_COMPLETE_COLD_BUILD"
         and result["source_sha256"] == SOURCE_SHA256 and result["functions"] == 2699
         and isinstance(result["native_sha256"], str) and len(result["native_sha256"]) == 64
         and isinstance(result["units"], int) and result["units"] > 0,
         "actual successor source/ELF and complete native census, never an invented pin")
    return result


NATIVE_SHA256 = execution()["native_sha256"] if (HERE / "execution-lock.json").is_file() else None


def identity(path):
    raw = reader.read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def parent_module():
    lock = json.loads(reader.read(HERE / "adapter-lock.json"))
    for relative, expected in lock["fixed_producers"].items():
        need(identity(ROOT / relative) == expected, "complete fixed inherited producer: " + relative)
    return load(ROOT / "tests/unified_typed_classify_v1/binding.py", "retained_layout_whole_common2678_admission")


def source_paths():
    parent = parent_module()
    own = [HERE / name for name in ("binding.py", "adapter.py", "run.py", "replay.py", "adapter-lock.json", "execution-lock.json")]
    lock = json.loads(reader.read(HERE / "adapter-lock.json"))
    return sorted(set(own + parent.source_paths() + composer.source_paths() +
                      [PACKAGE / "build.py", READER] + [ROOT / relative for relative in lock["fixed_producers"]]))


def bind(report_path, binary, source_sha256, parent_source, donor_parent_source,
         base_build_report, common_build_report):
    observed = execution()
    need(source_sha256 == SOURCE_SHA256 and NATIVE_SHA256 == observed["native_sha256"], "fixed actual successor image identity")
    parent = parent_module()
    base_root = Path(base_build_report).resolve().parent.parent
    base_outer_raw = reader.read(base_root / "build.json")
    base_outer = json.loads(base_outer_raw)
    need(Path(base_outer["native_build"]["path"]).resolve() == Path(base_build_report).resolve(), "explicit complete2678 baseline report")
    parent_result = parent.bind(base_build_report, Path(base_outer["native"]["path"]), PARENT_SOURCE_SHA256,
                               Path(base_outer["parent"]["path"]), donor_parent_source, common_build_report)
    need(reader.read(Path(base_outer["source"]["path"])) == reader.read(parent_source)
         and identity(parent_source)["sha256"] == PARENT_SOURCE_SHA256,
         "entire actual admitted2678 source is the repair parent")
    result = reader.bind(report_path, binary, SOURCE_SHA256)
    units = observed["units"]
    need(result["native_sha256"] == NATIVE_SHA256 and result["functions"] == 2699
         and result["objects"] == units, "all observed repaired native objects and exact ELF")
    source, admission = composer.compose(parent_source, PARENT_SOURCE_SHA256)
    root = Path(report_path).resolve().parent.parent
    need(reader.read(root / "aggregate.hepta") == source == reader.read(Path(report_path).resolve().parent / "runtime.hepta"),
         "actual complete compiler source equals freshly recomposed repaired source")
    need(json.loads(reader.read(root / "source-admission.json")) == admission,
         "every physical composition receipt field equals fresh full source admission")
    outer_raw = reader.read(root / "build.json")
    outer = json.loads(outer_raw)
    need(outer["schema"] == "heptatorch.common2699.build.v1" and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and outer["functions"] == 2699 and outer["units"] == units
         and outer["runtime_qualified"] is False and outer["full_pytorch_rewrite_complete"] is False,
         "actual complete successor cold build, with no numerical promotion")
    for key in ("builder", "original_build_driver", "parent", "source", "source_admission", "native_build", "native"):
        pin = outer[key]
        need(identity(Path(pin["path"])) == {name: pin[name] for name in ("bytes", "sha256")},
             "entire actual outer build artifact: " + key)
    need(Path(outer["native_build"]["path"]).resolve() == Path(report_path).resolve()
         and Path(outer["native"]["path"]).resolve() == Path(binary).resolve()
         and reader.read(Path(outer["parent"]["path"])) == reader.read(parent_source), "same actual parent, build and execution image")
    builder = load(PACKAGE / "build.py", "retained_layout_complete_cold_driver_inverse")
    unused_source, driver_proof = builder.derive()
    need(outer["whole_build_driver_derivation"] == driver_proof, "entire original parent-only native driver inverse")
    native_raw = reader.read(report_path)
    native = json.loads(native_raw)
    inputs = {}
    for path, expected in native["inputs"].items():
        actual = identity(path)
        need(actual == expected, "every complete actual portable build input: " + path)
        inputs[path] = actual
    need(len(inputs) == observed["portable_inputs"] and len(native["processes"]) == units + 1,
         "complete observed portable-input and native-process census")
    processes = []
    for row in outer["processes"]:
        need(row["exit_code"] == 0 and row["stdout_EOF"] is row["stderr_EOF"] is True
             and row["timed_out"] is False, "complete original outer process termination")
        for channel in ("stdout", "stderr"):
            pin = row[channel]
            need(identity(pin["path"]) == {name: pin[name] for name in ("bytes", "sha256")}, "complete original outer process stream")
        need(row["stderr"]["bytes"] == 0, "whole empty outer stderr")
        processes.append(row)
    need([row["name"] for row in processes] == ["partition", "native"], "both complete original build phases")
    need(reader.read(root / "build.json") == outer_raw and reader.read(report_path) == native_raw
         and reader.read(base_root / "build.json") == base_outer_raw,
         "all complete original/current build reports unchanged through admission")
    adapter = load(HERE / "adapter.py", "retained_layout_complete_eight_case_source_inverse")
    gate_derivations = {kind: adapter.derive(kind)[1] for kind in ("run", "replay")}
    result.update(source_admission=admission,
        common_build_custody=dict(outer=identity(root / "build.json"), complete_native_inputs=inputs,
             whole_build_driver_inverse=driver_proof, complete_outer_processes=processes,
             native_units=units, native_processes=units + 1, original_artifact_predicates_unchanged=True),
        complete_original_common2678_admission=parent_result,
        all_original_common2671_admission_preserved=True, parent_numerical_qualification_transferred=False,
        complete_original_eight_case_gate_derivations=gate_derivations,
        native_qualification_granted=False)
    return result
