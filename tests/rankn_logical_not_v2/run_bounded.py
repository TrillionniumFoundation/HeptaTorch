#!/usr/bin/env python3
"""Run all 731 unchanged cases with an explicit 80 MiB evidence budget and 700 MiB reserve."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=HERE/'run.py'
ORIGINAL_SHA256='36c5c7cc08acb0870acd304dc63ab389ccbae279b03e015b7bb4fdac3404764e'

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

raw=ORIGINAL.read_bytes()
need(sha(raw)==ORIGINAL_SHA256,'complete unchanged 731-case gate')
budget=json.loads((HERE/'resource-budget.json').read_bytes())
baseline_raw=(HERE/'evidence/resource-baseline60025.json').read_bytes()
need(sha(baseline_raw)==budget['complete_baseline_report_sha256'],'complete original measured evidence footprint')
baseline=json.loads(baseline_raw)
need(baseline['status']=='PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT'
     and baseline['cases']==baseline['calls']==731
     and baseline['frames']==5091 and baseline['owner_observations']==7739
     and baseline['allocation_refusals']==baseline['smaller_recovery_calls']==7,
     'whole unchanged population supplies the measured budget baseline')
need(baseline['final_resources']['output_allocated_bytes']==budget['measured_complete_output_allocated_bytes']
     and budget['measured_complete_output_allocated_bytes']*2<80*(1<<20)
     and budget['output_limit_bytes']==80*(1<<20)
     and budget['runtime_free_reserve_bytes']==700*(1<<20)
     and budget['initial_free_required_bytes']==780*(1<<20),
     'two measured complete records fit the stricter cap; startup reserves the entire cap')
spec=importlib.util.spec_from_file_location('logical_not_original_complete731_gate',ORIGINAL)
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
tree=ast.parse(raw)
definition=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='resource_snapshot')
resource_original=''.join(raw.decode().splitlines(keepends=True)[definition.lineno-1:definition.end_lineno])
resource_edits=[('(1100000000 if initial else 700*(1<<20))','(780*(1<<20) if initial else 700*(1<<20))'),
                ('allocated > 200*(1<<20)','allocated > 80*(1<<20)')]
resource_body=resource_original
for before,after in resource_edits:
    need(resource_body.count(before)==1 and after not in resource_body,'exact resource-only budget replacement')
    resource_body=resource_body.replace(before,after)
inverse=resource_body
for before,after in reversed(resource_edits):
    need(inverse.count(after)==1,'exact resource-only inverse site')
    inverse=inverse.replace(after,before)
need(inverse==resource_original,'complete original resource function inverse')
resource_scope=dict(original.__dict__)
exec(compile(resource_body,str(HERE/'derived-budget-resource.py'),'exec'),resource_scope)

complete=original.source
capture='    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n'
captured=capture+'''    names |= {"tests/rankn_logical_not_v2/" + name for name in (
        "run_bounded.py", "resource-budget.json", "evidence/resource-baseline60025.json")}
'''
report_line='        report = dict(schema="heptatorch.rankn-logical-not.native.v1",'
budget_report=report_line+' resource_profile=RESOURCE_BUDGET_PROFILE,'
gate_edits=[(capture,captured),(report_line,budget_report)]
derived=complete
for before,after in gate_edits:
    need(derived.count(before)==1 and after not in derived,'exact evidence/provenance-only whole gate edit')
    derived=derived.replace(before,after)
inverse=derived
for before,after in reversed(gate_edits):
    need(inverse.count(after)==1,'exact complete gate inverse site')
    inverse=inverse.replace(after,before)
need(inverse==complete,'every original numerical/graph/Owner/control predicate retained')
DERIVATION=dict(original_wrapper_sha256=ORIGINAL_SHA256,complete_original_gate_inverse=True,
    complete_original_resource_function_inverse=True,original_gate=original.DERIVATION,
    original_resource_sha256=sha(resource_original.encode()),derived_resource_sha256=sha(resource_body.encode()),
    original_effective_gate_sha256=sha(complete.encode()),derived_effective_gate_sha256=sha(derived.encode()),
    resource_edits=[dict(before=a,after=b) for a,b in resource_edits],
    provenance_edits=[dict(before=a,after=b) for a,b in gate_edits],
    original_numerical_population_and_all_predicates_unchanged=True,
    original_1_1GB_startup_profile_executed=False,resource_profile=budget)
scope=dict(__name__='logical_not_complete731_bounded_gate',__file__=str(Path(__file__).resolve()),
           DERIVATION=DERIVATION,resource_snapshot=resource_scope['resource_snapshot'],RESOURCE_BUDGET_PROFILE=budget)
exec(compile(derived,str(HERE/'derived-bounded-run.py'),'exec'),scope)
main=scope['main']

if __name__=='__main__':main()
