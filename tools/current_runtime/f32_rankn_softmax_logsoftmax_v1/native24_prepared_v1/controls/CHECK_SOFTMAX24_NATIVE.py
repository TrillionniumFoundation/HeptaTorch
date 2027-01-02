#!/usr/bin/env python3
"""Unbound native-only Softmax24 template; requires exact fresh SOURCE/native65/MACHINE before use."""
import argparse,hashlib,importlib.util,json,os,signal,struct,sys,time,traceback
from pathlib import Path
IMAGE=(16613376, '78d583b3e21e89f4d56a082044257ddf4275cbf5529b53dcec87f754fa440dfb')
SOURCE=(16610081, '1d83b101433dbbba59b1025f30b4abb864eafecbb09331f78d85c81b6476958b')
PROFILE=(94650, 'be5a5f9f6c270e650247457757a8f7fb3a6ba66141fbcc99b02f6c0ff866b304')
SOURCE_COUNTS={'functions': 4771, 'blocks': 46204, 'instructions': 220003, 'units_planned': 64}
BINDING_SCHEMA='heptatorch.exact1d83b101.native65-image-binding.v1'
BINDING_INPUT_COUNT=316
IMPORTED_CALLS=28467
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
 result=P.audit_trace(path);qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01');audits=[];normalizations=[];backs=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original request envelope');count=struct.unpack_from('<Q',q,8)[0]
  C.need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'successful complete lawful response header');at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);C.need(at+32<=len(r),'whole reply record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated response');payload=r[at:at+size];at+=size
   if op==53:C.need(value==1 and payload==b'','successful full public53');audits.append(i+1)
   if op==63329 or (op==4 and w[1]in(20,21)):normalizations.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
   if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
  C.need(at==len(r),'complete response payload EOF')
 C.need(len(normalizations)==2 and len(backs)==0 and len(audits)==3,'two actual high-rank normalizations, no backward and all three public audits')
 C.need(len(row['output_handles'])==len(row['normalization_call_intervals'])==2 and len(set(row['output_handles']))==2,'two distinct retained normalization outputs')
 for normalization,handle,interval,label,operation in zip(normalizations,row['output_handles'],row['normalization_call_intervals'],('softmax_explicit','logsoftmax_explicit'),(20,21)):
  C.need(normalization['words']==[63329,1,row['input_handle'],operation,spec['axis']&((1<<64)-1),0,0,0]and normalization['value']==handle and normalization['payload']==C.pin(b''),'exact public normalization version1, signed dimension and output identity')
  C.need(interval['label']==label and interval['before']<normalization['frame']<=interval['after'],'each normalization inside its observed public call interval')
 C.need([x['label']for x in row['public53']]==['initial','softmax_explicit','logsoftmax_explicit'],'all three exact stage audit intervals')
 for interval,frame in zip(row['public53'],audits):
  C.need(interval['before']<frame<=interval['after'],'public53 is inside its exact observed call interval');interval['actual_frame']=frame
  for k in range(frame,interval['after']):
   q=qs[k][0];C.need(struct.unpack_from('<Q',q,8)[0]==1 and struct.unpack_from('<Q',q,32)[0]==96 and struct.unpack_from('<Q',q,48)[0]==2,'only original trailing read-only graph-classification probe')
 transport=json.loads((path/'transport.json').read_bytes());C.need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'fixed exact executable and no retry')
 result.update(actual_public53=audits,actual_normalizations=normalizations,actual_backward=backs);return result
def run_case(C,P,h,torch,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],output_handles=[],normalization_call_intervals=[],native_process_started=False);report['cases'].append(row);session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];trace=out/('case-%02d'%spec['case'])
 try:
  C.guard(deadline);C.need(spec['operations']==['softmax','log_softmax']and spec['dtype']==0 and 5<=len(spec['shape'])<=64 and spec['logical_count']<=262144 and spec['requires_grad']is False,'frozen finite no-grad F32 rankN normalization domain');raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined storage bytes')
  if native:
   session=h.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True;identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32 if spec['dtype']==0 else h.float64,requires_grad=False)
  else:
   dtype=torch.float32 if spec['dtype']==0 else torch.float64;base=(torch.frombuffer(bytearray(raw),dtype=dtype).clone()if raw else torch.empty(spec['base_shape'],dtype=dtype));base=base.reshape(spec['base_shape']).requires_grad_(False)
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])if spec['as_strided']else base;retained.extend([base,x]);y=None
  if native:row['input_handle']=session._handle(x)
  def observe(label):
   C.guard(deadline);g=base.grad;retained.append(g)
   value=dict(label=label,base=C.snapshot(torch,base,native,base),input=C.snapshot(torch,x,native,base),output=C.snapshot(torch,y,native),base_gradient=C.snapshot(torch,g,native),input_is_base=x is base)
   C.need(value['base_gradient'] is None,'no gradient created by no-grad normalization')
   if row['stages']:C.need(value['base']==row['stages'][0]['base']and value['input']==row['stages'][0]['input'],'complete original base/input bytes and metadata unchanged')
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'no additional original reference phase');row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
    before=session.native._completed;reply=session.native.command(53);after=session.native._completed;C.need(reply.value==1 and reply.payload==b'','actual successful public53');row['public53'].append(dict(label=label,before=before,after=after))
  observe('initial')
  before=session.native._completed if native else None;y=x.softmax(dim=spec['axis']);retained.append(y)
  if native:
   row['output_handles'].append(session._handle(y));row['normalization_call_intervals'].append(dict(label='softmax_explicit',before=before,after=session.native._completed))
  observe('softmax_explicit')
  before=session.native._completed if native else None;y=x.log_softmax(dim=spec['axis']);retained.append(y)
  if native:
   row['output_handles'].append(session._handle(y));row['normalization_call_intervals'].append(dict(label='logsoftmax_explicit',before=before,after=session.native._completed))
  observe('logsoftmax_explicit');C.need(len(row['stages'])==3,'all three declared forward-only observations')
  if native:
   C.need(len(want['stages'])==3,'both new reference phases');C.guard(deadline);session.close();row['wire']=audit_wire(C,P,trace,row,spec);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline);finish=True;row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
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
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args();raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw);C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False);native=q['kind']=='candidate-native';report=dict(schema='heptatorch.f32-rankn-softmax-logsoftmax.actual-native24.v1',status='FAIL',cohort=q['cohort_name'],cases=[],Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,high_rank_backward_executed=False,ordinary_public_API_only=True,damaged_Owner_or_malformed_wire_tests=False,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS);bound=[];P=h=torch=None
 try:
  C.need(q['kind']=='candidate-native','native-only prepared role');C.need(IMAGE[0]>0 and SOURCE[0]>0 and PROFILE[0]>0 and SOURCE_COUNTS['functions']>0 and BINDING_INPUT_COUNT>0 and IMPORTED_CALLS>0,'complete observed target binding required');C.need(q['schema']=='heptatorch.f32-rankn-softmax-logsoftmax.once-request.v1'and q['limits']==C.LIMITS,'fixed source/request scope');bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]+[C.binding(Path(r['path']),r['content'])for r in q['control_inputs']];plan=json.loads(Path(q['plan']['path']).read_bytes());selected=[x for x in plan['cases']if x['cohort']==q['cohort_name']];C.need([x['case']for x in selected]==plan['cohorts'][q['cohort_name']]and q['cohort']==dict(cases=len(selected),stages=3*len(selected)),'complete predeclared finite cohort');report['input_bindings_before']=bound
  if native:
   P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated native worker');br=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(br['schema']==BINDING_SCHEMA and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete exact new source/native binding')
   C.need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'exact new65 source and image without inherited application')
   C.need(br['source_counts']==SOURCE_COUNTS and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE and len(br['checked_inputs'])==BINDING_INPUT_COUNT and len({r['path']for r in br['checked_inputs']})==BINDING_INPUT_COUNT,'complete frozen current source/profile and physical population')
   report['build_and_machine_scope']='The frozen source/native65 and same-image MACHINE64 identify this one new lawful forward-only cohort; its actual application outcomes are independent.'
   for r in br['checked_inputs']:
    got=P.binding(Path(r['path']));C.need(got['content']==r['content']and list(got['physical'])==r['physical'],'every complete source/native input and physical identity');bound.append(C.binding(Path(r['path']),r['content']))
   machine=json.loads(Path(q['machine']['path']).read_bytes());C.need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==IMPORTED_CALLS and machine['all64_machine_frames_decoded']is True,'same-image complete MACHINE64')
   client=Path(q['client']);source_manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());C.need(set(source_manifest)=={'schema','files'}and source_manifest['schema']=='heptatorch.client16.rankn-softmax-logsoftmax-f32.v1','exact source-generated client16 manifest envelope')
   entries=source_manifest['files'];C.need(len(entries)==16 and all(name.startswith('heptatorch/')for name in entries),'complete source manifest namespace')
   manifest={name[len('heptatorch/'):]:content for name,content in entries.items()};C.need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'full fixed mean client16')
   for name,w in manifest.items():bound.append(C.binding(client/'heptatorch'/name,w))
   sys.path.insert(0,str(client));import heptatorch as h
   report['image_path']=br['image']['path'];report['image_binding']=br;reference=json.loads(Path(q['reference']['path']).read_bytes());C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_SOFTMAX_COHORT'and reference['cohort']==q['cohort_name']and reference['completed_cases']==reference['passed_cases']==len(selected)and reference['completed_stages']==3*len(selected),'complete newly executed fixed reference cohort');expected=reference['cases']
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
  report['status']=('PASS_COMPLETE_NATIVE_SOFTMAX_COHORT'if native else'PASS_COMPLETE_FIXED_TORCH_SOFTMAX_COHORT')if report['completed_cases']==report['passed_cases']==len(selected)and report['completed_stages']==3*len(selected)else'FAIL_COMPLETE_SOFTMAX_COHORT'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  C.finish(report,start)
  if native and P is not None:report['final_children']=P.children();C.need(not report['final_children'],'no remaining native children')
  rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb);print(json.dumps({k:report.get(k)for k in('status','cohort','completed_cases','passed_cases','completed_stages','frames','actual_public53','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_COMPLETE_')else 1
if __name__=='__main__':raise SystemExit(main())
