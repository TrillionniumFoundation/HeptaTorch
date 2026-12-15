#!/usr/bin/env python3
"""Finite wire220 native capture. Official Torch observations remain independent."""
import argparse,hashlib,importlib.util,json,os,resource,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=(6683011, 'fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa')
ELF=(8159232, '9fb81c8a57e1e2825c7e93dae4ccf84193a7b85fb397aa1bfa1ce90e212d5414')
COLD=(120385, '5e57f40c4cfab475e7e5ea33773ebfd810854923792cd15dce490cf88de41085')
INPUTS=(18487, '500decb9edfd9f0c4cfaee12d6066842b517bf3fc0aebb3dca82c791f9899e5d')
def need(ok,message):
 if not ok:raise AssertionError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def physical(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link input '+str(path))
 raw=path.read_bytes();b=path.lstat();need(physical(a)==physical(b)and len(raw)==a.st_size,'stable complete input '+str(path))
 return raw,dict(**identity(raw),path=str(path),physical=physical(a),mode=stat.S_IMODE(a.st_mode))
def exact(path,pin):
 raw,row=read(path);need((row['bytes'],row['sha256'])==tuple(pin),'exact input '+str(path));return raw,row
def put(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with Path(path).open('xb')as f:f.write(raw)
 return identity(raw)
def source_bind():
 manifest=json.loads((HERE.parent/'source-manifest.json').read_bytes())
 names=set()
 for p in HERE.parent.rglob('*'):
  mode=p.lstat().st_mode
  if stat.S_ISDIR(mode):continue
  need(stat.S_ISREG(mode)and p.lstat().st_nlink==1,'source census accepts only directories/regular single links')
  names.add(p.relative_to(HERE.parent).as_posix())
 need(names==set(manifest['files'])|{'source-manifest.json'},'complete test source census')
 result={}
 for name,pin in manifest['files'].items():
  _,row=exact(HERE.parent/name,(pin['bytes'],pin['sha256']));result[name]=row
 return result
def bind(build):
 build=Path(build).resolve(strict=True);report_raw,report_info=exact(build/'report.json',COLD)
 report=json.loads(report_raw);need(report['status']=='PASS_OWN2115_LOCAL_COLD_ONLY','actual own cold terminal')
 need((report['objects'],report['tool_processes'],report['artifacts'])==(39,40,123),'complete own cold denominator')
 binding=report['full_native_binding']['all123_artifacts']
 need(binding['functions']==2115 and binding['units']==39 and len(binding['artifacts'])==123,'actual frozen full artifact binder')
 actual={}
 for name,pin in binding['artifacts'].items():
  path=build/'native'/name
  need(not Path(name).is_absolute()and '..'not in Path(name).parts,'relative artifact')
  raw,row=exact(path,(pin['bytes'],pin['sha256']));actual[name]=row
  if name=='heptatorch':need(row['mode']==0o500 and (len(raw),row['sha256'])==ELF,'exact own new native executable')
  if name=='runtime.hepta':need((len(raw),row['sha256'])==SOURCE,'exact own new source')
 for name,key in [('build.json','build_report'),('manifest.json','manifest')]:
  pin=binding[key];_,row=exact(build/'native'/name,(pin['bytes'],pin['sha256']));actual[name]=row
 policy_raw,policy=read(build/'source-policy.json');p=json.loads(policy_raw)
 need(p['functions']==2115 and p['unchanged_bodies']==2083 and p['entire_inverse_verified']is True,'original product source inverse')
 need((p['candidate']['bytes'],p['candidate']['sha256'])==SOURCE,'source policy binds own candidate')
 return build/'native/heptatorch',dict(report=report_info,policy=policy,artifacts=actual,
   historical_cold_report=json.loads(report_raw),current_physical_observation=True,
   historical_inode_is_not_fabricated_from_restored_files=True)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 spec.loader.exec_module(m);return m
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--build',required=True);parser.add_argument('--output',required=True)
 parser.add_argument('--only-index',type=int);args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated stdlib runner without bytecode')
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
 resource.setrlimit(resource.RLIMIT_CPU,(1800,1800));resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
 out=Path(args.output).resolve();need(not out.exists(),'fresh output only')
 need(os.statvfs(out.parent).f_bavail*os.statvfs(out.parent).f_frsize>=512<<20,'unchanged512MiB output capacity')
 sources=source_bind();binary,before=bind(args.build);raw,_=exact(HERE.parent/'fixed-inputs.json',INPUTS);plan=json.loads(raw)
 need(plan['case_count']==len(plan['cases'])==16 and len({r['case_id']for r in plan['cases']})==16,'entire independent16 plan')
 selected=plan['cases']if args.only_index is None else[plan['cases'][args.only_index]]
 if args.only_index is not None:need(0<=args.only_index<16,'explicit diagnostic index')
 out.mkdir();(out/'source').mkdir()
 for name in sorted(sources):
  target=out/'source'/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write((HERE.parent/name).read_bytes())
 with (out/'source/source-manifest.json').open('xb')as f:f.write((HERE.parent/'source-manifest.json').read_bytes())
 put(out/'preflight.json',dict(sources=sources,build=before,original_case_count=36,selected_case_ids=[r['case_id']for r in selected]))
 core=module(HERE/'original_core.py','original220_core');parts=core.framework();rows=[];errors=[]
 for row in selected:
  active=None
  try:
   active=core.OriginalRun(parts,binary,out/row['case_id'],row,release_order=plan['release_order'][row['case_id']])
   result=active.execute();put(out/row['case_id']/'case.json',result);rows.append(result)
  except BaseException:
   failure=dict(case_id=row['case_id'],traceback=traceback.format_exc())
   if active is not None:
    try:failure['child_exit_after_failure']=active.failure()
    except BaseException:failure['capture_failure']=traceback.format_exc()
   errors.append(failure);put(out/('failure-'+row['case_id']+'.json'),failure)
   break
 _,after=bind(args.build);need(before==after,'all123 artifacts/build metadata physically unchanged')
 need(source_bind()==sources,'complete frozen test sources physically unchanged')
 report=dict(schema='heptatorch.original-saved220.native-finite16.v1',
  status='PASS_NATIVE_ORIGINAL_TENSOR_AND_EIGHT_OWNER_TABLES_ONLY'if len(rows)==len(selected)and not errors else'FAILED',
  original_plan_cases=16,selected_case_ids=[r['case_id']for r in selected],completed_cases=len(rows),errors=errors,
  frames=sum(r['frames']for r in rows),owners=sum(r['owners']for r in rows),
  snapshots=sum(len(t['snapshots'])for r in rows for t in r['timeline']),
  snapshot_fields=sum(17*len(t['snapshots'])for r in rows for t in r['timeline']),
  alias_relations=sum(len(t['relations'])for r in rows for t in r['timeline']),
  controls=sum(len(r['controls'])for r in rows),readonly_bytes=sum(r['readonly_bytes']for r in rows),
  rollback_bytes=sum(r['rollback_bytes']for r in rows),build=before,
  complete_plan_run=args.only_index is None,Torch_executed=False,full_SavedVariable_qualification=False,
  process_no_forced_cleanup=all(r['child_exit']==0 for r in rows)and not errors)
 put(out/'report.json',report)
 print(json.dumps({k:v for k,v in report.items()if k!='build'},sort_keys=True,allow_nan=False),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
