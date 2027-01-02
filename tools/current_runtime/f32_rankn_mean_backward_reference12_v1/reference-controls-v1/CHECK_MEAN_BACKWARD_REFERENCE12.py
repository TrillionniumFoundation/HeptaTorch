#!/usr/bin/env python3
"""Fixed-Torch-only tracked rank5..64 mean backward reference; native branch is disabled."""
import argparse,hashlib,importlib.util,json,os,signal,struct,sys,time,traceback
from pathlib import Path
IMAGE=(16416768, 'fda702d2f0fa6e68d5788dc6151cae7f0e75769935ae7e8b57360c237a464fb7')
SOURCE=(16275736, 'ccbe2dd13899c0881c685f809d6d52bdae078450aa909f34a99c65648832ae6c')
PROFILE=(90993, '5f81dd878a0e16987daf3cd7289ada873de28fe8681b26046ff3a966883ab1c9')
SOURCE_COUNTS={'functions': 4682, 'blocks': 45408, 'instructions': 215592, 'units_planned': 64}
BINDING_SCHEMA='heptatorch.integratedccbe2dd1.native65-image-binding.v1'
BINDING_INPUT_COUNT=316
def load(q,name):
 row=next(x for x in q['control_inputs']if Path(x['path']).name==name);p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['content']['bytes']and hashlib.sha256(raw).hexdigest()==row['content']['sha256'];sp=importlib.util.spec_from_file_location('sum_'+name.replace('.','_'),p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def site_audit(C,site,manifest,raw):
 C.need({str(p.relative_to(site))for p in site.rglob('*')if p.is_file()}==set(manifest),'complete installed site population')
 for name,w in manifest.items():
  p=site/name;s=p.stat();C.need(not p.is_symlink()and s.st_size==w['bytes']and C.physical(p)==w['physical_decimal_strings'],'exact new localized site physical identity')
  with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
  C.need(d==w['sha256']and p.stat()==s,'whole stable installed bytes')
 return dict(files=len(manifest),bytes=sum(x['bytes']for x in manifest.values()),manifest=C.pin(raw),whole_population=True)
def audit_wire(C,P,path,row,spec):
 result=P.audit_trace(path);qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01');audits=[];reductions=[];backs=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original request envelope');count=struct.unpack_from('<Q',q,8)[0]
  C.need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'successful complete lawful response header');at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);C.need(at+32<=len(r),'whole reply record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated response');payload=r[at:at+size];at+=size
   if op==53:C.need(value==1 and payload==b'','successful full public53');audits.append(i+1)
   if op==4 and w[1]in(7,8)or op==20 and w[1]in(274,275,1296384334):reductions.append(dict(frame=i+1,words=list(w),value=value))
   if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
  C.need(at==len(r),'complete response payload EOF')
 C.need(len(reductions)==1 and len(backs)==0 and len(audits)==2,'one actual reduction, no backward and both public audits')
 selector=7 if spec['operation']=='sum'and spec['dtype']==0 else 1296384334 if spec['dtype']==0 else 274 if spec['operation']=='sum'else 275
 expected_op=4 if spec['dtype']==0 and spec['operation']=='sum'else 20
 C.need(reductions[0]['words'][0:3]==[expected_op,selector,row['input_handle']]and reductions[0]['value']==row['output_handle'],'actual public reduction identity')
 for interval,frame in zip(row['public53'],audits):
  C.need(interval['before']<frame<=interval['after'],'public53 is inside its exact observed call interval');interval['actual_frame']=frame
  for k in range(frame,interval['after']):
   q=qs[k][0];C.need(struct.unpack_from('<Q',q,8)[0]==1 and struct.unpack_from('<Q',q,32)[0]==96 and struct.unpack_from('<Q',q,48)[0]==2,'only original trailing read-only graph-classification probe')
 transport=json.loads((path/'transport.json').read_bytes());C.need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'fixed exact executable and no retry')
 result.update(actual_public53=audits,actual_reduction=reductions[0],actual_backward=backs);return result
def graph_snapshot(C,y,parameter,spec,retained):
 if y is None:return None
 fn=y.grad_fn;C.need(fn is not None and type(fn).__name__=='MeanBackward0','actual MeanBackward0')
 retained.append(fn);edges=fn.next_functions
 C.need(type(edges)is tuple and len(edges)==1 and edges[0][0]is not None and edges[0][1]==0,'one actual mean parent edge')
 parent=edges[0][0];retained.append(parent)
 result=dict(type=type(fn).__name__,name=fn.name(),next_functions=[dict(type=type(parent).__name__,name=parent.name(),output_nr=edges[0][1])])
 if spec['construction']=='view_of_leaf':
  links=parent.next_functions;C.need(type(links)is tuple and len(links)==1 and links[0][0]is not None and links[0][1]==0,'one actual view-to-base edge')
  leaf=links[0][0];retained.append(leaf);result['parent_next_functions']=[dict(type=type(leaf).__name__,name=leaf.name(),output_nr=links[0][1])]
 else:leaf=parent;result['parent_next_functions']=None
 C.need(type(leaf).__name__=='AccumulateGrad','actual final leaf accumulator')
 variable=leaf.variable;retained.append(variable);result['leaf_variable_is_parameter']=variable is parameter
 sizes=fn._saved_self_sym_sizes;numel=fn._saved_self_sym_numel
 C.need(type(sizes)is tuple and all(type(x)is int for x in sizes)and type(numel)is int,'exact saved metadata Python types')
 C.need(sizes==tuple(spec['shape'])and numel==spec['logical_count'],'complete mean saved shape/count')
 result['saved_self_sym_sizes']=list(sizes);result['saved_self_sym_numel']=numel
 return result
def run_case(C,P,h,torch,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],backward_intervals=[],clear_intervals=[],native_process_started=False);report['cases'].append(row)
 session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];trace=out/('case-%02d'%spec['case'])
 first=dict(base=None,input=None);y=seed=None
 try:
  C.guard(deadline);C.need(spec['operation']=='mean_omitted'and spec['dtype']==0 and spec['requires_grad']is True and 5<=len(spec['shape'])<=64 and spec['logical_count']<=262144,'frozen legal tracked F32 mean domain')
  raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined storage bytes');view=spec['construction']=='view_of_leaf'
  if native:
   session=h.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True
   identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=view)
  else:
   base=(torch.frombuffer(bytearray(raw),dtype=torch.float32).clone()if raw else torch.empty(spec['base_shape'],dtype=torch.float32)).reshape(spec['base_shape']).requires_grad_(view)
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])
  if not view:x=x.detach().requires_grad_(True)
  else:x.retain_grad()
  parameter=base if view else x;retained.extend([base,x,parameter]);optimizer=(h.optim.SGD if native else torch.optim.SGD)([parameter],lr=spec['optimizer']['lr'])
  ss=spec['seed']
  if ss['kind']=='explicit':
   sb=bytes.fromhex(ss['hex']);C.need(C.pin(sb)==ss['pin']and ss['dtype']in(0,4),'exact finite scalar seed bytes')
   if native:seed=session.from_bytes(sb,(),dtype=h.float32 if ss['dtype']==0 else h.float64,requires_grad=False)
   else:seed=torch.frombuffer(bytearray(sb),dtype=torch.float32 if ss['dtype']==0 else torch.float64).clone().reshape(())
   retained.append(seed)
  else:C.need(ss==dict(kind='implicit',dtype=None,hex=None,pin=None),'one declared implicit scalar seed')
  if native:
   row['base_handle']=session._handle(base);row['input_handle']=session._handle(x);row['parameter_handle']=session._handle(parameter);row['seed_handle']=0 if seed is None else session._handle(seed)
  def observe(label):
   C.guard(deadline);bg=base.grad;ig=x.grad;retained.extend([bg,ig])
   if first['base']is None and bg is not None:first['base']=bg
   if first['input']is None and ig is not None:first['input']=ig
   value=dict(label=label,base=C.snapshot(torch,base,native,base,retained),input=C.snapshot(torch,x,native,base,retained),output=C.snapshot(torch,y,native,retained=retained),seed=C.snapshot(torch,seed,native,retained=retained),base_gradient=C.snapshot(torch,bg,native,retained=retained),input_gradient=C.snapshot(torch,ig,native,retained=retained),first_base_gradient=C.snapshot(torch,first['base'],native,retained=retained),first_input_gradient=C.snapshot(torch,first['input'],native,retained=retained),parameter_is_base=parameter is base,input_is_base=x is base,graph=graph_snapshot(C,y,parameter,spec,retained))
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'no additional reference phase')
    row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
    before=session.native._completed;reply=session.native.command(53);after=session.native._completed
    C.need(reply.value==1 and reply.payload==b'','actual successful public53');row['public53'].append(dict(label=label,before=before,after=after))
  def backward(index):
   C.guard(deadline);retain=spec['backward_retain_graph'][index];before=session.native._completed if native else None
   if seed is None:y.backward(retain_graph=retain)
   else:y.backward(seed,retain_graph=retain)
   report['high_rank_backward_executed']=True
   if native:row['backward_intervals'].append(dict(index=index,retain_graph=retain,before=before,after=session.native._completed))
  observe('initial')
  before=session.native._completed if native else None;y=x.mean();retained.append(y)
  if native:row['output_handle']=session._handle(y);row['mean_call_interval']=dict(before=before,after=session.native._completed)
  observe('mean_forward');backward(0);observe('backward_seed');backward(1);observe('backward_accumulated')
  before=session.native._completed if native else None;optimizer.zero_grad(set_to_none=False)
  if native:row['clear_intervals'].append(dict(set_to_none=False,before=before,after=session.native._completed))
  observe('zero_grad_false');backward(2);observe('backward_after_zero')
  before=session.native._completed if native else None;optimizer.zero_grad(set_to_none=True)
  if view:x.grad=None
  if native:row['clear_intervals'].append(dict(set_to_none=True,before=before,after=session.native._completed))
  observe('zero_grad_none');backward(3);observe('backward_after_none')
  C.need([x['label']for x in row['stages']]==['initial','mean_forward','backward_seed','backward_accumulated','zero_grad_false','backward_after_zero','zero_grad_none','backward_after_none'],'all eight frozen observations')
  if native:
   C.need(len(want['stages'])==8,'all eight reference phases');C.guard(deadline);session.close()
   row['wire']=audit_wire(C,P,trace,row,spec);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline)
   finish=True;row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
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
  C.put(out/('case-%02d.RESULT.json'%spec['case']),C.enc(row));print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),differences=sum(len(x['differences'])for x in row['comparisons']),failure=row.get('failure'))),flush=True)
 if native:C.need(not row.get('remaining_children'),'no native descendant leak')
 if isinstance(exc,TimeoutError):raise exc
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args();raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw);C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False);native=q['kind']=='candidate-native';report=dict(schema='heptatorch.f32-rankn-tracked-mean.actual-reference12.v1',status='FAIL',cohort=q['cohort_name'],cases=[],Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,high_rank_backward_executed=False,ordinary_public_API_only=True,damaged_Owner_or_malformed_wire_tests=False,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS);bound=[];P=h=torch=None
 try:
  C.need(q['kind']=='reference','this preparation authorizes fixed reference only');C.need(q['schema']=='heptatorch.f32-rankn-tracked-mean.once-request.v1'and q['limits']==C.LIMITS,'fixed source/request scope');bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]+[C.binding(Path(r['path']),r['content'])for r in q['control_inputs']];plan=json.loads(Path(q['plan']['path']).read_bytes());selected=[x for x in plan['cases']if x['cohort']==q['cohort_name']];C.need([x['case']for x in selected]==plan['cohorts'][q['cohort_name']]and q['cohort']==dict(cases=len(selected),stages=8*len(selected)),'complete predeclared finite cohort');report['input_bindings_before']=bound
  if native:
   P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated native worker');br=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(br['schema']==BINDING_SCHEMA and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete exact new source/native binding')
   C.need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'exact new65 source and image without inherited application')
   C.need(br['source_counts']==SOURCE_COUNTS and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE and len(br['checked_inputs'])==BINDING_INPUT_COUNT and len({r['path']for r in br['checked_inputs']})==BINDING_INPUT_COUNT,'complete frozen current source/profile and physical population')
   report['build_and_machine_scope']='The frozen source/native65 and same-image MACHINE64 identify this one new lawful forward-only cohort; its actual application outcomes are independent.'
   for r in br['checked_inputs']:
    got=P.binding(Path(r['path']));C.need(got['content']==r['content']and list(got['physical'])==r['physical'],'every complete source/native input and physical identity');bound.append(C.binding(Path(r['path']),r['content']))
   machine=json.loads(Path(q['machine']['path']).read_bytes());C.need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==27493 and machine['all64_machine_frames_decoded']is True,'same-image complete MACHINE64')
   client=Path(q['client']);manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());C.need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'full fixed MultiStep integrated client16')
   for name,w in manifest.items():bound.append(C.binding(client/'heptatorch'/name,w))
   sys.path.insert(0,str(client));import heptatorch as h
   report['image_path']=br['image']['path'];report['image_binding']=br;reference=json.loads(Path(q['reference']['path']).read_bytes());C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_MEAN_BACKWARD_COHORT'and reference['cohort']==q['cohort_name']and reference['completed_cases']==reference['passed_cases']==len(selected)and reference['completed_stages']==8*len(selected),'complete newly executed fixed reference cohort');expected=reference['cases']
  else:
   site=Path(q['site']);mr=Path(q['site_manifest']['path']).read_bytes();manifest=json.loads(mr);C.need(len(manifest)==15400 and sum(x['bytes']for x in manifest.values())==794430212,'exact fixed installed population');report['site_before']=site_audit(C,site,manifest,mr)
   for name in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[name]='1'
   os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(site));import torch
   C.need(torch.__version__=='2.15.0+cpu'and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','exact fixed original Torch');torch.set_num_threads(1);torch.set_num_interop_threads(1);C.need(torch._C._get_cpu_capability()=='AVX2','actual AVX2 reference');report.update(Torch_executed=True,reference=dict(version=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),python=sys.version,executable=sys.executable));expected=[None]*len(selected)
  for spec,want in zip(selected,expected):
   if native:C.need(C.enc(spec)==C.enc(want['spec']),'exact complete predeclared reference case')
   run_case(C,P,h,torch,native,spec,want,out,deadline,report);C.guard(deadline)
  if not native:report['site_after']=site_audit(C,site,manifest,mr);C.need(report['site_before']==report['site_after'],'complete site before/after bytes and physical identity')
  report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound];C.need(report['input_bindings_after']==bound,'every complete original input unchanged');C.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']==('PASS_COMPLETE_NATIVE_CASE'if native else'PASS_COMPLETE_REFERENCE_CASE')for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases']);report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['actual_public53']=sum(len(x.get('wire',{}).get('actual_public53',[]))for x in report['cases']);report['differences']=sum(len(x['differences'])for row in report['cases']for x in row['comparisons'])
  report['status']=('PASS_COMPLETE_NATIVE_SUM_COHORT'if native else'PASS_COMPLETE_FIXED_TORCH_MEAN_BACKWARD_COHORT')if report['completed_cases']==report['passed_cases']==len(selected)and report['completed_stages']==8*len(selected)else'FAIL_COMPLETE_MEAN_BACKWARD_COHORT'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  C.finish(report,start)
  if native and P is not None:report['final_children']=P.children();C.need(not report['final_children'],'no remaining native children')
  rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb);print(json.dumps({k:report.get(k)for k in('status','cohort','completed_cases','passed_cases','completed_stages','frames','actual_public53','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_COMPLETE_')else 1
if __name__=='__main__':raise SystemExit(main())
