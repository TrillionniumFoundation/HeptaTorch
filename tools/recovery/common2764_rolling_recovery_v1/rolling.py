#!/usr/bin/env python3
"""Rolling recovery only: exact Library ZIPs, all PAX predicates, selected originals."""
from pathlib import Path
import argparse,ast,contextlib,hashlib,importlib.util,json,os,stat,types,zipfile
ROOT=Path(__file__).resolve().parent
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
lib=module(ROOT/'library_recovery.py','complete_official_Library_recovery')
reader=module(ROOT/'reader/read.py','fixed_common2764_original_reader')
need,save=lib.need,lib.save
transport,original_budget_inverse=reader.load_transport()
checkpoint=json.loads((ROOT/'observed-after-reset.json').read_bytes())
transfers=json.loads((ROOT/'private/part-transfers.json').read_bytes())['structuredContent']['transfers']
first=ROOT/'restored-PAX-audit/readback/full-v1'
need(lib.identity(first/'report.json')['sha256']=='3713fedd45b4253c02432b048c7df342d10006a72c4830da58aec1d1d1dc3760','whole original completed reader report recovered exactly')
first_final=json.loads((first/'final.json').read_bytes())
need(first_final['status']=='PASS_ALL_ORIGINAL_ZIP_BYTES_PARTS_CRC_AND_EVERY_PAX_MEMBER','actual original complete all-files reader success')
inputs=reader.inspect_inputs(ROOT/'metadata/official-artifacts.json',ROOT/'metadata/receipt.zip',ROOT/'parts',transport)
need(len(inputs['paths'])==len(transfers)==len(checkpoint['parts'])==8,'all eight exact immutable Library originals')
for expected,part,tx in zip(inputs['expected'],checkpoint['parts'],transfers):
 official=expected['official'];saved=part['original_Library']['results'][0]
 need(saved['status']=='succeeded' and saved['local_metadata_applied'] is True and part['artifact_id']==official['id'],'previous actual original Library write')
 need(tx['file_id']==saved['file_id'] and tx['library_file_id']==saved['library_file_id'] and tx['file_name']==saved['file_name'],'exact immutable original Library version, not latest search')
 need(part['original_ZIP']==dict(bytes=official['size_in_bytes'],sha256=official['digest'].removeprefix('sha256:')),'full original official identity')
need(sum(x['official']['size_in_bytes'] for x in inputs['expected'])==824697621,'complete original ZIP byte census')
original=inputs['original_manifest'];selected=set()
for name in ['report.json','source-inputs.json','plan.json','completed-processes.json','complete-boundary-source.json']:
 key='execution/'+name
 if key in original:selected.add(key)
for name in ['common2671-build','common2678-build','common2699-build','common2711-build','common2712-build','common2713-build','common2764-build']:
 for suffix in ['build.json','native/build.json']:selected.add('execution/'+name+'/'+suffix)
for name in ['cold-observation','layout-cold-observation','joint-cold-observation','complete2712-source-check','f64-native','f64-replay','f64-clone-native','f64-clone-replay','fresh-f64-reference','fresh-f64-clone-reference','fresh-reference8','fresh-reference300','probe8-native','probe8-pure','full300-native','full300-pure']:
 for suffix in ['report.json','complete-build-before.json','complete-build-after.json','observed-execution-lock.json','inputs.json']:
  key='execution/'+name+'/'+suffix
  if key in original:selected.add(key)
for path,row in original.items():
 if row['type']!='file':continue
 parts=path.split('/')
 if ((path.startswith('execution/processes/') and len(parts)==4) or (path.startswith('execution/clone-coexistence/processes/') and len(parts)==5)) and parts[-1] in ['process.json','runner.json','resource-report.json']:selected.add(path)
 if path.startswith('execution/clone-coexistence/') and len(parts)==3 and path.endswith('.json'):selected.add(path)
for population in ['typed-normal4','f32-probe8','f32-full300']:selected.add('execution/clone-coexistence/native-comparison/'+population+'/report.json')
wheel_name='execution/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl'
selected.add(wheel_name)
selected.add('execution/coordinator-producers/tests/common2712_f64_seed_reference_v3/cases.py')
selected={name:original[name] for name in sorted(selected)}
need(len(selected)==177 and all(x['type']=='file' for x in selected.values()),'complete explicitly fixed selected report and wheel census')
unique={(x['sha256'],x['mode']):x['bytes'] for x in selected.values()}
need(sum(unique.values())==256460994,'exact all selected content and mode byte budget')
class Null:
 def write(self,chunk):return len(chunk)
class Capture:
 def __init__(self,root):self.root=root;self.seen=set();self.records={}
 @contextlib.contextmanager
 def open(self,name):
  if name not in selected:yield Null();return
  row=selected[name];key=row['sha256']+'-'+format(row['mode'],'04o');p=self.root/key
  self.seen.add(name)
  if p.exists():
   z=lib.identity(p);need(all(z[k]==row[k] for k in ('bytes','sha256','mode')),'same existing selected original')
   yield Null()
  else:
   with p.open('xb') as out:yield out
   p.chmod(row['mode']);z=lib.identity(p);need(all(z[k]==row[k] for k in ('bytes','sha256','mode')),'exact whole selected original')
  self.records[name]=dict(original=dict(path=name,**row),content_file=str(p.relative_to(self.root.parent)))
LIFECYCLES=[]
OriginalParts=transport.ConcatenatedParts
class RollingParts(OriginalParts):
 def start(self):
  if self.position>=len(self.paths):return super().start()
  index=self.position;path=self.paths[index];row=self.expected[index]['official'];tx=transfers[index]
  need(not list((ROOT/'parts').glob('artifact-*.zip')),'at most one active whole large part')
  expected=dict(bytes=row['size_in_bytes'],sha256=row['digest'].removeprefix('sha256:'))
  self.current_lifecycle=lib.materialize(tx,path,expected,ROOT/'controls'/('part-'+str(index+1)))
  need(len(self.current_lifecycle['members'])==4,'all four recovered original member CRCs already consumed')
  self.current_identity=lib.identity(path)
  return super().start()
 def finish(self):
  index=self.position;path=self.paths[index];before=self.current_identity
  super().finish()
  after=lib.identity(path);need(before==after,'entire original Library part unchanged throughout its actual stream lifecycle')
  refs=[];denied=[]
  for proc in Path('/proc').iterdir():
   if not proc.name.isdigit():continue
   try:
    for fd in (proc/'fd').iterdir():
     try:
      z=fd.stat()
      if (z.st_dev,z.st_ino)==(before['device'],before['inode']):refs.append(str(fd))
     except FileNotFoundError:pass
   except FileNotFoundError:pass
   except PermissionError:denied.append(proc.name)
  need(not refs and not denied,'no active or inaccessible consumer before exact recovered-cache retirement')
  need(lib.identity(path)==before,'whole exact recovered object and attributes again before retirement')
  life=dict(index=index+1,artifact_id=self.expected[index]['official']['id'],before=before,after=after,complete_raw_part=self.verified[-1],exact_saved_Library=checkpoint['parts'][index]['original_Library'],original_independent_proof_Library=checkpoint['parts'][index]['complete_independent_read_proof_Library'],no_open_descriptors=True,all_four_member_CRCs_read=True,retirement_authorized_after_completed_original_Library_and_prior_full_PAX=True)
  save(ROOT/'controls'/('part-'+str(index+1))/'lifecycle-before-retirement.json',life)
  path.unlink();need(not path.exists(),'only exact completed recovered cache retired')
  life['retired']=True;life['resource_after']=lib.guard();LIFECYCLES.append(life)
  save(ROOT/'controls'/('part-'+str(index+1))/'lifecycle.json',life)
  print(json.dumps(dict(status='COMPLETE_ROLLING_LIBRARY_PART_AND_EXACT_RETIREMENT',part=index+1,artifact_id=life['artifact_id'],bytes=before['bytes'])),flush=True)
def derive_read_all():
 raw=(ROOT/'reader/original_transport.py').read_bytes();need(hashlib.sha256(raw).hexdigest()==reader.ORIGINAL_SHA,'whole original stream reader')
 node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=='read_all')
 original_function=b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
 edits=[
 (b"        before = [identity(p) for p in paths]\n        for actual, declared in zip(before, expected):\n            official = declared['official']\n            need(actual['bytes'] == official['size_in_bytes'] and actual['sha256'] == official['digest'].removeprefix('sha256:'),\n                 'complete original provider ZIP size and digest')",
  b"        need(not LIFECYCLES, 'fresh rolling recovery; every complete original ZIP is admitted at its own materialization start')"),
 (b'                                with source:',b'                                with source, CAPTURE.open(name) as selected_sink:'),
 (b'                                        digest.update(chunk)\n                                        size += len(chunk)',b'                                        digest.update(chunk)\n                                        selected_sink.write(chunk)\n                                        size += len(chunk)'),
 (b"        after = [identity(p) for p in paths]\n        need(before == after, 'all complete ZIP bytes/modes/incarnations unchanged before and after')",
  b"        need(len(LIFECYCLES) == len(paths) and all(x['retired'] for x in LIFECYCLES), 'every complete actual Library lifecycle closed')\n        before = [x['before'] for x in LIFECYCLES]\n        after = [x['after'] for x in LIFECYCLES]\n        need(before == after, 'every complete ZIP bytes/modes/incarnation unchanged during its actual materialized lifecycle')"),
 (b"schema='heptatorch.hosted-original76.four-ZIP-stream-readback.v1'",b"schema='heptatorch.common2764.rolling-Library-stream-recovery.v3'"),
 (b"status='PASS_COMPLETE_PROVIDER_ZIPS_ORDERED_PARTS_GZIP_AND_ALL_PAX_MEMBERS'",b"status='PASS_ALL_SAVED_LIBRARY_ZIPS_ORDERED_PARTS_GZIP_AND_ALL_PAX_MEMBERS_DURING_ROLLING_RECOVERY'"),
 (b'original_payload_files_extracted=False,',b'original_payload_files_extracted=True,'),
 (b'all_inputs_unchanged=True,',b'all_materialized_lifecycles_unchanged=True, historical_all_files_at_once_predicate_reexecuted=False,'),
 ]
 body=original_function
 for a,b in edits:need(body.count(a)==1 and b not in body,'one explicit rolling recovery/source-output change');body=body.replace(a,b)
 inverse=body
 for a,b in reversed(edits):need(inverse.count(b)==1,'exact explicit full rolling inverse');inverse=inverse.replace(b,a)
 need(inverse==original_function,'entire original read_all restored; retained all PAX/CRC/gzip/EOF and fixed-source predicates')
 return body,dict(original=dict(bytes=len(original_function),sha256=hashlib.sha256(original_function).hexdigest()),effective=dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest()),whole_function_inverse=True,old_full_reader_success_preserved_separately=True,historical_all_files_present_before_after_not_claimed_here=True,all_ZIP_PAX_complete_content_mode_link_CRC_EOF_predicates_unchanged=True,edits=[dict(before=a.decode(),after=b.decode()) for a,b in edits])
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--plan',action='store_true');ap.add_argument('--run',action='store_true');args=ap.parse_args();need(args.plan != args.run,'one explicit source-plan or recovery execution')
 body,proof=derive_read_all()
 plan=dict(schema='heptatorch.common2764.rolling-Library-recovery.plan.v3',selected=selected,selected_paths=len(selected),unique_files=len(unique),complete_selected_bytes=sum(unique.values()),maximum_large_part_bytes=max(x['official']['size_in_bytes'] for x in inputs['expected']),original_PAX_entries=len(original),source_inverse=proof,native_executed=False,Torch_executed=False)
 if args.plan:
  save(ROOT/'rolling-plan.json',plan);print(json.dumps(dict(status='PASS_SOURCE_ONLY_FULL_ROLLING_INVERSE_AND_EXACT_ORIGINAL_SELECTION',selected_paths=len(selected),selected_bytes=sum(unique.values()),parts=8)));return
 need(not (ROOT/'rolling-final.json').exists() and not LIFECYCLES,'fresh complete rolling run')
 before=lib.guard();required=sum(unique.values())+max(x['official']['size_in_bytes'] for x in inputs['expected'])+32*1024*1024
 need(before['output_bytes']+required<lib.CAP and before['disk_free']-required>=lib.FLOOR and before['MemAvailable']-required-256*1024*1024>=lib.FLOOR,'full rolling preflight keeps original output disk and memory limits')
 save(ROOT/'rolling-execution-plan.json',plan)
 cas=ROOT/'selected/cas';need(not cas.exists(),'fresh exact selected CAS');cas.mkdir()
 capture=Capture(cas)
 transport.__dict__.update(CAPTURE=capture,LIFECYCLES=LIFECYCLES,ConcatenatedParts=RollingParts)
 exec(compile(body,str(ROOT/'reader/original_transport.py')+':explicit-rolling-selection','exec',dont_inherit=True),transport.__dict__)
 pins=tuple(transport.identity(p) for p in [Path(__file__),ROOT/'library_recovery.py',ROOT/'reader/original_transport.py',ROOT/'reader/read.py',ROOT/'resource-plan.json',ROOT/'observed-after-reset.json',first/'report.json',first/'complete-readback-members.jsonl',ROOT/'metadata/official-artifacts.json',ROOT/'metadata/receipt.zip'])
 result=transport.read_all(inputs['paths'],inputs['expected'],inputs['metadata'],original,inputs['archive'],ROOT/'rolling-full-PAX',input_pins=pins)
 need(capture.seen==set(selected),'every selected original recovered completely')
 save(ROOT/'selected/selected-files.json',capture.records)
 wheel=ROOT/'selected'/capture.records[wheel_name]['content_file']
 actual=lib.identity(wheel);need(actual['bytes']==209530490 and actual['sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3','whole exact original official wheel recovered')
 with zipfile.ZipFile(wheel) as z:
  infos=z.infolist();need(len(infos)==13337 and sum(not x.is_dir() for x in infos)==12568 and sum(x.is_dir() for x in infos)==769,'entire original official wheel census')
  need(z.testzip() is None,'every whole recovered official wheel member CRC')
 final=dict(status='PASS_ROLLING_RECOVERY_ALL_EIGHT_LIBRARY_LIFECYCLES_ALL_PAX_AND_SELECTED_ORIGINALS',run_id=49987544063,head_sha=reader.HEAD,parts=len(LIFECYCLES),entries=result['entries'],files=result['files'],original_bytes=result['original_bytes'],archive=result['archive'],selected_paths=len(selected),selected_bytes=sum(unique.values()),wheel=dict(actual=actual,ZIP_members=13337,files=12568,directories=769,all_member_CRCS_read=True),whole_original_PAX_report_preserved=lib.identity(first/'report.json'),source_inverse=proof,lifecycles=LIFECYCLES,resource_before=before,resource_after=lib.guard(),historical_all_files_at_once_predicate_reexecuted=False,selected37_semantic_join_completed=False,native_executed=False,Torch_executed=False)
 save(ROOT/'rolling-final.json',final);print(json.dumps({k:final[k] for k in ['status','parts','entries','files','original_bytes','selected_paths','selected_bytes']}))
if __name__=='__main__':main()
