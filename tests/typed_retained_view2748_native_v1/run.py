#!/usr/bin/env python3
"""Execute one complete normal exact2748 native family and its independent zero-child raw replay."""
import argparse,hashlib,importlib.util,json,platform,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
PROCESS=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
PREPARE=dict(bytes=9473,sha256='1f07c2142e62c8736afb893efae006ec6c833f169ad9dcc2819e641e09ca5b4b')
DRIVER=dict(bytes=13166,sha256='9e96ad4168333b4ee487e6beccd8b7825867bc29995b68e441f2ed0f7fdde531')
VERIFY=dict(bytes=7279,sha256='442db4a51e6f66fc3ff8eac4a555e2be2bbc74e7c6d80d6a796f9e964106f7f1')
SOURCE='012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27'
NATIVE='1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b'
FAMILIES={
 'retained48':dict(count=48,native_output='native48-v1',pure_output='pure48-v1',
  template='pure48-template.py',inverse='pure48-controller-inverse.json',
  pure_status='PASS_TYPED_RETAIN2748_NORMAL48_RAW_REPLAY',
  summary_status='PASS_COMPLETE2748_NORMAL_RETAINED48_RAW_REPLAY'),
 'directview96':dict(count=96,native_output='native96-v1',pure_output='pure96-v1',
  template='pure96-template.py',inverse='pure96-controller-inverse.json',
  pure_status='PASS_TYPED_DIRECT_VIEW_CLONE2748_NORMAL96_RAW_REPLAY',
  summary_status='PASS_COMPLETE2748_TYPED_DIRECT_VIEW_CLONE96_RAW_REPLAY'),
 'retainedview160':dict(count=160,native_output='native160-v1',pure_output='pure160-v1',
  template='pure160-template.py',inverse='pure160-controller-inverse.json',
  pure_status='PASS_TYPED_RETAINED_VIEW2748_NORMAL160_RAW_REPLAY',
  summary_status='PASS_COMPLETE2748_TYPED_RETAINED_VIEW160_RAW_REPLAY'),
}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
def common_module(path):
 need({k:pin(path.read_bytes())[k] for k in COMMON}==COMMON,'whole complete-file module')
 spec=importlib.util.spec_from_file_location('normal144_complete_common',path)
 result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def inverse(common,before,after,proof_name):
 original=common.read(HERE/before);derived=common.read(HERE/after)
 proof=json.loads(common.read(HERE/proof_name))
 need(pin(original)==proof['original'] and pin(derived)==proof['derived'],'whole original inverse endpoints')
 value=original.decode()
 for edit in proof['edits']:
  need(value.count(edit['before'])==edit['count'] and edit['after'] not in value,'entire counted forward inverse')
  value=value.replace(edit['before'],edit['after'])
 need(value.encode()==derived,'every byte of complete successor')
 for edit in reversed(proof['edits']):
  need(value.count(edit['after'])==edit['count'],'entire counted reverse inverse')
  value=value.replace(edit['after'],edit['before'])
 need(value.encode()==original,'complete original recovered byte for byte')
 return derived,proof
def execute(common,supervisor,command,directory,cwd,timeout):
 directory.mkdir(parents=True,exist_ok=False)
 intent=dict(argv=command,cwd=str(cwd),timeout_seconds=timeout)
 common.save(directory/'request-intent.json',intent)
 import inspect
 inspect.signature(supervisor.execute).bind(command,directory,timeout,cwd=cwd,mirror_stderr=False)
 receipt=supervisor.execute(command,directory,timeout,cwd=cwd,mirror_stderr=False)
 need(json.loads(common.read(directory/'runner.json'))==receipt
  and json.loads(common.read(directory/'request-intent.json'))==intent,
  'complete real child request and terminal')
 for channel in ('stdout','stderr'):
  need(common.simple(common.identity(directory/('runner.'+channel)))==
   dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
   'entire authoritative child stream including EOF')
 return receipt
def write(path,raw):
 with path.open('xb') as stream:stream.write(raw)
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ('repository','paired','basis-restored','actual','output'):
  parser.add_argument('--'+name,type=Path,required=True)
 parser.add_argument('--family',choices=tuple(FAMILIES),required=True)
 parser.add_argument('--source-manifest-sha256',required=True)
 args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  'real unoptimized -I -S -B complete family supervisor')
 need(sys.version_info[:2]==(3,12) and sys.platform=='linux' and platform.machine()=='x86_64',
  'actual Linux x86_64 CPython3.12')
 repository=args.repository.resolve(strict=True);fixed=repository/'tests/fixed_torch_ci_v2'
 common=common_module(fixed/'common.py')
 output=args.output.absolute();need(not output.exists(),'fresh complete family run output')
 (output/'source').mkdir(parents=True);(output/'processes').mkdir()
 plan=FAMILIES[args.family]
 result=dict(schema='heptatorch.typed2748.complete-normal-native-and-raw-replay.v2',
  status='FAIL_INCOMPLETE_NATIVE_AND_PURE',family=args.family,expected_cases=plan['count'],
  source=SOURCE,native=NATIVE,native_executed=False,actual_Torch_executed=False,
  complete_raw_replay_executed=False,native_plus_pure_qualification=False,
  previous_family_PASS_transferred=False,old_unknown_jobs_restarted=False,
  new_memory_tampering_tests=False,full_PyTorch_rewrite_complete=False,processes={})
 try:
  inputs=common.source_manifest(HERE,args.source_manifest_sha256)
  inputs.update(common.source_manifest(fixed,FIXED_MANIFEST))
  verifier=common.module(HERE/'verify-source.py','normal144_complete_source_verifier',VERIFY)
  checked=verifier.check(HERE)
  inputs.update(checked['basis_source_inputs'])
  common.save(output/'source/source-check.json',checked)
  prepare=common.module(HERE/'prepare.py','normal144_complete_source_preparer',PREPARE)
  common.read(HERE/'run-native.py',DRIVER)
  pure_template,pure_basis_proof=inverse(common,'basis-complete-pure-controller.py',
   plan['template'],plan['inverse'])
  pure_bootstrap,pure_bootstrap_proof=inverse(common,'basis-bootstrap-normal4-v4-data.py',
   'bootstrap-pure-template.py','bootstrap-pure-inverse.json')
  common.save(output/'source/whole-original-pure-controller-inverse.json',pure_basis_proof)
  common.save(output/'source/whole-original-pure-bootstrap-inverse.json',pure_bootstrap_proof)
  supervisor=common.module(fixed/'basis-process.py','normal144_complete_original_supervisor',PROCESS)
  native_phase=output/'native-phase'
  command=[sys.executable,'-I','-S','-B',str(HERE/'run-native.py'),
   '--repository',str(repository),'--paired',str(args.paired.resolve(strict=True)),
   '--basis-restored',str(args.basis_restored.resolve(strict=True)),
   '--actual',str(args.actual.resolve(strict=True)),'--family',args.family,
   '--output',str(native_phase),'--source-manifest-sha256',args.source_manifest_sha256]
  result['native_entry_requested']=True;result['native_executed']=None
  receipt=execute(common,supervisor,command,output/'processes/native-family',output,3600)
  result['processes']['native_family']=receipt
  need(common.complete_receipt(receipt,command),'complete native driver actual exit0 and dual EOF')
  native_driver=json.loads(common.read(native_phase/'report.json'))
  need(native_driver['status']=='PASS_EXACT2748_'+args.family.upper()+'_NATIVE_ONLY'
   and native_driver['native_executed'] is True and native_driver['native_cases']==plan['count']
   and native_driver['actual_native_children']==plan['count']
   and not native_driver['actual_Torch_executed'] and not native_driver['native_plus_pure_qualification'],
   'entire original native-only driver actually succeeded with its limited scope')
  result['native_executed']=True
  native_root=native_phase/(args.family+'-current2748-v1')
  original_path=native_root/plan['native_output']/'report.json'
  original=json.loads(common.read(original_path))
  original_files=json.loads(common.read(native_phase/'complete-native-evidence-files.json'))
  need(len(original_files)==native_driver['complete_native_evidence_files']
   and sum(row['bytes'] for row in original_files.values())==native_driver['complete_native_evidence_bytes'],
   'complete original captured evidence census')
  common.unchanged({row['path']:row for row in original_files.values()})
  pure_root=output/'pure-phase';pure_source=pure_root/'source';pure_source.mkdir(parents=True)
  controller,controller_proof=prepare.derive(pure_template,[
   ("Path('__NATIVE_ROOT__')","Path("+repr(str(native_root))+")")])
  write(pure_source/'replay.py',controller)
  common.save(pure_source/'controller-path-inverse.json',controller_proof)
  bootstrap,bootstrap_proof=prepare.derive(pure_bootstrap,[
   ("Path('__PURE_WORK_ROOT__')","Path("+repr(str(pure_root))+")"),
   ("Path('__BASIS_RESTORED__')","Path("+repr(str(args.basis_restored.resolve(strict=True)))+")"),
   ("Path('__NATIVE_ROOT__')","Path("+repr(str(native_root))+")"),
   ("Path('__ARCHIVE_INDEX__')","Path("+repr(str(repository/'reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json'))+")"),
   ("Path('__NATIVE_BINARY__')","Path("+repr(str(args.paired.resolve(strict=True)/'native-first/heptatorch'))+")")])
  write(pure_source/'bootstrap-pure.py',bootstrap)
  common.save(pure_source/'bootstrap-path-inverse.json',bootstrap_proof)
  pure_inputs={str(path):common.identity(path) for path in pure_source.iterdir()}
  pure_command=[sys.executable,'-I','-S','-B',str(pure_source/'bootstrap-pure.py')]
  result['raw_replay_entry_requested']=True
  pure_receipt=execute(common,supervisor,pure_command,output/'processes/pure-family',output,3600)
  result['processes']['pure_family']=pure_receipt
  need(common.complete_receipt(pure_receipt,pure_command),'complete independent raw replay actual exit0 and dual EOF')
  replay_path=pure_root/plan['pure_output']/'report.json'
  summary_path=pure_root/plan['pure_output']/'complete-readback.json'
  bootstrap_path=pure_root/'bootstrap-outcome.json'
  replay=json.loads(common.read(replay_path));summary=json.loads(common.read(summary_path))
  bootstrap_report=json.loads(common.read(bootstrap_path))
  need(replay['status']==plan['pure_status'] and not replay['native_executed']
   and not replay['actual_torch_executed'] and not replay['failures'],
   'pure report has no native or Torch execution and no failed normal case')
  for field in ('rows','sessions','failures','source','native','sources','actual_reference','original_transport_proof'):
   need(replay[field]==original[field],'entire actual native field independently reconstructed: '+field)
  need(summary['status']==plan['summary_status'] and summary['cases']==plan['count']
   and summary['source']==SOURCE and summary['native']==NATIVE
   and summary['all_original_owners_and_blocks_consumed'] and summary['complete_original_frame_EOF']
   and summary['all_original_normal_outcomes_identical'] and not summary['native_executed']
   and not summary['Torch_executed'] and summary['children_started']==0
   and not summary['original_evidence_modified'],'complete raw records, Owner blocks, numeric and lifetime replay')
  need(summary['frames']==native_driver['native_frames'] and summary['owners']==native_driver['native_owners']
   and summary['complete_logical_owner_bytes']==sum(s['owner_storage']['cumulative_raw_bytes'] for s in original['sessions']),
   'every native frame and logical Owner byte is included in pure replay')
  need(bootstrap_report['status']=='PASS_NEW2748_COMPLETE_NORMAL_RAW_REPLAY_WITHOUT_CHILDREN'
   and not bootstrap_report['permitted_native_processes'] and not bootstrap_report['audit_violations']
   and bootstrap_report['frozen_input_census_unchanged']
   and bootstrap_report['whole_original_file_count']==2293
   and bootstrap_report['whole_original_byte_count']==505889723
   and bootstrap_report['new_physical_data_roots_not_impersonating_old_roots']
   and bootstrap_report['new_source']==SOURCE and bootstrap_report['new_native']==NATIVE,
   'zero-child original-path guard and complete immutable original corpus')
  common.unchanged(inputs);common.unchanged(pure_inputs)
  common.unchanged({row['path']:row for row in original_files.values()})
  physical={}
  for path in sorted(output.rglob('*')):
   need(not path.is_symlink() and (path.is_file() or path.is_dir()),'ordinary complete family output tree')
   if path.is_file():physical[path.relative_to(output).as_posix()]=common.identity(path)
  common.save(output/'complete-native-and-pure-evidence-files.json',physical)
  common.unchanged({row['path']:row for row in physical.values()})
  result.update(status='PASS_EXACT2748_'+args.family.upper()+'_NATIVE_AND_COMPLETE_RAW_REPLAY',
   native_cases=plan['count'],native_frames=summary['frames'],native_owners=summary['owners'],
   complete_logical_owner_bytes=summary['complete_logical_owner_bytes'],
   actual_native_children=plan['count'],pure_children_started=0,complete_raw_replay_executed=True,
   native_plus_pure_qualification=True,whole_original_native_evidence_unchanged=True,
   actual_reference=str(args.actual.resolve(strict=True)),entire_source_inputs=inputs,
   native_driver_report=common.identity(native_phase/'report.json'),
   native_report=common.identity(original_path),pure_report=common.identity(replay_path),
   pure_readback=common.identity(summary_path),pure_bootstrap=common.identity(bootstrap_path),
   complete_evidence_manifest=common.identity(output/'complete-native-and-pure-evidence-files.json'),
   complete_evidence_files=len(physical),complete_evidence_bytes=sum(row['bytes'] for row in physical.values()))
 except BaseException as error:
  result.update(status='FAIL_EXACT2748_'+args.family.upper()+'_NATIVE_AND_COMPLETE_RAW_REPLAY',
   error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 common.save(output/'report.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','family','native_cases','native_frames','native_owners',
  'complete_logical_owner_bytes','native_plus_pure_qualification','error')},sort_keys=True),flush=True)
 return 0 if result['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
