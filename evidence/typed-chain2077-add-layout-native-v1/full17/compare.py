#!/usr/bin/env python3
"""Compare sealed native records with the actual baseline202 full reference rows.

No product or Torch process is started. Original execution status is not edited.
"""
import argparse,ast,base64,hashlib,io,itertools,json,math,resource,tarfile
from pathlib import Path,PurePosixPath

FIELDS=('shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last','dtype','element_width','is_view','base_is_none')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def record(raw):return {k:v for k,v in pin(raw).items()if k!='git_blob_sha1'}
def pure_function(source,name,scope):
 node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name==name)
 exec(compile(ast.Module(body=[node],type_ignores=[]),'original-pure-'+name,'exec'),scope)
 return scope[name],pin(ast.get_source_segment(source,node))

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--inputs',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CPU,(120,120))
 need(not args.output.exists(),'new comparison output')
 carrier=(args.inputs/'native44-complete.tar.xz.b64').read_bytes()
 need(pin(carrier)==dict(bytes=2463921,sha256='3412fcf9cf7eb304bc199202a633d384b222eeee636bfd0cf4d0690bff58692e',git_blob_sha1='bcb3316b46ea42d2f9e4b32bdd8d73e9e9eadbc7'),'entire original native44 carrier')
 compressed=base64.b64decode(carrier.strip(),validate=True)
 need(pin(compressed)==dict(bytes=1847940,sha256='643a210ca4e588f9788c9fc3f857487e5a9f87622c6a22bb4810f3b8f63da563',git_blob_sha1='adeaaeabd27f97ba65b22bc2569a98be785d3a23'),'entire original native44 archive')
 archive={};headers={}
 with tarfile.open(fileobj=io.BytesIO(compressed),mode='r:xz')as tar:
  for member in tar:
   path=PurePosixPath(member.name)
   need(member.isreg()and member.name not in archive and not path.is_absolute()and '..'not in path.parts,'all exact regular archive members')
   body=tar.extractfile(member).read();need(len(body)==member.size,'whole archive member')
   archive[member.name]=body;headers[member.name]=member.mode
 manifest_raw=archive['member-manifest.json'];manifest=json.loads(manifest_raw)
 need(pin(manifest_raw)==dict(bytes=958082,sha256='241806b9cef2a40451c2896ff96d44d170f4ce02b74ce6199340371a67f49614',git_blob_sha1='208c2ec601e119ee00c2e3d486a461ae22e0f402'),'original complete member manifest')
 need(set(archive)==set(manifest['members'])|{'member-manifest.json'}and len(manifest['members'])==1082,'complete original1082 population')
 for name,meta in manifest['members'].items():
  need(pin(archive[name])=={k:meta[k]for k in pin(archive[name])}and headers[name]==meta['mode'],('whole original member and mode',name))
  need(len(meta['physical'])==7 and all(type(x)is int for x in meta['physical']),'lossless original physical metadata; not new inode attribution')
 result=json.loads(archive['native44/result.json']);native_inputs=json.loads(archive['native44/inputs.json'])
 need(result['requested_children']==result['completed_children']==44 and result['failed_children']==0,'original44 actual result')
 need(result['elf']==native_inputs['elf']==pin(archive['native44/heptatorch'])and result['elf']['sha256']=='93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56','new 2077 actual ELF, no native execution here')
 source_manifest=json.loads(archive['original26/source-manifest.json'])
 need(len(source_manifest['files'])==25 and source_manifest['files']==native_inputs['source_pins'],'complete frozen26 source population')
 for name,wanted in source_manifest['files'].items():need(pin(archive['original26/'+name])==wanted,('original complete source',name))
 plan_raw=archive['original26/reference/fixed-inputs.json'];plan=json.loads(plan_raw)
 record_report_name=next(n for n in archive if n.endswith('record-verification/report.json'))
 record_report=json.loads(archive[record_report_name])
 need(record_report['status']=='PASS_COMPLETE_LOCAL_RECORD_REPLAY_AND_VISIBLE12_ONLY'and record_report['counts']['children']==record_report['counts']['complete_case_replays']==44,'original actual complete frame/Owner replay proof')
 need(record_report['counts']['frames']==736 and record_report['counts']['owners']==2554 and record_report['counts']['snapshots']==688,'original fixed complete record counts')

 reference_package_raw=(args.inputs/'complete-reference23.json').read_bytes();package=json.loads(reference_package_raw);reference_master=package['master'];rf=package['files']
 need(reference_master['run_id']==49457128471 and reference_master['head']=='14b2efc1df80a4c3ae3e012ac1c9a9d8173de3a2','exact later baseline202 reference execution, not first reference30 identity')
 need(set(rf)==set(reference_master['original_reference23_full_texts'])and len(rf)==23,'all actual23 reference files')
 for name,text in rf.items():need(pin(text)==reference_master['original_reference23_full_texts'][name],('whole reference member',name))
 observations_raw=rf['reference/observations.jsonl'].encode()
 need(observations_raw==(args.inputs/'observations-original30.jsonl').read_bytes(),'independently fetched full30 equals complete23 record set')
 need(rf['producer/fixed-inputs.json'].encode()==plan_raw,'entire original30 recipes byte-identical across actual executions')
 worker=json.loads(rf['reference/report.json']);observer=json.loads(rf['reference/observer-report.json']);custody=json.loads(rf['report.json'])
 need(worker==custody['reference']and worker['observations']==record(observations_raw)and worker['observer_report']==record(rf['reference/observer-report.json'].encode()),'complete worker and collector records')
 source_pins={name.removeprefix('producer/'):record(raw.encode())for name,raw in rf.items()if name.startswith('producer/')}
 need(worker['source_inventory']==custody['source_files']==source_pins,'actual five staged producers')
 need(worker['torch_version']=='2.15.0+cpu'and custody['wheel_members']==12567,'recorded fixed official Torch identity')
 need(rf['installation-before.json']==rf['installation-after.json'],'complete recorded before/after reports')
 private=Path(custody['private_prefix']);stages=('installation-before','private-interpreter','fixed30-view-chain218','installation-after')
 need([r['stage']for r in custody['processes']]==list(stages),'original four-process order')
 for stage in stages:
  receipt=json.loads(rf['processes/'+stage+'/runner.json'])
  need(receipt['started']is True and receipt['exit_code']==0 and receipt['timeout_seconds']==900 and receipt['stdout_EOF']is True and receipt['stderr_EOF']is True and receipt['forced_cleanup']is False,'clean original supervised reference stage')
  need(not receipt.get('timed_out')and not receipt.get('execution_error')and receipt['cleanup_errors']==[]and receipt['running_descendants_after_cleanup']==[],'original failure/cleanup conditions')
  need(str(private/'bin/python3.12')in receipt['argv']and receipt['argv'][0]=='/usr/bin/env','actual private interpreter argv')
  for channel in ('stdout','stderr'):
   raw=rf['processes/'+stage+'/runner.'+channel].encode();need(len(raw)==receipt[channel+'_bytes']and pin(raw)['sha256']==receipt[channel+'_sha256'],'entire original reference stream')
 before=json.loads(rf['installation-before.json'])
 for stage in ('installation-before','installation-after'):need(json.loads(rf['processes/'+stage+'/runner.stdout'])==before,'original before/after stdout matches full report')
 need(json.loads(rf['processes/fixed30-view-chain218/runner.stdout'])==dict(status=worker['status'],counts=worker['counts']),'whole original worker stdout')
 scope=dict(math=math,itertools=itertools,need=need,FIELDS=FIELDS)
 validate,validate_pin=pure_function(archive['original26/native/reference_records.py'].decode(),'validate_snapshot',scope)
 snapshot,snapshot_pin=pure_function(archive['original26/native/native_core.py'].decode(),'snapshot17',{})
 labels,labels_pin=pure_function(archive['original26/native/reference_records.py'].decode(),'checkpoint_labels',dict(need=need))
 refs={};row_ledger=[];total_snapshots=0
 lines=observations_raw.splitlines(keepends=True)
 need(len(lines)==len(observer['rows'])==len(plan['cases'])==30,'all30 lines and ledger')
 for raw,ledger,recipe in zip(lines,observer['rows'],plan['cases'],strict=True):
  value=json.loads(raw);need(raw.endswith(b'\n')and record(raw)=={k:ledger[k]for k in ('bytes','sha256')},'full original row ledger')
  need(value['recipe']==recipe and value['case_id']==ledger['case_id']==recipe['case_id']and value['status']==ledger['status'],'entire original recipe and outcome')
  need(value['case_id']not in refs,'unique actual row');refs[value['case_id']]=value;row_ledger.append(dict(case_id=value['case_id'],record=pin(raw),domain=recipe['domain'],status=value['status']))
  count=0
  for checkpoint in value['timeline']:
   for s in checkpoint['snapshots'].values():validate(s);count+=1
  need(count==ledger['snapshots']==value['snapshots']and len(value['timeline'])==ledger['checkpoints'],'complete actual checkpoint and snapshot census');total_snapshots+=count
 need(total_snapshots==observer['actual_counts']['snapshots']==worker['counts']['snapshots'],'all30 complete reference snapshot total')
 differences=[];case_proofs=[];fields=0;checkpoints=0;snapshots=0;pairs=0;domain=[];controls=[]
 for declared in result['cases']:
  case_id=declared['case_id'];case=declared['result'];kind=declared['kind']
  need(json.loads(archive['native44/'+case_id+'/case-report.json'])==case,'whole original case result equals original collective result')
  if kind!='supported':
   (domain if kind=='domain'else controls).append(case_id);continue
  ref=refs[case_id];need(ref['status']=='ok'and ref['domain']=='candidate-supported-finite','only actually successful supported reference cases compared')
  need([r['label']for r in ref['timeline']]==labels(ref['recipe']),'all original checkpoint labels')
  extra=[r for r in case['snapshots']if r['label']=='late-successful-backward-then-invalid-header']
  need(len(extra)==1 and case['native_controls']==[dict(label=extra[0]['label'],expected_status=7,whole_owner_unchanged=True)],'exact independently retained native-only rollback control')
  common=[r for r in case['snapshots']if r['label']!=extra[0]['label']]
  need([r['label']for r in common]==[r['label']for r in ref['timeline']],'all common checkpoints once in original order')
  physical={r['label']:r for r in case['physical_snapshots']};local_fields=local_snaps=local_pairs=0
  for got,want in zip(common,ref['timeline'],strict=True):
   label=got['label'];roles=physical[label]['roles'];selected={n:p for n,p in roles.items()if p['descriptor'][25]==1}
   if 'base'in selected and roles['base']['descriptor'][45]:
    node=roles['base']['descriptor'][48];g=next(p for p in roles.values()if p['node']==node)
    if g['descriptor'][25]==0:selected['bound_gradient']=g
   need({n:snapshot(p)for n,p in selected.items()}==got['snapshots'],'all actual17 rederived from original physical role records using unchanged function')
   need(set(got['snapshots'])==set(want['snapshots']),'identical public roles at common checkpoint')
   for role in got['snapshots']:
    a=got['snapshots'][role];b=want['snapshots'][role];validate(a);validate(b)
    for field in FIELDS:
     fields+=1;local_fields+=1
     if canonical(a[field])!=canonical(b[field]):differences.append(dict(case_id=case_id,label=label,role=role,field=field,native=a[field],reference=b[field]))
    snapshots+=1;local_snaps+=1
   expected_pairs={}
   for key,value in want['relations'].items():
    a,b=key.split('--');newkey='--'.join(sorted((a,b)))
    expected_pairs[newkey]=value if a<b else dict(value,left_version=value['right_version'],right_version=value['left_version'])
   actual_pairs={}
   for key,value in got['relations'].items():
    a,b=key.split('--');newkey='--'.join(sorted((a,b)))
    need(newkey not in actual_pairs and a!=b,'unique original native pair')
    need(value==dict(same_tensor=selected[a]['node']==selected[b]['node'],same_storage=selected[a]['storage']==selected[b]['storage'],left_version=got['snapshots'][a]['version'],right_version=got['snapshots'][b]['version']),'original native pair follows complete physical records')
    actual_pairs[newkey]=value if a<b else dict(value,left_version=value['right_version'],right_version=value['left_version'])
   need(set(actual_pairs)==set(expected_pairs),'all original pairwise roles, same directional representation')
   for key,value in expected_pairs.items():
    pairs+=1;local_pairs+=1
    if canonical(actual_pairs[key])!=canonical(value):differences.append(dict(case_id=case_id,label=label,pair=key,native=actual_pairs[key],reference=value))
   checkpoints+=1
  case_proofs.append(dict(case_id=case_id,common_checkpoints=len(common),snapshots=local_snaps,fields=local_fields,pairs=local_pairs,retained_extra_rollback=extra[0]['label'],reference_record=next(r['record']for r in row_ledger if r['case_id']==case_id),native_case_report=pin(archive['native44/'+case_id+'/case-report.json'])))
 need(len(case_proofs)==26 and len(domain)==4 and len(controls)==14,'unchanged26+4+14 domains')
 report=dict(schema='heptatorch.typed-chain2077-add-layout.original44-vs-baseline202.full17-readonly.v1',status='PASS_COMPLETE_FULL17_AND_ALIASES'if not differences else'COMPLETE_WITH_EXACT_DIFFERENCES',
  candidate_source=native_inputs['own_candidate_source'],actual_native_ELF=result['elf'],reference_run=dict(run_id=reference_master['run_id'],job_id=reference_master['job_id'],head=reference_master['head'],artifact_id=reference_master['artifact_id']),
  source_files=26,reference_files=23,all_reference_rows=30,all_reference_snapshots=total_snapshots,supported_cases_compared=26,domain_cases_not_claimed_as_native_success=domain,original_control_cases_preserved=controls,
  common_checkpoints=checkpoints,full17_snapshots=snapshots,full17_fields=fields,alias_pairs=pairs,differences=len(differences),case_proofs=case_proofs,all_reference_row_ledger=row_ledger,
  archive=pin(compressed),carrier=pin(carrier),archive_member_manifest=pin(manifest_raw),all_archive_members_whole_verified=1082,all_archive_original_bytes=sum(len(archive[n])for n in manifest['members']),reference23_package=pin(reference_package_raw),original_observations=pin(observations_raw),
  original_native_result=pin(archive['native44/result.json']),prior_record_replay=pin(archive[record_report_name]),pure_unchanged_functions=dict(snapshot17=snapshot_pin,validate_snapshot=validate_pin,checkpoint_labels=labels_pin),
  native_executed=False,Torch_executed=False,original_statuses_rewritten=False,physical_copies_are_new_identities=True,full_installed_body_custody_replayed=False,formal_admission=False,
  scope='New read-only full17 comparison against actual later baseline202 collection of the unchanged original30. Originalfirst30 large artifact remains separate. Original44 controls and raw outputs remain unchanged; historical installed12567 bodies are absent from compact artifact.')
 args.output.mkdir(parents=True)
 (args.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
 (args.output/'differences.json').write_text(json.dumps(differences,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps({k:v for k,v in report.items()if k not in ('case_proofs','all_reference_row_ledger','domain_cases_not_claimed_as_native_success','original_control_cases_preserved')},sort_keys=True))
 raise SystemExit(1 if differences else 0)

if __name__=='__main__':main()
