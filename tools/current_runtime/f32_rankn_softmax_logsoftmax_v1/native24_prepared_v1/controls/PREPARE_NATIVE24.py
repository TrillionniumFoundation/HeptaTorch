#!/usr/bin/env python3
"""Create-only native24 controls and exact worker admission prefix; no client/native/Torch execution."""
import argparse,ast,base64,hashlib,importlib.util,json,os,resource,signal,sys,textwrap,time,traceback,zlib
from pathlib import Path
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def exact(p,b,w=None):
 if w is not None:need(pin(b)==w,'complete expected bytes '+str(p))
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'complete installed readback')
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def run(payload_raw,own_source):
 wall=time.monotonic();cpu=time.process_time();root=None;owned=False
 report=dict(schema='heptatorch.softmax24-native-controls-preflight.v1',status='FAIL',native_or_HIA_VM_or_Torch_executed=False,client_imported=False,worker_main_executed=False)
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
  def expired(*args):raise TimeoutError('original15 preflight wall bound')
  signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,15)
  payload=json.loads(payload_raw);need(payload['schema']=='heptatorch.softmax24-create-only-native-controls-payload.v1','prepared payload schema')
  root=Path(payload['root']);root.mkdir(exist_ok=False);owned=True
  exact(root/'INSTALL_PAYLOAD.json',payload_raw)
  exact(root/'controls'/'PREPARE_NATIVE24.py',own_source)
  for x in payload['files']:
   rel=Path(x['path']);need(not rel.is_absolute()and '..'not in rel.parts,'safe relative control path')
   raw=base64.b64decode(x['data_base64'],validate=True);exact(root/rel,raw,x['content'])
  cr=payload['reference_carrier_raw'].encode();need(pin(cr)==payload['reference_carrier_content'],'whole original reference carrier')
  exact(root/'basis'/'reference'/'ORIGINAL_REFERENCE_CARRIER.json',cr)
  carrier=json.loads(cr);need(len(carrier['rows'])==2,'exact reference REPORT and TERM')
  seen=set()
  for row in carrier['rows']:
   name=Path(row['path']).name;need(name in('REPORT.json','TERMINAL.json')and name not in seen,'exact unique reference originals');seen.add(name)
   packed=base64.b64decode(row['zlib_base64'],validate=True);cp=pin(packed)
   for k in row['compressed']:need(cp[k]==row['compressed'][k],'reference compressed '+k)
   d=zlib.decompressobj();b=d.decompress(packed,row['content']['bytes']+1)
   need(d.eof and not d.unused_data and not d.unconsumed_tail,'strict reference zlib EOF')
   b+=d.flush();exact(root/'basis'/'reference'/name,b,row['content'])
  relation=payload['binding_relation_raw'].encode();exact(root/'COMPLETE_TEMPLATE_BINDING_RELATION.json',relation,payload['binding_relation_content'])
  request_path=root/'REQUEST_NATIVE.v1.json';request_raw=request_path.read_bytes();need(pin(request_raw)==payload['request'],'complete final native request');q=json.loads(request_raw)
  need(q['kind']=='candidate-native'and q['cohort']==dict(cases=24,stages=72),'exact finite prepared native cohort')
  for p in(root/'controls').glob('*.py'):ast.parse(p.read_text(),str(p))
  C=module(root/'controls'/'SUM_COMMON.py','fixed_softmax_common')
  need(q['limits']==C.LIMITS,'unchanged original90/120/150/2GiB')
  bound=[C.binding(request_path,payload['request']),C.binding(Path(q['worker']['path']),q['worker']['content'])]
  bound.extend(C.binding(Path(row['path']),row['content'])for row in q['control_inputs'])
  worker_path=Path(q['worker']['path']);wb=worker_path.read_bytes();W=module(worker_path,'bound_softmax_worker_for_readonly_admission')
  marker="  if native:\n   P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py')"
  endmarker="   sys.path.insert(0,str(client));import heptatorch as h"
  text=wb.decode();need(text.count(marker)==1 and text.count(endmarker)==1,'exact original native admission cut')
  start=text.index(marker)+len("  if native:\n");end=text.index(endmarker,start);original_prefix=text[start:end];executed_prefix=textwrap.dedent(original_prefix)
  need(executed_prefix.startswith("P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py')")and 'import heptatorch'not in executed_prefix and 'TensorSession('not in executed_prefix,'no application/client execution in prefix')
  env=dict(C=C,q=q,load=W.load,Path=Path,json=json,report={},bound=bound,IMAGE=W.IMAGE,SOURCE=W.SOURCE,PROFILE=W.PROFILE,SOURCE_COUNTS=W.SOURCE_COUNTS,BINDING_SCHEMA=W.BINDING_SCHEMA,BINDING_INPUT_COUNT=W.BINDING_INPUT_COUNT,IMPORTED_CALLS=W.IMPORTED_CALLS)
  exec(compile(executed_prefix,str(root/'admission-v1'/'ADMISSION_PREFIX.exact.py'),'exec'),env)
  plan=json.loads(Path(q['plan']['path']).read_bytes());reference=json.loads(Path(q['reference']['path']).read_bytes());term=json.loads(Path(q['reference_terminal']['path']).read_bytes());rr=Path(q['reference_request']['path']).read_bytes()
  need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_SOFTMAX_COHORT'and reference['completed_cases']==reference['passed_cases']==24 and reference['completed_stages']==72 and reference['differences']==0,'complete actual reference24/72')
  need(term['exit_code']==0 and term['stdout_EOF']and term['stderr_EOF']and term['cleanup_complete']and term['protocol_pass']and term['whole_worker_result_pass'],'original reference terminal')
  need(term['request']==pin(rr)and term['worker_report']==pin(Path(q['reference']['path']).read_bytes()),'reference original request and REPORT join')
  need(reference['site_before']==reference['site_after']and reference['input_bindings_before']==reference['input_bindings_after'],'reference whole site/inputs stable')
  selected=[c for c in plan['cases']if c['cohort']==q['cohort_name']]
  need([c['case']for c in selected]==plan['cohorts'][q['cohort_name']]and len(selected)==24,'exact finite plan population')
  for spec,case in zip(selected,reference['cases']):
   need(type(spec)is type(case['spec'])and spec==case['spec']and case['status']=='PASS_COMPLETE_REFERENCE_CASE'and [x['label']for x in case['stages']]==['initial','softmax_explicit','logsoftmax_explicit'],'full reference case/phase identity')
  after=[C.binding(Path(x['path']))for x in bound];need(after==bound,'all control/316-native/16-client physical inputs stable')
  need(not Path(q['output']).exists()and not Path(q['persistent_report']).exists(),'actual native output has not been created')
  exact(root/'admission-v1'/'ADMISSION_PREFIX.original-indentation.py',original_prefix.encode())
  exact(root/'admission-v1'/'ADMISSION_PREFIX.exact.py',executed_prefix.encode())
  report.update(status='PASS_COMPLETE14_CONTROLS_316_NATIVE_INPUTS_16_CLIENT_REFERENCE24_72_READONLY_ADMISSION',request=pin(request_raw),worker=pin(wb),original_prefix=pin(original_prefix.encode()),executed_prefix=pin(executed_prefix.encode()),payload=pin(payload_raw),prepare_control=pin(own_source),fixed_control_inputs=len(q['control_inputs']),complete_native_inputs=len(env['br']['checked_inputs']),client_files=16,input_bindings_before=bound,input_bindings_after=after,reference_report=pin(Path(q['reference']['path']).read_bytes()),reference_terminal=pin(Path(q['reference_terminal']['path']).read_bytes()),source_counts=env['br']['source_counts'],image=env['br']['image']['content'],machine_status=env['machine']['status'],actual_output_absent=True)
 except BaseException as e:
  report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0)
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=10,wall_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19),configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  if not(report['CPU_seconds']<=10 and report['wall_seconds']<=15):report['semantic_status_before_resource_check']=report['status'];report['status']='FAIL_ORIGINAL_PREFLIGHT_RESOURCE_BOUND'
  if owned:exact(root/'admission-v1'/'REPORT.json',enc(report))
  print(json.dumps({k:report.get(k)for k in('status','CPU_seconds','wall_seconds','fixed_control_inputs','complete_native_inputs','client_files','native_or_HIA_VM_or_Torch_executed','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--payload',type=Path,required=True);a=ap.parse_args();raise SystemExit(run(a.payload.read_bytes(),Path(__file__).read_bytes()))
