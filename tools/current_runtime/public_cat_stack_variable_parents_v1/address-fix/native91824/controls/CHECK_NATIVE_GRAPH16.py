#!/usr/bin/env python3
"""New d690 public variable-parent graph16; unchanged numerical, graph and terminal gates."""
import argparse,hashlib,importlib.util,json,os,resource,struct,sys,time,traceback,warnings
from pathlib import Path
def module(q,name):
 p=Path(__file__).with_name(name);b=p.read_bytes();want=next(x['content']for x in q['control_inputs']if x['path']==str(p));assert len(b)==want['bytes']and hashlib.sha256(b).hexdigest()==want['sha256']
 s=importlib.util.spec_from_file_location(name.replace('.','_'),p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def audit_join_trace(C,P,trace,row,image):
 result=P.audit_trace(trace);requests=P.frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01');responses=P.frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01');tr=json.loads((trace/'transport.json').read_bytes())
 C.need(tr['binary_before']==tr['binary_after']==dict(bytes=image['bytes'],sha256=image['sha256']),'whole executed image unchanged')
 joins=[];backwards=[];audits=[]
 for i,((q,qw),(r,rw))in enumerate(zip(requests,responses)):
  C.need(len(q)>=32 and struct.unpack_from('<Q',q,16)[0]==len(q),'whole request extent');count=struct.unpack_from('<Q',q,8)[0];magic,version,n,status=struct.unpack_from('<8s3Q',r)
  C.need(magic==b'HTORSP03'and version==3 and status==0 and n==count,'all ordinary join frames successful')
  off=32
  for j in range(count):
   fields=struct.unpack_from('<8Q',q,32+j*64);op,error,value,size=struct.unpack_from('<4Q',r,off);off+=32;C.need(error==0 and fields[0]==op and off+size<=len(r),'whole corresponding result');payload=r[off:off+size];off+=size
   if op in(34,35):
    C.need(count==1 and q[:8]==b'HTORCH03'and fields[3:]==(0,)*5,'ordinary original join record')
    address=fields[2];C.need(address>=96 and address%8==0 and address+8<=len(q),'join payload starts after original record')
    length=struct.unpack_from('<Q',q,address)[0];C.need(address+8+8*length==len(q),'complete join payload count and EOF');handles=list(struct.unpack_from('<'+'Q'*length,q,address+8))
    C.need(handles==row['operand_handles']and fields[1]==(row['spec']['dim']&((1<<64)-1))and op==(35 if row['spec']['operation']=='stack' else 34),'exact occurrence-preserving native join')
    C.need(value==row['output_handle']and not payload,'actual public result identity');joins.append(dict(frame=i+1,opcode=op,handles=handles,axis_u64=fields[1],request=C.pin(qw),response=C.pin(rw)))
   if op in(57,58):backwards.append(dict(frame=i+1,opcode=op,fields=list(fields),value=value,payload_hex=payload.hex()))
   if op==53:C.need(value==1 and not payload,'complete actual public53');audits.append(i+1)
  C.need(off==len(r),'complete response EOF')
 C.need(len(joins)==1 and len(backwards)==int(row['spec']['backward'])and audits==[x['frame']for x in row['public53']],'actual join/backward/audit stage correspondence')
 result.update(joins=joins,backwards=backwards,public53_frames=audits);return result

def run_case(C,P,G,A,h,q,spec,expected,deadline,report):
 P.guard(deadline);out=Path(q['output']);trace=out/('case-%02d'%spec['case']);row=dict(case=spec['case'],spec=spec,status='FAIL',phase='start',stages=[],public53=[],session_construction_entered=False,session_constructor_returned=False,native_process_started=None,fixed_case_parent_graph_comparison=True,full_grad_fn_qualification=False);report['cases'].append(row);starting=P.children();session=None;err=None;finish_ok=False;retained=[]
 try:
  row['session_construction_entered']=True;session=h.TensorSession(Path(q['image']['path']),expected_sha256=q['image']['content']['sha256'],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['session_constructor_returned']=True;row['native_process_started']=True;report['native_executed']=True
  ident=P.process_identity(session.native.pid);C.need(ident and ident['ppid']==os.getpid()and ident['pgrp']==ident['session']==ident['pid'],'unique actual owned native process');row['native_process']=ident
  with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(ident,sort_keys=True)+'\n');f.flush()
  leaves=[];inputs=[]
  for ls in spec['leaves']:
   raw=struct.pack('<'+'I'*len(ls['storage_bits']),*ls['storage_bits']);base=session.from_bytes(raw,(len(ls['storage_bits']),),dtype=h.float32);view=base.as_strided(ls['shape'],ls['strides'],storage_offset=ls['storage_offset']);leaf=view.detach();leaf.requires_grad_(ls['requires_grad']);inp=C.apply_views(leaf,ls['views']);leaves.append(leaf);inputs.append(inp);retained.extend([base,view,leaf,inp])
  def observe(label,obs):
   expected_stage=expected['stages'][len(row['stages'])];C.need(expected_stage['label']==label,'fixed stage order');diff=C.differences(obs,expected_stage['observation']);row['stages'].append(dict(label=label,observation=obs,differences=diff));C.need(not diff,'full actual '+label+' observation matches fixed Torch');before=session.native._completed;P.owner_audit(session,row,label,deadline);audit=row['public53'][-1];audit['before_frame']=before;audit['completed_counter_after_sync']=audit['frame'];audit['frame']=before+1
  row['phase']='before';observe('before',dict(leaves=[C.native_snapshot(t)for t in leaves],inputs=[C.native_snapshot(t)for t in inputs]))
  operands=[inputs[i]for i in spec['operands']];row['operand_handles']=[t._handle for t in operands];row['phase']='join'
  with warnings.catch_warnings(record=True)as ws:
   warnings.simplefilter('always')
   with h.no_grad()if spec['no_grad']else h.enable_grad():y=getattr(h,spec['operation'])(operands,dim=spec['dim'])
   row['warnings']=[dict(category=w.category.__name__,message=str(w.message))for w in ws]
  retained.append(y);row['output_handle']=y._handle;row['output_has_independent_storage']=all(y.metadata().storage_id!=t.metadata().storage_id for t in inputs);C.need(row['output_has_independent_storage']==expected['output_has_independent_storage']and row['warnings']==expected['warnings'],'whole copy/notification behavior')
  row['phase']='public-grad-fn-name';gradient_node=y.grad_fn;actual_name=None if gradient_node is None else gradient_node.name();actual_type=None if gradient_node is None else type(gradient_node).__name__;row['public_grad_fn_name']=dict(name=actual_name,type=actual_type,expected=expected['reference_grad_fn']);C.need(actual_name==actual_type==expected['reference_grad_fn'],'exact public grad_fn name and type');del gradient_node
  graph,holds=G.snapshot(y,inputs,leaves);retained.extend(holds)
  row['phase']='forward';observe('forward',dict(output=C.native_snapshot(y),leaves=[C.native_snapshot(t)for t in leaves],inputs=[C.native_snapshot(t)for t in inputs],graph=graph))
  if spec['backward']:
   words=C.seed_bits(list(y.shape));seed=session.from_bytes(struct.pack('<'+'I'*len(words),*words),y.shape,dtype=h.float32);retained.append(seed);row['phase']='backward';y.backward(seed);gradients=[t.grad for t in leaves];retained.extend(t for t in gradients if t is not None)
   graph,holds=G.snapshot(y,inputs,leaves);retained.extend(holds)
   observe('backward',dict(output=C.native_snapshot(y),leaves=[C.native_snapshot(t)for t in leaves],leaf_gradients=[C.native_snapshot(t)for t in gradients],seed=C.native_snapshot(seed),graph=graph))
  row['phase']='normal-close';P.guard(deadline);session.close();row['graph_wire']=A.audit(C,P,trace,row);row['wire']=audit_join_trace(C,P,trace,row,q['image']['content']);row['terminal']=P.ensure_session_gone(session,starting);P.guard(deadline);finish_ok=True;row['status']='PASS_ACTUAL_NATIVE_PUBLIC_JOIN_FORWARD_BACKWARD_AND_CLOSE';row['phase']='completed'
 except BaseException as e:err=e;row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if not finish_ok:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(err)if err else RuntimeError,err,None)
    except BaseException as e:row['cleanup_failure']=dict(type=type(e).__name__,message=str(e))
   row['remaining_direct_children']=P.children()
   if session is not None:row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
  row['finish_ok']=finish_ok
  if trace.exists():row['complete_saved_files']={p.name:C.pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  C.put(out/('case-%02d.RESULT.json'%spec['case']),C.enc(row));print(json.dumps(dict(case=spec['case'],status=row['status'],phase=row['phase'],stages=len(row['stages']),frames=row.get('wire',{}).get('frames'),failure=row.get('failure'))),flush=True)
 if isinstance(err,(P.CohortDeadline,TimeoutError,MemoryError)):raise err
 C.need(not row.get('remaining_direct_children'),'no remaining native child after failure')
 return row

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args();qb=a.request.read_bytes();assert hashlib.sha256(qb).hexdigest()==a.request_sha256;q=json.loads(qb)
 C=module(q,'JOIN_COMMON.py');P=module(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');G=module(q,'GRAPH_OBSERVATIONS.py');A=module(q,'GRAPH_TRACE_AUDIT.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False)
 report=dict(schema='heptatorch.public-cat-stack.actual-native-variable-parent16-address-space.v3',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,limits=C.LIMITS,cases=[],ordinary_valid_F32_only=True,damaged_Owner_tests=False,malformed_wire_tests=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,inherited_application_qualification=False,full_dtype_rank_qualification=False,fixed_case_parent_graph_comparison=True,full_grad_fn_qualification=False)
 initial=[]
 try:
  C.need(q['kind']=='candidate-native'and q['limits']==C.LIMITS,'new native role and original resources')
  for x in q['control_inputs']:initial.append(C.binding(Path(x['path']),x['content']))
  for k in ['plan','reference','client_manifest','image_binding','image']:initial.append(C.binding(Path(q[k]['path']),q[k]['content']))
  plan=json.loads(Path(q['plan']['path']).read_bytes());reference=json.loads(Path(q['reference']['path']).read_bytes());C.need(plan['schema']=='heptatorch.public-cat-stack.legal-variable-parent16.v1'and len(plan['cases'])==16,'new fixed16 plan')
  C.need(reference['status']=='PASS_ACTUAL_FIXED_TORCH_ALL16_PUBLIC_JOIN_GRAPH_CASES'and reference['Torch_executed']is True and reference['native_HIA_executed']is False and reference['completed_cases']==reference['passed_cases']==16 and reference['completed_stages']==46,'whole actual completed fixed Torch reference')
  binding=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(binding['schema']=='heptatorch.adam-lowprecision.native65-image-binding.v1'and binding['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual original complete image/source provenance')
  C.need(P.strict_equal(binding['original14_limits'],P.ORIGINAL14)and type(binding['source_units'])is int and binding['source_units']==64 and binding['completed_native_processes']==65 and binding['objects_reused']is False and binding['native_application_execution_inherited']is False,'all original14caps and complete65')
  C.need(binding['runtime']['content']['sha256']=='d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1'and binding['runtime']['content']['bytes']==16112131,'fixed newd690 source')
  C.need(binding['profile']['content']['sha256']=='cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a'and binding['profile']['content']['bytes']==44213,'complete newd690 profile')
  C.need(binding['image']['content']==q['image']['content']and binding['image']['path']==q['image']['path']and q['image']['content']['sha256']=='94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d'and q['image']['content']['bytes']==16666624,'exact executed newd690 image')
  for x in binding['checked_inputs']:initial.append(C.binding(Path(x['path']),x['content']))
  cm=json.loads(Path(q['client_manifest']['path']).read_bytes());client=Path(q['client']);C.need(len(cm)==14 and set(cm)=={p.name for p in(client/'heptatorch').glob('*.py')},'whole14 client')
  for name,want in cm.items():initial.append(C.binding(client/'heptatorch'/name,want))
  report['whole_inputs_before']=initial;report['original_image_binding']=q['image_binding'];report['original14_limits']=P.ORIGINAL14
  C.need(P.children()==[],'initial isolated worker');sys.path.insert(0,str(client));import heptatorch as h
  for spec,expected in zip(plan['cases'],reference['cases']):
   P.guard(deadline);C.need(P.strict_equal(spec,expected['spec'])and expected['status']=='PASS_ACTUAL_FIXED_TORCH_LEGAL_JOIN','exact complete case/reference association')
   run_case(C,P,G,A,h,q,spec,expected,deadline,report)
   usage=resource.getrusage(resource.RUSAGE_CHILDREN);C.need(time.process_time()-start[1]+usage.ru_utime+usage.ru_stime-start[2].ru_utime-start[2].ru_stime<=90,'observed aggregate original90CPU')
  final=[C.binding(Path(x['path']))for x in initial];C.need(final==initial,'whole exact source/image/reference/client before-after identities');report['whole_inputs_after']=final;P.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']=='PASS_ACTUAL_NATIVE_PUBLIC_JOIN_FORWARD_BACKWARD_AND_CLOSE'for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases']);report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['public53_successes']=sum(len(x.get('wire',{}).get('public53_frames',[]))for x in report['cases'])
  report['status']='PASS_ACTUAL_NATIVE_ALL16_PUBLIC_JOIN_GRAPH_CASES'if report['completed_cases']==report['passed_cases']==16 and report['completed_stages']==report['public53_successes']==46 else'FAIL_ACTUAL_NATIVE_PUBLIC_JOIN_CASES'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  C.finish_report(report,start);report['constructor_start_unknown']=any(x['session_construction_entered']and not x['session_constructor_returned']for x in report['cases'])
  if report['constructor_start_unknown']and report['native_executed']is False:report['native_executed']=None
  report['final_direct_children']=P.children()
  if report['final_direct_children']:report['status']='FAIL_NATIVE_CHILDREN_REMAIN'
  C.put(out/'REPORT.json',C.enc(report));print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','frames','public53_successes','observed_aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status']=='PASS_ACTUAL_NATIVE_ALL16_PUBLIC_JOIN_GRAPH_CASES'else 1
if __name__=='__main__':raise SystemExit(main())
