"""Retire only two exact, fully Library-backed old extraction caches after complete readback."""
import gzip,hashlib,io,json,os,shutil,stat,tarfile,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path('/workspace/scratch/c10d27f434b9/native-cache-retirement-v1')
CASES=[
 dict(name='rank-strided-sum2831-v1',archive='/tmp/heptatorch-native-cache2831-verification-v1/HeptaTorch_RankStridedSum2831_ColdPair_Originals_v1.zip',
      bytes=33323721,sha256='2ddd0924e363d8cc54aa1d80e5ec7996900697dcf44637d03e3296feaa3089cb',
      library_file_id='libfile_fde3_f-7caa038198848191a598f56d8f17197b_8da960a3c0b48191a74898256d846263',
      files=515,original_bytes=201740625),
 dict(name='strided-seed2822-v2',archive='/workspace/scratch/c10d27f434b9/recovery2822/HeptaTorch_StridedSeed2822_Cold_ExactRebuild_v2.zip',
      bytes=18996494,sha256='be1c4ca4df76513c438bf898c56283f1da38f25cdff61a077a903ff9ca4394c8',
      library_file_id='libfile_fde3_f-d8317d6ee9188191bc8a1ff3b48ace13_8da960a3c0b48191a74898256d846263',
      files=269,original_bytes=114910632)]
def need(v,m):
 if not v:raise AssertionError(m)
def ident(p):
 with p.open('rb')as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def physical(p):
 s=p.lstat();return {k:getattr(s,k)for k in ['st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns']}
def census(r):
 return {str(p.relative_to(r)):physical(p)for p in [r,*sorted(r.rglob('*'))]}
def save(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2,sort_keys=True);f.write('\n')
def verify(case):
 archive=Path(case['archive']);target=Path('/workspace/scratch/c10d27f434b9')/case['name']
 need(target.is_dir()and not target.is_symlink(),'exact old cache directory')
 source_physical=physical(archive);before=census(target)
 need(ident(archive)=={k:case[k]for k in ['bytes','sha256']},'whole already-backed archive')
 need(os.getxattr(archive,'user.library-file-id').decode()==case['library_file_id']
      and os.getxattr(archive,'user.library-file-version').decode()=='0','official Library xattrs')
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==len(set(z.namelist()))==3,'three complete distinct original archive members')
  member_pins={}
  for i in z.infolist():
   with z.open(i)as f:h=hashlib.file_digest(f,'sha256').hexdigest()
   member_pins[i.filename]=dict(bytes=i.file_size,sha256=h)
  tn=next(n for n in z.namelist()if n.endswith('.tar.gz'));mn=tn+'.manifest.jsonl.gz';vn=tn+'.verification.json'
  v=json.loads(z.read(vn));need(v['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and v['exclusions']==[],'complete original archive with no exclusions')
  need(v['root']==str(target)and v['files']==case['files']and v['original_bytes']==case['original_bytes'],'original cache identity and full census')
  need(member_pins[tn]=={k:v['archive'][k]for k in ['bytes','sha256']}
       and member_pins[mn]=={k:v['manifest'][k]for k in ['bytes','sha256']},'whole original tar and manifest')
  rows=[json.loads(s)for s in gzip.decompress(z.read(mn)).splitlines()]
  expected={x['path']:x for x in rows};need(len(expected)==len(rows)==v['entries'],'entire unique original manifest')
  need(set(before)==set(expected),'all and only the original backed-up cache members')
  seen={};files=total=0
  with z.open(tn)as raw,gzip.GzipFile(fileobj=raw)as gz:
   with tarfile.open(fileobj=gz,mode='r|')as tar:
    for item in tar:
     q=PurePosixPath(item.name);need(str(q)==item.name and not q.is_absolute()and '..'not in q.parts and item.name not in seen,'canonical complete original path')
     p=target.joinpath(*q.parts);row=dict(path=item.name,mode=item.mode)
     need(stat.S_IMODE(p.lstat().st_mode)==item.mode,'unchanged physical mode')
     if item.isdir():
      row['type']='directory';need(p.is_dir()and not p.is_symlink(),'original ordinary directory')
     elif item.isfile():
      row['type']='file';h=hashlib.sha256();size=0
      with tar.extractfile(item)as f:
       while block:=f.read(1<<20):size+=len(block);h.update(block)
      need(size==item.size,'whole archived byte extent')
      row.update(bytes=size,sha256=h.hexdigest());files+=1;total+=size
      need(p.is_file()and not p.is_symlink()and ident(p)==dict(bytes=size,sha256=row['sha256']),'every complete original file equals the Library archive')
     elif item.issym():
      row.update(type='symlink',target=item.linkname);need(p.is_symlink()and os.readlink(p)==item.linkname,'original link target')
     else:raise AssertionError('unsupported archived inode')
     need(row==expected.get(item.name),'whole original manifest entry')
     seen[item.name]=row
   while gz.read(1<<20):pass
   while raw.read(1<<20):pass
  need(seen==expected and files==case['files']and total==case['original_bytes'],'all original members read through gzip CRC and EOF')
 need(census(target)==before and physical(archive)==source_physical,'all physical originals unchanged during complete verification')
 need(ident(archive)=={k:case[k]for k in ['bytes','sha256']},'whole archive stable after all reads')
 return target,dict(status='PASS_COMPLETE_LIBRARY_AND_CACHE_BYTE_MODE_LINK_IDENTITY',
     target=str(target),library_file_id=case['library_file_id'],library_version=0,archive=str(archive),
     archive_identity=ident(archive),archive_physical=source_physical,member_pins=member_pins,
     full_original_verification=v,entries=seen,physical_originals=before,
     all_original_SHA_modes_links_ZIP_gzip_CRC_and_EOF=True,all_physical_inputs_unchanged=True,
     source_or_numeric_qualification_changed=False)
def main():
 ROOT.mkdir(parents=True,exist_ok=False)
 outcomes=[]
 for case in CASES:
  target,proof=verify(case)
  save(ROOT/(case['name']+'-before-retirement.json'),proof)
  need(census(target)==proof['physical_originals'],'last physical equality before authorized cache retirement')
  free_before=shutil.disk_usage(target.parent).free
  shutil.rmtree(target)
  need(not target.exists(),'only the verified extraction cache was retired')
  result=dict(status='RETIRED_ONLY_COMPLETE_LIBRARY_BACKED_EXTRACTION_CACHE',
      target=str(target),library_file_id=case['library_file_id'],retained_archive=case['archive'],
      files=case['files'],original_bytes=case['original_bytes'],
      disk_free_before=free_before,disk_free_after=shutil.disk_usage(target.parent).free,
      complete_archive_and_member_proof=case['name']+'-before-retirement.json',
      no_unbacked_originals_deleted=True,shared_reference_prefix_untouched=True,
      new_ci_inputs_untouched=True,new_numeric_execution=False)
  save(ROOT/(case['name']+'-retirement.json'),result);outcomes.append(result)
  print(json.dumps({k:result[k]for k in ['status','target','files','original_bytes','disk_free_after']}),flush=True)
 save(ROOT/'summary.json',dict(status='PASS_TWO_COMPLETE_LIBRARY_BACKED_CACHE_RETIREMENTS',retired=outcomes,
      recovered_original_bytes=sum(x['original_bytes']for x in outcomes)))
if __name__=='__main__':main()
