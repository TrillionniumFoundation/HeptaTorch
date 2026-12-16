"""Bind the complete migrated60021 source and every actual native build product."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6"
NATIVE = "8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919"


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if path.read_bytes() != raw:
        raise ValueError("complete layout admission dependency unchanged")
    return value


def source_paths():
    paths = {HERE / name for name in ("adapter.py", "binding.py", "reference.py", "stream_reference.py", "run.py", "replay.py", "inputs-lock.json")}
    folder = ROOT / "tools/current_runtime/rankn_layout_protocol_v2"
    lock = json.loads((folder / "source-lock.json").read_bytes())
    paths.update(ROOT / name for name in lock["original_inputs"])
    paths.update(folder / name for name in ("compose.py", "source-lock.json", "build.py", "build-derivation.json"))
    paths.update((ROOT / "tests/rankn_join_promotion_v1/binding.py",
                  ROOT / "tools/current_runtime/rankn_join_promotion_v1/compose.py",
                  ROOT / "tools/current_runtime/rankn_join_promotion_v1/kernels.hepta",
                  ROOT / "tools/current_runtime/rankn_join_promotion_v1/rankn_join_tensor.hepta",
                  ROOT / "tools/current_runtime/rankn_join_v1/added/rankn_join_tensor.hepta",
                  ROOT / "tests/rankn_strided_autograd_fix_v1/version.py"))
    return sorted(paths)


def bind(binary, build_report, source_sha256, native_sha256):
    cold = load(ROOT / "tests/rankn_join_promotion_v1/binding.py", "layout60021_original_complete_native_binding")
    cold.need(source_sha256 == SOURCE and native_sha256 == NATIVE, "exact selected layout2484 source and native image")
    result = cold.bind(build_report, binary, source_sha256)
    cold.need(result["native_sha256"] == native_sha256 and result["functions"] == 2484,
              "complete selected layout2484 native identity")
    root = Path(build_report).resolve().parent.parent
    outer_raw = cold.read(root / "build.json")
    outer = json.loads(outer_raw)
    cold.need(outer["schema"] == "heptatorch.rankn-layout-protocol.build.v2"
              and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and outer["functions"] == 2484,
              "successful complete outer layout build")
    for name in ("parent", "source", "source_admission", "native_build", "native", "builder"):
        record = outer[name]
        data = cold.read(record["path"])
        cold.need(len(data) == record["bytes"] and cold.sha(data) == record["sha256"], "whole outer artifact: " + name)
    cold.need(Path(outer["native_build"]["path"]).resolve() == Path(build_report).resolve()
              and Path(outer["native"]["path"]).resolve() == Path(binary).resolve(), "exact executed outer native products")
    admission_raw = cold.read(root / "source-admission.json")
    admission = json.loads(admission_raw)
    folder = ROOT / "tools/current_runtime/rankn_layout_protocol_v2"
    composer = load(folder / "compose.py", "layout60021_original_complete_composer")
    lock = json.loads(cold.read(folder / "source-lock.json"))
    originals = [Path(path) for path, pin in admission["inputs"].items()
                 if pin["sha256"] == lock["original_parent_sha256"]]
    cold.need(len(originals) == 1, "one complete historical2414 parent input")
    source, recomputed = composer.compose(Path(outer["parent"]["path"]), originals[0], composer.PARENT)
    cold.need(source == cold.read(Path(build_report).resolve().parent / "runtime.hepta")
              and source == cold.read(root / "aggregate.hepta") and admission == recomputed,
              "entire actual native source and original source admission freshly recomposed")
    cold.need(admission["complete_parent_inverse"] and admission["complete_original_kernel_inverse"]
              and admission["complete_fallback_inverses"] and admission["opcode"] == 60021
              and admission["mathematical_kernel_edits"] is False,
              "complete parent and original22 mathematical kernel inverse")
    cold.need(cold.read(root / "build.json") == outer_raw and cold.read(root / "source-admission.json") == admission_raw,
              "complete original outer records remain unchanged")
    result.update(outer_build_sha256=cold.sha(outer_raw), source_admission_sha256=cold.sha(admission_raw),
                  logical_parent_sha256=composer.PARENT, original_parent_sha256=lock["original_parent_sha256"],
                  complete_parent_inverse=True, complete_original_kernel_inverse=True,
                  complete_fallback_inverses=True, opcode=60021, mathematical_kernel_edits=False,
                  parent_qualification_transferred=False)
    return result
