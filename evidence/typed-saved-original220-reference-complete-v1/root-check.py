#!/usr/bin/env python3
"""Independently read the original raw220 compact archive and full finite records."""
from pathlib import Path,PurePosixPath
from decimal import Decimal
import hashlib,json,os,stat,sys,tarfile,types,zipfile
R=Path('/tmp/heptatorch_runtime_raw220_compact_v1')
REST=R/'original-regular'
REPLAY=Path('/dev/shm/heptatorch_runtime_raw220_reader_replay_v1')
OUT=Path('/dev/shm/heptatorch_root_raw220_v537')
ROOT=REST/'runner-temp/typed-saved-original220-reference-ci'
READERS=REST/'workspace/tools/ci/typed_saved_original220_reference_v1/reader'
EXPECTED={'reader_support.py':(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191'),'reference_records.py':(25837,'8707e6cb9c044b822fe6457f3dc2425fca3162758deecb695d94ea2a3201223e'),'summarize_reference.py':(3318,'d37af82073a7f87f191bb3b04b6f0aebc9f16add422c94ec04edb96e2a606fa2')}
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def sig(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 with p.open('rb')as f:
  assert sig(os.fstat(f.fileno()))==sig(s);b=f.read();assert sig(os.fstat(f.fileno()))==sig(s)
 assert sig(p.lstat())==sig(s) and len(b)==s.st_size
 return b
def unique(pairs):
 d={}
 for k,v in pairs:assert k not in d;d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 zraw=read(R/'original.zip')
 assert pin(zraw)==dict(bytes=3079431,sha256='0b5fe4d717a2eeb6ccd23d2c7d67309d96ea496d5dffd4964f07c7d7069ecd68',git_blob_sha1='1e3374a3ff1cb93c004cc1dfeee36996a4939fbe')
 outer={}
 with zipfile.ZipFile(R/'original.zip')as z:
  assert len(z.infolist())==3 and set(z.namelist())=={'native-evidence.tar','manifest.json','SHA256SUMS'}
  assert sum(i.file_size for i in z.infolist())<32*1024*1024
  for i in z.infolist():
   assert not(i.flag_bits&1)and not i.is_dir()
   raw=z.read(i.filename);assert len(raw)==i.file_size and raw==read(R/'original-zip-members'/i.filename)
   outer[i.filename]=pin(raw)
 manifest_raw=read(R/'original-zip-members/manifest.json');manifest=parse(manifest_raw)
 tarpath=R/'original-zip-members/native-evidence.tar'
 assert manifest['archive']['size']==outer['native-evidence.tar']['bytes']==20623360
 assert manifest['archive']['sha256']==outer['native-evidence.tar']['sha256']=='a616b059c60fc4b9a986d833ca10c0ce46cf6e8aa199abf30abd302f27c2315b'
 assert not manifest['missing_inputs'] and manifest['qualification']=='transport-only'
 assert read(R/'original-zip-members/SHA256SUMS').decode()==manifest['archive']['sha256']+'  native-evidence.tar\n'+outer['manifest.json']['sha256']+'  manifest.json\n'
 regular={};symlinks=[];dirs=[];rows=manifest['members']
 assert len(rows)==124 and len({x['path']for x in rows})==124
 with tarfile.open(tarpath,'r:')as tar:
  members=tar.getmembers();assert [x.name for x in members]==[x['path']for x in rows]
  for member,row in zip(members,rows):
   rel=PurePosixPath(row['path']);assert not rel.is_absolute()and '..'not in rel.parts and str(rel)==row['path']
   assert member.mode==int(row['mode'],8)and member.uid==row['uid']and member.gid==row['gid']
   assert int(Decimal(member.pax_headers.get('mtime',str(member.mtime)))*1000000000)==row['mtime_ns']
   if row['kind']=='directory':assert member.isdir();dirs.append(row['path']);continue
   if row['kind']=='symlink':
    assert member.issym()and member.linkname==row['target']and hashlib.sha256(os.fsencode(member.linkname)).hexdigest()==row['target_sha256']
    symlinks.append(row);continue
   assert row['kind']=='file'and(member.isfile()or member.islnk())
   if member.islnk():assert member.linkname==row['hardlink_to']
   raw=tar.extractfile(member).read();p=REST/row['path'];probe=REST
   for part in rel.parts:probe=probe/part;assert not probe.is_symlink()
   assert len(raw)==row['size']and hashlib.sha256(raw).hexdigest()==row['sha256']and read(p)==raw
   assert stat.S_IMODE(p.lstat().st_mode)==int(row['mode'],8)
   regular[row['path']]=pin(raw)
 assert len(regular)==94 and sum(v['bytes']for v in regular.values())==20407159 and len(symlinks)==5 and len(dirs)==25
 reader_pins={}
 for filename,(size,sha)in EXPECTED.items():
  raw=read(READERS/filename);assert(len(raw),hashlib.sha256(raw).hexdigest())==(size,sha)
  reader_pins[filename]=pin(raw)
  if filename=='summarize_reference.py':continue
  name=filename[:-3];mod=types.ModuleType(name);mod.__file__=str(READERS/filename);sys.modules[name]=mod
  exec(compile(raw,mod.__file__,'exec',dont_inherit=True,optimize=0),mod.__dict__)
 validator=sys.modules['reference_records']
 plan_path=READERS.parent/'reference/fixed-inputs.json';plan_raw=read(plan_path);plan=parse(plan_raw)
 assert pin(plan_raw)['sha256']=='500decb9edfd9f0c4cfaee12d6066842b517bf3fc0aebb3dca82c791f9899e5d'
 raw=read(ROOT/'saved-reference/reference/observations.jsonl');lines=raw.splitlines(keepends=True)
 assert len(lines)==len(plan['cases'])==16 and b''.join(lines)==raw
 observations=[];counts=dict(cases=16,checkpoints=0,snapshots=0,fields=0,saved_events=0,public_accesses=0,relationship_pairs=0,relationship_fields=0,Version_exceptions=0)
 facts=[]
 for line,recipe in zip(lines,plan['cases']):
  row=parse(line);validator.validate_observation(row,recipe,plan['release_order'][recipe['case_id']])
  assert row['status']=='ok'and row['stage']=='complete'
  counts['checkpoints']+=len(row['timeline']);counts['snapshots']+=row['snapshots']
  counts['saved_events']+=len(row['saved_events']);counts['public_accesses']+=len(row['public_accesses'])
  counts['relationship_pairs']+=sum(len(t['relations'])for t in row['timeline'])
  errors=[e for e in row['saved_events']if e['action']=='after-mutation-check']
  assert len(errors)==2 and all(e['outcome']=='exception'and e['error']['type']=='RuntimeError'for e in errors)
  counts['Version_exceptions']+=len(errors)
  assert row['final_storage_expired']and not any(row['final_tensor_weak_liveness'].values())
  saved_only=[t for t in row['timeline']if not t['snapshots']and t['saved_owners']]
  assert saved_only and all(not t['storage_expired']for t in saved_only)
  assert all(a['identity']['python_id']==row['original_identity']['python_id']and a['identity']['tensor_impl']==row['original_identity']['tensor_impl']for a in row['public_accesses'])
  facts.append(dict(case_id=row['case_id'],dtype=row['dtype'],release_order=row['release_order'],whole_original_line=pin(line),saved_only_checkpoints=len(saved_only),original_Public_python_and_TensorImpl_identities_preserved=True,final_storage_expired=True,all_final_public_weak_expired=True,Version_errors=errors))
  observations.append(row)
 counts['fields']=17*counts['snapshots'];counts['relationship_fields']=4*counts['relationship_pairs']
 assert counts==dict(cases=16,checkpoints=304,snapshots=392,fields=6664,saved_events=128,public_accesses=80,relationship_pairs=160,relationship_fields=640,Version_exceptions=32)
 original_raw=read(ROOT/'reference-summary/report.json');original=parse(original_raw)
 replayed_raw=read(REPLAY/'summary/report.json');replayed=parse(replayed_raw)
 assert {k:v for k,v in original.items()if k!='complete_inputs'}=={k:v for k,v in replayed.items()if k!='complete_inputs'}
 old=original['complete_inputs'];new=replayed['complete_inputs'];assert set(old)==set(new)and len(old)==32
 for k in old:assert old[k]['bytes']==new[k]['bytes']and old[k]['sha256']==new[k]['sha256']
 rr_raw=read(REPLAY/'reader-result.json');rr=parse(rr_raw)
 assert rr['original_reference_proof']==original['complete_reference_proof']and rr['whole_observations']==pin(raw)
 assert rr['original_summary']==pin(original_raw)and rr['replayed_summary']==pin(replayed_raw)
 assert rr['original_reader_unchanged']and not rr['torch_executed']and not rr['native_executed']and not rr['native_comparison_success']
 stdout=read(REPLAY/'original-summary.stdout');emitted=[parse(v)for v in stdout.splitlines()]
 assert len(emitted)==17 and read(REPLAY/'original-summary.stderr')==b''
 for frame,line,row in zip(emitted,lines,observations):
  assert frame['case_id']==row['case_id']and frame['original_line_utf8'].encode()==line and frame['bytes']==len(line)and frame['sha256']==hashlib.sha256(line).hexdigest()
 report=dict(schema='heptatorch.raw220.complete-original-independent-root-read.v537',status='PASS_COMPLETE_ORIGINAL_COMPACT_AND_FINITE_RECORDS',original_zip=pin(zraw),outer_members=outer,original_manifest_members=124,complete_regular_bodies=regular,regular_bytes=20407159,directories=dirs,symlinks_metadata_only=symlinks,reader_sources=reader_pins,original_plan=pin(plan_raw),original_observations=pin(raw),original_summary=pin(original_raw),replayed_summary=pin(replayed_raw),original_agent_reader_result=pin(rr_raw),whole_original_input_bodies=32,whole_summary_equal_except_explicit_new_physical_metadata=True,all_original_replay_stdout_lines_exact=True,counts=counts,finite_actual_findings=facts,root_executed_original_validate_observation=True,root_reran_original_reader_main=False,root_native_or_Torch_executed=False,primary909608695_body_downloaded=False,private12567_installed_bodies_read=False,full_SavedVariable_qualification=False)
 OUT.mkdir(mode=0o700,exist_ok=False)
 out=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();p=OUT/'report.json'
 with p.open('xb')as f:f.write(out)
 assert read(p)==out
 print(json.dumps(dict(status=report['status'],report=pin(out),counts=counts,regular_files=94,regular_bytes=20407159),sort_keys=True))
if __name__=='__main__':main()

