#!/usr/bin/env python3
"""Run a whole normal typed native family; complete raw replay qualifies separately."""
import argparse,hashlib,importlib.util,json,platform,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
PROCESS=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
PREPARE=dict(bytes=9473,sha256='1f07c2142e62c8736afb893efae006ec6c833f169ad9dcc2819e641e09ca5b4b')
VERIFY=dict(bytes=7279,sha256='442db4a51e6f66fc3ff8eac4a555e2be2bbc74e7c6d80d6a796f9e964106f7f1')
BOOTSTRAP=dict(bytes=7440,sha256='a77db512f5af15123d3b099019b17762cf1a90d2be6c3386b05b4fd7e06a025d')
OLD_ROOT='/home/agent/heptatorch-native-r3-recovery-v27'
SOURCE='012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27'
NATIVE='1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b'
FAMILIES={
 'retained48':dict(count=48,output='native48-v1',native_status='PASS_TYPED_RETAIN2748_NORMAL48_NATIVE',
  bootstrap_status='PASS_NEW2748_ORIGINAL_RETAINED48_NATIVE',clone_calls=96,backward_calls=192,retention_calls=192),
 'directview96':dict(count=96,output='native96-v1',native_status='PASS_TYPED_DIRECT_VIEW_CLONE2748_NORMAL96_NATIVE',
  bootstrap_status='PASS_NEW2748_DIRECT_VIEW_CLONE96_NATIVE',clone_calls=192,backward_calls=384,retention_calls=384),
 'retainedview160':dict(count=160,output='native160-v1',native_status='PASS_TYPED_RETAINED_VIEW2748_NORMAL160_NATIVE',
  bootstrap_status='PASS_NEW2748_RETAINED_VIEW160_NATIVE',clone_calls=288,backward_calls=640,retention_calls=576),
}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def common_module(path):
 need(pin(path.read_bytes())==COMMON,'whole complete-file identity module')
 spec=importlib.util.spec_from_file_location('typed2748_native_driver_common',path)
 result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
 return result
def check_bootstrap_inverse(common):
 old=common.read(HERE/'basis-bootstrap-normal4-v3.py')
 new=common.read(HERE/'basis-bootstrap-normal4-v4-data.py',BOOTSTRAP)
 proof=json.loads(common.read(HERE/'bootstrap-desktop-path-inverse.json'))
 need(pin(old)=={k:proof['original'][k] for k in ('bytes','sha256')}
  and pin(new)=={k:proof['derived'][k] for k in ('bytes','sha256')},'complete bootstrap endpoints')
 value=old.decode()
 for edit in proof['edits']:
  need(value.count(edit['before'])==edit['count'] and edit['after'] not in value,'whole counted forward edit')
  value=value.replace(edit['before'],edit['after'])
 need(value.encode()==new,'entire forward desktop-path successor')
 for edit in reversed(proof['edits']):
  need(value.count(edit['after'])==edit['count'],'whole reverse cardinality')
  value=value.replace(edit['after'],edit['before'])
 need(value.encode()==old,'entire original bootstrap restored')
 return new,proof
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ('repository','paired','basis-restored','actual','output'):
  parser.add_argument('--'+name,type=Path,required=True)
 parser.add_argument('--family',choices=tuple(FAMILIES),required=True)
 parser.add_argument('--source-manifest-sha256',required=True)
 args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  'isolated unoptimized actual native supervisor')
 need(sys.version_info[:2]==(3,12) and sys.platform=='linux' and platform.machine()=='x86_64',
  'actual Linux x86_64 CPython3.12 supervisor')
 repository=args.repository.resolve(strict=True);fixed=repository/'tests/fixed_torch_ci_v2'
 common=common_module(fixed/'common.py');output=args.output.absolute()
 need(not output.exists(),'fresh separate native family driver output')
 (output/'source').mkdir(parents=True);(output/'processes').mkdir()
 plan=FAMILIES[args.family]
 result=dict(schema='heptatorch.typed2748.normal-native-family-driver.v1',
  status='FAIL_INCOMPLETE_NATIVE',family=args.family,expected_cases=plan['count'],
  source=SOURCE,native=NATIVE,native_executed=False,actual_Torch_executed=False,
  complete_native_pure_replay_executed=False,native_plus_pure_qualification=False,
  old_numerical_PASS_transferred=False,new_memory_tampering_tests=False,
  full_PyTorch_rewrite_complete=False,processes={})
 try:
  inputs=common.source_manifest(HERE,args.source_manifest_sha256)
  inputs.update(common.source_manifest(fixed,FIXED_MANIFEST))
  verify=common.module(HERE/'verify-source.py','typed2748_native_driver_source_verification',VERIFY)
  checked=verify.check(HERE)
  inputs.update(checked['basis_source_inputs'])
  common.save(output/'source/source-check.json',checked)
  bootstrap_basis,desktop_proof=check_bootstrap_inverse(common)
  common.save(output/'source/complete-desktop-bootstrap-inverse.json',desktop_proof)
  prepare=common.module(HERE/'prepare.py','typed2748_native_driver_source_preparer',PREPARE)
  native_root=output/(args.family+'-current2748-v1')
  prepared=prepare.prepare(repository,args.paired,args.basis_restored,args.actual,args.family,
   native_root,args.source_manifest_sha256)
  common.save(output/'source/source-preparation.json',prepared)
  paired=args.paired.resolve(strict=True);restored=args.basis_restored.resolve(strict=True)
  index=repository/'reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json'
  binary=paired/'native-first/heptatorch'
  for path in (output,native_root,paired,restored,index,binary):
   need("'" not in str(path) and '\\' not in str(path) and '\n' not in str(path),
    'literal-safe explicit complete source path')
  bootstrap,bootstrap_proof=prepare.derive(bootstrap_basis,[
   ("R=Path('"+OLD_ROOT+"')","R=Path("+repr(str(output))+")"),
   ("RESTORED=R/'normal4-basis-restored'","RESTORED=Path("+repr(str(restored))+")"),
   ("NEW=R/'normal4-current2748-v3'","NEW=R/"+repr(native_root.name)),
   ("INDEX=R/'repository/reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json'",
    "INDEX=Path("+repr(str(index))+")"),
   ("BINARY=R/'local-cold2748-v3/paired/native-first/heptatorch'","BINARY=Path("+repr(str(binary))+")"),
   ("len(native_calls)<4","len(native_calls)<"+str(plan['count'])),
   ("len(native_calls)==4","len(native_calls)=="+str(plan['count'])),
   ("exactly four normal new-native child processes","exactly "+str(plan['count'])+" normal new-native child processes"),
   ("current2748_original_normal4_producer","current2748_normal_"+args.family+"_producer"),
   ("PASS_NEW2748_ORIGINAL_NORMAL4_NATIVE",plan['bootstrap_status'])])
  bootstrap_path=output/'source/bootstrap-native.py'
  with bootstrap_path.open('xb') as stream:stream.write(bootstrap)
  common.save(output/'source/native-bootstrap-inverse.json',bootstrap_proof)
  inputs[str(bootstrap_path)]=common.identity(bootstrap_path)
  supervisor=common.module(fixed/'basis-process.py','typed2748_native_driver_original_supervisor',PROCESS)
  import inspect
  inspect.signature(supervisor.execute).bind([],output,1800,cwd=output,mirror_stderr=False)
  directory=output/'processes/native';directory.mkdir()
  command=[sys.executable,'-I','-S','-B',str(bootstrap_path)]
  intent=dict(argv=command,cwd=str(output),timeout_seconds=1800)
  common.save(directory/'request-intent.json',intent)
  result['native_entry_requested']=True
  result['native_executed']=None
  receipt=supervisor.execute(command,directory,1800,cwd=output,mirror_stderr=False)
  result['processes']['native']=receipt
  need(json.loads(common.read(directory/'runner.json'))==receipt
   and json.loads(common.read(directory/'request-intent.json'))==intent,
   'complete original supervisor receipt and actual request')
  for channel in ('stdout','stderr'):
   need(common.simple(common.identity(directory/('runner.'+channel)))==
    dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
    'whole authoritative child stream through EOF')
  result['process_terminal_complete']=dict(exit_code=receipt['exit_code'],
   stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'],
   stdout_bytes=receipt['stdout_bytes'],stderr_bytes=receipt['stderr_bytes'])
  need(common.complete_receipt(receipt,command),'normal native driver exit0/both EOF/empty stderr/no cleanup')
  native_report_path=native_root/plan['output']/'report.json'
  native_report=json.loads(common.read(native_report_path))
  bootstrap_report_path=native_root/'bootstrap-outcome.json'
  bootstrap_report=json.loads(common.read(bootstrap_report_path))
  need(native_report['status']==plan['native_status'] and len(native_report['rows'])==plan['count']
   and len(native_report['sessions'])==plan['count'] and not native_report['failures']
   and native_report['source']==SOURCE and native_report['native']==NATIVE
   and native_report['native_executed'] is True and native_report['actual_torch_executed'] is False
   and native_report['new_memory_tampering_tests'] is False,
   'all normal actual numerical, complete Owner and lifetime outcomes')
  need(bootstrap_report['status']==plan['bootstrap_status']
   and len(bootstrap_report['permitted_native_processes'])==plan['count']
   and not bootstrap_report['audit_violations'] and bootstrap_report['frozen_input_census_unchanged']
   and bootstrap_report['whole_original_file_count']==2293
   and bootstrap_report['whole_original_byte_count']==505889723
   and bootstrap_report['new_physical_data_roots_not_impersonating_old_roots']
   and bootstrap_report['new_source']==SOURCE and bootstrap_report['new_native']==NATIVE,
   'all native fork/exec contracts and complete immutable original corpus')
  frames=owners=0
  for session in native_report['sessions']:
   need(session['exit_code']==0 and session['stdout_EOF'] and session['stderr_EOF']
    and session['rollback_frames']==0 and type(session['frames']) is int
    and type(session['owner_observations']) is int,'whole normal session with no injected control frames')
   frames+=session['frames'];owners+=session['owner_observations']
  for key in ('clone_calls','backward_calls','retention_calls'):
   need(sum(row[key] for row in native_report['rows'])==plan[key],'whole declared call population '+key)
  if args.family=='directview96':
   need(sum(row['view_calls'] for row in native_report['rows'])==96
    and sum(row['view_public_release'] is not None for row in native_report['rows'])==48,
    'all96 direct views and exactly48 early public releases')
  if args.family=='retainedview160':
   need(sum(row['view_calls'] for row in native_report['rows'])==160
    and sum(row['view_retention_calls'] for row in native_report['rows'])==320
    and sum(row['view_public_release'] is not None for row in native_report['rows'])==96
    and sum(row['standalone_view_backward'] for row in native_report['rows'])==16,
    'all160 retained views,320 retains,96 early public releases and16 standalone backwards')
  need(all(row['all_original_tensor_owner_predicates'] and row['outer_owner_success_mapping_predicate']
   and row['exact_public_reference_census']
   and row['complete_owner_reclamation'] and not row['differences'] for row in native_report['rows']),
   'complete original Tensor Owner predicates, exact success mapping, public census and final reclamation')
  physical={}
  for path in sorted(native_root.rglob('*')):
   need(not path.is_symlink() and (path.is_file() or path.is_dir()),'ordinary complete native raw evidence tree')
   if path.is_file():physical[path.relative_to(native_root).as_posix()]=common.identity(path)
  common.save(output/'complete-native-evidence-files.json',physical)
  common.unchanged(inputs);common.unchanged(prepared['inputs'])
  common.unchanged({row['path']:row for row in physical.values()})
  result.update(status='PASS_EXACT2748_'+args.family.upper()+'_NATIVE_ONLY',native_executed=True,
   native_cases=plan['count'],native_frames=frames,native_owners=owners,actual_native_children=plan['count'],
   native_report=common.identity(native_report_path),bootstrap_report=common.identity(bootstrap_report_path),
   complete_native_evidence_manifest=common.identity(output/'complete-native-evidence-files.json'),
   complete_native_evidence_files=len(physical),complete_native_evidence_bytes=sum(r['bytes'] for r in physical.values()),
   entire_source_inputs=inputs,complete_input_census_unchanged=True,
   actual_reference=str(args.actual.resolve(strict=True)),
   raw_replay_required_before_native_plus_pure_qualification=True)
 except BaseException as error:
  result.update(status='FAIL_EXACT2748_'+args.family.upper()+'_NATIVE_ONLY',
   error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 common.save(output/'report.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','family','native_cases','native_frames',
  'native_owners','process_terminal_complete','error')},sort_keys=True),flush=True)
 return 0 if result['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
