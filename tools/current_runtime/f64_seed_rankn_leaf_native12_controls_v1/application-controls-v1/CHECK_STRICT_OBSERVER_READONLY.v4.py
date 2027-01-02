#!/usr/bin/env python3
"""Inspect complete saved baseline wire with exact new observer; no native/VM/Torch."""
import ast,copy,hashlib,importlib.util,json,resource,signal,struct,sys,time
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
 out=S/'strict-observer-readonly-v4';need(not out.exists(),'independent readonly identity');out.mkdir()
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
 cb=(CLIENT/'heptatorch/_tensor.py').read_text();ct=ast.parse(cb);lines=cb.splitlines(keepends=True)
 for cls,name,expected in [["Tensor","backward",[8693,"c700e569ae83e9ca29138764047eb0f3eaf86ae154fb9759aa6f846b4815d646"]],["TensorSession","_take_gradient_layout_warning",[1880,"8a323020107690ba1f5d2359da68c6fea3cba63a9330e0b14b30a2f3b0744da9"]],[None,"_physical_backward_metadata",[2259,"15f9c6917cbee4ce4d5221e35f76b194025f3eb5ee44054589a1976c9a89b9ca"]]]:
  nodes=ct.body if cls is None else [x for x in ct.body if isinstance(x,ast.ClassDef)and x.name==cls][0].body
  fs=[x for x in nodes if isinstance(x,ast.FunctionDef)and x.name==name];need(len(fs)==1,'one exact original error source')
  f=fs[0];body=''.join(lines[f.lineno-1:f.end_lineno]).encode()
  need([len(body),hashlib.sha256(body).hexdigest()]==expected,'whole original error source '+name)
 cm=CLIENT.parent/'CLIENT16_MANIFEST.json';cmraw=cm.read_bytes();need(pin(cmraw)=={'bytes':3088,'sha256':'9e4847e35caab5d4b4851052ee6d2e6484226197179164b7b45d100a4475755d'},'whole current unified16 manifest')
 manifest=json.loads(cmraw);need(len(manifest)==16,'all16 current files');bound=[C.binding(CLIENT/'heptatorch'/n,v)for n,v in manifest.items()]
 original=(D/'result/REPORT.json').read_bytes();need(pin(original)=={'bytes':820486,'sha256':'455e43f3d5a2afcbaba3bb3b6c14e067406e928ad6038cec481d656e14e4648e'},'whole immutable original FAIL')
 report=json.loads(original);need(len(report['cases'])==12,'whole original12')
 cases=[];wires=[]
 for oldrow in report['cases']:
  case=oldrow['case'];directory=D/'result'/('case-%02d'%case);row=copy.deepcopy(oldrow)
  for name,expected in row['complete_saved_files'].items():
   p=directory/name;raw=p.read_bytes();need(C.pin(raw)==expected,'whole original saved file '+str(p));wires.append((p,raw))
  if case in(0,1):
   got=W.audit_wire(C,P,directory,row,row['spec'],report['image_content'])
   need(len(got['actual_backward'])==2 and len(got['actual_public53'])==4 and len(got['actual_exact_rankn_fallbacks'])==2,'two backwards/four real53/two exact fallbacks')
   need(all(not x['differences']for x in oldrow['comparisons']),'original observed values unchanged')
   cases.append({'case':case,'status':'PASS_READONLY_COMPLETE_EXISTING_TRACE_CLASSIFICATION','original_application_status_unchanged':oldrow['status'],'original_finish_ok':oldrow['finish_ok'],'wire':got,'associated_public53':row['public53']})
  else:
   transport_raw=(directory/'transport.json').read_bytes();transport=json.loads(transport_raw)
   need(transport['process_stopped']is True and transport['clean_eof']is False and transport['exit_code']==-15 and transport['cleanup_errors']==[] and transport['binary_after']is None and transport['automatic_request_retry']is False and transport['error']=='session aborted; request not retried','exact observed abort remains failure, never normal-finish qualification')
   try:P.audit_trace(directory)
   except AssertionError as e:need(str(e)=='actual native child stopped with both EOF and no cleanup error','unchanged normal-finish gate rejects original abort')
   else:raise AssertionError('original abort must fail normal-finish audit')
   qs=P.frames((directory/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((directory/'responses.frames.bin').read_bytes(),b'HTOWNS01')
   need(len(qs)==len(rs)==transport['attempted_frames']==transport['completed_frames'],'complete original aborted frame population')
   fallback=[];failed=[];success53=[]
   for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
    need(len(q)>=96 and len(r)>=32 and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original envelope')
    count=struct.unpack_from('<Q',q,8)[0];status=struct.unpack_from('<Q',r,24)[0]
    if status==7:fallback.append(W._audit_exact_rankn_fallback(C,qs,rs,i));continue
    if status:
     need(status==2 and r==struct.pack('<8s3Q',b'HTORSP03',3,0,2),'exact original status2 without fabricated payload')
     need(q==struct.pack('<8s11Q',b'HTORCH03',1,96,0,57,row['input_handle'],row['seed_handle'],0,0,0,0,0),'exact declared failing direct-leaf backward')
     need(i==len(qs)-3,'exact original failed backward has two source-defined diagnostic queries')
     failed.append({'frame':i+1,'opcode':57,'status':2,'request':C.pin(q),'response':C.pin(r)});continue
    need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'complete successful prefix header')
    at=32
    for j in range(count):
     w=struct.unpack_from('<8Q',q,32+64*j);need(at+32<=len(r),'complete original reply record')
     op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32
     need(op==w[0]and error==0 and at+size<=len(r),'exact prefix reply association')
     payload=r[at:at+size];at+=size
     if op==53:need(value==1 and not payload,'exact successful initial53');success53.append(i+1)
    need(at==len(r),'whole original prefix reply EOF')
   tq,tr=qs[-2][0],rs[-2][0]
   need(tq==struct.pack('<8s11Q',b'HTORCH03',1,96,0,60133,0,0,0,0,0,0,0)and tr==struct.pack('<8s7Q',b'HTORSP03',3,1,0,60133,0,0,0),'exact original empty gradient-layout diagnostic after error')
   tq,tr=qs[-1][0],rs[-1][0]
   need(tq==struct.pack('<8s11Q',b'HTINSP01',1,96,1,96,row['input_handle'],6,0,0,0,0,0),'exact same-input posterror physical metadata query')
   need(len(tr)==104 and struct.unpack_from('<8s7Q',tr)==(b'HTORSP03',3,1,0,96,0,0,40),'whole original posterror typed reply')
   tc,width,incarnation,leaf,view=struct.unpack_from('<5Q',tr,64)
   need((tc,width,leaf,view)==(0,4,1,0)and incarnation>0,'exact original F32 direct-leaf failure metadata')
   need(len(fallback)==2 and len(failed)==1 and len(success53)==1 and len(oldrow['stages'])==1,'original actual failure boundary')
   cases.append({'case':case,'status':'PASS_READONLY_REAL_FAILURE_CLASSIFIED_NOT_APPLICATION_PASS','original_status':oldrow['status'],'original_stages':len(oldrow['stages']),'normal_finish_rejected':True,'transport':transport,'transport_raw':C.pin(transport_raw),'original_failure':failed[0],'actual_initial53':success53,'exact_original_fallbacks':fallback})

 for p,b in wires:need(p.read_bytes()==b,'all original captured files final exact unchanged')
 need([C.binding(Path(x['path']))for x in bound]==bound,'all16 current client bytes/physical unchanged')
 need((D/'result/REPORT.json').read_bytes()==original and wp.read_bytes()==wb and rb.read_bytes()==relation and cm.read_bytes()==cmraw,'whole original report/new controls/manifest final unchanged')
 need('torch'not in sys.modules and 'heptatorch'not in sys.modules,'no tensor runtime execution')
 r={'schema':'heptatorch.seed64-f32.strict-observer.saved-wire-readonly.v4','status':'PASS_READONLY_2_COMPLETE_AND_10_REAL_REFUSALS_PRESERVED','worker':pin(wb),'relation':pin(relation),'original_report':pin(original),'original_application_status':report['status'],'cases':cases,'source_method_guard_passed':True,'all16_client_bindings':bound,'original_saved_files_checked':len(wires),'original_run_case_whole_bytes_and_AST_unchanged':True,'native_executed':False,'Torch_executed':False,'source_VM_executed':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-wall}
 need(r['CPU_seconds']<=10 and r['wall_seconds']<=15,'original readonly resource gate');b=enc(r)
 with(out/'REPORT.json').open('xb')as f:f.write(b)
 need((out/'REPORT.json').read_bytes()==b,'whole report readback');signal.alarm(0);print(json.dumps({'status':r['status'],'report':pin(b),'CPU':r['CPU_seconds'],'wall':r['wall_seconds']}),flush=True)
if __name__=='__main__':main()
