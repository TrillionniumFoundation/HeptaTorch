#!/usr/bin/env python3
"""Reparse every stored public frame; never launch native or Torch."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
AUDIT={'process_attempts':0,'Torch_import_attempts':0}
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
  AUDIT['process_attempts']+=1;raise RuntimeError('pure process execution denied')
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('pure Torch import denied')
sys.addaudithook(audit)
INPUTS={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path,want=None):
 p=Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'regular input')
 raw=p.read_bytes();need(identity(s)==identity(p.lstat())and len(raw)==s.st_size,'whole stable physical input')
 found=pin(raw)
 if want is not None:
  need(found=={k:want[k]for k in ('bytes','sha256')},'whole physical pin '+str(p))
  if 'mode'in want:need(stat.S_IMODE(s.st_mode)==want['mode'],'original physical mode')
 item=dict(**found,mode=stat.S_IMODE(s.st_mode),identity=identity(s));key=str(p.resolve())
 need(key not in INPUTS or INPUTS[key]==item,'unchanged input identity');INPUTS[key]=item;return raw
def module(name,path):
 raw=read(path);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m;exec(compile(raw,str(path),'exec'),m.__dict__);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--request',required=True,type=Path);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python')
 os.umask(0o022);request=json.loads(read(a.request))
 need(set(request)=={'schema','observer_root','observer_lock','native_root','native_report','outer_report','reference','image','output'},'explicit complete request')
 need(request['schema']=='scan480.whole-raw-pure-request.v1','request version')
 out=Path(request['output']);out.mkdir(parents=True,exist_ok=False);here=Path(__file__).resolve().parent
 lockraw=read(here/'source-lock.json');lock=json.loads(lockraw)
 need(not any(p.is_symlink()for p in here.rglob('*')),'pure source symlinks')
 need({p.relative_to(here).as_posix()for p in here.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'closed pure source')
 for row in lock['files']:read(here/row['path'],row)
 C=module('scan480_full14_compare',here/'compare.py');R=module('scan480_original_frame_replay',here/'replay.py')
 observer_root=Path(request['observer_root']);observer_lock=read(observer_root/'source-lock.json',request['observer_lock'])
 need(request['observer_lock']in [
  dict(bytes=2952,sha256='c6a4e4758dc970cbd7b0104ced4f5e3ed1f6b2472978f0e200d5fc197642dbf0'),
  dict(bytes=2952,sha256='b02d8ee22b969023dded5de27ceb188420db38a4833dca9097b8a0a6e335685e')],'explicit frozen observer version')
 for row in json.loads(observer_lock)['files']:read(observer_root/row['path'],row)
 S=module('scan480_original_observer_gate',observer_root/'source_check.py');source=S.validate(observer_root)
 module('expand',observer_root/'expand.py');module('wire',observer_root/'wire.py');O=module('observe',observer_root/'observe.py')
 matrix=json.loads(read(observer_root/'cases.json'));cases=O.expand(matrix)
 rr=read(request['reference']['path'],request['reference'])
 need(pin(rr)==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2'),'unchanged complete fixed480 reference')
 native_root=Path(request['native_root']);nr=read(native_root/'report.json',request['native_report']);native=json.loads(nr)
 outerraw=read(request['outer_report']['path'],request['outer_report']);outer=json.loads(outerraw)
 need(outer['native_report']==pin(nr)and outer['native']==native['native'],'complete outer-to-native join')
 image=read(request['image']['path'],request['image']);need(pin(image)==native['native'],'whole actual image')
 for path,row in outer['inputs'].items():read(path,row)
 need(native['cases']==len(native['observations'])==len(cases)==480,'complete original480')
 reference=json.loads(rr);replay_rows=[];replay_failures=[]
 for i,(spec,original) in enumerate(zip(cases,native['observations'])):
  need(spec==original['case']and spec['index']==original['index']==i,'complete original case specification')
  folder=native_root/('case-%03d'%i);case_raw=read(folder/'result.json');need(json.loads(case_raw)==original,'complete per-case and combined record join')
  try:
   need(original['transport']['native']==native['native'],'per-case actual native identity')
   replay_rows.append(R.replay_case(O,Path(request['image']['path']),folder,spec,original,read))
  except BaseException as exc:replay_failures.append(dict(index=i,type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()))
  print(json.dumps(dict(index=i,replayed=len(replay_rows),replay_failures=len(replay_failures)),sort_keys=True),flush=True)
 result=C.compare(reference,native)
 try:controls=module('scan480_pure_negative_controls',here/'controls.py').check(C,reference,native,R,O,Path(request['image']['path']),native_root,cases,read)
 except BaseException as exc:controls=dict(status='FAIL_CONTROLS',type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
 for path,row in list(INPUTS.items()):read(path,row)
 report=dict(schema='scan480.complete-public-frame-and-exact14.v1',status='PASS'if result['status']=='PASS'and not replay_failures and controls.get('status')=='PASS'and AUDIT=={'process_attempts':0,'Torch_import_attempts':0}else'FAIL',comparison=result,replayed_cases=len(replay_rows),replayed_frames=sum(x['frames']for x in replay_rows),replay_rows=replay_rows,replay_failures=replay_failures,negative_controls=controls,reference=pin(rr),native=pin(nr),outer=pin(outerraw),image=pin(image),observer_source=source,inputs=INPUTS,all_inputs_unchanged=True,audit=AUDIT,raw_frame_replay_performed=True,reference_reexecuted=False,native_reexecuted=False,production_qualification_granted=False,public31_gate_passed=outer.get('public31_gate_passed',False),diagnostic_only=outer.get('diagnostic_only',True),original35_qualified=False)
 (out/'report.json').write_bytes(encode(report));summary={k:report[k]for k in ('status','replayed_cases','replayed_frames','reference','native','image','audit')}
 summary.update(difference_fields=result['difference_fields'],missing_snapshots=result['missing_snapshots'],observation_failures=result['observation_failures'],full_report=pin(encode(report)))
 (out/'summary.json').write_bytes(encode(summary));print(json.dumps(summary,sort_keys=True))
 return int(report['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
