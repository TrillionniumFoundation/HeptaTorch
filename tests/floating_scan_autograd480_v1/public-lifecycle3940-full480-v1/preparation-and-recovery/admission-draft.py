"""Current integration31 physical admission; no historical c0 qualification is transferred."""
from pathlib import Path
from types import SimpleNamespace
import gzip,hashlib,io,json,os,stat,sys,tarfile
SCOPE='PRIMARY_PUBLIC_LIFECYCLE3940_CURRENT_PAIRED_IMAGE'
def durable(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644)
def preserve_inputs(R):
 records=[];blobs={}
 for path,row in sorted(R.INPUTS.items()):
  raw=R.recorded_input(path,row);record=dict(path=path,**row);records.append(record);blobs.setdefault(row['sha256'],path)
 manifest=R.encode(dict(schema='public61ee.current-physical-input-custody.v1',scope=SCOPE,files=records,physical_qualification_transferred=False))
 directory=R.OUTPUT/'input-custody';directory.mkdir();durable(directory/'manifest.json',manifest);archive=directory/'complete-inputs.tar.gz'
 with archive.open('xb')as stream:
  with gzip.GzipFile(fileobj=stream,mode='wb',compresslevel=1,mtime=0,filename='')as zipped:
   with tarfile.open(fileobj=zipped,mode='w|')as tar:
    def member(name,raw):
     t=tarfile.TarInfo(name);t.size=len(raw);t.mode=0o644;t.mtime=0;tar.addfile(t,io.BytesIO(raw))
    member('manifest.json',manifest)
    for digest,path in sorted(blobs.items()):member('blobs/'+digest,R.recorded_input(path,R.INPUTS[path]))
  stream.flush();os.fsync(stream.fileno())
 seen=set()
 with gzip.open(archive,'rb')as gz:
  with tarfile.open(fileobj=gz,mode='r|')as tar:
   for t in tar:
    R.need(t.isfile()and t.name not in seen,'whole unique input-custody member');seen.add(t.name);raw=tar.extractfile(t).read()
    if t.name=='manifest.json':R.need(raw==manifest,'whole input manifest');continue
    digest=t.name[6:];R.need(t.name.startswith('blobs/')and digest in blobs and raw==R.recorded_input(blobs[digest],R.INPUTS[blobs[digest]]),'every entire preserved input')
  while gz.read(1048576):pass
 R.need(seen=={'manifest.json'}|{'blobs/'+d for d in blobs},'complete input-custody census')
 report=dict(status='PASS_ALL_CURRENT_INPUT_BYTES_DURABLE_BEFORE_NATIVE',files=len(records),unique_blobs=len(blobs),logical_bytes=sum(r['bytes']for r in records),manifest=R.pin(manifest),archive=R.pin(archive.read_bytes()),all_member_bytes_reread=True,scope=SCOPE,native_executed=False,Torch_executed=False,physical_qualification_transferred=False)
 durable(directory/'report.json',R.encode(report));return report
def admit(namespace):
 R=SimpleNamespace(**namespace);here=Path(__file__).resolve().parent;binding=json.loads(R.read(here/'binding.json'));need=R.need
 need(binding['root']==str(R.ROOT)and binding['scope']==SCOPE and binding['current_pair_root']==str(R.CURRENT_PAIR_ROOT),'exact current successor binding')
 lock=json.loads(R.read(here/'source-lock.json'))
 for row in lock['files']:R.read(here/row['path'],row)
 gate=R.module('public61ee_closed_source_gate',here/'source_check.py').check(here)
 reference=R.read(Path(binding['reference']),binding['reference_pin']);need(binding['reference_pin']==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')and len(json.loads(reference)['rows'])==480,'whole unchanged original480 reference')
 A=R.CURRENT_PAIR_ROOT;raw={name:R.read(A/name,p)for name,p in binding['reports'].items()};d={name:json.loads(b)for name,b in raw.items()}
 entry=d['report.json'];pair=d['paired-readback.json'];source=d['source/source-report.json'];first=d['native-first/report.json'];second=d['native-second/report.json'];request=d['request.json']
 need(entry['status']=='PASS_SOURCE_AND_NATIVE_COLD_PAIR_ONLY'and pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR','actual complete current public cold pair')
 need(entry['native']==pair['native']==first['native']==second['native']==R.IMAGE and entry['source']==pair['source']==first['source']==second['source']==source['source']==R.PROJECTED and entry['full_source']==pair['full_source']==first['full_source']==second['full_source']==source['full_source']==R.SOURCE,'all exact current source/image joins')
 need(entry['source_report']==R.PROOF and entry['paired_report']==R.PAIR and entry['binary']==str(A/'native-first/heptatorch'),'actual report joins and actual executable path')
 need(entry['original_limits']==pair['limits']==source['limits']==first['limits']==second['limits']==R.LIMITS and len(R.LIMITS)==14,'all original fourteen limits')
 need(entry['units_per_build']==pair['units_per_build']==source['current_unit_count']==source['original_unit_count']==31 and entry['tool_processes']==pair['tool_processes']==64 and entry['compared_native_products']==pair['compared_native_products']==len(pair['products'])==34,'complete current31/34/64 census')
 need(pair['complete_link_requests_reconstructed']==2 and not pair['native_or_Torch_executed_by_reader']and not pair['old_physical_qualification_transferred']and not pair['public_entry_qualified']and not pair['full_pytorch_rewrite_complete'],'explicit current paired-only scope')
 need(entry['all_inputs_unchanged']and not entry['numeric_tests_executed']and not entry['old_physical_qualification_transferred']and not entry['default_runtime_promoted']and not entry['full_pytorch_rewrite_complete'],'complete actual public entry scope')
 need(source['schema']=='heptatorch.scan3940.integration-source.v1'and source['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'and source['full_functions']==3940 and source['projected_functions']==3736 and source['external_calls']==32194<=32768,'explicit complete successor source population and capacity')
 need(len(source['changed_functions'])==len(set(source['changed_functions']))==19 and len(source['new_functions'])==len(set(source['new_functions']))==16 and source['original_functions_removed']==[]and source['complete_source_inverses']and source['all_unchanged_bodies_preserved'],'whole19 replacements/16 helpers and all other bodies preserved')
 need(source['previous_source']==dict(bytes=11713841,sha256='c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72')and source['full_previous']==dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5'),'whole c0 source ancestry without physical qualification transfer')
 need(not source['native_executed']and not source['numerical_qualification']and not source['old_physical_qualification_transferred'],'actual source-only boundary')
 parser=source['parser_derivation'];need(parser['whole_source_inverse']and parser['all_parser_function_bodies_unchanged']and parser['original_limits_unchanged'],'complete original parser functions and limits')
 need(source['source_admission']==first['source_admission']==second['source_admission']and source['source_admission']['complete_core_bodies_matched']==3736,'all current module bodies actually admitted')
 repo=Path(request['repository']);profile=R.read(repo/'tools/current_runtime/scan_view_integration_v1/profile.json',binding['profile']);need(entry['profile']==request['profile']==R.pin(profile),'exact published profile')
 profile=json.loads(profile);need(profile['native']==R.IMAGE and profile['projected_source']==R.PROJECTED and profile['full_source']==R.SOURCE,'whole published profile source identities')
 for row in profile['files']:R.read(repo/row['path'],row)
 need(request['inputs']==entry['inputs']and request['original_native_phase_timeout_seconds']==1200 and request['outer_native_cleanup_budget_seconds']==60 and request['per_tool_timeout_seconds']==120,'original native deadline with separate cleanup allowance')
 names=['source','native-first','native-second','pair-readback'];need([r['name']for r in entry['phases']]==names,'all actual public phases')
 for phase in entry['phases']:
  name=phase['name'];t=phase['receipt'];need(t['started']and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 and 0<=t['elapsed_seconds']<=1200 and t['timeout_seconds']==(1260 if name.startswith('native-')else 1200),'whole actual phase terminal and original work budget')
  need(not t['forced_cleanup']and not t['cleanup_errors']and not t['running_descendants_after_cleanup']and not t['terminated_process_groups'],'natural completed public phase')
  c=A/(name+'-control');terminal=R.read(c/'terminal.json');need(json.loads(terminal)==t and R.read(c/'runner.json')==terminal,'full actual phase receipt')
  for stream in('stdout','stderr'):R.read(c/('runner.'+stream),dict(bytes=t[stream+'_bytes'],sha256=t[stream+'_sha256']))
  R.read(c/'request.json')
 for build in(first,second):
  need(build['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and build['units']==31 and build['tool_processes']==len(build['processes'])==32 and build['all_inputs_unchanged']and not build['object_reuse']and not build['old_physical_qualification_transferred']and not build['numerical_qualification'],'all tools cold and actual scope')
  need(build['phase_timeout_seconds']==1200 and build['per_tool_timeout_seconds']==120 and 0<=build['elapsed_seconds']<=1200 and build['external_calls']==32194,'unchanged native phase and module capacity')
  need(build['stack']['required_stack_bytes']<=R.LIMITS['stack_bytes']and build['stack']['maximum_path_bytes']<=R.LIMITS['stack_path_bytes']and build['stack']['reserved_helper_and_startup_bytes']==4096,'original actual stack bounds')
  for p in build['processes']:need(p['exit_code']==0 and not p['timed_out']and p['stdout_eof']and p['stderr_eof']and p['process_stopped']and p['stderr']['bytes']==0 and 0<=p['elapsed_seconds']<=120,'all64 complete actual tool terminals')
 for report in(entry,pair,source,first,second):
  for path,want in report['inputs'].items():
   need(Path(path).is_absolute(),'absolute original input');R.recorded_input(path,want)
   if 'physical'in want:need(R.INPUTS[str(Path(path).resolve())]['identity']==want['physical'],'complete actual current physical identity')
 R.read(A/'source/full-aggregate.hepta',R.SOURCE);R.read(A/'source/runtime.hepta',R.PROJECTED)
 R.read(A/'source/sources/prepare.executed.py',dict(bytes=23994,sha256='811b3d871dc78b969cf0717b1f4b3712fb3ee943e7de0b103a8ab3e48fd4e857'))
 independent=R.module('public61ee_unchanged_current_pair_reader',here/'current-pair-reader.py');target=R.OUTPUT/'original/current-pair-independent.json';argv=R.sys.argv
 try:
  R.sys.argv=[str(here/'current-pair-reader.py'),'--first',str(A/'native-first'),'--second',str(A/'native-second'),'--output',str(target)];independent.main()
 finally:R.sys.argv=argv
 need(R.read(target,R.PAIR)==raw['paired-readback.json'],'whole independent current pair report identical')
 image=R.read(A/'native-first/heptatorch',R.IMAGE);need(image[:4]==b'\x7fELF'and image[4:6]==b'\x02\x01'and R.os.uname().machine in('x86_64','amd64')and R.sys.byteorder=='little','actual complete native architecture')
 durable(R.OUTPUT/'original/controller-source-check.json',R.encode(gate));durable(R.OUTPUT/'original/public-entry.json',raw['report.json'])
 custody=preserve_inputs(R)
 report=dict(schema='scan3940.explicit-successor-current-physical-admission.v1',status='PASS_CURRENT_SUCCESSOR_COMPLETE_PHYSICAL_ADMISSION',scope=SCOPE,source=R.SOURCE,projected=R.PROJECTED,native=R.IMAGE,paired=R.PAIR,source_proof=R.PROOF,first_build=R.BUILD,second_build=R.SECOND_BUILD,current_units=31,current_paired_products=34,shared_source_units_each_side_verified=31,current_actual_tools=64,complete_link_requests_reconstructed=2,original14_limits_unchanged=True,original480_observer_unchanged=True,original25_controls_unchanged=True,legacy_c0_seven_report_physical_admission_executed=False,explicit_successor_admission=True,old_physical_qualification_transferred=False,input_custody=custody,inputs=R.INPUTS,original_limits=R.LIMITS,deadline_seconds=1200,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False)
 durable(R.OUTPUT/'current-physical-admission.json',R.encode(report));return raw['native-first/report.json'],raw['source/source-report.json'],raw['paired-readback.json']
