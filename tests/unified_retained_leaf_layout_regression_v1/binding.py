"""Whole original logical binding with complete actual2699/2678/2671 custody."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("common2699_regression_binding_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
predecessor, derived, DERIVATION = adapter.binding_source()
successor = adapter.load(adapter.SUCCESSOR, "common2699_regression_complete_actual_binding")
finite_predecessor = adapter.predecessor("finite_binding")
original = predecessor.original
SOURCE_SHA256, PARENT_SHA256, NATIVE_SHA256 = adapter.SOURCE, adapter.PARENT, adapter.NATIVE
adapter.need(successor.SOURCE_SHA256 == SOURCE_SHA256 and successor.NATIVE_SHA256 == NATIVE_SHA256,
             "fixed actual cold image from the complete retained-layout admission")


def source_paths():
    return sorted(set(successor.source_paths() + predecessor.source_paths() + finite_predecessor.source_paths()
                      + [ROOT / path for path in adapter.LOCK["fixed_predecessor_producers"]]
                      + [HERE / path for path in adapter.LOCK["own_execution_files"]]))


scope = dict(__name__="common2699_complete_logical_binding", __file__=str(predecessor.ORIGINAL),
             _source_paths=source_paths, _successor=successor)
exec(compile(derived, str(HERE / "derived-complete-logical-binding.py"), "exec"), scope)


def bind(report_path, binary, source_sha256, parent_source, donor_parent_source, base_build_report, common_build_report):
    adapter.need(source_sha256 == SOURCE_SHA256, "explicit exact repaired2699 source")
    result = scope["bind"](report_path, binary, source_sha256, parent_source, donor_parent_source,
                           base_build_report, common_build_report)
    adapter.need(result["native_sha256"] == NATIVE_SHA256 and result["functions"] == 2699
                 and result["objects"] == 52, "exact current ELF and all52 native units")
    result["binding_derivation"] = DERIVATION
    return result
