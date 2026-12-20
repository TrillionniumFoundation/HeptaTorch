#!/usr/bin/env python3
"""One entry for all 989 retained records and a fresh complete conditional proof."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from recover import enc,pin,ph,read,save
from restore_review import restore
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 out=a.output.absolute();assert not out.is_relative_to(R);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 inputs=sorted(p for p in R.rglob('*')if p.is_file())
 before=[dict(path=str(p.relative_to(R)),physical=ph(p.lstat()),**pin(read(p)))for p in inputs]
 save(out/'publication-before.json',enc(before))
 try:
  argv=[sys.executable,'-I','-S','-B',str(R/'recover.py'),'--output',str(out/'core')]
  control=out/'core-collector';control.mkdir()
  save(control/'request.json',enc(dict(argv=argv,cwd='/',child_proof_deadline_seconds=300,extra_total_deadline_added=False,executed_entry=pin(read(Path(__file__))))))
  with(control/'stdout').open('xb')as stdout,(control/'stderr').open('xb')as stderr:
   child=subprocess.Popen(argv,cwd='/',stdout=stdout,stderr=stderr);code=child.wait()
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  term=dict(exit_code=code,stdout=pin(read(control/'stdout')),stderr=pin(read(control/'stderr')),stdout_EOF=True,stderr_EOF=True)
  save(control/'terminal.json',enc(term));assert code==0 and term['stderr']['bytes']==0
  core=json.loads(read(out/'core/report.json'))
  assert core['status']=='PASS_COMPLETE_RESTORE_AND_FRESH_CONDITIONAL_PROOF'
  assert json.loads(read(control/'stdout'))==core
  source_map=json.loads(read(R/'source-map.json'))
  for row in source_map['rows']:
   public=R/row['public_path'];original=out/'core/restored'/row['original_path']
   assert pin(read(public))=={k:row[k]for k in('bytes','sha256')}and read(public)==read(original)
   assert (public.stat().st_mode&0o777)==(original.stat().st_mode&0o777)==row['mode']
  development=[]
  for p in sorted((R/'development').rglob('*')):
   if p.is_dir():continue
   q=out/'development'/p.relative_to(R/'development');raw=read(p);save(q,raw,p.stat().st_mode&0o777)
   development.append(dict(path=str(p.relative_to(R)),**pin(raw),new_physical=ph(q.lstat())))
  save(out/'retained-development.json',enc(development))
  review=restore(out/'portable-review',out/'core/restored')
  after=[dict(path=str(p.relative_to(R)),physical=ph(p.lstat()),**pin(read(p)))for p in inputs];assert before==after
  save(out/'publication-after.json',enc(after))
  report=dict(schema='heptatorch.history-release-v2.complete-public-entry.v1',status='PASS_ALL_RECORDS_RESTORED_AND_NEW_FULL_CONDITIONAL_PROOF',core_records=core['restored_files'],portable_test_records=review['restored_files'],all_records=core['restored_files']+review['restored_files'],all_record_bytes=core['restored_logical_bytes']+review['restored_bytes'],core_report=pin(read(out/'core/report.json')),portable_review_report=pin(read(out/'portable-review/report.json')),new_actual=core['new_actual'],all_publication_inputs_unchanged=True,old_v1_raw_custody_incomplete=True,old_v1_claim_requalified=False,caller_layout_premises_discharged=False,hold_release_imports_composed=False,global_memory_induction_complete=False,source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,native_executed=False,Torch_executed=False,elapsed_seconds=time.monotonic()-start)
  assert report['all_records']==989 and report['all_record_bytes']==85028599
  report['direct_development_files']=len(development);report['all_retained_original_records']=report['all_records']+len(development);report['source_views_byte_identical']=len(source_map['rows'])
  save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',enc(dict(status='FAIL_COMPLETE_PUBLIC_ENTRY',traceback=traceback.format_exc(),source33_admitted=False)));raise
if __name__=='__main__':main()

