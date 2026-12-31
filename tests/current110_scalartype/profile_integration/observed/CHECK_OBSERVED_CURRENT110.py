#!/usr/bin/env python3
"""Execute the real checker and immutable admission for the observed profile."""
import argparse, hashlib, importlib.util, json, os, sys, time
from pathlib import Path
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();root=args.root.resolve(strict=True);out=args.output.resolve()
    if out.exists():raise ValueError('create-only actual checker output')
    if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError('Python -I -S -B')
    out.mkdir(parents=True)
    spec=importlib.util.spec_from_file_location('_current110_real_acceptance',root/'tools/check_acceptance.py')
    A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
    if A.select_registry() is not A.contracts.VERIFIERS:raise ValueError('unchanged exact default R53 registry object')
    started=time.monotonic();actual=A.check(root,profile='current110-scalartype');elapsed=time.monotonic()-started
    raw=encoded(actual);(out/'ACCEPTANCE.json').write_bytes(raw)
    passed=actual['accounting_status']=='PASS' and actual['whole_project_status']=='HOLD' and actual['whole_pytorch_rewrite_complete'] is False and actual['full_upstream_schema_parity_count']==2 and actual['full_derivative_declaration_parity_count']==0 and actual['native_schema_inventory_count']==2590 and actual['derivative_declaration_inventory_count']==688 and actual['open_full_subsystem_gates']==17 and actual['registered_full_contract_verifiers']==2 and actual['qualification_errors']==[] and all(actual['checks'].values())
    report={'schema':'heptatorch.current110.scalartype.real-checker.actual.v1','status':'PASS' if passed else 'FAIL','entry':'check(root, profile="current110-scalartype")','elapsed_seconds':elapsed,'complete_admissions':2 if passed else len(actual['qualified_contracts']['native']),'acceptance':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'default_registry_same_object':True,'new_native_execution':False,'new_reference_execution':False,'main_default_qualification_changed':False,'whole_pytorch_rewrite_complete':False}
    (out/'REPORT.json').write_bytes(encoded(report));print(json.dumps(report,sort_keys=True))
    if not passed:print(json.dumps(actual['qualification_errors'],sort_keys=True),file=sys.stderr)
    return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
