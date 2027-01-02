#!/usr/bin/env python3
"""Restore the fixed capsule to fresh physical entities; execute no source or model."""
import argparse, base64, hashlib, json, os, resource, signal, time, zipfile
from pathlib import Path, PurePosixPath
INDEX=(29022,'45a27a8dd8337731065fe7bab1f73a7ae5b718428abee48c4b892d9af06f19d2')
CENSUS=(289136,'4068388d2e3fc91b06936b0d44340b8036e475b3118604e5a3c6d6eabf9ae2c6')
ARCHIVE=(7660722,'162fa6fb571363cb7bff3063f499f8ab3f18c2972cea84db031611aae4940a17')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output')
 need(p.read_bytes()==b,'whole output readback')
def digest_file(p):
 size=p.stat().st_size;sha=hashlib.sha256();git=hashlib.sha1(b'blob '+str(size).encode()+b'\0');count=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):sha.update(b);git.update(b);count+=len(b)
 need(count==size,'whole file size');return dict(bytes=count,sha256=sha.hexdigest(),git_blob_sha=git.hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--index',type=Path,required=True);ap.add_argument('--parts',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expire(*unused):raise TimeoutError('original45 second restore alarm')
 signal.signal(signal.SIGALRM,expire);signal.setitimer(signal.ITIMER_REAL,45)
 raw=a.index.read_bytes();need((len(raw),hashlib.sha256(raw).hexdigest())==INDEX,'fixed complete index');idx=json.loads(raw)
 need(idx['schema']=='heptatorch.rankn-forward.complete-capsule-index.v1'and idx['files']==488 and idx['members']==298 and idx['unique_contents']==297 and len(idx['parts'])==59,'exact finite capsule')
 a.output.mkdir(parents=True,exist_ok=False);archive=a.output/'complete.zip';parts=[];offset=0
 with archive.open('xb')as target:
  for number,row in enumerate(idx['parts']):
   name='part-%03d.json'%number;need(row['name']==name,'exact part order');p=a.parts/name;need(p.is_file()and not p.is_symlink(),'regular exact transport input');before=physical(p);pr=p.read_bytes();need(pin(pr)==row['content']and physical(p)==before,'whole stable transport');item=json.loads(pr)
   need(item['schema']=='heptatorch.exact-byte-transport.v1'and item['index']==number and item['offset']==row['offset']==offset,'part index and offset')
   b=base64.b64decode(item['base64'],validate=True);need(pin(b)==row['decoded']==item['content'],'complete decoded part');need(target.write(b)==len(b),'whole archive reconstruction');offset+=len(b);parts.append(dict(path=str(p),content=row['content'],physical_decimal_strings=before))
 archive_pin=digest_file(archive);need((archive_pin['bytes'],archive_pin['sha256'])==ARCHIVE and archive_pin==idx['archive'],'whole fixed archive')
 original_root=a.output/'originals';original_root.mkdir();new=[]
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==298 and len(set(z.namelist()))==298,'complete unique archive members');cr=z.read('ORIGINALS_CENSUS.json');need((len(cr),hashlib.sha256(cr).hexdigest())==CENSUS and pin(cr)==idx['originals_census'],'whole fixed raw census')
  census=json.loads(cr);need(census['file_count']==len(census['files'])==488 and census['original_bytes']==114033451,'finite original population')
  expected={'ORIGINALS_CENSUS.json'}|{r['archive_member']for r in census['files']};need(set(z.namelist())==expected,'no extra or absent member')
  seen=set();total=0
  for row in census['files']:
   rel=PurePosixPath(row['relative']);need(not rel.is_absolute()and all(x not in('','.', '..')for x in rel.parts)and str(rel)not in seen,'safe unique output relative path');seen.add(str(rel));member='content/'+row['content']['sha256'];need(row['archive_member']==member,'content addressed original')
   p=original_root/str(rel);p.parent.mkdir(parents=True,exist_ok=True)
   with z.open(member)as source,p.open('xb')as target:
    count=0
    for b in iter(lambda:source.read(1048576),b''):count+=len(b);need(count<=row['content']['bytes'],'bounded member');need(target.write(b)==len(b),'whole restored write')
   need(count==row['content']['bytes'],'full member EOF');os.chmod(p,row['mode']);need(digest_file(p)==row['content'],'whole restored bytes')
   new.append(dict(relative=str(rel),content=row['content'],physical_decimal_strings=physical(p)));total+=count
  need(total==114033451 and set(x.relative_to(original_root).as_posix()for x in original_root.rglob('*')if x.is_file())==seen,'whole output population')
 for row in parts:need(physical(Path(row['path']))==row['physical_decimal_strings']and digest_file(Path(row['path']))==row['content'],'all input parts complete final re-read')
 for row in new:need(physical(original_root/row['relative'])==row['physical_decimal_strings']and digest_file(original_root/row['relative'])==row['content'],'all output whole final re-read')
 report={'schema':'heptatorch.rankn-forward.complete-new-physical-restoration.v1','status':'PASS_ALL488_ORIGINAL_BYTE_RESTORATIONS_ONLY','index':pin(raw),'archive':archive_pin,'census':pin(cr),'output':str(original_root),'files':new,'part_inputs':parts,'complete_all_archive_members_CRC_EOF':True,'historical_physical_identity_inherited':False,'source_native_Torch_or_model_execution':False,'source_application_qualification_inherited':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start,'limits':dict(CPU_seconds=30,alarm_seconds=45,AS_bytes=268435456),'configured_CPU':list(resource.getrlimit(resource.RLIMIT_CPU)),'configured_AS':list(resource.getrlimit(resource.RLIMIT_AS)),'nice':os.nice(0)}
 need(report['CPU_seconds']<=30 and report['wall_seconds']<=45,'original restore resource gate');put(a.report,enc(report));signal.setitimer(signal.ITIMER_REAL,0);print(json.dumps({k:v for k,v in report.items()if k not in('files','part_inputs')},sort_keys=True))
if __name__=='__main__':main()
