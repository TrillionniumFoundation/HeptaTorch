#!/usr/bin/env python3
"""Audit only existing ZIPs/records, with explicit omitted-body boundaries."""
import argparse,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from audit_archive import *
from audit_contracts import select_archive,slice_archive,diagonal_archive
from audit_observations import reference_rows
from audit_readers import select_semantics,slice_custody
from audit_diagonal import diagonal_reports
from collections import Counter

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in('zip-root','materialized-root','api','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated read-only audit')
 a.output.mkdir(mode=0o700,parents=False,exist_ok=False)
 result=dict(schema='heptatorch.three-original-ci.compacts-independent-audit.v1',status='RUNNING',runs={},native_executed=False,Torch_imported=False,compiler_executed=False,downloaded_again=False,historical_physical_metadata_recreated=False,original_runs_replayed=False)
 try:
  result['checker_sources']={n:fact(read(HERE/n))for n in('check_three_compacts.py','audit_archive.py','audit_contracts.py','audit_observations.py','audit_readers.py','audit_diagonal.py')}
  api_raw=read(a.api);api=doc(api_raw);retrieval_raw=read(a.zip_root/'retrieval.json');retrieval=doc(retrieval_raw)
  result['original_api']=fact(api_raw);result['ROOT_original_retrieval']=fact(retrieval_raw)
  for label in('select','slice','diagonal-cold'):
   root=a.materialized_root/label;archive,parts=audit_zip(label,a.zip_root,a.materialized_root,retrieval)
   run=dict(identity=api_bind(api,label),archive={k:v for k,v in archive.items()if k!='members'})
   m=archive['members'];run['full_member_index']=save(a.output/(label+'-member-index.json'),m)
   run['archive_contract']=dict(select=select_archive,slice=slice_archive,**{'diagonal-cold':diagonal_archive})[label](root,archive,parts)
   run['complete_available_process_receipts']=process_receipts(root,m)
   if label in('select','slice'):
    observation,rows,strict,report,cases,public=reference_rows(root,m,label);run['official_raw_observation_audit']=observation
    if label=='select':
     run['semantic_replay']=select_semantics(root,m,rows,strict,cases,public,a.output)
     new=doc(body(root,m,'payload/run/report.json'))
     need(new['actual_comparison']==pair(body(root,m,'payload/run/strict/comparison.json'))and new['inputs_before']==new['inputs_after']and new['old_failure_preserved']is True,'new strict whole report/source chain')
     old=doc(body(root,m,'payload/run/official/compact/payload/reference-comparison.json'))
     run['preserved_original_select_failure']=dict(status=old['status'],differences=len(old['differences']),fields=dict(Counter(d['field']for d in old['differences'])),pin=fact(body(root,m,'payload/run/official/compact/payload/reference-comparison.json')))
    else:run['complete_retained_reference_custody']=slice_custody(root,m,report,strict)
   else:run['source_cold']=diagonal_reports(root,m)
   result['runs'][label]=run
   print(json.dumps(dict(stage=label,status='READ_ONLY_AUDIT_PASS',members=archive['tar_member_count'],bytes=archive['member_bytes']),sort_keys=True),flush=True)
  for path,before in STATES.items():need(physical(Path(path).lstat())==before,'all local inputs stable after whole audit')
  # Normalize only this new read ledger's location labels, never original metadata.
  ledger={('zip-root/'+str(Path(k).relative_to(a.zip_root))if Path(k).is_relative_to(a.zip_root)else'audit-root/'+str(Path(k).relative_to(a.materialized_root))if Path(k).is_relative_to(a.materialized_root)else k):v for k,v in LEDGER.items()}
  result['complete_read_ledger']=save(a.output/'complete-read-ledger.json',ledger)
  result['local_read_files']=len(LEDGER);result['local_read_bytes']=sum(v['bytes']for v in LEDGER.values())
  result['status']='PASS_THREE_COMPLETE_COMPACTS_WITH_EXPLICIT_OMITTED_BODY_BOUNDARIES'
 except BaseException as error:
  result.update(status='FAIL_INDEPENDENT_READER_OR_BINDING',exception_type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
  save(a.output/'failure.json',result);raise
 finally:
  pin=save(a.output/'result.json',result);print(json.dumps(dict(status=result['status'],result=pin),sort_keys=True),flush=True)

if __name__=='__main__':main()
