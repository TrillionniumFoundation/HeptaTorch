#!/usr/bin/env python3
"""Materialize frozen consumer sources and bind an already completed current3838 J report."""
from pathlib import Path
import argparse,base64,hashlib,importlib.util,json,os,stat,sys,traceback
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
NATIVE=dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary single-link0644 source')
 b=p.read_bytes();need(len(b)==s.st_size and identity(s)==identity(p.lstat()),'stable complete source input')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole fixed file pin')
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'whole create-only readback')
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original checked process')
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('bundle','admission-package','admission-report','output'):p.add_argument('--'+n,type=Path,required=True)
 for n in('bundle','admission-report'):
  p.add_argument('--'+n+'-bytes',type=int,required=True);p.add_argument('--'+n+'-sha256',required=True)
 a=p.parse_args();bundle_raw=read(a.bundle,dict(bytes=a.bundle_bytes,sha256=a.bundle_sha256));need(len(bundle_raw)<=1048576,'bounded frozen source bundle')
 bundle=json.loads(bundle_raw);need(set(bundle)=={'schema','files'}and bundle['schema']=='heptatorch.joint3838.consumer-binding-source-bundle.v1'and len(bundle['files'])==71,'complete frozen71 source materialization')
 report_raw=read(a.admission_report,dict(bytes=a.admission_report_bytes,sha256=a.admission_report_sha256));actual=json.loads(report_raw)
 need(actual['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and actual['source']==SOURCE and actual['native']==NATIVE,'completed same actual3838 physical J required')
 need(actual['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not actual['new_native_executed']and not actual['Torch_executed'],'whole actual pure admission audit')
 root=a.output.absolute();root.mkdir(parents=True,exist_ok=False);save(root/'input-bundle.json',bundle_raw);material=root/'materialized';material.mkdir();rows=[];names=set();result=dict(status='PENDING',native_executed=False,Torch_executed=False,reference_reexecuted=False,full_actual_J_reexecuted=False)
 try:
  for row in bundle['files']:
   need(set(row)=={'path','bytes','sha256','git_blob','mode','base64'}and row['mode']==420,'exact whole source row')
   rel=Path(row['path']);need(not rel.is_absolute()and '..'not in rel.parts and rel.as_posix()==row['path']and row['path']not in names,'unique bounded source path');names.add(row['path'])
   b=base64.b64decode(row['base64'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'whole original bytes and Git identity');save(material/rel,b);rows.append({k:v for k,v in row.items()if k!='base64'})
  need({q.relative_to(material).as_posix()for q in material.rglob('*')if q.is_file()}==names and not any(q.is_symlink()for q in material.rglob('*')),'exact entire materialized71 closure')
  supervisor=material/'draft/basis-process.py';read(supervisor,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
  roots=actual['complete3838_source_capacity_evidence']['portable_binding']['roots']
  argv=[sys.executable,'-I','-S','-B',str(material/'bind_current_consumers.py'),'--draft',str(material/'draft'),'--native36',str(material/'native36'),'--comparison36',str(material/'comparison36'),'--admission-package',str(a.admission_package.resolve(strict=True)),'--admission-report',str(a.admission_report.resolve(strict=True)),'--admission-report-bytes',str(a.admission_report_bytes),'--admission-report-sha256',a.admission_report_sha256,'--reshape-guard',str(material/'reshape-guard/guard.py'),'--reshape-guard-inverse',str(material/'reshape-guard/guard-inverse.json'),'--output',str(root/'bound')]
  for name in('source_root','source_package','build_root','basis'):
   path=Path(roots[name]);need(path.is_absolute()and'..'not in path.parts,'actual complete J physical root');argv+=['--'+name.replace('_','-'),str(path)]
  control=root/'control';control.mkdir();save(control/'request.json',encode(dict(argv=argv,cwd=str(root),timeout_seconds=1200)))
  P=module(supervisor,'unchanged_original_consumer_preparation_supervisor');terminal=P.execute(argv,control,1200,cwd=root,mirror_stderr=False);save(control/'terminal.json',encode(terminal))
  bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
  need(terminal.get('started')and terminal.get('exit_code')==0 and terminal.get('stdout_EOF')and terminal.get('stderr_EOF')and terminal.get('stderr_bytes')==0 and not any(terminal.get(k)for k in bad),'complete original1200 source-only finalizer process')
  raw=read(root/'bound/report.json');bound=json.loads(raw);need(bound['status']=='PASS_ACTUAL3838_PUBLIC84_AND_RESHAPE36_SOURCE_BINDING_ONLY'and bound['source']==SOURCE and bound['native']==NATIVE and not bound['native_executed']and not bound['Torch_executed'],'whole actual physical source binding')
  result.update(status='PASS_WHOLE71_SOURCE_MATERIALIZATION_AND_ACTUAL3838_CONSUMER_BINDING',source=SOURCE,native=NATIVE,actual_admission=pin(report_raw),binding_report=pin(raw),stage_locks=bound['stage_locks'],source_files=rows,original_phase_seconds=1200,original_outer_seconds=3600,actual_source_phase_request=dict(argv=argv,cwd=str(root),timeout_seconds=1200),source_roots={n:roots[n]for n in('source_root','source_package','build_root','basis')},original84_qualified=False,reshape36_qualified=False)
 except BaseException:
  result.update(status='FAIL_CONSUMER_SOURCE_MATERIALIZATION_OR_BINDING',error=traceback.format_exc());raise
 finally:
  for row in rows:read(material/row['path'],row)
  need(read(a.admission_report)==report_raw and read(a.bundle)==bundle_raw,'whole original reports/bundle unchanged');save(root/'report.json',encode(result));print(json.dumps({k:v for k,v in result.items()if k not in('source_files','actual_source_phase_request')},sort_keys=True))
if __name__=='__main__':main()

