"""Full literal reference union; neither copied Oracle is admitted as this host's Oracle."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("inplace_float_reference_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
_CONTEXT = None


def source_paths():
    previous = c.load(OLD / "capture_reference.py", "float_reference_original_literal_sources")
    floating = c.load(HERE / "literal_reference.py", "float_reference_complete_float_sources")
    return set(previous.source_paths()) | set(floating.source_paths()) | {Path(__file__).resolve()}


def configure(args, runtime_root):
    global _CONTEXT
    c.need(args.candidate_kind == "noad", "this complete literal union is explicitly the noAD successor")
    _CONTEXT = (Path(args.float_reference).absolute(), Path(runtime_root).absolute())


def read(reference, control, lock):
    c.need(_CONTEXT is not None, "explicit real floating checkpoint and current source roots")
    previous = c.load(OLD / "capture_reference.py", "float_reference_entire_original_bool_reader")
    floating = c.load(HERE / "literal_reference.py", "float_reference_entire_original_float_reader")
    old_rows, old_proof = previous.read(reference, control, lock)
    float_rows, float_proof = floating.read(*_CONTEXT)
    c.need(len(old_rows) == 578 and len(float_rows) == 206
           and old_proof["runtime_qualified"] is float_proof["runtime_qualified"] is False,
           "both entire literal populations retain their independent blocked physical admissions")
    proof = dict(schema="heptatorch.inplace-float.complete-literal-union.v1",
        status="COMPLETE_LITERAL_UNION_PHYSICAL_REFERENCE_ADMISSION_BLOCKED",
        runtime_qualified=False, physical_reference_admission="BLOCKED",
        actual_Torch_executed_here=False, complete_original_bool_I64_reference=old_proof,
        complete_original_floating_reference=float_proof,
        selected_rows=784, original_bool_I64_rows=578, selected_float_noad_rows=206,
        excluded_float_AD_rows=32, excluded_float_AD_rows_fully_model_checked=True,
        no_original_literal_numeric_alias_Version_or_storage_predicate_removed=True)
    return old_rows + float_rows, proof
