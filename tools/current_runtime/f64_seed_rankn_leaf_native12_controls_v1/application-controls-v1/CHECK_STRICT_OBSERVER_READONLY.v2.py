#!/usr/bin/env python3
"""Inspect complete saved baseline wire with exact new observer; no native/VM/Torch."""
import ast,copy,hashlib,importlib.util,json,resource,signal,sys,time
from pathlib import Path
S=Path("/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1")
D=Path('/home/qq/HeptaTorch-work/precision-leaf-seed12-controls-r68-v1/df393-baseline-v1')
CLIENT=Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/client-cast14-v1/client')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic()
 out=S/'strict-observer-readonly-v2';need(not out.exists(),'independent readonly identity');out.mkdir()
 wp=S/'application-controls-v1/CHECK_NATIVE_LEAF_SEED12.strict.v2.py';rb=S/'application-controls-v1/STRICT_WORKER_COMPLETE_RELATION.v2.json'
 wb=wp.read_bytes();relation=rb.read_bytes();need(pin(wb)=={'bytes':22328,'sha256':"30297b0f7f063b1caf067d57e7caedbe701ca25b39898d93a948cc07c4bf2e87"},'whole new worker')
 rel=json.loads(relation);old=rel['before']['text'];new=rel['after']['text'];need(new.encode()==wb,'complete after text')
 need((D/'prepared/CHECK_NATIVE_LEAF_SEED12.composed.v1.py').read_text()==old,'whole original baseline worker')
 b=old
 for e in rel['edits']:
  need(b.count(e['before'])==1,'exact forward edit');b=b.replace(e['before'],e['after'],1)
 need(b==new,'whole forward equality')
 for e in reversed(rel['edits']):
  need(b.count(e['after'])==1,'exact reverse edit');b=b.replace(e['after'],e['before'],1)
 need(b==old,'whole reverse equality')
 before=ast.parse(old);after=ast.parse(new);compile(after,str(wp),'exec')
 def fn(t,name):
  xs=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(xs)==1,'one function '+name);return xs[0]
 need(ast.dump(fn(before,'run_case'),include_attributes=False)==ast.dump(fn(after,'run_case'),include_attributes=False),'whole original run_case AST unchanged')
 need(ast.get_source_segment(old,fn(before,'run_case'))==ast.get_source_segment(new,fn(after,'run_case')),'whole original run_case bytes unchanged')
 for name in ('load','content_pair'):
  need(ast.get_source_segment(old,fn(before,name))==ast.get_source_segment(new,fn(after,name)),'whole original helper unchanged '+name)
 W=mod(wp,'strict_seed_worker_readonly')
 qraw=(D/'prepared/REQUEST.json').read_bytes();q=json.loads(qraw)
 C=W.load(q,'SUM_COMMON.py');P=W.load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py')
 W._check_fallback_client_sources(C,CLIENT)
 cm=CLIENT.parent/'CLIENT16_MANIFEST.json';cmraw=cm.read_bytes();need(pin(cmraw)=={'bytes':3088,'sha256':'9e4847e35caab5d4b4851052ee6d2e6484226197179164b7b45d100a4475755d'},'whole current unified16 manifest')
 manifest=json.loads(cmraw);need(len(manifest)==16,'all16 current files');bound=[C.binding(CLIENT/'heptatorch'/n,v)for n,v in manifest.items()]
 original=(D/'result/REPORT.json').read_bytes();need(pin(original)=={'bytes':820486,'sha256':'455e43f3d5a2afcbaba3bb3b6c14e067406e928ad6038cec481d656e14e4648e'},'whole immutable original FAIL')
 report=json.loads(original);need(len(report['cases'])==12,'whole original12')
 cases=[];wires=[]
 for oldrow in report['cases']:
  case=oldrow['case'];directory=D/'result'/('case-%02d'%case);row=copy.deepcopy(oldrow)
  for name,expected in row['complete_saved_files'].items():
   p=directory/name;raw=p.read_bytes();need(C.pin(raw)==expected,'whole original saved file '+str(p));wires.append((p,raw))
  try:
   got=W.audit_wire(C,P,directory,row,row['spec'],report['image_content'])
  except AssertionError as e:
   need(case>=2,'first two complete original traces must satisfy exact fallback classifier')
   need(str(e)=='successful complete lawful response header','original real57/status2 remains exact refusal, no alternative ignored failure')
   cases.append({'case':case,'status':'EXPECTED_ORIGINAL_BACKWARD_STATUS2_REJECTION','message':str(e),'original_status':oldrow['status'],'original_stages':len(oldrow['stages'])})
  else:
   need(case in(0,1),'original refused57 must not be accepted')
   need(len(got['actual_backward'])==2 and len(got['actual_public53'])==4 and len(got['actual_exact_rankn_fallbacks'])==2,'two backwards/four real53/two exact fallbacks')
   need(all(not x['differences']for x in oldrow['comparisons']),'original observed values unchanged')
   cases.append({'case':case,'status':'PASS_READONLY_COMPLETE_EXISTING_TRACE_CLASSIFICATION','original_application_status_unchanged':oldrow['status'],'original_finish_ok':oldrow['finish_ok'],'wire':got,'associated_public53':row['public53']})
 for p,b in wires:need(p.read_bytes()==b,'all original captured files final exact unchanged')
 need([C.binding(Path(x['path']))for x in bound]==bound,'all16 current client bytes/physical unchanged')
 need((D/'result/REPORT.json').read_bytes()==original and wp.read_bytes()==wb and rb.read_bytes()==relation and cm.read_bytes()==cmraw,'whole original report/new controls/manifest final unchanged')
 need('torch'not in sys.modules and 'heptatorch'not in sys.modules,'no tensor runtime execution')
 r={'schema':'heptatorch.seed64-f32.strict-observer.saved-wire-readonly.v2','status':'PASS_READONLY_2_COMPLETE_AND_10_REAL_REFUSALS_PRESERVED','worker':pin(wb),'relation':pin(relation),'original_report':pin(original),'original_application_status':report['status'],'cases':cases,'source_method_guard_passed':True,'all16_client_bindings':bound,'original_saved_files_checked':len(wires),'original_run_case_whole_bytes_and_AST_unchanged':True,'native_executed':False,'Torch_executed':False,'source_VM_executed':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-wall}
 need(r['CPU_seconds']<=10 and r['wall_seconds']<=15,'original readonly resource gate');b=enc(r)
 with(out/'REPORT.json').open('xb')as f:f.write(b)
 need((out/'REPORT.json').read_bytes()==b,'whole report readback');signal.alarm(0);print(json.dumps({'status':r['status'],'report':pin(b),'CPU':r['CPU_seconds'],'wall':r['wall_seconds']}),flush=True)
if __name__=='__main__':main()
