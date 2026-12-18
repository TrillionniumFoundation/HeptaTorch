"""Independently read complete original native252 ZIP and every raw Owner payload."""
from pathlib import Path
import argparse,gzip,hashlib,importlib.util,json,os,re,stat,time,zipfile

ZIP={'bytes':56844079,'sha256':'3710c9df659b68556681036d97877c0dc877d23464ddc9a8c7215f400d799ba0'}
MANIFEST={'bytes':9297089,'sha256':'aaba036f059d2dc03846b33de5257a815acf0a4d8676c57aca70c8c881196113'}
ACTUAL={'bytes':113181763,'sha256':'fba31df2f2f3770b6e195734062144ca34bddec6dd8f4a3afbe290fcbd37691f'}
WRAPPER={'bytes':2468,'sha256':'3da62d57be79b35ef1c47e2e7bb974be5ee030d6f548838cca02032ded2cfcd4'}
BINDING={'bytes':4642651,'sha256':'f7085f04e423c03182bbbb6460b4cbddd1fdbc6f4d457774d6b9c72496570c8c'}
OWNER_PREFIX='run/full252/actual/owners/'

def pin_stream(stream):
 h=hashlib.sha256();size=0
 while True:
  b=stream.read(1<<20)
  if not b:return dict(bytes=size,sha256=h.hexdigest())
  h.update(b);size+=len(b)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return {k:getattr(s,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')}
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 parser.add_argument('--archive',type=Path,required=True)
 parser.add_argument('--helper',type=Path,required=True)
 parser.add_argument('--output',type=Path,required=True)
 a=parser.parse_args();assert not a.output.exists()
 source=Path(__file__).read_bytes();helper=a.helper.read_bytes()
 assert pin(helper)==dict(bytes=5194,sha256='f9be79bc7dd546b531ddd6ef266bb27c65e40f06a63f00e5648070799e656e8b')
 spec=importlib.util.spec_from_file_location('fixed_complete_archive_admission',a.helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 before=physical(a.archive);start=time.monotonic()
 with a.archive.open('rb') as stream:assert pin_stream(stream)==ZIP
 with zipfile.ZipFile(a.archive) as archive:manifest_raw=archive.read('complete-file-manifest.json')
 assert pin(manifest_raw)==MANIFEST
 manifest=json.loads(manifest_raw)
 assert manifest['native_job_id']=='1a288b57abd-774e-4fac'
 with a.archive.open('rb') as stream:whole=m.verify_zip_members(stream,manifest_raw,(13946,544,449843845))
 print(json.dumps(dict(stage='complete_original_ZIP_members',**whole)),flush=True)
 with zipfile.ZipFile(a.archive) as archive:
  wrapper_raw=archive.read('run/full252/report.json');assert pin(wrapper_raw)==WRAPPER
  wrapper=json.loads(wrapper_raw)
  assert wrapper['status']=='PASS_BOUND_FULL252_NATIVE_REFERENCE_GATE' and wrapper['complete252_qualified'] is True
  assert wrapper['cases']==252 and wrapper['whole_binding_equal'] is True and wrapper['report']==ACTUAL
  assert wrapper['native']==dict(bytes=11214848,sha256='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625')
  assert wrapper['terminal']['exit_code']==0 and wrapper['terminal']['timed_out'] is False and wrapper['terminal']['stderr']['bytes']==0
  assert wrapper['terminal']['stdout_EOF'] and wrapper['terminal']['stderr_EOF']
  binding_before=archive.read('run/full252/binding-before.json');binding_after=archive.read('run/full252/binding-after.json')
  assert binding_before==binding_after and pin(binding_before)==BINDING
  assert wrapper['binding_before']==wrapper['binding_after']==BINDING
  actual_row=manifest['files']['run/full252/actual/report.json'];assert {k:actual_row[k] for k in ('bytes','sha256')}==ACTUAL
  ledger=json.loads(archive.read('run/full252/actual/owner-snapshots.json'))
  assert isinstance(ledger,list) and len(ledger)==57708
  expected={}
  for row in ledger:
   key=row['sha256'];record={k:row[k] for k in ('bytes','sha256')}
   assert re.fullmatch('[0-9a-f]{64}',key) and type(row['bytes']) is int and row['bytes']>=0
   assert key not in expected or expected[key]==record
   expected[key]=record
  empty_rows=[row for row in ledger if row['bytes']==0]
  assert len(empty_rows)==252 and {row['case'] for row in empty_rows}==set(range(252))
  assert all(row['label']=='overlapping-leaf:before' and row['pointer']==0 and row['sha256']==hashlib.sha256(b'').hexdigest() for row in empty_rows)
  assert len(expected)==12315 and sum(row['bytes'] for row in ledger)==40163122944
  members={name[len(OWNER_PREFIX):-7]:name for name in archive.namelist() if name.startswith(OWNER_PREFIX) and name.endswith('.bin.gz')}
  assert set(members)==set(expected)
  assert all(re.fullmatch(re.escape(OWNER_PREFIX)+'[0-9a-f]{64}\\.bin\\.gz',name) for name in members.values())
  raw_bytes=0
  for index,key in enumerate(sorted(expected)):
   with archive.open(members[key]) as encoded,gzip.GzipFile(fileobj=encoded) as decoded:
    observed=pin_stream(decoded)
   assert observed==expected[key]
   raw_bytes+=observed['bytes']
   if (index+1)%2000==0:print(json.dumps(dict(stage='complete_original_Owner_payloads',files=index+1,raw_bytes=raw_bytes)),flush=True)
  assert raw_bytes==8607781536
 assert physical(a.archive)==before and a.helper.read_bytes()==helper and Path(__file__).read_bytes()==source
 result=dict(status='PASS_COMPLETE_NATIVE252_LIBRARY_OR_TRANSPORT_READBACK',archive=ZIP,manifest=MANIFEST,
  complete_members=whole,original_native_job_id='1a288b57abd-774e-4fac',original_population={'cases':252,'backwards':756,'frames':18396},
  full_original_wrapper=WRAPPER,full_actual_report=ACTUAL,complete_equal_before_after_binding=BINDING,
  owner_observations=len(ledger),initial_empty_owner_observations=len(empty_rows),unique_owner_files=len(expected),unique_raw_owner_bytes=raw_bytes,logical_owner_bytes=40163122944,
  every_original_ZIP_member_and_inner_Owner_gzip_CRC_EOF_SHA_verified=True,physical_archive_unchanged=before,
  source=pin(source),helper=pin(helper),current_cold_tree_included=True,all_historical_cold_ancestors_self_contained=False,
  fixed_Torch_environment_included=False,native_or_Torch_reexecuted=False,elapsed_seconds=time.monotonic()-start)
 with a.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
