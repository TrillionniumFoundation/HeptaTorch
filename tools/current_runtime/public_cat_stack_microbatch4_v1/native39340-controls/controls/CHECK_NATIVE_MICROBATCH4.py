#!/usr/bin/env python3
"""New physical restoration of exact d690; unchanged ordinary microbatch4 and bounds."""
import argparse,hashlib,importlib.util,json,os,resource,struct,sys,time,traceback,warnings
from pathlib import Path
def module(q,name):
 p=Path(__file__).with_name(name);b=p.read_bytes();want=next(x['content']for x in q['control_inputs']if x['path']==str(p));assert len(b)==want['bytes']and hashlib.sha256(b).hexdigest()==want['sha256']
 s=importlib.util.spec_from_file_location(name.replace('.','_'),p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def run_case(C,P,G,A,S,h,q,spec,expected,deadline,report):
 P.guard(deadline);out=Path(q['output']);trace=out/('case-%02d'%spec['case']);row=dict(case=spec['case'],spec=spec,status='FAIL',phase='start',stages=[],public53=[],session_construction_entered=False,session_constructor_returned=False,native_process_started=None,fixed_case_parent_graph_comparison=True,full_grad_fn_qualification=False);report['cases'].append(row);starting=P.children();session=None;err=None;finish_ok=False;retained=[]
 try:
  row['session_construction_entered']=True;session=h.TensorSession(Path(q['image']['path']),expected_sha256=q['image']['content']['sha256'],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['session_constructor_returned']=True;row['native_process_started']=True;report['native_executed']=True
  ident=P.process_identity(session.native.pid);C.need(ident and ident['ppid']==os.getpid()and ident['pgrp']==ident['session']==ident['pid'],'unique actual owned native process');row['native_process']=ident
  with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(ident,sort_keys=True)+'\n');f.flush()
  row['join_rounds']=[];row['reset_handles']=[];row['seed_handles']=[]
  def make_leaf(ls,held):
   raw=struct.pack('<'+'I'*len(ls['storage_bits']),*ls['storage_bits']);base=session.from_bytes(raw,(len(ls['storage_bits']),),dtype=h.float32);view=base.as_strided(ls['shape'],ls['strides'],storage_offset=ls['storage_offset']);leaf=view.detach();leaf.requires_grad_(ls['requires_grad']);held.extend([base,view,leaf]);return leaf
  def make_seed(seed,held):
   raw=struct.pack('<'+'I'*len(seed['bits']),*seed['bits']);value=session.from_bytes(raw,seed['shape'],dtype=h.float32);held.append(value);row['seed_handles'].append(value._handle);return value
  def observe(label,obs):
   row['phase']=label;expected_stage=expected['stages'][len(row['stages'])];C.need(expected_stage['label']==label,'fixed stage order');diff=C.differences(obs,expected_stage['observation']);row['stages'].append(dict(label=label,observation=obs,differences=diff));C.need(not diff,'full actual '+label+' observation matches fixed Torch');before=session.native._completed;P.owner_audit(session,row,label,deadline);audit=row['public53'][-1];audit['before_frame']=before;audit['completed_counter_after_sync']=audit['frame'];audit['frame']=before+1
  def on_join(iteration,operands,y):row['join_rounds'].append(dict(round=iteration,operand_handles=[x._handle for x in operands],output_handle=y._handle))
  def on_reset(leaves):row['reset_handles']=[x._handle for x in leaves]
  S.run(C,G,h,spec,make_leaf,make_seed,C.native_snapshot,lambda y,inputs:all(y.metadata().storage_id!=x.metadata().storage_id for x in inputs),observe,on_join,on_reset,retained)
  row['phase']='normal-close';P.guard(deadline);session.close();row['wire']=A.audit(C,P,trace,row,q['image']['content']);row['terminal']=P.ensure_session_gone(session,starting);P.guard(deadline);finish_ok=True;row['status']='PASS_ACTUAL_NATIVE_PUBLIC_MICROBATCH_AND_CLOSE';row['phase']='completed'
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
 C=module(q,'JOIN_COMMON.py');P=module(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');G=module(q,'GRAPH_OBSERVATIONS.py');A=module(q,'MICROBATCH_TRACE_AUDIT.py');S=module(q,'MICROBATCH_SCENARIO.py');start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False)
 report=dict(schema='heptatorch.public-cat-stack.actual-native-microbatch4.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,limits=C.LIMITS,cases=[],ordinary_valid_F32_only=True,damaged_Owner_tests=False,malformed_wire_tests=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,inherited_application_qualification=False,full_dtype_rank_qualification=False,fixed_case_parent_graph_comparison=True,full_grad_fn_qualification=False)
 initial=[]
 try:
  C.need(q['kind']=='candidate-native'and q['limits']==C.LIMITS,'new native role and original resources')
  for x in q['control_inputs']:initial.append(C.binding(Path(x['path']),x['content']))
  for k in ['plan','reference','client_manifest','image_binding','image']:initial.append(C.binding(Path(q[k]['path']),q[k]['content']))
  plan=json.loads(Path(q['plan']['path']).read_bytes());reference=json.loads(Path(q['reference']['path']).read_bytes());C.need(plan['schema']=='heptatorch.public-cat-stack.legal-microbatch4.v1'and len(plan['cases'])==4,'new fixed4 plan')
  C.need(reference['status']=='PASS_ACTUAL_FIXED_TORCH_ALL4_PUBLIC_MICROBATCH_CASES'and reference['Torch_executed']is True and reference['native_HIA_executed']is False and reference['completed_cases']==reference['passed_cases']==4 and reference['completed_stages']==36,'whole actual completed fixed Torch reference')
  binding=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(binding['schema']=='heptatorch.precision.d690-restored-image-binding.v1'and binding['status']=='PASS_COMPLETE_381_ORIGINALS_NEW_PHYSICAL_BINDING','actual original complete image/source provenance')
  C.need(P.strict_equal(binding['original14_limits'],P.ORIGINAL14)and type(binding['source_units'])is int and binding['source_units']==64 and binding['completed_native_processes']==65 and binding['captured_native_objects_reused']is False and binding['native_application_execution_inherited']is False,'all original14caps and complete65')
  C.need(binding['runtime']['content']['sha256']=='d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1'and binding['runtime']['content']['bytes']==16112131,'fixed newd690 source')
  C.need(binding['profile']['content']['sha256']=='cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a'and binding['profile']['content']['bytes']==44213,'complete newd690 profile')
  C.need(binding['image']['content']==q['image']['content']and binding['image']['path']==q['image']['path']and q['image']['content']['sha256']=='94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d'and q['image']['content']['bytes']==16666624,'exact executed newd690 image')
  C.need(binding['old_physical_identity_inherited']is False and binding['native_build_reexecuted']is False and binding['source_VM_reexecuted']is False and binding['restored_member_count']==381 and binding['all_restored_source_object_image_bytes_equal']is True,'explicit whole-originals recovery boundary')
  for x in binding['checked_inputs']+binding['restoration_evidence']+[binding['historical_binding']]:initial.append(C.binding(Path(x['path']),x['content']))
  cm=json.loads(Path(q['client_manifest']['path']).read_bytes());client=Path(q['client']);C.need(len(cm)==14 and set(cm)=={p.name for p in(client/'heptatorch').glob('*.py')},'whole14 client')
  for name,want in cm.items():initial.append(C.binding(client/'heptatorch'/name,want))
  report['whole_inputs_before']=initial;report['original_image_binding']=q['image_binding'];report['original14_limits']=P.ORIGINAL14
  C.need(P.children()==[],'initial isolated worker');sys.path.insert(0,str(client));import heptatorch as h
  for spec,expected in zip(plan['cases'],reference['cases']):
   P.guard(deadline);C.need(P.strict_equal(spec,expected['spec'])and expected['status']=='PASS_ACTUAL_FIXED_TORCH_LEGAL_MICROBATCH','exact complete case/reference association')
   run_case(C,P,G,A,S,h,q,spec,expected,deadline,report)
   usage=resource.getrusage(resource.RUSAGE_CHILDREN);C.need(time.process_time()-start[1]+usage.ru_utime+usage.ru_stime-start[2].ru_utime-start[2].ru_stime<=90,'observed aggregate original90CPU')
  final=[C.binding(Path(x['path']))for x in initial];C.need(final==initial,'whole exact source/image/reference/client before-after identities');report['whole_inputs_after']=final;P.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']=='PASS_ACTUAL_NATIVE_PUBLIC_MICROBATCH_AND_CLOSE'for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases']);report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['public53_successes']=sum(len(x.get('wire',{}).get('public53_frames',[]))for x in report['cases'])
  report['status']='PASS_ACTUAL_NATIVE_ALL4_PUBLIC_MICROBATCH_CASES'if report['completed_cases']==report['passed_cases']==4 and report['completed_stages']==report['public53_successes']==36 else'FAIL_ACTUAL_NATIVE_PUBLIC_JOIN_CASES'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  C.finish_report(report,start);report['constructor_start_unknown']=any(x['session_construction_entered']and not x['session_constructor_returned']for x in report['cases'])
  if report['constructor_start_unknown']and report['native_executed']is False:report['native_executed']=None
  report['final_direct_children']=P.children()
  if report['final_direct_children']:report['status']='FAIL_NATIVE_CHILDREN_REMAIN'
  C.put(out/'REPORT.json',C.enc(report));print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','frames','public53_successes','observed_aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status']=='PASS_ACTUAL_NATIVE_ALL4_PUBLIC_MICROBATCH_CASES'else 1
if __name__=='__main__':raise SystemExit(main())
