#!/usr/bin/env python3
"""Read the officially downloaded GitHub artifact and every original archived member."""
import gzip,hashlib,io,json,os,stat,tarfile,urllib.request,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def need(ok,why):
 if not ok:raise AssertionError(why)
def save(p,x):
 with p.open('x')as h:json.dump(x,h,indent=2,sort_keys=True);h.write('\n')
def main():
 q=json.loads((ROOT/'private-transfer.json').read_bytes());out=ROOT/q['file_name']
 h=hashlib.sha256();count=0
 with urllib.request.urlopen(q['download_url'],timeout=90)as remote,out.open('xb')as local:
  while b:=remote.read(1<<20):local.write(b);h.update(b);count+=len(b)
 need(count==q['expected_bytes']and h.hexdigest()==q['expected_sha256'],'whole official artifact ZIP bytes and GitHub digest')
 out.chmod(0o600)
 save(ROOT/'download-observation.json',dict(status='PASS_WHOLE_OFFICIAL_ARTIFACT_DOWNLOAD',file_id=q['file_id'],artifact_id=q['artifact_id'],run_id=q['run_id'],bytes=count,sha256=h.hexdigest(),path=str(out),download_url_published=False))
 selected=ROOT/'selected-originals';selected.mkdir()
 with zipfile.ZipFile(out)as z:
  members=z.infolist();need(len(members)==3 and len({x.filename for x in members})==3,'exact three original package members')
  identities={}
  for item in members:
   name=PurePosixPath(item.filename);need(not name.is_absolute()and '..'not in name.parts and str(name)==item.filename and not item.is_dir(),'canonical package members')
   with z.open(item)as f:identities[item.filename]=dict(bytes=item.file_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
  tname=next(n for n in identities if n.endswith('.tar.gz'));mname=tname+'.manifest.jsonl.gz';vname=tname+'.verification.json'
  verification=json.loads(z.read(vname))
  need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and verification['files']==679 and verification['entries']==791 and verification['original_bytes']==372668942,'complete hosted original archive census')
  need(identities[tname]=={k:verification['archive'][k]for k in ('bytes','sha256')}
       and identities[mname]=={k:verification['manifest'][k]for k in ('bytes','sha256')},'entire original tar and manifest SHA')
  with gzip.GzipFile(fileobj=io.BytesIO(z.read(mname)))as f:expected_rows=[json.loads(x)for x in f.read().splitlines()]
  expected={r['path']:r for r in expected_rows};need(len(expected)==len(expected_rows)==791,'full unique original manifest')
  actual={};files=total=0
  choose={'execution/qualification.json','execution/build/report.json','execution/build/cold/build.json','execution/native4/qualification.json','execution/native4/actual/report.json','execution/reference/qualification.json','execution/reference/actual/report.json','plan/plan.json'}
  with z.open(tname)as raw,gzip.GzipFile(fileobj=raw)as gz:
   with tarfile.open(fileobj=gz,mode='r|')as t:
    for item in t:
     name=PurePosixPath(item.name);need(str(name)==item.name and not name.is_absolute()and '..'not in name.parts and item.name not in actual,'canonical unique original tar member')
     row=dict(path=item.name,mode=item.mode)
     if item.isdir():row['type']='directory'
     elif item.issym():row.update(type='symlink',target=item.linkname)
     elif item.isfile():
      row['type']='file';stream=t.extractfile(item);digest=hashlib.sha256();size=0;capture=bytearray()if item.name in choose else None
      while b:=stream.read(1<<20):
       digest.update(b);size+=len(b)
       if capture is not None:capture.extend(b)
      need(size==item.size,'full original member EOF')
      row.update(bytes=size,sha256=digest.hexdigest());files+=1;total+=size
      if capture is not None:
       p=selected/item.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(capture);p.chmod(item.mode)
     else:raise AssertionError('unexpected archived special inode')
     need(row==expected.get(item.name),'entire original path/bytes/SHA/mode/link '+item.name);actual[item.name]=row
   while gz.read(1<<20):pass
   while raw.read(1<<20):pass
  need(set(actual)==set(expected)and files==679 and total==372668942,'every full archived original accounted')
  for n in (mname,vname):(ROOT/n).write_bytes(z.read(n))
 need(selected.joinpath('execution/qualification.json').is_file(),'actual final complete CI qualification retained')
 qual=json.loads((selected/'execution/qualification.json').read_bytes())
 need(qual['status']=='PASS_PUBLIC_ACTUAL2895_COLD_FRESH_REFERENCE_AND_COMPLETE_HOLE4'and qual['objects']==55 and qual['native_build_processes']==56
      and qual['cases']==4 and qual['backward_calls']==12 and qual['frames']==172 and qual['owner_observations']==644 and qual['unique_owner_files']==155,'whole archived actual qualified result')
 with out.open('rb')as f:need(hashlib.file_digest(f,'sha256').hexdigest()==q['expected_sha256'],'whole ZIP unchanged after complete native original readback')
 proof=dict(schema='heptatorch.actual2895.hosted50103606457.complete-artifact-readback.v1',status='PASS_COMPLETE_OFFICIAL_ZIP_AND_ALL679_ORIGINAL_FILES',
  artifact_id=q['artifact_id'],run_id=q['run_id'],head_sha='d5659063083b8c7723022f9d155b07adc2a75213',bytes=count,sha256=h.hexdigest(),zip=str(out),
  complete_ZIP_members=identities,entries=len(actual),files=files,original_bytes=total,all_manifest_paths_bytes_SHA_modes_links=True,full_ZIP_and_GZIP_CRC_EOF=True,
  entire_archive_unchanged=True,qualified_source_sha256=qual['source_sha256'],qualified_native_sha256=qual['native_sha256'],actual_hosted_cases=4,
  actual_hosted_frames=172,actual_hosted_Owners=644,actual_hosted_unique_Owners=155,reading_archive_starts_new_native_processes=False,
  whole_private17467_environment_claimed=False,full_PyTorch_rewrite_claimed=False)
 save(ROOT/'complete-artifact-readback.json',proof)
 print(json.dumps({k:proof[k]for k in ('status','files','entries','original_bytes','bytes','sha256','actual_hosted_cases')},sort_keys=True),flush=True)
if __name__=='__main__':main()
