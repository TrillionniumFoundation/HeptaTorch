"""Whole original finite layout binding plus the complete current image custody."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("common2699_finite_binding_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
predecessor, derived, DERIVATION = adapter.finite_binding_source()
common = adapter.load(HERE / "binding.py", "common2699_finite_complete_current_binding")


def source_paths():
    return sorted(set(predecessor.source_paths() + common.source_paths()))


scope = dict(__name__="common2699_complete_finite_binding", __file__=str(predecessor.ORIGINAL),
             _source_paths=source_paths, _common=common)
exec(compile(derived, str(HERE / "derived-complete-finite-binding.py"), "exec"), scope)
SOURCE, PARENT, NATIVE = (scope[name] for name in ("SOURCE", "PARENT", "NATIVE"))


def bind(binary, build_report, parent_source, donor_parent_source, base_build_report, common_build_report):
    result = scope["bind"](binary, build_report, parent_source, donor_parent_source,
                           base_build_report, common_build_report)
    result["finite_binding_derivation"] = DERIVATION
    return result
