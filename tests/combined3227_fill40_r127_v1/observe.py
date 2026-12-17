#!/usr/bin/env python3
"""Run frozen native40 on the independently qualified combined3227 cold image."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ADMISSION=dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3')
INDEX=dict(bytes=3773,sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21')
PROCESS=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'whole ordinary input');b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable input');return b
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated native observation')
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('paired','native-source','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);inputs={};result=dict(schema='heptatorch.combined3227.native-fill40.v1',status='FAIL',error=None,native_runtime_qualified=False,strict_reference_join=False,Torch_executed=False,full_pytorch_rewrite_complete=False,processes={},cold_builds_repeated=False)
 def bind(p,w=None):
  b=read(p);got=pin(b)
  if w is not None:need(got=={k:w[k] for k in ('bytes','sha256')},'whole exact bound input '+str(p))
  need(str(p) not in inputs or inputs[str(p)]==got,'same bound input')
  inputs[str(p)]=got;return b
 try:
  bind(Path(__file__).resolve());library=Path(__file__).with_name('combined_admission.py');bind(library,ADMISSION);A=load(library,'complete_combined3227_admission')
  before=A.admit(a.paired);save(out/'complete-admission-before.json',before);inputs.update(before['inputs']);save(out/'double-cold-comparison.json',before['comparison'])
  index=json.loads(bind(a.native_source/'source-index.json',INDEX))
  need({p.relative_to(a.native_source).as_posix() for p in a.native_source.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'all25 frozen observer files')
  for name,w in index['files'].items():bind(a.native_source/name,w)
  process=a.native_source/'observer-basis/process.py';bind(process,PROCESS);P=load(process,'actual_unchanged9586')
  identity=dict(schema='heptatorch.native-source-image-identity.v1',functions=3227,source=dict(path=str(a.paired/'composed/aggregate.hepta'),**A.SOURCE),native=dict(path=str(a.paired/'native-first/heptatorch'),**A.NATIVE),build_report=dict(path=str(a.paired/'native-first/build.json'),**A.BUILDS['native-first']))
  ip=out/'native-identity.json';save(ip,identity);identity_pin=pin(bind(ip))
  command=[sys.executable,'-I','-S','-B',str(a.native_source/'native.py'),'--identity',str(ip),'--identity-sha256',identity_pin['sha256'],'--source-index-sha256',INDEX['sha256'],'--output',str(out/'native40-v1')]
  authority=out/'native40-authority';authority.mkdir();save(authority/'request-intent.json',dict(argv=command,cwd=str(out),timeout_seconds=600))
  r=P.execute(command,authority,600,cwd=out,mirror_stderr=False);result['processes']['native40']=r
  need(json.loads(bind(authority/'runner.json'))==r and r['argv']==command and r['started'] is True and r['pid']>0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'entire actual native observer process')
  for channel in ('stdout','stderr'):bind(authority/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
  qraw=bind(out/'native40-v1/report.json');q=json.loads(qraw);after=A.admit(a.paired);save(out/'complete-admission-after.json',after);need(before==after,'all source and both cold builds unchanged')
  for name,w in inputs.items():need(pin(read(name))==w,'all complete observer inputs unchanged')
  need(r['exit_code']==0 and r['stderr_bytes']==0 and q['status']=='PASS_ALL40_RANKN_FILL_AND_COMPLETE_OWNER' and q['cases']==len(q['rows'])==40 and not q['failed_cases'] and q['identity']==identity and q['source_index']==INDEX,'all40 actual complete native observations')
  need([q[k] for k in ('successful_fills','guard_refusals','backward_attempts','successful_backward_operations','saved_version_refusals','freed_graph_refusals')]==[56,238,30,14,14,2],'all original fixed fill and backward boundaries')
  need(q['frames']==1754 and q['complete_Owner_endpoints']==3508 and len({x['actual_pid'] for x in q['rows']})==40 and all(x['native_exit_code']==0 for x in q['rows']),'complete unchanged raw native40 denominator')
  result.update(status='PASS_DOUBLE_COLD_AND_NATIVE40_OBSERVATION_STRICT_JOIN_PENDING',source=A.SOURCE,native=A.NATIVE,functions=3227,cold_units=62,cold_products=193,two_actual_cold_builds=True,all193_products_identical=True,identity=identity_pin,native_report=pin(qraw),native_cases=40,frames=q['frames'],complete_Owner_endpoints=q['complete_Owner_endpoints'],successful_fills=56,guard_refusals=238,backward_attempts=30,successful_backward_operations=14,saved_version_refusals=14,freed_graph_refusals=2,native_executed=True,all_complete_inputs_unchanged=True,inputs=inputs)
 except BaseException:result['error']=traceback.format_exc()
 save(out/'controller-report.json',result);print(json.dumps({k:result.get(k) for k in ('status','error','source','native','native_cases','frames','complete_Owner_endpoints')},sort_keys=True),flush=True)
 return int(result['status']!='PASS_DOUBLE_COLD_AND_NATIVE40_OBSERVATION_STRICT_JOIN_PENDING')
if __name__=='__main__':raise SystemExit(main())
