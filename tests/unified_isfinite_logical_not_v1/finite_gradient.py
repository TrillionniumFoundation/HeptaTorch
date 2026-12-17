#!/usr/bin/env python3
"""Run all ten original F32 graph inputs and thirty refusals on common2671."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_isfinite_layout_full_v1/gradient_refusals_v2.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


lock = json.loads((HERE / "finite-lock.json").read_bytes())
raw = ORIGINAL.read_bytes()
pin = lock["fixed_producers"][str(ORIGINAL.relative_to(ROOT))]
need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "entire original ten-input gradient refusal gate")
spec = importlib.util.spec_from_file_location("common2671_finite_gradient_resource_gate", HERE / "finite_run.py")
numerical = importlib.util.module_from_spec(spec)
spec.loader.exec_module(numerical)


def workspace_start(temporary, output):
    numerical.configure_workspace(temporary, output)


def resource_check(output, initial=False):
    result = numerical.check_resources(output)
    need(not initial or result["output_free_bytes"] >= 464*(1<<20), "complete authorized workspace startup reserve")
    return result


old_proof = "proof=old_binding.bind(build/'native/build.json',binary,binding.PARENT,build/'mixed_compare/aggregate.hepta') if name=='baseline2544' else binding.bind(binary,build/'native/build.json',a.parent_source)"
new_proof = "proof=binding.bind(binary,build/'native/build.json',a.parent_source,a.donor_parent_source)"
text = raw.decode()
edits = [
    ("binding=load(HERE/'binding.py','finite_ad_binding')", "binding=load(ADAPTER/'finite_binding.py','finite_ad_binding')", 1),
    ("['baseline-build','repaired-build','parent-source','reference','output']",
     "['common-build','parent-source','reference','output','donor-parent-source','temporary-root']", 1),
    ("    out=a.output.resolve();out.mkdir(exist_ok=False);s.need(shutil.disk_usage(out).free>=710*(1<<20),'complete graph-control budget/reserve')",
     "    workspace_start(a.temporary_root,a.output)\n    out=a.output.resolve();out.mkdir(exist_ok=False);resource_check(out,initial=True)", 1),
    ("    pins={str(x):reference.identity(x) for x in sorted(paths)}",
     "    paths.update((ADAPTER/'finite_gradient.py',ADAPTER/'finite-lock.json'))\n    pins={str(x):reference.identity(x) for x in sorted(paths)}", 1),
    ("    cas=cas_module.Writer(out/'cas');reports={};active=None",
     "    cas=cas_module.Writer(out/'cas');reports={};active=None\n    s.save(out/'complete-gate-derivation.json',COMMON_DERIVATION)", 1),
    ("for name,build in [('baseline2544',a.baseline_build),('repaired2547',a.repaired_build)]:",
     "for name,build in [('common2671',a.common_build)]:", 1),
    (old_proof, new_proof, 1),
    ("            for sample in samples:results.append(execute(active,sample))",
     "            for sample in samples:\n                results.append(execute(active,sample));resource_check(out)", 1),
    ("            reports[name]=dict(status='PASS_UNCHANGED_EXISTING_GRADIENT_REFUSALS',binding=proof,cases=results,session=termination)",
     "            reports[name]=dict(status='PASS_UNCHANGED_EXISTING_GRADIENT_REFUSALS',binding=proof,cases=results,session=termination)\n            s.need(binding.bind(binary,build/'native/build.json',a.parent_source,a.donor_parent_source)==proof,'entire common source/build unchanged after all actual graph controls')", 1),
    ("schema='heptatorch.isfinite-layout.paired-gradient-refusals.v1'",
     "schema='heptatorch.common2671.isfinite.single-image-gradient-refusals.v1'", 1),
    ("actual_cases_per_image=10,actual_refusals_per_image=30,all_actual_refusals=60,results=reports",
     "actual_cases_per_image=10,actual_refusals_per_image=30,all_actual_refusals=30,historical_baseline_reexecuted=False,historical_paired60_results_transferred=False,results=reports", 1),
]
derived = text
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "one complete graph-control replacement")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "one complete graph-control inverse site")
    inverse = inverse.replace(after, before)
need(inverse.encode() == raw, "all complete original graph-control source bytes restore")
DERIVATION = dict(schema="heptatorch.common2671.complete30-gradient-refusal-derivation.v1",
                  original_sha256=sha(raw), derived_sha256=sha(derived.encode()),
                  complete_original_source_inverse=True,
                  entire_original_execute_lowrank_state_and_snapshot_recipe_unchanged=True,
                  original_all84_words_and_complete_legacy_and_union_decoders_unchanged=True,
                  candidate_images=1, original_inputs_per_image=10, original_refusals_per_image=30,
                  historical_baseline_executed=False, historical_paired60_results_transferred=False,
                  additional_before_after_common_build_check=True,
                  explicit_workspace_resource_profile=numerical.DERIVATION["resource_profile"],
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
scope = dict(__name__="common2671_original_graph_refusal_predicates", __file__=str(ORIGINAL),
             ADAPTER=HERE, workspace_start=workspace_start, resource_check=resource_check,
             COMMON_DERIVATION=DERIVATION)
exec(compile(derived, str(HERE / "derived-gradient-refusals.py"), "exec"), scope)
execute, lowrank_state, snapshot_recipe, main, old_binding, legacy, union, s, reference, binding = (
    scope[n] for n in ("execute", "lowrank_state", "snapshot_recipe", "main", "old_binding", "legacy", "union", "s", "reference", "binding"))

if __name__ == "__main__":
    main()
