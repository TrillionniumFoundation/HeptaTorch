#!/usr/bin/env python3
"""Direct public grad_fn/next_functions and lifecycle comparison with the fixed graph12 reference."""
import argparse,hashlib,importlib.util,json,os,struct,sys,time,traceback,warnings
from pathlib import Path

IMAGE=(16457728,'fdd357674e657012490ec2f760acb23a75dd96667824f57dbdcb4f11512fbbe6')
BINDING_SCHEMA='heptatorch.exactdd860ee8.native65-image-binding.v1'
GRAPH=None
SOURCE=(16454860,'dd860ee818459ce5bedd76b8717f5e209543d7f80580c6b32c47f15178c6a592')
DTYPES={0:'float32',1:'bool',2:'int64',4:'float64',5:'float16',6:'bfloat16',7:'complex64',8:'complex128',9:'uint8',10:'int8',11:'int16',12:'int32',13:'complex32'}
ONE={0:'0000803f',4:'000000000000f03f',5:'003c',6:'803f',7:'0000803f00000000',8:'000000000000f03f0000000000000000',13:'003c0000'}

def load(q,name):
 row=next(x for x in q['control_inputs']if Path(x['path']).name==name);p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['content']['bytes']and hashlib.sha256(raw).hexdigest()==row['content']['sha256'];sp=importlib.util.spec_from_file_location('cast_'+name.replace('.','_'),p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def site_audit(C,site,manifest,raw):
 from concurrent.futures import ThreadPoolExecutor
 C.need({str(p.relative_to(site))for p in site.rglob('*')if p.is_file()}==set(manifest),'complete installed site population')
 def audit_one(item):
  name,w=item
  p=site/name;s=p.stat();C.need(not p.is_symlink()and s.st_size==w['bytes']and C.physical(p)==w['physical_decimal_strings'],'exact new localized site physical identity')
  with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
  C.need(d==w['sha256']and p.stat()==s,'whole stable installed bytes')
  return True
 items=list(manifest.items())
 def audit_lane(lane):
  completed=0
  for item in items[lane::4]:
   C.need(audit_one(item)is True,'complete joined site file audit');completed+=1
  return completed
 with ThreadPoolExecutor(max_workers=4,thread_name_prefix='fixed_site_read')as pool:
  completed=sum(pool.map(audit_lane,range(4)))
 C.need(completed==len(manifest),'every installed file audit joined through four bounded lanes')
 return dict(files=len(manifest),bytes=sum(x['bytes']for x in manifest.values()),manifest=C.pin(raw),whole_population=True)

def snapshot(C,t,api,native):
 if t is None:return None
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  if native:
   m=t.metadata();raw=t.to_bytes();C.need(m.dtype.value in DTYPES and len(raw)==m.dtype.itemsize*m.numel,'complete logical native values')
   return dict(dtype=m.dtype.value,shape=list(m.shape),strides=list(m.strides),count=m.numel,version=m.version,logical_hex=raw.hex(),requires_grad=m.requires_grad,is_leaf=m.is_leaf,storage_nbytes=m.storage_bytes,storage_offset=m.storage_offset_bytes//m.dtype.itemsize)
  code=next(k for k,v in DTYPES.items()if t.dtype is getattr(api,v));raw=bytes(t.detach().contiguous().reshape(-1).view(api.uint8).tolist());C.need(len(raw)==t.numel()*t.element_size(),'complete logical Torch values')
  return dict(dtype=code,shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_hex=raw.hex(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,storage_nbytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset())

def caught(fn):
 with warnings.catch_warnings(record=True)as records:
  warnings.simplefilter('always');result=fn()
 return result,[dict(category=x.category.__name__,message=str(x.message))for x in records]

def audit_graph_wire(C,P,path,row):
 result=P.audit_trace(path)
 qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01')
 C.need(len(qs)==len(rs),'all actual graph requests joined to responses')
 audits=[];queries=[];copies=[];backs=[];graphs=[];variables=[];releases=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original request envelope')
  count=struct.unpack_from('<Q',q,8)[0];magic,version,rcount,status=struct.unpack_from('<8s3Q',r)
  C.need(magic==b'HTORSP03'and version==3 and status==0 and rcount==count,'every ordinary graph operation succeeds; no refused optional graph probe accepted')
  at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);C.need(at+32<=len(r),'whole reply record')
   op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32
   C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated successful reply')
   payload=r[at:at+size];at+=size
   item=dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload))
   if op==53:C.need(value==1 and payload==b'','full successful public53');audits.append(i+1)
   if op==144:C.need(value in(0,1)and payload==b'','actual contiguous boolean');queries.append(item)
   if op==145:copies.append(item)
   if op in(57,58):
    if op==58:
     C.need(len(payload)==32,'whole ordinary partial-backward four-field reply')
     semantic,completed_nodes,completed_leaves,failing_operation=struct.unpack('<4Q',payload)
     C.need(semantic==value==0,'actual partial backward has no semantic error')
     item['partial_backward_fields']=dict(semantic_error=semantic,completed_nodes=completed_nodes,completed_leaves=completed_leaves,failing_operation=failing_operation)
    backs.append(item)
   if op==96 and w[2]==7:graphs.append(item)
   if op==117:variables.append(item)
   if op==41:releases.append(item)
  C.need(at==len(r),'complete response payload EOF')
 C.need(len(audits)==len(row['public53'])==4,'three graph observations and final graph-wrapper cleanup audit')
 for interval,frame in zip(row['public53'],audits):
  C.need(interval['before']<frame<=interval['after'],'exact declared public53 interval');interval['actual_frame']=frame
 x=row['layout_interval'];C.need(len(queries)==2 and all(x['before']<t['frame']<=x['after']for t in queries),'two original contiguous queries')
 C.need(queries[0]['words']==[144,x['input_handle'],0,0,0,0,0,0]and queries[1]['words']==[144,x['output_handle'],0,0,0,0,0,0],'exact public layout handles')
 C.need(queries[1]['value']==1 and x['repeated_is_output']is True,'repeated contiguous is identity')
 C.need(len(copies)==int(queries[0]['value']==0),'only the first noncontiguous input allocates a copy')
 if copies:C.need(copies[0]['words']==[145,x['input_handle'],0,0,0,0,0,0]and copies[0]['value']==x['output_handle']and x['output_is_input']is False and x['before']<copies[0]['frame']<=x['after'],'exact successful original copy')
 else:C.need(x['output_is_input']is True and x['input_handle']==x['output_handle'],'identity uses original handle')
 b=row['backward_interval'];observed_output=row['stages'][0]['output']
 partial_f64=(row['spec']['dtype']==4 and len(row['spec']['shape'])<=4 and observed_output['requires_grad']is True and observed_output['is_leaf']is False)
 expected_backward=58 if partial_f64 else 57
 C.need(len(backs)==1 and b['before']<backs[0]['frame']<=b['after']and backs[0]['words']==[expected_backward,b['output_handle'],b['seed_handle'],0,0,0,0,0],'single original explicit backward via its fixed ordinary Tensor route')
 if row['stages'][0]['graph']['root']is not None:
  C.need(len([g for g in graphs if g['words'][3]==1])>=2 and len(variables)>=1,'direct parent edge and accumulator variable commands actually executed')
 transport=json.loads((path/'transport.json').read_bytes())
 C.need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'complete fixed image and no automatic retry')
 result.update(actual_public53=audits,actual_format_queries=queries,actual_contiguous_copies=copies,actual_backwards=backs,actual_owned_graph_queries=graphs,actual_accumulator_variable_queries=variables,actual_release_commands=releases,no_refused_probe_whitelisted=True)
 return result

def run_case(C,P,api,native,spec,want,out,deadline,report):
 C.need(native is True,'candidate-native graph worker only')
 GRAPH.run_case(C,sys.modules[__name__],P,api,True,spec,want,out,deadline,report)

def main():
 global GRAPH
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args()
 raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw)
 C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False)
 report=dict(schema='heptatorch.lowp-clone-public-gradfn.actual-native12.v1',status='FAIL',cohort=q['cohort_name'],cases=[],Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,ordinary_public_API_only=True,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS)
 bound=[];P=None
 try:
  C.need(IMAGE[0]>0 and BINDING_SCHEMA!='UNBOUND_FRESH_NATIVE_BINDING','fresh actual native identity must be bound before execution')
  C.need(q['schema']=='heptatorch.tensor-casts14.once-request.v1'and q['kind']=='candidate-native'and q['limits']==C.LIMITS,'original exact request scope and limits')
  bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]+[C.binding(Path(x['path']),x['content'])for x in q['control_inputs']]
  plan=json.loads(Path(q['plan']['path']).read_bytes());selected=plan['cases']
  C.need(q['cohort']==dict(cases=12,stages=36)and[x['case']for x in selected]==[9,10,11,12,14,23,24,25,26,28,30,32],'exact original finite graph plan')
  report['input_bindings_before']=bound
  P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');GRAPH=load(q,'GRAPH_SCENARIO.native.v2.py')
  C.need(P.children()==[],'isolated native worker')
  br=json.loads(Path(q['image_binding']['path']).read_bytes())
  C.need(br['schema']==BINDING_SCHEMA and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'exact fresh source/native binding and original14 limits')
  C.need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'whole fresh source/image native build identity')
  C.need(len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64 and br['source_counts']==dict(functions=4729,blocks=45835,instructions=217867,units_planned=64)and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==(53702,'a1b8adbd2d2bfcdc92f9b2baa9a609c99cd3e4b2d3540196b8dce5e3c2aad616'),'whole exactdd860 populations and profile')
  for x in br['checked_inputs']:
   got=P.binding(Path(x['path']));C.need(got['content']==x['content']and list(got['physical'])==x['physical'],'every complete fresh physical input')
   bound.append(C.binding(Path(x['path']),x['content']))
  machine=json.loads(Path(q['machine']['path']).read_bytes())
  C.need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==28009 and machine['all64_machine_frames_decoded']is True,'same-image actual complete MACHINE64')
  client=Path(q['client']);manifest=json.loads(Path(q['client_manifest']['path']).read_bytes())
  C.need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'complete exact candidate client16')
  for name,w in manifest.items():
   b=C.binding(client/'heptatorch'/name);C.need(b['content']['bytes']==w['bytes']and b['content']['sha256']==w['sha256'],'whole candidate client member');bound.append(b)
  C.need(manifest['_tensor.py']==dict(bytes=204803,sha256='9ab52bc4741b816922597dbea6eb2948f2e405a35980ccf69d4c22cbb26f82f8',git_blob_sha='8cd2af14b19071a5bbce4cba6c537689b30762b3'),'unchanged public Tensor and owned Node implementations')
  sys.path.insert(0,str(client));import heptatorch as api
  report.update(image_path=br['image']['path'],image_sha256=IMAGE[1],image_binding=br)
  rr=Path(q['reference']['path']).read_bytes();reference=json.loads(rr)
  C.need(C.pin(rr)==dict(bytes=135105,sha256='7530abede3be1037f282286f9e9bfc939fb36fd5bc1ca031b3bba34455f25eb6',git_blob_sha='ec631b4300db607158a36ce9d49cf405f0b90828'),'complete original new reference bytes')
  C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_GRAPH_COHORT'and reference['cohort']==q['cohort_name']and reference['completed_cases']==reference['passed_cases']==12 and reference['completed_stages']==36,'whole actual fixed graph reference12')
  terminal=json.loads(Path(q['reference_terminal']['path']).read_bytes())
  C.need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['worker_report']==C.pin(rr)and terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['cleanup_complete']is True,'reference strict original terminal')
  expected=reference['cases'];C.need(len(expected)==12,'all reference case bodies')
  api.set_warn_always(True)
  for spec,want in zip(selected,expected):
   C.need(C.enc(spec)==C.enc(want['spec']),'exact frozen full numerical fixture')
   run_case(C,P,api,True,spec,want,out,deadline,report);C.guard(deadline)
  report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound];C.need(report['input_bindings_after']==bound,'all complete bound inputs unchanged');C.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']=='PASS_COMPLETE_NATIVE_GRAPH_CASE'for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases'])
  report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['actual_public53']=sum(len(x.get('wire',{}).get('actual_public53',[]))for x in report['cases'])
  report['actual_owned_graph_queries']=sum(len(x.get('wire',{}).get('actual_owned_graph_queries',[]))for x in report['cases']);report['actual_accumulator_variable_queries']=sum(len(x.get('wire',{}).get('actual_accumulator_variable_queries',[]))for x in report['cases'])
  report['actual_backwards']=sum(len(x.get('wire',{}).get('actual_backwards',[]))for x in report['cases']);report['differences']=sum(len(x['differences'])for row in report['cases']for x in row['comparisons'])
  report['status']='PASS_COMPLETE_NATIVE_GRAPH_COHORT'if report['completed_cases']==report['passed_cases']==12 and report['completed_stages']==36 and report['actual_public53']==48 and report['actual_backwards']==12 and report['differences']==0 else'FAIL_COMPLETE_NATIVE_GRAPH_COHORT'
 except BaseException as exc:report['failure']=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
 finally:
  C.finish(report,start)
  if P is not None:report['final_children']=P.children();C.need(not report['final_children'],'no remaining native children')
  rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb)
  print(json.dumps({k:report.get(k)for k in('status','cohort','completed_cases','passed_cases','completed_stages','frames','actual_public53','actual_owned_graph_queries','actual_accumulator_variable_queries','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status']=='PASS_COMPLETE_NATIVE_GRAPH_COHORT'else 1
if __name__=='__main__':raise SystemExit(main())
