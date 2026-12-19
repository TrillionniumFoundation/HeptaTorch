#!/usr/bin/env python3
"""Source-only finalizer checks; synthetic refusal controls grant no execution qualification."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,os,sys,types
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('root','admission-package','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();os.umask(0o022);out=a.output;out.mkdir(parents=True,exist_ok=False)
 F=module(a.root/'bind_current_consumers.py','consumer_finalizer_source_check')
 r=a.root/'repository/tests';draft=r/'f64_leaf_view_ad_public84_v1/joint3838-source-draft-v1'
 locations={'observer':draft/'observer','comparison84':draft/'comparison','native36':r/'f64_reshape113_public36_v1/source-prepared-v1/native','comparison36':r/'f64_reshape113_public36_v1/comparison-source-v1/package','admission':a.admission_package}
 whole={k:F.closed(v,k)for k,v in locations.items()};proofs=F.inverses(whole['admission'])
 guard=F.read(a.root/'reshape-guard-v1/guard.py');old=F.read(draft/'basis-guard.py');deriv=F.read(a.root/'reshape-guard-v1/guard-inverse.json')
 guard_proof=F.check_guard(old,guard,deriv)
 checks={}
 for k in('observer','comparison84','native36','comparison36'):
  file='compare.py'if k.startswith('comparison')else'run.py'
  checks[k]=module(locations[k]/file,'source_only_'+k).source()
 jgate=module(a.admission_package/'source_check.py','complete_actual_profile_source_only').validate()
 recovered=out/'original24';oldlock=F.recover_original24(draft,whole['observer'],recovered)
 P=module(draft/'basis-process.py','unchanged_source_preparation_supervisor')
 control=out/'draft-reproduction-control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(draft/'prepare.py'),'--basis-observer',str(recovered),'--output',str(out/'reproduced-draft29')]
 F.save(control/'request.json',F.encode(dict(argv=argv,cwd=str(out),timeout_seconds=1200)))
 terminal=P.execute(argv,control,1200,cwd=out,mirror_stderr=False);F.save(control/'terminal.json',F.encode(terminal))
 F.need(terminal.get('started')and terminal.get('exit_code')==0 and terminal.get('stdout_EOF')and terminal.get('stderr_EOF')and terminal.get('stderr_bytes')==0 and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'entire original preparation executed successfully')
 F.need(F.closed(out/'reproduced-draft29','observer')==whole['observer'],'original24 reproduces all29 prepared files byte-for-byte')
 seed=dict(status='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION',source=F.SOURCE,native=F.NATIVE,units=31,products_per_side=66,processes=64,external_call_sites=31568,original_global_patch_capacity=32768,all_inputs_whole_bytes_and_identity_rechecked=True,audit=dict(process_attempts=0,Torch_import_attempts=0),new_native_executed=False,Torch_executed=False)
 bad=[('missing_pass',dict(status='PENDING')),('wrong_source',dict(source=dict(bytes=0,sha256='0'*64))),('wrong_image',dict(native=dict(bytes=0,sha256='0'*64))),('unit_count',dict(units=32)),('product_count',dict(products_per_side=65)),('process_count',dict(processes=63)),('call_count',dict(external_call_sites=31569)),('call_capacity',dict(original_global_patch_capacity=32769)),('physical_not_rechecked',dict(all_inputs_whole_bytes_and_identity_rechecked=False)),('process_audit',dict(audit=dict(process_attempts=1,Torch_import_attempts=0))),('Torch_audit',dict(audit=dict(process_attempts=0,Torch_import_attempts=1))),('native_execution',dict(new_native_executed=True)),('Torch_execution',dict(Torch_executed=True))]
 controls=[]
 for name,changes in bad:
  v=copy.deepcopy(seed);v.update(changes)
  try:F.bind(types.SimpleNamespace(),v,whole['admission'])
  except ValueError as e:controls.append(dict(name=name,rejected=True,error=str(e)))
  else:raise AssertionError('source-only bad report accepted '+name)
 F.need(len(controls)==13,'all synthetic admission refusal controls')
 b=F.read(a.root/'bind_current_consumers.py');compile(b,str(a.root/'bind_current_consumers.py'),'exec')
 c=out/'cli-control';c.mkdir();argv=[sys.executable,'-I','-S','-B',str(a.root/'bind_current_consumers.py'),'--help'];F.save(c/'request.json',F.encode(dict(argv=argv,cwd=str(out),timeout_seconds=30)));help_result=P.execute(argv,c,30,cwd=out,mirror_stderr=False);F.save(c/'terminal.json',F.encode(help_result));F.need(help_result['exit_code']==0 and help_result['stderr_bytes']==0 and help_result['stdout_EOF']and help_result['stderr_EOF'],'actual finalizer CLI')
 report=dict(status='PASS_SOURCE_ONLY_FINALIZER_AND_COMPLETE_ORIGINAL_CONSUMERS',finalizer=F.pin(b),frozen_input_counts={k:len(v)for k,v in whole.items()},original24_lock=oldlock,all29_original_prepared_files_reproduced=True,whole_J_and_E_inverses=proofs,complete_J_source_check=jgate,guard=guard_proof,source_checks=checks,synthetic_negative_controls=controls,full_actual_J_called=False,native_executed=False,Torch_executed=False,reference_reexecuted=False,original84_qualified=False,reshape36_qualified=False)
 F.save(out/'report.json',F.encode(report));print(json.dumps({k:v for k,v in report.items()if k not in('source_checks','complete_J_source_check','whole_J_and_E_inverses')},sort_keys=True))
if __name__=='__main__':main()

