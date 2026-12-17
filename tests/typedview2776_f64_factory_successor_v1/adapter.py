"""Keep the original four-case runner intact except CLI, binding and report identity."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/common2699_f64_factory_successor_v1/run.py"
ORIGINAL_SHA = "7919721b10533bf899b4c45fa884cfc5786dda05891de3c576eefd8a9457f467"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "entire original four-case native and pure runner")
    edits = (
        ('"""Exact common2699 four-case F64 factory successor and lossless full physical replay."""',
         '"""Exact typedview2776 four-case F64 factory successor and lossless full physical replay."""', 1),
        ('\nimport binding\n', '\nbinding = _SUCCESSOR_BINDING\n', 1),
        ('    for flag in ("binary","build-report","parent-source","donor-parent-source",\n'
         '                 "base-build-report","common-build-report","reference","output"):\n',
         '    for flag in ("binary","build-report","ancestor-source","typed-source","f64-source","reference","output"):\n', 1),
        ('heptatorch.common2699.f64-factory-successor.',
         'heptatorch.typedview2776.f64-factory-successor.', 2),
        ('complete original three-build admission unchanged before/after',
         'complete current2776 build and original F64 model admission unchanged before/after', 1),
        ('complete_three_build_before_after_equal=True',
         'complete_frontier_build_before_after_equal=True', 1),
    )
    derived = original
    records = []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(derived.count(a) == count and b not in derived,
             "exact whole original runner adapter site: " + before)
        derived = derived.replace(a, b)
        records.append(dict(before=before, after=after, occurrences=count))
    recovered = derived
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(recovered.count(b) == count, "whole four-case native/pure inverse site")
        recovered = recovered.replace(b, a)
    need(recovered == original and ORIGINAL.read_bytes() == original,
         "every original numerical,84word,8table,rollback,lifetime and EOF byte restores")
    compile(derived, str(ORIGINAL) + ":typedview2776", "exec", dont_inherit=True, optimize=0)
    return derived, dict(schema="heptatorch.typedview2776.whole-four-case-runner-inverse.v1",
        original=dict(bytes=len(original), sha256=sha(original)),
        derived=dict(bytes=len(derived), sha256=sha(derived)), edits=records,
        whole_original_file_inverse=True, all_four_cases_and_original_counts_unchanged=True,
        complete_raw_replay_and_native_custody_predicates_unchanged=True,
        all_original_reference_values_versions_and_lifetimes_unchanged=True,
        original_status5_failures_not_reclassified=True,
        original_component_numerical_qualification_transferred=False)


def load():
    spec = importlib.util.spec_from_file_location("f64_successor_typedview2776_binding", HERE / "binding.py")
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    binding.source_paths()
    source, proof = derive()
    module = types.ModuleType("f64_successor_original_whole_runner_for_typedview2776")
    module.__file__ = str(ORIGINAL)
    module.__dict__["_SUCCESSOR_BINDING"] = binding
    exec(compile(source, str(ORIGINAL) + ":typedview2776", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    return module, proof
