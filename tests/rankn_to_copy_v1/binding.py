"""Require the complete new source inverse and every original native build artifact."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bind(report_path, binary, source_sha256, parent_source, parent_sha256):
    original = module(ROOT / "tests/rankn_join_promotion_v1/binding.py", "to_copy_original_native_binding")
    result = original.bind(report_path, binary, source_sha256)
    composer = module(ROOT / "tools/current_runtime/rankn_to_copy_v1/compose.py", "to_copy_source_binding")
    expected, admission = composer.compose(parent_source, parent_sha256)
    actual = original.read(Path(report_path).resolve().parent / "runtime.hepta")
    original.need(actual == expected and admission["source_sha256"] == source_sha256,
                  "whole to-copy source exactly recomposed from its explicitly pinned complete parent")
    original.need(admission["complete_parent_inverse"] and admission["complete_command_alias_inverse"],
                  "original functions and public dispatcher fully invertible")
    result.update(parent_source_sha256=parent_sha256, source_admission=admission)
    return result
