"""Full2699 admission retaining the complete2678 and2671 source/build proofs."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASELINE = ROOT / "tests/unified_typed_classify_v1/binding.py"
DELEGATE = ROOT / "tests/unified_retained_leaf_layout_v1/binding.py"
SOURCE_SHA256 = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
NATIVE_SHA256 = "021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


lock = json.loads((HERE / "adapter-lock.json").read_bytes())
for relative, expected in lock["fixed_producers"].items():
    raw = (ROOT / relative).read_bytes()
    need(len(raw) == expected["bytes"] and sha(raw) == expected["sha256"],
         "whole frozen classification/admission producer: " + relative)
need(sha(BASELINE.read_bytes()) == "93f9c15cbd103b4e15a7003e0b29965823bef4c558bd63961c2a68c6429bfd0e"
     and sha(DELEGATE.read_bytes()) == "5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf",
     "both whole final baseline and successor admissions")
baseline = module(BASELINE, "classification2699_complete_original2678_admission")
delegate = module(DELEGATE, "classification2699_complete_retained_layout_admission")
original = baseline.original
DERIVATION = dict(schema="heptatorch.common2699.classification-whole-admission-delegation.v1",
    original_common2678_binding=lock["fixed_producers"][str(BASELINE.relative_to(ROOT))],
    actual_common2699_binding=lock["fixed_producers"][str(DELEGATE.relative_to(ROOT))],
    complete_original_source_inverse=baseline.DERIVATION["complete_original_source_inverse"],
    whole_original_common2678_and2671_bindings_executed_unchanged=True,
    successor_uses_complete_physical_source_alias_and_cold_build_admission=True,
    numerical_qualification_transferred=False, delegate_DERIVATION_global_invented=False,
    inherited=baseline.DERIVATION)


def source_paths():
    own = [HERE / name for name in ("binding.py", "run.py", "replay.py", "adapter-lock.json")]
    return sorted(set(own + baseline.source_paths() + delegate.source_paths()
                      + [ROOT / name for name in lock["fixed_producers"]]))


def bind(report_path, binary, source_sha256, parent_source, donor_parent_source,
         base_build_report, common_build_report):
    need(source_sha256 == SOURCE_SHA256, "exact classification successor source")
    result = delegate.bind(report_path, binary, source_sha256, parent_source, donor_parent_source,
                           base_build_report, common_build_report)
    need(result["source_sha256"] == SOURCE_SHA256 and result["native_sha256"] == NATIVE_SHA256
         and result["functions"] == 2699 and result["objects"] == 52,
         "actual complete2699 source/ELF and all52 objects")
    parent = result["complete_original_common2678_admission"]
    need(parent["source_sha256"] == baseline.SOURCE_SHA256 and parent["functions"] == 2678
         and parent["native_sha256"] == "738b48ed5b68539c019540e8bdf890e65c6121ff54389c4c99309d4c014f3c23"
         and parent["binding_derivation"] == baseline.DERIVATION,
         "entire original2678 admission and its original source inverse remain exact")
    earlier = parent["complete_original_common2671_admission"]
    need(earlier["source_sha256"] == baseline.PARENT_SHA256 and earlier["functions"] == 2671
         and result["all_original_common2671_admission_preserved"] is True
         and result["parent_numerical_qualification_transferred"] is False,
         "entire original2671 admission without numerical transfer")
    need(result["common_build_custody"]["native_units"] == 52
         and result["common_build_custody"]["native_processes"] == 53
         and len(result["common_build_custody"]["complete_native_inputs"]) == 60,
         "all actual successor compiler/linker processes and portable inputs")
    result.update(binding_derivation=DERIVATION,
                  complete_original_classification_source_and_build_bindings_preserved=True,
                  classification_numerical_qualification_transferred=False)
    return result
