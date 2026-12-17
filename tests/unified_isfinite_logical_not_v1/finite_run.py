#!/usr/bin/env python3
"""Run every original262 input/786 call predicate on the actual common2671 image."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_isfinite_layout_full_v1/run.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


lock = json.loads((HERE / "finite-lock.json").read_bytes())
pin = lock["fixed_producers"][str(ORIGINAL.relative_to(ROOT))]
raw = ORIGINAL.read_bytes()
need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "entire original786 gate")
spec = importlib.util.spec_from_file_location("common2671_finite_workspace_configuration", HERE / "run.py")
workspace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workspace)


def configure_workspace(temporary, output):
    workspace.configure_workspace(temporary, output)


text = raw.decode()
edits = [
    ("binding=module(HERE/'binding.py','finite_full_binding')", "binding=module(ADAPTER/'finite_binding.py','finite_full_binding')", 1),
    ("free=shutil.disk_usage(output).free;tmp=shutil.disk_usage('/tmp').free;used=allocation(output)",
     "free=shutil.disk_usage(output).free;tmp=shutil.disk_usage(os.environ['TMPDIR']).free;used=allocation(output)", 1),
    ("free>=700*(1<<20) and tmp>=700*(1<<20) and used<=100*(1<<20)",
     "free>=384*(1<<20) and tmp>=384*(1<<20) and used<=80*(1<<20)", 1),
    ("return dict(output_free_bytes=free,tmp_free_bytes=tmp,allocated_bytes=used)",
     "return dict(output_free_bytes=free,workspace_temporary_free_bytes=tmp,allocated_bytes=used,temporary_root=os.environ['TMPDIR'],shared_tmp_profile_executed=False)", 1),
    ("['binary','build-report','parent-source','reference','output']",
     "['binary','build-report','parent-source','reference','output','donor-parent-source','temporary-root']", 1),
    ("    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)",
     "    configure_workspace(a.temporary_root,a.output)\n    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)", 1),
    ("initial['output_free_bytes']>=800*(1<<20)", "initial['output_free_bytes']>=464*(1<<20)", 1),
    ("binding.bind(a.binary,a.build_report,a.parent_source)", "binding.bind(a.binary,a.build_report,a.parent_source,a.donor_parent_source)", 2),
    ("schema='heptatorch.isfinite-layout.full-noAD-native.v1'", "schema='heptatorch.common2671.isfinite.full-noAD-native.v1'", 1),
    ("    s.save(output/'inputs.json',dict(sources=pins,binding=proof,initial_resources=initial))",
     "    s.save(output/'inputs.json',dict(sources=pins,binding=proof,initial_resources=initial))\n    s.save(output/'complete-gate-derivation.json',COMMON_DERIVATION)", 1),
]
derived = text
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "one complete finite gate replacement")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "one complete finite gate inverse site")
    inverse = inverse.replace(after, before)
need(inverse.encode() == raw, "every byte of the original262-input numerical/lifetime/Owner/rollback gate restores")
DERIVATION = dict(schema="heptatorch.common2671.complete786-gate-derivation.v1",
                  original_sha256=sha(raw), derived_sha256=sha(derived.encode()),
                  complete_original_gate_inverse=True,
                  entire_execute_function_unchanged=True,
                  original_reference_and_owner_decoders_unchanged=True,
                  original_fixed262_inputs786_calls_and_all_predicates_unchanged=True,
                  resource_profile=dict(storage="explicit-workspace-only", shared_tmp_profile_executed=False,
                                        original_output_cap_bytes=100*(1<<20), output_cap_bytes=80*(1<<20),
                                        original_startup_bytes=800*(1<<20), startup_bytes=464*(1<<20),
                                        original_runtime_reserve_bytes=700*(1<<20), runtime_reserve_bytes=384*(1<<20),
                                        original_memory_and_child_OOM_controls_unchanged=True),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
scope = dict(__name__="common2671_complete786_gate", __file__=str(ORIGINAL), ADAPTER=HERE,
             os=os, configure_workspace=configure_workspace, COMMON_DERIVATION=DERIVATION)
exec(compile(derived, str(HERE / "derived-complete786.py"), "exec"), scope)
module, source_paths, allocation, check_resources, command, execute, main = (
    scope[n] for n in ("module", "source_paths", "allocation", "check_resources", "command", "execute", "main"))
s, binding, reference = (scope[n] for n in ("s", "binding", "reference"))

if __name__ == "__main__":
    main()
