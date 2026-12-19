#!/usr/bin/env python3
"""Check the complete normal public480 observer source without running a native or Torch process."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'closed regular0644 source')
 raw=path.read_bytes();t=path.lstat();need((s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole source');return raw
def validate(root=HERE):
 lock=json.loads(read(root/'source-lock.json'));need(not any(p.is_symlink()for p in root.rglob('*')),'no source symlinks')
 actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
 need(actual=={r['path']for r in lock['files']}|{'source-lock.json'},'whole closed source population')
 inputs={};trees={}
 for row in lock['files']:
  path=root/row['path'];raw=read(path);need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete source identity');inputs[row['path']]=pin(raw)
  if path.suffix=='.py':trees[row['path']]=ast.parse(raw,filename=row['path']);compile(raw,str(path),'exec')
 basis=read(root/'original-public-wire.py');need(pin(basis)==dict(bytes=10461,sha256='640b71f0caeb3f305dec76a80f4b0bfa41af395bb57880941353fa691da3609e'),'entire original Session and transport')
 original=read(root/'original-ad84-run.py').decode();wire=read(root/'wire.py').decode()
 start=original.index('def decode_response');end=original.index('def source():')
 need(wire.count(original[start:end])==1,'entire original response decoder, Refusal and Session.issue preserved')
 old_session=next(x for x in trees['original-public-wire.py'].body if isinstance(x,ast.ClassDef)and x.name=='Session')
 new_session=next(x for x in trees['wire.py'].body if isinstance(x,ast.ClassDef)and x.name=='Session')
 need({x.name for x in new_session.body if isinstance(x,ast.FunctionDef)}=={'issue','tensor'},'inherit complete original process/write/read/finish and budgets')
 need(len([x for x in old_session.body if isinstance(x,ast.FunctionDef)and x.name in {'__init__','read_exact','issue','finish'}])==4,'all original actual process and both EOF functions')
 matrix_raw=read(root/'cases.json');need(pin(matrix_raw)==dict(bytes=372587,sha256='307b268c2b52144dd775cfd246af799b099310f94941ce0ba883d5e5387b7602'),'complete frozen original240 geometries')
 plan_raw=read(root/'reference-plan.json');need(pin(plan_raw)==dict(bytes=89866,sha256='36bda06c836bb96c96c7721915c3050cf7452e4c8c9629a3b7375f0162416f7d'),'complete frozen reference plan')
 matrix=json.loads(matrix_raw);plan=json.loads(plan_raw);base=matrix['cases']
 need(len(base)==240 and all(c['index']==i for i,c in enumerate(base)),'complete original240 order')
 expand_raw=read(root/'expand.py');need(pin(expand_raw)==dict(bytes=454,sha256='78841bd588677412412b1f4ccc65b4ebe452a4bb4371d6a477a7ee457819c4f0'),'whole original two-operation expansion')
 namespace={};exec(compile(expand_raw,'expand.py','exec'),namespace);cases=namespace['expand'](matrix)
 need(len(cases)==480 and all(c['index']==i and c['source_index']==i%240 and c['operation']==('cumprod'if i<240 else'cumsum')for i,c in enumerate(cases)),'all480 exact operation and geometry order')
 source=read(root/'observe.py').decode();expected=read(root/'original-reference-driver.py').decode()
 observer_tree=trees['observe.py'];reference_tree=trees['original-reference-driver.py']
 function=lambda tree,name:next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==name)
 need(ast.dump(function(observer_tree,'expected_snapshots'),include_attributes=False)==ast.dump(function(reference_tree,'expected_snapshots'),include_attributes=False),'whole frozen snapshot census function')
 fields=lambda tree:ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='FIELDS'for t in x.targets)))
 need(fields(observer_tree)==fields(reference_tree)==plan['original_tensor_fields'],'all14 original fields')
 ns={};exec(compile(ast.Module(body=[function(observer_tree,'expected_snapshots')],type_ignores=[]),'snapshot-count','exec'),ns)
 snapshots=sum(ns['expected_snapshots'](c)for c in cases)
 need(snapshots==plan['expected_snapshot_count']==5976 and plan['expected_backward_success']==928 and plan['expected_saved_errors']==16,'all reference snapshots and successful/refused backward cases')
 need("decoded_refusal']['status']==6"in source and "s.one((57,y,seed,0))"in source,'actual Saved version error6 and original public backward')
 need("session.one((60014,1,1,base,W.Payload(payload),len(payload),0,0))"in wire,'real public as_strided factory')
 need("s.one((204,1,2,target,4,"in source and "spec['operation']=='cumsum'"in source,'legal Scalar mutation and cumsum noSaved scope')
 for name,rawpin in inputs.items():need(pin(read(root/name))==rawpin,'all source bytes reread')
 return dict(schema='scan480.complete-observer-source.v1',status='PASS_SOURCE_ONLY',files=len(inputs)+1,inputs=inputs,cases=480,snapshots=5976,fields=14,successful_backward=928,Saved_errors=16,all_original_transport_and_budgets_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,ready_for_numeric_execution=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original Python invocation')
 os.umask(0o022);report=validate();a.output.mkdir(parents=True,exist_ok=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(a.output/'report.json').write_bytes(raw)
 print(json.dumps(dict(status=report['status'],cases=480,snapshots=5976,report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
