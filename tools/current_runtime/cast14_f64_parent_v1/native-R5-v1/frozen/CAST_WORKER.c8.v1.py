#!/usr/bin/env python3
"""Observe the fourteen public conversion methods against a fixed Torch build."""
import argparse,hashlib,importlib.util,json,os,struct,sys,time,traceback,warnings
from pathlib import Path

IMAGE=(16523264,'f7cc83dea73e3c90ee848eeb263b24852ef299b157a67198adf3209bf59ef0cf')
SOURCE=(16383943,'c8e33ae470b9c0848c16416653b07fe820eb89e93fdd1cb34fdff1d8bfb24dd1')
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
 result=P.audit_trace(path);qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01');audits=[];casts=[];backs=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original request envelope');count=struct.unpack_from('<Q',q,8)[0]
  C.need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'successful complete lawful response header');at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);C.need(at+32<=len(r),'whole reply record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated response');payload=r[at:at+size];at+=size
   if op==53:C.need(value==1 and payload==b'','successful full public53');audits.append(i+1)
   if op in(108,60018):casts.append(dict(frame=i+1,words=list(w),value=value))
   if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
  C.need(at==len(r),'complete response payload EOF')
 C.need(len(audits)==3 and len(backs)==int(row['backward_executed']),'all declared public audits and explicit backwards')
 for interval,frame in zip(row['public53'],audits):C.need(interval['before']<frame<=interval['after'],'public53 in observed interval');interval['actual_frame']=frame
 for interval in row['conversion_intervals']:
  relevant=[x for x in casts if interval['before']<x['frame']<=interval['after']]
  C.need(len(relevant)==(0 if interval['identity']else 1),'exact native conversion count')
  if relevant:
   command=relevant[0];C.need(command['words'][0]==60018 and command['words'][1:4]==[2,1,interval['input_handle']]and command['words'][4]==row['output_dtype']and command['value']==interval['output_handle'],'actual HIA conversion target and tensor handles')
  interval['actual_conversions']=relevant
 C.need(len(casts)==sum(len(x['actual_conversions'])for x in row['conversion_intervals']),'no unaccounted conversion')
 if backs:C.need(backs[0]['words'][1:3]==[row['output_handle'],row['seed_handle']],'explicit output and seed handles')
 transport=json.loads((path/'transport.json').read_bytes());C.need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'fixed image and no retry')
 result.update(actual_public53=audits,actual_conversions=casts,actual_backwards=backs);return result

def run_case(C,P,api,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],conversion_intervals=[],backward_executed=False,native_process_started=False);report['cases'].append(row);session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];trace=out/('case-%03d'%spec['case']);observed_warnings={};repeated=None
 try:
  C.guard(deadline);raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined input bytes');dtype=getattr(api,DTYPES[spec['dtype']])
  if native:
   session=api.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True;identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=dtype,requires_grad=True)
  else:base=(api.frombuffer(bytearray(raw),dtype=dtype).clone()if raw else api.empty(spec['base_shape'],dtype=dtype));base=base.reshape(spec['base_shape']).requires_grad_(True)
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])if spec['as_strided']else base;retained.extend([base,x]);y=None
  kwargs={}if spec['memory_format']=='omitted'else dict(memory_format=None if spec['memory_format']=='none'else getattr(api,spec['memory_format']))
  def observe(label):
   C.guard(deadline);g=base.grad;retained.append(g)
   shared=None if y is None else(x.metadata().storage_id==y.metadata().storage_id if native else x.untyped_storage()._cdata==y.untyped_storage()._cdata)
   value=dict(label=label,base=snapshot(C,base,api,native),input=snapshot(C,x,api,native),output=snapshot(C,y,api,native),base_gradient=snapshot(C,g,api,native),input_is_base=x is base,output_is_input=None if y is None else y is x,repeated_is_output=None if repeated is None else repeated is y,input_output_share_storage=shared,warnings=json.loads(json.dumps(observed_warnings)),backward_executed=row['backward_executed'])
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'declared reference stage');row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])));before=session.native._completed;reply=session.native.command(53);after=session.native._completed;C.need(reply.value==1 and reply.payload==b'','successful actual public53');row['public53'].append(dict(label=label,before=before,after=after))
  observe('initial')
  def convert(t,key):
   before=session.native._completed if native else None;input_handle=session._handle(t)if native else None;result,ws=caught(lambda:getattr(t,spec['method'])(**kwargs));observed_warnings[key]=ws
   if native:row['conversion_intervals'].append(dict(label=key,before=before,after=session.native._completed,input_handle=input_handle,output_handle=session._handle(result),identity=result is t))
   return result
  y=convert(x,'method');retained.append(y);repeated=convert(y,'repeated_method');retained.append(repeated)
  if native:row['output_handle']=session._handle(y);row['output_dtype']=y.dtype.value
  observe('forward')
  if y.requires_grad:
   target=spec['dtype']if spec['method']=='cpu'else spec['target_dtype'];numel=1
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
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args();raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw);C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False);native=q['kind']=='candidate-native';report=dict(schema='heptatorch.tensor-casts14.actual-cohort.v1',status='FAIL',cohort=q['cohort_name'],cases=[],Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,ordinary_public_API_only=True,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS);bound=[];P=api=None
 try:
  C.need(q['schema']=='heptatorch.tensor-casts14.once-request.v1'and q['limits']==C.LIMITS,'fixed request scope and limits');bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]+[C.binding(Path(r['path']),r['content'])for r in q['control_inputs']];plan=json.loads(Path(q['plan']['path']).read_bytes());selected=plan['cases'];C.need(q['cohort']==dict(cases=56,stages=168)and len(selected)==56 and sorted(set(x['case']for x in selected))==list(range(1,57)),'complete frozen 56-case plan');report['input_bindings_before']=bound
  if native:
   P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated native worker');br=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(br['schema']=='heptatorch.integratedc8e33ae4.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'exact restored D7 binding');C.need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'source/image historical native build binding');C.need(len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64 and br['source_counts']=={'functions':4711,'blocks':45667,'instructions':216936,'units_planned':64}and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==(22680,'24e79f711ce948568e66f79575d58560a0533d14ecf828bf319f0ca9c62acf46'),'whole parent populations')
   for r in br['checked_inputs']:
    got=P.binding(Path(r['path']));C.need(got['content']==r['content']and list(got['physical'])==r['physical'],'every restored input and new physical identity');bound.append(C.binding(Path(r['path']),r['content']))
   machine=json.loads(Path(q['machine']['path']).read_bytes());C.need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==27758 and machine['all64_machine_frames_decoded']is True,'same-image full MACHINE64')
   client=Path(q['client']);manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());C.need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'complete candidate client16')
   for name,w in manifest.items():
    b=C.binding(client/'heptatorch'/name);C.need(b['content']['bytes']==w['bytes']and b['content']['sha256']==w['sha256'],'whole candidate client member');bound.append(b)
   C.need(manifest['_tensor.py']==dict(bytes=204618,sha256='1c9d6cc23e11d0630b5bd8537323f370da7bd47d6283cece4c009d425f0e1ead',git_blob_sha='3e9319a830e53db9a90f96828a953edb59d554e4'),'fixed candidate public methods');sys.path.insert(0,str(client));import heptatorch as api
   report['image_path']=br['image']['path'];report['image_binding']=br;reference=json.loads(Path(q['reference']['path']).read_bytes());C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_CAST_COHORT'and reference['cohort']==q['cohort_name']and reference['completed_cases']==reference['passed_cases']==56 and reference['completed_stages']==168,'whole newly executed reference');expected=reference['cases']
  else:
   site=Path(q['site']);mr=Path(q['site_manifest']['path']).read_bytes();manifest=json.loads(mr);C.need(len(manifest)==15400 and sum(x['bytes']for x in manifest.values())==794430212,'fixed installed population');report['site_before']=site_audit(C,site,manifest,mr)
   for name in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[name]='1'
   os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(site));import torch as api
   C.need(api.__version__=='2.15.0+cpu'and api.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','exact fixed Torch');api.set_num_threads(1);api.set_num_interop_threads(1);C.need(api._C._get_cpu_capability()=='AVX2','actual AVX2');report.update(Torch_executed=True,reference=dict(version=api.__version__,git=api.version.git_version,capability=api._C._get_cpu_capability(),threads=api.get_num_threads(),interop_threads=api.get_num_interop_threads(),python=sys.version,executable=sys.executable));expected=[None]*56
  api.set_warn_always(True)
  for spec,want in zip(selected,expected):
   if native:C.need(C.enc(spec)==C.enc(want['spec']),'exact frozen case and reference')
   run_case(C,P,api,native,spec,want,out,deadline,report);C.guard(deadline)
  if not native:report['site_after']=site_audit(C,site,manifest,mr);C.need(report['site_before']==report['site_after'],'unchanged complete reference site')
  report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound];C.need(report['input_bindings_after']==bound,'all complete bound inputs unchanged');C.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']==('PASS_COMPLETE_NATIVE_CASE'if native else'PASS_COMPLETE_REFERENCE_CASE')for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases']);report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['actual_public53']=sum(len(x.get('wire',{}).get('actual_public53',[]))for x in report['cases']);report['actual_conversions']=sum(len(x.get('wire',{}).get('actual_conversions',[]))for x in report['cases']);report['actual_backwards']=sum(len(x.get('wire',{}).get('actual_backwards',[]))for x in report['cases']);report['differences']=sum(len(x['differences'])for row in report['cases']for x in row['comparisons'])
  report['status']=('PASS_COMPLETE_NATIVE_CAST_COHORT'if native else'PASS_COMPLETE_FIXED_TORCH_CAST_COHORT')if report['completed_cases']==report['passed_cases']==56 and report['completed_stages']==168 else'FAIL_COMPLETE_CAST_COHORT'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  C.finish(report,start)
  if native and P is not None:report['final_children']=P.children();C.need(not report['final_children'],'no remaining native children')
  rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb);print(json.dumps({k:report.get(k)for k in('status','cohort','completed_cases','passed_cases','completed_stages','frames','actual_public53','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_COMPLETE_')else 1
if __name__=='__main__':raise SystemExit(main())
