#!/usr/bin/env python3
"""Consume every recorded786 classification and30 graph-refusal frame and Owner."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_isfinite_layout_full_v1/replay.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


lock = json.loads((HERE / "finite-lock.json").read_bytes())
raw = ORIGINAL.read_bytes()
pin = lock["fixed_producers"][str(ORIGINAL.relative_to(ROOT))]
need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "entire original independent physical replay")


def prepare_workspace(temporary, output, native):
    native.configure_workspace(temporary, output)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    need(shutil.disk_usage(Path(output).parent).free >= 384*(1<<20), "explicit workspace replay reserve")


def no_execution(event, args):
    if event.startswith("subprocess.") or event in ("os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.exec"):
        raise RuntimeError("pure physical replay cannot execute a child process: " + event)


old_gradient_binding = """        if name=='baseline2544':
            bound=gradient.old_binding.bind(build/'native/build.json',build/'native/heptatorch',native.binding.PARENT,build/'mixed_compare/aggregate.hepta')
            reader_bound=bound
        else:
            bound=native.binding.bind(build/'native/heptatorch',build/'native/build.json',args.parent_source);reader_bound=bound['native']"""
new_gradient_binding = """        bound=native.binding.bind(build/'native/heptatorch',build/'native/build.json',args.parent_source,args.donor_parent_source);reader_bound=bound['native']"""
text = raw.decode()
edits = [
    ("native=load(HERE/'run.py','finite_replay_complete_native_controller')",
     "native=load(ADAPTER/'finite_run.py','finite_replay_complete_native_controller')", 1),
    ("gradient=load(HERE/'gradient_refusals_v2.py','finite_replay_complete_gradient_controller')",
     "gradient=load(ADAPTER/'finite_gradient.py','finite_replay_complete_gradient_controller')", 1),
    ("bound=native.binding.bind(args.repaired_build/'native/heptatorch',args.repaired_build/'native/build.json',args.parent_source)",
     "bound=native.binding.bind(args.common_build/'native/heptatorch',args.common_build/'native/build.json',args.parent_source,args.donor_parent_source)", 1),
    ("for name,build in [('baseline2544',args.baseline_build),('repaired2547',args.repaired_build)]:",
     "for name,build in [('common2671',args.common_build)]:", 1),
    (old_gradient_binding, new_gradient_binding, 1),
    ("status='PASS_COMPLETE_60_REFUSAL_PHYSICAL_REPLAY',actual_graph_cases_per_image=10,total_refusals=60,counts=counts",
     "status='PASS_COMPLETE_30_REFUSAL_PHYSICAL_REPLAY',actual_graph_cases_per_image=10,total_refusals=30,historical_baseline_reexecuted=False,historical_paired60_results_transferred=False,counts=counts", 1),
    ("['execution','gradient-execution','reference','baseline-build','repaired-build','parent-source','output']",
     "['execution','gradient-execution','reference','common-build','parent-source','output','donor-parent-source','temporary-root']", 1),
    ("    args=p.parse_args()",
     "    args=p.parse_args()\n    prepare_workspace(args.temporary_root,args.output,native)\n    sys.addaudithook(no_execution)", 1),
    ("    pins={str(x):native.reference.identity(x) for x in own}",
     "    own.extend((ADAPTER/'finite_replay.py',ADAPTER/'finite_gradient.py',ADAPTER/'finite-lock.json'))\n    pins={str(x):native.reference.identity(x) for x in own}", 1),
    ("schema='heptatorch.isfinite-layout.complete-native-and-gradient-replay.v1'",
     "schema='heptatorch.common2671.isfinite.complete-native-and-gradient-replay.v1'", 1),
    ("        numerical=replay_numerical(args.execution,args),gradient=replay_gradient(args.gradient_execution,args),reader_sources=pins,",
     "        numerical=replay_numerical(args.execution,args),gradient=replay_gradient(args.gradient_execution,args),reader_sources=pins,complete_replay_derivation=COMMON_DERIVATION,", 1),
    ("    s.need(pins=={str(x):native.reference.identity(x) for x in own},'whole replay sources unchanged')",
     "    after=native.binding.bind(args.common_build/'native/heptatorch',args.common_build/'native/build.json',args.parent_source,args.donor_parent_source)\n    s.need(after==document(args.execution/'inputs.json')['binding']==document(args.gradient_execution/'report.json')['results']['common2671']['binding'],'entire shared image unchanged after all physical replay')\n    s.need(pins=={str(x):native.reference.identity(x) for x in own},'whole replay sources unchanged')\n    s.need(shutil.disk_usage(args.output.parent).free>=384*(1<<20),'explicit workspace replay reserve after complete read')", 1),
]
derived = text
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "one complete physical replay replacement")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "one complete physical replay inverse site")
    inverse = inverse.replace(after, before)
need(inverse.encode() == raw, "every byte of the complete original physical replay restores")
DERIVATION = dict(schema="heptatorch.common2671.complete786-plus30-replay-derivation.v1",
                  original_sha256=sha(raw), derived_sha256=sha(derived.encode()),
                  complete_original_source_inverse=True,
                  original_complete_wire_parser_and_Owner_CAS_decoders_unchanged=True,
                  original_request_response_owner_EOF_and_exhaustion_predicates_unchanged=True,
                  all262_numerical_inputs786_calls_and2367_frames3406_owners_required=True,
                  all10_candidate_graph_inputs30_refusals_required=True,
                  historical_baseline_reexecuted=False, historical_paired60_results_transferred=False,
                  no_child_execution_permitted=True, shared_tmp_profile_executed=False,
                  workspace_reserve_bytes=384*(1<<20),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
scope = dict(__name__="common2671_complete_physical_replay", __file__=str(ORIGINAL),
             ADAPTER=HERE, prepare_workspace=prepare_workspace, no_execution=no_execution,
             sys=sys, shutil=shutil, COMMON_DERIVATION=DERIVATION)
exec(compile(derived, str(HERE / "derived-complete-finite-replay.py"), "exec"), scope)
main = scope["main"]

if __name__ == "__main__":
    main()
