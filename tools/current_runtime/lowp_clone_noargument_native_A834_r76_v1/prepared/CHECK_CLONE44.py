#!/usr/bin/env python3
"""Observe no-argument and explicit Half/BF16 clone formats with the fixed Torch build."""
import argparse,hashlib,importlib.util,json,os,struct,sys,time,traceback,warnings
from pathlib import Path

IMAGE=(16560128,'520c2cffb9c7c1872567754536fa6ce07e7e6a22375da36f523fbd71bc8a516b')
SOURCE=(16566376,'a8345543ca97ba779bb4bd0491c7f556b665f2f2691d749af9f45e06b3a70217')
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

def audit_wire(C,P,path,row):
 result=P.audit_trace(path);qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01');audits=[];queries=[];copies=[];backs=[];refusals=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original request envelope');count=struct.unpack_from('<Q',q,8)[0];magic,version,rcount,status=struct.unpack_from('<8s3Q',r)
  C.need(magic==b'HTORSP03'and version==3,'complete lawful response header')
  if status:
   C.need(status==1 and count==1 and rcount==0 and len(r)==32,'only captured ordinary clone-format rank refusal');w=struct.unpack_from('<8Q',q,32)
   intervals=[x for x in row['layout_intervals']if x['before']<i+1<=x['after']]
   C.need(len(intervals)==1 and intervals[0]['kind']=='clone'and intervals[0]['exception']is not None and intervals[0]['exception']['type']=='RuntimeError'and w[0]==143,'refusal belongs to captured public clone format error')
   C.need((w[2]==2 and len(row['spec']['shape'])!=4)or w[2]==3,'unchanged rank4 or rank5 format boundary')
   refusal=dict(frame=i+1,words=list(w),status=status,value=None);refusals.append(refusal);copies.append(refusal);continue
  C.need(rcount==count,'complete successful response population');at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);C.need(at+32<=len(r),'whole reply record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated response');payload=r[at:at+size];at+=size
   if op==53:C.need(value==1 and payload==b'','successful full public53');audits.append(i+1)
   if op==144:C.need(value in(0,1)and payload==b'','actual boolean memory-format query');queries.append(dict(frame=i+1,words=list(w),value=value))
   if op in(18,143):copies.append(dict(frame=i+1,words=list(w),status=0,value=value,payload=C.pin(payload)))
   C.need(op!=145,'clone cohort forbids contiguous-copy opcode145')
   if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
  C.need(at==len(r),'complete response payload EOF')
 C.need(len(audits)==3 and len(backs)==int(row['backward_executed']),'all declared public audits and explicit backwards')
 for interval,frame in zip(row['public53'],audits):C.need(interval['before']<frame<=interval['after'],'public53 in observed interval');interval['actual_frame']=frame
 for interval in row['layout_intervals']:
  actual_queries=[x for x in queries if interval['before']<x['frame']<=interval['after']];actual_copies=[x for x in copies if interval['before']<x['frame']<=interval['after']]
  if interval['kind']=='query':
   C.need(len(actual_queries)==1 and not actual_copies and interval['exception']is None,'one query and no clone')
   query=actual_queries[0];C.need(query['words']==[144,interval['input_handle'],interval['format_code'],0,0,0,0,0]and interval['boolean']==bool(query['value']),'exact boolean format query')
  else:
   C.need(not actual_queries and len(actual_copies)==1,'one prescribed native clone per public call, with no identity shortcut')
   copy=actual_copies[0];C.need(copy['words']==[interval['expected_opcode'],interval['input_handle'],0 if interval['expected_opcode']==18 else interval['format_code'],0,0,0,0,0],'exact clone input handle, format, and all reserved words')
   if copy['status']==0:C.need(interval['exception']is None and copy['value']==interval['output_handle']and copy['payload']==C.pin(b'')and not interval['identity']and copy['value']!=interval['input_handle'],'distinct actual clone handle and empty payload')
   else:C.need(interval['exception']is not None and interval['output_handle']is None,'captured ordinary refusal has no output tensor')
  interval['actual_queries']=actual_queries;interval['actual_copies']=actual_copies
 C.need(len(queries)==sum(len(x['actual_queries'])for x in row['layout_intervals'])==4 and len(copies)==sum(len(x['actual_copies'])for x in row['layout_intervals'])==7,'every declared native layout command accounted once')
 C.need(all(x['before']==x['after']and x['exception']['type']=='TypeError'for x in row['argument_intervals'])and len(row['argument_intervals'])==4,'public argument errors make no native request')
 if backs:C.need(backs[0]['words'][1:3]==[row['output_handle'],row['seed_handle']],'explicit output and seed handles')
 transport=json.loads((path/'transport.json').read_bytes());C.need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'fixed image and no retry')
 result.update(actual_public53=audits,actual_format_queries=queries,actual_clone_copies=copies,actual_expected_format_refusals=refusals,actual_backwards=backs);return result
def run_case(C,P,api,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],layout_intervals=[],argument_intervals=[],backward_executed=False,native_process_started=False);report['cases'].append(row);session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];graph_holders=[];trace=out/('case-%03d'%spec['case']);observed_warnings={};repeated=None;layout_results={};argument_results={}
 try:
  C.guard(deadline);raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined input bytes');dtype=getattr(api,DTYPES[spec['dtype']])
  if native:
   session=api.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True;identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=dtype,requires_grad=spec['requires_grad'])
  else:base=(api.frombuffer(bytearray(raw),dtype=dtype).clone()if raw else api.empty(spec['base_shape'],dtype=dtype));base=base.reshape(spec['base_shape']).requires_grad_(spec['requires_grad'])
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])if spec['as_strided']else base;retained.extend([base,x]);y=None
  def shares(a,b):return a.metadata().storage_id==b.metadata().storage_id if native else a.untyped_storage()._cdata==b.untyped_storage()._cdata
  def public_graph(t):
   if t is None:return None
   node=t.grad_fn;again=t.grad_fn
   if node is None:C.need(again is None,'repeat absent public grad_fn');return dict(root=None,repeat_same=True)
   graph_holders.extend([node,again])
   def visit(n,depth):
    if n is None:return None
    graph_holders.append(n);result=dict(name=n.name())
    if depth:
     edges=n.next_functions;C.need(isinstance(edges,tuple),'public next_functions is a tuple');result['edges']=[]
     for parent,index in edges:
      C.need(type(index)is int,'public edge input number');graph_holders.append(parent);result['edges'].append(dict(input_nr=index,node=visit(parent,depth-1)))
    return result
   return dict(root=visit(node,2),repeat_same=again is node)
  def observe(label):
   C.guard(deadline);g=base.grad;og=None if y is None else y.grad;retained.extend([g,og])
   shared=None if y is None else shares(x,y)
   value=dict(label=label,base=snapshot(C,base,api,native),input=snapshot(C,x,api,native),output=snapshot(C,y,api,native),base_gradient=snapshot(C,g,api,native),output_gradient=snapshot(C,og,api,native),input_is_base=x is base,output_is_input=None if y is None else y is x,repeated_is_output=None if repeated is None else repeated is y,input_output_share_storage=shared,input_graph=public_graph(x),output_graph=public_graph(y),warnings=json.loads(json.dumps(observed_warnings)),layout_results=json.loads(json.dumps(layout_results)),argument_results=json.loads(json.dumps(argument_results)),backward_executed=row['backward_executed'])
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'declared reference stage');row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])));before=session.native._completed;reply=session.native.command(53);after=session.native._completed;C.need(reply.value==1 and reply.payload==b'','successful actual public53');row['public53'].append(dict(label=label,before=before,after=after))
  observe('initial')
  def act(t,key,kind,format_name,format_code):
   C.guard(deadline);before=session.native._completed if native else None;input_handle=session._handle(t)if native else None;result=None;error=None
   with warnings.catch_warnings(record=True)as records:
    warnings.simplefilter('always')
    try:
     if kind=='query':result=t.is_contiguous()if format_name=='omitted'else t.is_contiguous(memory_format=getattr(api,format_name))
     elif format_name=='omitted':result=t.clone()
     else:result=t.clone(memory_format=None if format_name=='None'else getattr(api,format_name))
    except (RuntimeError,TypeError,ValueError)as e:error=dict(type=type(e).__name__,message=str(e))
   observed_warnings[key]=[dict(category=r.category.__name__,message=str(r.message))for r in records]
   if error is not None:value=dict(exception=error)
   elif kind=='query':C.need(type(result)is bool,'public format query returns bool');value=dict(boolean=result)
   else:
    retained.append(result);value=dict(tensor=snapshot(C,result,api,native),identity=result is t,shares_input_storage=shares(t,result),shares_base_storage=shares(base,result))
   layout_results[key]=value
   if native:row['layout_intervals'].append(dict(label=key,kind=kind,format_name=format_name,format_code=format_code,expected_opcode=spec['expected_noarg_opcode']if kind=='clone'and format_name=='omitted'else 143,before=before,after=session.native._completed,input_handle=input_handle,output_handle=session._handle(result)if error is None and kind=='clone'else None,identity=result is t if error is None and kind=='clone'else None,boolean=result if error is None and kind=='query'else None,exception=error))
   return result,error
  for label,format_name,code in(('default','omitted',0),('preserve','preserve_format',1),('channels_last','channels_last',2),('channels_last_3d','channels_last_3d',3)):
   _,error=act(x,'is_contiguous/'+label,'query',format_name,code);C.need(error is None,'all legal memory-format queries complete')
  outputs={}
  for label,format_name,code in(('omitted','omitted',1),('None','None',1),('preserve','preserve_format',1),('contiguous','contiguous_format',0),('channels_last','channels_last',2),('channels_last_3d','channels_last_3d',3)):
   result,error=act(x,'clone/'+label,'clone',format_name,code)
   if code<2 or(code==2 and len(spec['shape'])==4):C.need(error is None and result is not x,'ordinary explicit clone returns a distinct tensor');outputs[format_name]=result
   else:C.need(error is not None and error['type']=='RuntimeError','ordinary invalid-rank format raises RuntimeError')
  y=outputs[spec['backward_format']]
  repeated,error=act(y,'clone/repeated-omitted','clone','omitted',1);C.need(error is None and repeated is not y,'repeated clone also copies')
  for key,fn in(
   ('positional',lambda:x.clone(api.contiguous_format)),
   ('nonformat',lambda:x.clone(memory_format='contiguous_format')),
   ('dtype',lambda:x.clone(dtype=dtype)),
   ('device',lambda:x.clone(device='cpu'))):
   before=session.native._completed if native else None;error=None
   with warnings.catch_warnings(record=True)as records:
    warnings.simplefilter('always')
    try:fn()
    except (RuntimeError,TypeError,ValueError)as e:error=dict(type=type(e).__name__,message=str(e))
   C.need(error is not None and error['type']=='TypeError','ordinary unsupported clone argument rejects before native')
   argument_results[key]=dict(exception=error);observed_warnings['clone/error/'+key]=[dict(category=r.category.__name__,message=str(r.message))for r in records]
   if native:row['argument_intervals'].append(dict(label=key,before=before,after=session.native._completed,exception=error))
  if y.requires_grad:_,observed_warnings['retain_grad']=caught(y.retain_grad)
  else:observed_warnings['retain_grad']=[]
  if native:row['output_handle']=session._handle(y);row['output_dtype']=y.dtype.value
  observe('forward')
  if y.requires_grad:
   target=spec['target_dtype'];numel=1
   for n in spec['shape']:numel*=n
   seed_raw=bytes.fromhex(ONE[target])*numel
   with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    if native:seed=session.from_bytes(seed_raw,spec['shape'],dtype=getattr(api,DTYPES[target]))
    else:seed=(api.frombuffer(bytearray(seed_raw),dtype=getattr(api,DTYPES[target])).clone()if seed_raw else api.empty(spec['shape'],dtype=getattr(api,DTYPES[target]))).reshape(spec['shape'])
   retained.append(seed)
   if native:row['seed_handle']=session._handle(seed)
   _,observed_warnings['backward']=caught(lambda:y.backward(seed));row['backward_executed']=True
  else:observed_warnings['backward']=[]
  observe('backward');C.need(len(row['stages'])==3,'all declared observations')
  if native:
   C.need(len(want['stages'])==3,'all original reference observations');C.guard(deadline);session.close();row['wire']=audit_wire(C,P,trace,row);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline);finish=True;row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
  else:row['status']='PASS_COMPLETE_REFERENCE_CASE';finish=True
 except BaseException as e:exc=e;row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if native and not finish:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(exc)if exc else RuntimeError,exc,None)
    except BaseException as cleanup:row['cleanup_failure']=dict(type=type(cleanup).__name__,message=str(cleanup))
   row['remaining_children']=P.children()
   if session is not None:row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
  row['finish_ok']=finish
  if trace.exists():row['complete_saved_files']={p.name:C.pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  C.put(out/('case-%03d.RESULT.json'%spec['case']),C.enc(row));print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),differences=sum(len(x['differences'])for x in row['comparisons']),failure=row.get('failure'))),flush=True)
 if native:C.need(not row.get('remaining_children'),'no native descendant leak')
 if isinstance(exc,TimeoutError):raise exc
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args();raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw);C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False);native=q['kind']=='candidate-native';report=dict(schema='heptatorch.lowprecision-clone-noarg-and-preserve.actual-cohort.v1',status='FAIL',cohort=q['cohort_name'],cases=[],Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,ordinary_public_API_only=True,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS);bound=[];P=api=None
 try:
  C.need(q['schema']=='heptatorch.lowprecision-clone-noarg-and-preserve.once-request.v1'and q['limits']==C.LIMITS,'fixed request scope and limits');bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]+[C.binding(Path(r['path']),r['content'])for r in q['control_inputs']];plan=json.loads(Path(q['plan']['path']).read_bytes());selected=plan['cases'];C.need(q['cohort']==dict(cases=44,stages=132)and len(selected)==44 and sorted(set(x['case']for x in selected))==list(range(1,45))and plan['cohort']==q['cohort']and plan['cohort_name']==q['cohort_name'],'complete frozen clone44 plan');report['input_bindings_before']=bound
  if native:
   C.need(IMAGE[0]>0 and IMAGE[1]!='UNBOUND_ROOT_IMAGE','root native image identity must be explicitly bound');P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated native worker');br=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(br['schema']=='heptatorch.exacta8345543.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'exact candidate native65 binding');C.need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'source/image historical native build binding');C.need(len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64 and br['source_counts']=={'functions':4756,'blocks':46102,'instructions':219530,'units_planned':64}and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==(88877,'22b74f8d548d7651bc669824413e88229593ffa3b3e0afef806f85af6630028a'),'whole parent populations')
   for r in br['checked_inputs']:
    got=P.binding(Path(r['path']));C.need(got['content']==r['content']and list(got['physical'])==r['physical'],'every restored input and new physical identity');bound.append(C.binding(Path(r['path']),r['content']))
   machine=json.loads(Path(q['machine']['path']).read_bytes());C.need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==28348 and machine['all64_machine_frames_decoded']is True,'same-image full MACHINE64')
   client=Path(q['client']);cm=json.loads(Path(q['client_manifest']['path']).read_bytes());C.need(cm['schema']=='heptatorch.client16.lowp-clone-noargument.v1'and all(n.startswith('heptatorch/')for n in cm['files']),'exact clone client manifest schema');manifest={n[len('heptatorch/'):]:w for n,w in cm['files'].items()};C.need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'complete candidate client16')
   for name,w in manifest.items():
    b=C.binding(client/'heptatorch'/name);C.need(b['content']['bytes']==w['bytes']and b['content']['sha256']==w['sha256'],'whole candidate client member');bound.append(b)
   C.need(manifest['_tensor.py']==dict(bytes=207007,sha256='669cfd7dd71e1ce736baab98d2a030f37662710ba2a84b1cefd6345c97723dfd',git_blob_sha='795428948b875211035ec69dd9fae85f5e69f00f'),'fixed candidate public methods');sys.path.insert(0,str(client));import heptatorch as api
   report['image_path']=br['image']['path'];report['image_binding']=br;reference=json.loads(Path(q['reference']['path']).read_bytes());C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT'and reference['cohort']==q['cohort_name']and reference['completed_cases']==reference['passed_cases']==44 and reference['completed_stages']==132,'whole newly executed reference');expected=reference['cases']
  else:
   site=Path(q['site']);mr=Path(q['site_manifest']['path']).read_bytes();manifest=json.loads(mr);C.need(len(manifest)==15400 and sum(x['bytes']for x in manifest.values())==794430212,'fixed installed population');report['site_before']=site_audit(C,site,manifest,mr)
   for name in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[name]='1'
   os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(site));import torch as api
   C.need(api.__version__=='2.15.0+cpu'and api.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','exact fixed Torch');api.set_num_threads(1);api.set_num_interop_threads(1);C.need(api._C._get_cpu_capability()=='AVX2','actual AVX2');report.update(Torch_executed=True,reference=dict(version=api.__version__,git=api.version.git_version,capability=api._C._get_cpu_capability(),threads=api.get_num_threads(),interop_threads=api.get_num_interop_threads(),python=sys.version,executable=sys.executable));expected=[None]*44
  api.set_warn_always(True)
  for spec,want in zip(selected,expected):
   if native:C.need(C.enc(spec)==C.enc(want['spec']),'exact frozen case and reference')
   run_case(C,P,api,native,spec,want,out,deadline,report);C.guard(deadline)
  if not native:report['site_after']=site_audit(C,site,manifest,mr);C.need(report['site_before']==report['site_after'],'unchanged complete reference site')
  report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound];C.need(report['input_bindings_after']==bound,'all complete bound inputs unchanged');C.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']==('PASS_COMPLETE_NATIVE_CASE'if native else'PASS_COMPLETE_REFERENCE_CASE')for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases']);report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['actual_public53']=sum(len(x.get('wire',{}).get('actual_public53',[]))for x in report['cases']);report['actual_format_queries']=sum(len(x.get('wire',{}).get('actual_format_queries',[]))for x in report['cases']);report['actual_clone_copies']=sum(len(x.get('wire',{}).get('actual_clone_copies',[]))for x in report['cases']);report['actual_expected_format_refusals']=sum(len(x.get('wire',{}).get('actual_expected_format_refusals',[]))for x in report['cases']);report['actual_backwards']=sum(len(x.get('wire',{}).get('actual_backwards',[]))for x in report['cases']);report['differences']=sum(len(x['differences'])for row in report['cases']for x in row['comparisons'])
  report['status']=('PASS_COMPLETE_NATIVE_CLONE_COHORT'if native else'PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT')if report['completed_cases']==report['passed_cases']==44 and report['completed_stages']==132 else'FAIL_COMPLETE_CLONE_COHORT'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  C.finish(report,start)
  if native and P is not None:report['final_children']=P.children();C.need(not report['final_children'],'no remaining native children')
  rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb);print(json.dumps({k:report.get(k)for k in('status','cohort','completed_cases','passed_cases','completed_stages','frames','actual_public53','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_COMPLETE_')else 1
if __name__=='__main__':raise SystemExit(main())
