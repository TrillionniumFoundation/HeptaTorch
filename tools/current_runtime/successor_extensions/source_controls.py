#!/usr/bin/env python3
"""Check every original full33 source gate plus the explicit complete1009 adapters.

All original33 source controls still run on their exact historical938 source
projection. Current1009 admission separately requires its complete source
inverse, exact owner one-body inverse, and the seven-role Threshold alias gate.
No historical numeric PASS or lost execution report supplies current credit.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = HERE.parent
OLD_SOURCE_CONTROLS = "a67663685d427784a0eb08b2b3cc8285307788477b131e092a927202758181e4"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name, pin=None):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "single-link source control implementation")
    raw = path.read_bytes()
    need(pin is None or sha(raw) == pin, "frozen entire source identity: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def apply(original, replacements):
    value = original
    for item in replacements:
        before, after = item["before"].encode(), item["after"].encode()
        need(before and before != after and value.count(before) == item["count"], "exact forward source site")
        value = value.replace(before, after)
    inverse = value
    for item in reversed(replacements):
        before, after = item["before"].encode(), item["after"].encode()
        need(inverse.count(after) == item["count"], "exact inverse source site")
        inverse = inverse.replace(after, before)
    need(inverse == original, "every complete original source byte recovered")
    return value


def memory():
    result = dict(ru_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    for path, keys in ((Path("/proc/self/status"), {"VmRSS", "VmHWM"}),
                       (Path("/proc/meminfo"), {"MemAvailable", "Shmem"})):
        if path.exists():
            for line in path.read_text().splitlines():
                name, _, value = line.partition(":")
                if name in keys:
                    result[name] = value.strip()
    return result


def run(parent):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized complete source controls")
    started = time.monotonic()
    observations = []
    def stage(name):
        row = dict(stage=name, elapsed_seconds=time.monotonic() - started, resources=memory())
        observations.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
    p = load(HERE / "project.py", "successor_extensions_source_control_project")
    before = p.input_inventory()
    stage("complete-current-input-closure")
    metadata = load(HERE / "metadata_controls.py", "successor_extensions_metadata_source_controls").run()
    need(metadata["status"] == "PASS_METADATA_SOURCE_CONTROLS_ONLY"
         and len(metadata["wrappers"]) == 21 and len(metadata["older_wrapper_lineage"]) == 20,
         "all original full33 wrapper and older-source derivations")
    stage("original-wrapper-and-threshold-reader-inverses")
    old = load(RUNTIME / "parameterized_threshold_integration/source_controls.py",
               "successor_extensions_preserved_historical33", OLD_SOURCE_CONTROLS)
    historical = old.run(parent)
    need(historical["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN" and historical["functions"] == 938
         and historical["original32_source_controls_preserved"]
         and historical["threshold_component_source_controls"]["controls"] == 454,
         "all original33 source controls remain independently mandatory")
    stage("complete-original33-source-controls")
    candidate = p.project(parent)
    proof = p.verify(parent, candidate)
    need(proof["functions"] == 1009 and proof["source_sha256"] == p.SOURCE
         and proof["complete_source_inverse_chain_verified"] is True
         and proof["whole_source_inverse_verified"] is True,
         "entire actual1009 source and complete ancestor inverse")
    stage("actual1009-complete-source-inverse")
    adapter = load(HERE / "adapter.py", "successor_extensions_original27_controls").controls()
    need(adapter["status"] == "PASS_SOURCE_ADAPTER_CONTROLS_ONLY"
         and adapter["required_original_observers"] == 27,
         "all original27 observer plans and original19 coordinator")
    coordinators = {}
    for name in ("inherited29", "inherited30", "inherited31", "inherited32"):
        raw, identity = load(HERE / (name + ".py"), "successor_extensions_" + name).adapted_source()
        need(identity["whole_file_inverse_verified"], "whole original inherited coordinator inverse")
        compile(raw, str(HERE / (name + ".py")), "exec", dont_inherit=True, optimize=0)
        coordinators[name] = identity
    owner_parent = p.owner_parent(parent)
    owner_module = load(HERE / "owner_admission.py", "successor_extensions_actual_owner_control")
    owner = owner_module.verify(owner_parent, candidate)
    need(owner["functions"] == owner["actual_successor_function_count"] == 1009
         and owner["unchanged_predecessor_functions"] == 1008
         and owner["changed_functions"] == ["half_dtype_audit"]
         and owner["whole_source_inverse_verified"]
         and owner["original_source_contract_function_counts_retained"] == [927, 933],
         "actual1009 one-body owner inverse with all original dependencies retained")
    stage("original27-coordinators-and-actual-owner-inverse")
    bridge = load(HERE / "threshold_source_admission.py", "successor_extensions_threshold_alias")
    adapted, alias_proof = bridge.derive()
    successor = types.ModuleType("successor_extensions_threshold_complete_source_controls")
    successor.__dict__.update(__file__=str(bridge.ORIGINAL), _successor_alias_admission=bridge.alias_admission)
    exec(compile(adapted, str(bridge.ORIGINAL), "exec", dont_inherit=True, optimize=0), successor.__dict__)
    contract = json.loads(successor.read(successor.CONTRACT))
    tail_proof = successor.verify_tail_helper(contract)
    wrapper = contract["wrapper_predecessor"]
    wrapper_original = p.read(successor.HERE / wrapper["path"], wrapper["sha256"])
    wrapper_actual = p.read(bridge.ORIGINAL, bridge.ORIGINAL_SHA256)
    need(apply(wrapper_original, [dict(row, count=1) for row in wrapper["changes"]]) == wrapper_actual,
         "complete original failed wrapper inverse, with every numeric predicate retained")
    cleanup = dict(tail=tail_proof, wrapper_original_sha256=sha(wrapper_original),
        wrapper_actual_sha256=sha(wrapper_actual), wrapper_whole_file_inverse_exact=True,
        original3508_full_failure_preserved=True, original_control_slots=2,
        original9680_matrix_preserved=True, original158_control_positions_preserved=True,
        source_admission_only=True)
    derived, threshold = successor.derive(successor.read(successor.ORIGINAL), contract)
    receipt_binding = load(HERE / "threshold_build_receipt_controls.py",
        "successor_extensions_threshold_receipt_controls").run()
    need(receipt_binding["status"] == "PASS_RECEIPT_BINDING_SOURCE_CONTROLS_ONLY"
         and len(receipt_binding["invalid_sources_rejected"]) == 6
         and receipt_binding["old_shadow_failure_reproduced"]["rejected"] is True
         and receipt_binding["repaired_binding"]["rejected"] is False
         and receipt_binding["changed_receipt_rejected"]["rejected"] is True
         and receipt_binding["executed_observer_sha256"] == sha(derived),
         "the actual second cold-build receipt survives both composition selectors and rejects changed metadata")
    admission = successor.native_admission(parent, candidate, p.verify)
    need(threshold["whole_file_inverse_exact"] and threshold["original_matrix_cases"] == 9680
         and threshold["original_controls"] == 158 and threshold["original_control_slots_replaced"] == 2
         and admission["actual_source_sha256"] == p.SOURCE and admission["supplied_callback_used"] is True,
         "all9680 cases and158 controls retained, plus complete actual1009 source admission")
    fixed_project = successor.load(successor.COMPONENT / "project.py", "successor_fixed_saved_source",
                                   contract["native_project_sha256"])
    fixed_source = fixed_project.project(parent)
    need(sha(fixed_source) == contract["default_native_source_sha256"], "entire original saved-source identity")
    fixed, actual = fixed_project.bodies(fixed_source), p.core().bodies(candidate)
    bridge.alias_admission(successor.FUNCTIONS, fixed, actual)
    alias_rejections = []
    for name in (*successor.FUNCTIONS, bridge.ALIAS):
        damaged = dict(actual)
        damaged[name] = damaged[name] + b"\n"
        try:
            bridge.alias_admission(successor.FUNCTIONS, fixed, damaged)
        except (ValueError, AssertionError):
            alias_rejections.append(name)
        else:
            raise AssertionError("altered complete Threshold source role was admitted: " + name)
    need(len(alias_rejections) == 8 and len(set(alias_rejections)) == 8,
         "all seven original roles plus the complete retained alias must reject changed bytes")
    stage("threshold9680-source-bridge-and-eight-rejections")
    wrong = []
    def reject(label, function):
        try:
            function()
        except (ValueError, AssertionError):
            wrong.append(label)
        else:
            raise AssertionError("invalid source accepted: " + label)
    parent972 = p.core().recover972(candidate)
    need(p.core().bodies(parent972) and len(p.core().bodies(parent972)) == 972,
         "whole inverse physically recovers the original972 source")
    reject("appended fixed858", lambda:p.project(parent + b"\n"))
    reject("truncated actual1009", lambda:p.core().recover_parent(candidate[:-1]))
    reject("appended actual1009", lambda:p.core().recover_parent(candidate + b"\n"))
    reject("historical972 substituted", lambda:p.core().recover_parent(parent972))
    reject("owner unrepaired1009 substituted", lambda:p.core().recover_parent(owner_parent))
    reject("already repaired owner parent", lambda:owner_module.verify(candidate, candidate))
    reject("unknown predecessor role", lambda:p.predecessor(parent, "unknown"))
    reject("unknown successor input", lambda:p.pinned("successor_extensions/unknown.py"))
    # Warm lookup must reopen/hash the whole target every time. The complete
    # expected-digest cache contains no source bytes and no source PASS result.
    relative = "successor_extensions/threshold_source_admission.py"
    first_read = p.pinned(relative)
    need(p.pinned(relative) == first_read and sha(first_read) == before[str(RUNTIME / relative)],
         "cached expected identity still reads the exact full physical target")
    need(all(isinstance(key, str) and isinstance(value, str) and len(value) == 64
             for key, value in p._pin_index().items()), "only expected SHA256 identities are cached")
    need(before == p.input_inventory(), "every complete original and current source input remains unchanged")
    stage("all-controls-and-complete-closure-recheck")
    return dict(schema="heptatorch.successor-extensions.source-controls.v2",
        status="PASS_SOURCE_CONTROLS_ONLY", functions=1009, objects=21, source_sha256=p.SOURCE,
        pin_index_version=2, resource_observations=observations,
        historical938_original33_source_controls=historical, historical_source_only=True,
        original32_and_threshold454_source_controls_preserved=True,
        actual1009_source_admission=proof, actual1009_owner_source_admission=owner,
        original27_adapter_controls=adapter, coordinator_adaptations=coordinators,
        metadata_source_controls=metadata,
        observer_wrapper_derivations=metadata["older_wrapper_lineage"],
        deleted_metadata_sites_rejected=metadata["rejected_removed_sites"],
        invalid_source_controls_rejected=wrong, threshold_explicit_tail_derivation=threshold,
        threshold_second_build_receipt_controls=receipt_binding,
        threshold_source_alias_derivation=alias_proof, threshold_alias_corruptions_rejected=alias_rejections,
        threshold_actual1009_source_admission=admission, threshold_page_cleanup_source_successor=cleanup,
        complete_input_inventory=before, all_inputs_unchanged=True,
        original33_numeric_matrices_executed=False, native_execution_performed=False, Torch_executed=False,
        earlier_lost_execution_reports_reconstructed=False, numerical_qualification_transferred=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new source-control output required")
    report = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], functions=1009, objects=21,
        wrapper_files=len(report["observer_wrapper_derivations"]),
        removed_sites_rejected=len(report["deleted_metadata_sites_rejected"]),
        invalid_source_controls_rejected=len(report["invalid_source_controls_rejected"]),
        threshold_alias_corruptions_rejected=len(report["threshold_alias_corruptions_rejected"]))), flush=True)


if __name__ == "__main__":
    main()
