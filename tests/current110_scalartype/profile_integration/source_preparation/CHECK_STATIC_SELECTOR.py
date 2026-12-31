#!/usr/bin/env python3
"""Check existing default accounting and explicit unknown-profile refusal."""
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2])
def load(name):
    p=ROOT/'tools'/name;s=importlib.util.spec_from_file_location(name.replace('.','_'),p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def need(v,m):
    if not v:raise ValueError(m)
old,new=load('original_check_acceptance.py'),load('check_acceptance.py')
first=old.check(ROOT);second=new.check(ROOT);explicit=new.check(ROOT,profile='r53')
need(second==explicit,'actual default and explicit R53 full accounting bytes')
a=dict(first);b=dict(second);a.pop('acceptance_source_sha256');b.pop('acceptance_source_sha256')
need(a==b,'all original accounting fields, denominators, checks and default registry semantics')
need(new.select_registry() is new.select_registry('r53') is new.contracts.VERIFIERS,'same exact original default registry object')
need(second['accounting_status']=='PASS' and second['whole_project_status']=='HOLD' and second['full_upstream_schema_parity_count']==second['full_derivative_declaration_parity_count']==0 and second['open_full_subsystem_gates']==17 and second['registered_full_contract_verifiers']==2 and not second['qualified_contracts']['native'],'unqualified original full scope and two original registrations')
refused=[]
for value in ('','current110','../puretype48_r53_v1.py','R53','current110-scalartype-extra',None,False,1,[]):
    try:new.check(ROOT,profile=value)
    except ValueError as e:need(str(e)=='unknown qualification profile','exact source-owned unknown-profile refusal');refused.append({'value':value,'error':str(e)})
    else:raise ValueError('unknown profile accepted')
report={'schema':'heptatorch.scalartype.profile-selector.actual-original-scope-check.v1','status':'PASS_ORIGINAL_UNQUALIFIED_SCOPE_AND_UNKNOWN_PROFILE_REFUSAL_ONLY','original':first,'default':second,'explicit_r53':explicit,'unknown_profile_refusals':refused,'original_engine_unchanged':Path(old.contracts.__file__).read_bytes()==Path(new.contracts.__file__).read_bytes(),'native_contract_callback_executed':False,'current110_contract_pass_claimed':False,'old_r53_complete_evidence_regression_still_required':True,'current110_complete_evidence_regression_still_required':True}
OUT.mkdir(parents=True,exist_ok=False);raw=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();(OUT/'REPORT.json').write_bytes(raw);need((OUT/'REPORT.json').read_bytes()==raw,'whole actual selector check report')
print(json.dumps({'status':report['status'],'unknown_profile_refusals':len(refused),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},sort_keys=True))
