"""Bind every native object and the entire reversible mixed-dtype comparison source."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA256 = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
PARENT_SHA256 = "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"
INHERITED = [
    "tests/rankn_join_promotion_v1/binding.py",
    "tools/current_runtime/rankn_minmax_v1/emit.py",
    "tools/current_runtime/rankn_join_promotion_v1/compose.py",
    "tools/current_runtime/rankn_join_promotion_v1/kernels.hepta",
    "tools/current_runtime/rankn_join_promotion_v1/rankn_join_tensor.hepta",
    "tools/current_runtime/rankn_join_v1/added/rankn_join_tensor.hepta",
]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def source_paths():
    package = ROOT / "tools/current_runtime/rankn_mixed_compare_v1"
    return [ROOT / name for name in INHERITED] + [
        path for path in sorted(package.rglob("*"))
        if path.is_file() and path.suffix in (".py", ".hepta", ".json") and "__pycache__" not in path.parts
    ]


def bind(report_path, binary, source_sha256, parent_source):
    original = module(ROOT / INHERITED[0], "minmax_original_complete_native_build_reader")
    result = original.bind(report_path, binary, source_sha256)
    original.need(result["linker_sha256"] == "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
                  "fixed complete image16 native linker")
    composer = module(ROOT / "tools/current_runtime/rankn_mixed_compare_v1/compose.py", "minmax_complete_source_binding")
    source, admission = composer.compose(parent_source, PARENT_SHA256)
    actual = original.read(Path(report_path).resolve().parent / "runtime.hepta")
    original.need(actual == source and admission["source_sha256"] == source_sha256,
                  "entire native runtime equals its complete fixed-parent minmax composition")
    original.need(composer.inverse(actual, PARENT_SHA256) == composer.read(parent_source, PARENT_SHA256),
                  "every original 2527 byte restored through the exact complete inverse")
    original.need(admission["opcode"] == 60023 and admission["gradient_inputs_supported"] is True
                  and admission["output_dtype"] == "Bool" and admission["output_requires_grad"] is False
                  and admission["dtype_pairs"] == 36 and admission["complete_native_specialization_inverses"] is True,
                  "explicit binary noAD domain and all native derivations")
    result.update(parent_source_sha256=PARENT_SHA256, source_admission=admission)
    return result
