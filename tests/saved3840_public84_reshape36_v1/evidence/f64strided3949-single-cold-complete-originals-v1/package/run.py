"""Run unchanged original84/36 observation, replay, comparison and controls on one cold image."""
from pathlib import Path
import argparse,collections,hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole saved record')
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def closed(want):
 raw=(HERE/'source-lock.json').read_bytes();need(pin(raw)['sha256']==want,'explicit whole source index');lock=json.loads(raw);names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,'entire closed functional source')
 for row in lock['files']:
  p=HERE/row['path'];s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')},'whole source bytes and modes')
 provenance=module(HERE/'source_check.py','f64strided_original141_source').check(HERE);need(provenance['status']=='PASS_ORIGINAL150_BASIS_AND141_UNCHANGED_CONSUMERS','complete original141 provenance')
 return pin(raw)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--mode',choices=['source','native','compare'],required=True);ap.add_argument('--kind',choices=['ad84','reshape36']);ap.add_argument('--source-lock-sha256',required=True);ap.add_argument('--actual',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original checked isolated interpreter');os.umask(0o022);index=closed(a.source_lock_sha256);binding=json.loads((HERE/'binding.json').read_bytes());W=module(HERE/'witness.py','functional_single_cold_witness');a.output.mkdir(parents=True,exist_ok=False)
 if a.mode=='source':
  legacy=module(HERE/'legacy-admission/source_check.py','functional_original78_source').validate();need(legacy['source_files']==78 and legacy['complete_original3838_source_gate']['source_files']==38 and legacy['all_original14_limits_preserved'],'whole original78 and38 source gates')
  checks={}
  for name in('observer84','observer36','comparison84','comparison36'):checks[name]=module(HERE/name/('run.py'if name.startswith('observer')else'compare.py'),'functional_source_'+name).source()
  report=dict(status='PASS_ORIGINAL_SOURCE_GATES_AND_SINGLE_COLD_WITNESS_ONLY',scope=W.SCOPE,source_index=index,legacy_source_gate=legacy,original_source_checks=checks,current_witness=W.check(binding),native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False)
 elif a.mode=='native':
  need(a.kind is not None,'explicit original population');n=84 if a.kind=='ad84' else 36;package=HERE/('observer84'if n==84 else'observer36');D=module(package/'run.py','functional_original_native_'+a.kind);D.source();before=W.check(binding);save(a.output/'single-cold-before.json',enc(before));observation=a.output/'observation';observation.mkdir()
  cases=json.loads((package/'cases.json').read_bytes())['cases'];need(len(cases)==n and[c['index']for c in cases]==list(range(n)),'entire original ordered population');binary=Path(binding['image_path']);rows=[]
  for case in cases:
   row=D.observe(binary,observation/('case-%03d'%case['index']),case);rows.append(row);print(json.dumps(dict(index=case['index'],status=row['status'],error=row['error']),sort_keys=True),flush=True)
  after=W.check(binding);need(after==before,'entire current inputs unchanged before and after');save(a.output/'single-cold-after.json',enc(after));D.source()
  report=dict(status='COMPLETE_ORDINARY_PUBLIC_AD_DIAGNOSTIC'if n==84 else'COMPLETE_ORDINARY_PUBLIC_RESHAPE_OBSERVATION',scope=W.SCOPE,cases=n,rows=rows,counts=dict(collections.Counter(r['status']for r in rows)),frames=sum(r['frames']for r in rows),snapshots=sum(r['snapshots']for r in rows),single_cold_before=pin(enc(before)),single_cold_after=pin(enc(after)),native_executed=True,Torch_executed=False,fixed_Torch_qualification=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False)
 else:
  need(a.kind is not None and a.actual is not None,'explicit whole actual records');n=84 if a.kind=='ad84' else 36;package=HERE/('observer84'if n==84 else'observer36');folder=HERE/('comparison84'if n==84 else'comparison36');C=module(folder/'compare.py','functional_original_strict_'+a.kind);C.source();sys.addaudithook(C.audit)
  R=C.module(folder/'reference_recover.py','functional_original_reference_'+a.kind);refrow=binding['references'][a.kind];need(pin(Path(refrow['path']).read_bytes())=={k:refrow[k]for k in('bytes','sha256')},'whole unchanged fixed reference archive')
  refproof=R.recover(Path(refrow['path']),a.output/'reference-originals');name='leaf-view-ad-report.json'if n==84 else'reshape113-report.json';raw=(a.output/'reference-originals/actual-provenance'/name).read_bytes();need(pin(raw)==C.REFERENCE,'whole original fixed reference')
  araw=(a.actual/'observation/report.json').read_bytes();actual=json.loads(araw);need(actual['scope']==W.SCOPE and actual['native_executed']and not actual['Torch_executed']and not actual['paired_qualification_granted']and not actual['public_entry_qualification_granted'],'single cold functional scope')
  before=(a.actual/'single-cold-before.json').read_bytes();after=(a.actual/'single-cold-after.json').read_bytes();need(before==after and pin(before)==actual['single_cold_before']==actual['single_cold_after'],'whole actual before/after witness equality');wb=json.loads(before);need(wb['image']==binding['image']and wb['scope']==W.SCOPE,'same original single image')
  P=C.module(folder/'raw_replay.py','functional_original_raw_replay_'+a.kind);P.run(package,a.actual/'observation',a.output/'raw-replay',pin(araw));rr=(a.output/'raw-replay/report.json').read_bytes();replay=json.loads(rr);need(replay['cases']==n and replay['status']==('PASS_COMPLETE_RAW_PUBLIC_AD_DIAGNOSTIC_REPLAY'if n==84 else'PASS_COMPLETE_RAW_PUBLIC_RESHAPE36_REPLAY'),'all original raw frames replayed')
  reference=json.loads(raw);cases=json.loads((folder/'cases.json').read_bytes())['cases'];strict=C.compare(actual,reference,cases,binding['image']);controls=C.negative_controls(actual,reference,cases,binding['image']);need(len(controls)==(18 if n==84 else 21)and not C.EVENTS,'all unchanged strict controls and no execution')
  strict.update(reference_admission=refproof,reference=C.REFERENCE,actual=pin(araw),image=binding['image'],raw_replay=pin(rr),frames=replay['frames'],negative_controls=controls,forbidden_execution_events=C.EVENTS,scope=W.SCOPE,paired_qualification_granted=False,public_entry_qualification_granted=False);save(a.output/'original-strict-result.json',enc(strict));need((a.actual/'observation/report.json').read_bytes()==araw,'whole original actual report unchanged');C.source()
  report=dict(status='PASS_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS'if strict['failed']==0 and strict['difference_count']==0 else'FAIL_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS',scope=W.SCOPE,kind=a.kind,cases=n,passed=strict['passed'],failed=strict['failed'],differences=strict['difference_count'],frames=replay['frames'],snapshots=strict['expected_snapshots'],fields=strict['fields'],negative_controls=len(controls),original_strict_result=pin(enc(strict)),original_comparison_functions_unchanged=True,complete_original_raw_replay_executed=True,original_paired_admission_main_not_executed=True,paired_qualification_granted=False,public_entry_qualification_granted=False,native_executed=False,Torch_executed=False,original35_qualified=False)
 closed(a.source_lock_sha256);save(a.output/'report.json',enc(report));
 if a.mode=='native':save(observation/'report.json',enc(report))
 print(json.dumps({k:report[k]for k in('status','scope','cases','passed','failed','differences')if k in report},sort_keys=True),flush=True)
 return 1 if report['status'].startswith('FAIL') else 0
if __name__=='__main__':raise SystemExit(main())
