#!/usr/bin/env python3
"""Restore the complete113 repaired source from the fixed complete original capture."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,sys,time,zipfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
CAPSULE=(103234,'d4a87324e098ea338a471752a357730a2cf23fe95691e6cea1738cdd68bc4dea')
INDEX=(558891,'49719e51a223f1c102f76b61e67614e172f34b1610251f3f22e59d61659107ca')
ARCHIVE=(43862532,'cf77c17ab9c777fb6c37bfdf15669a53a2db935ba45251f2cfbada6eecdb15b3')
PROFILE=(58666,'9603706bdc390c65eedd86234824a8e3c5d4784a23ec6c0f3e81d78336336ba5')
RUNTIME=(15789081,'d96409664eb10aab8fdc47b71dbd7b46865b8cebd7594d4fdfe8943af280ade4')
PREFIX='root/source-repair-v3/package/'
WATCH={}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def pair(row):return row['bytes'],row['sha256']
def physical(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(p.is_symlink()for p in(path,*path.parents)),'ordinary unique file')
 return tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
def read(path,expected):
 before=physical(path);raw=path.read_bytes();need(physical(path)==before and pair(pin(raw))==expected,'whole stable fixed input '+str(path));WATCH[str(path)]=(before,expected);return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as stream:need(stream.write(raw)==len(raw),'complete create-only restored file');stream.flush()
 need(path.read_bytes()==raw,'whole restored file readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated original interpreter flags')
 need(a.output.is_absolute()and not a.output.exists()and a.output.parent.is_dir()and not any(p.is_symlink()for p in(a.output,*a.output.parents)),'absent output with ordinary existing parent')
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError('original15-second source restoration bound')
 signal.signal(signal.SIGALRM,expired);signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 c=json.loads(read(HERE/'complete-delivery-v1/CAPSULE.json',CAPSULE));index=json.loads(read(HERE/'complete-delivery-v1/COMPLETE_CAPTURE_INDEX.json',INDEX))
 need(c['file_count']==index['file_count']==865 and c['decoded_bytes']==index['decoded_bytes']==250931853 and pair(c['archive'])==pair(index['archive'])==ARCHIVE and len(c['parts'])==224,'complete fixed capsule identities')
 chunks=[];offset=0
 for entry in c['parts']:
  name=entry['path'];need(PurePosixPath(name).name==name and name.endswith('.json'),'fixed flat carrier name')
  part=json.loads(read(HERE/'complete-delivery-v1'/name,pair(entry)))
  need(part['offset']==entry['offset']==offset and part['archive']==c['archive'],'whole ordered archive part binding')
  raw=base64.b64decode(part['base64'],validate=True);need(pin(raw)==part['decoded']==entry['decoded'],'whole decoded archive part');chunks.append(raw);offset+=len(raw)
 body=b''.join(chunks);del chunks
 need(offset==ARCHIVE[0]and pair(pin(body))==ARCHIVE,'whole archive reconstruction')
 selected=[r for r in index['files']if r['path'].startswith(PREFIX)];need(len(selected)==113,'complete repaired package member set')
 names={r['path']for r in index['files']};need(len(names)==len(index['files']),'no duplicate original members')
 a.output.mkdir();package=a.output/'package';package.mkdir();restored=[]
 with zipfile.ZipFile(io.BytesIO(body))as archive:
  need(len(archive.infolist())==len(names)and set(archive.namelist())==names,'all and only original ZIP entries')
  for entry in index['files']:
   raw=archive.read(entry['path']);need(pin(raw)=={k:entry[k]for k in('bytes','sha256','git_blob_sha')}and archive.getinfo(entry['path']).CRC==entry['zip_CRC32'],'complete original member CRC and hashes')
   if not entry['path'].startswith(PREFIX):continue
   name=entry['path'][len(PREFIX):];q=PurePosixPath(name)
   need(not q.is_absolute()and str(q)==name and '..'not in q.parts and '\\'not in name,'canonical restored member')
   write(package/name,raw);restored.append(dict(path=name,**pin(raw)))
 del body
 profile_raw=(package/'PROFILE.json').read_bytes();need(pair(pin(profile_raw))==PROFILE,'exact repaired PROFILE');profile=json.loads(profile_raw);roles=dict(profile['files'])
 for name in('builder','stack_inspector'):
  role=profile[name];need(role['path']not in roles,'distinct original helper role');roles[role['path']]=role
 need(len(roles)==112 and {p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}==set(roles)|{'PROFILE.json'},'all and only complete113 restored files')
 for name,expected in roles.items():need(pair(pin((package/name).read_bytes()))==pair(expected),'every restored PROFILE role')
 need(pair(pin((package/'source82/tools/current_runtime/source/runtime.hepta').read_bytes()))==RUNTIME,'full aggregate HIA runtime restored exactly')
 need(profile['source_counts']==dict(functions=4539,blocks=44722,instructions=210815,units_planned=64),'original repaired source population')
 for path,(identity,expected)in WATCH.items():
  q=Path(path);need(physical(q)==identity and pair(pin(q.read_bytes()))==expected and physical(q)==identity,'all original carrier files unchanged')
 elapsed,used=time.monotonic()-start,time.process_time()-cpu;need(elapsed<=15 and used<=10,'same original source-restoration bounds')
 report=dict(schema='heptatorch.lowprecision-unreachable-repair.portable113-restore.v1',status='PASS_COMPLETE865_CAPTURE_AND113_SOURCE_RESTORATION',archive=dict(bytes=ARCHIVE[0],sha256=ARCHIVE[1]),verified_archive_members=865,decoded_archive_bytes=250931853,restored_source_files=113,runtime=dict(bytes=RUNTIME[0],sha256=RUNTIME[1]),profile=dict(bytes=PROFILE[0],sha256=PROFILE[1]),all_input_files_unchanged=True,compiler_linker_VM_or_native_executed=False,original015_compiler_refusal_preserved=True,d964_linker_refusal_preserved=True,full_PyTorch=False,source_job11116='UNKNOWN',CPU_seconds=used,wall_seconds=elapsed,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),restored=restored)
 write(a.output/'REPORT.json',(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode());signal.alarm(0)
 print(json.dumps({k:report[k]for k in('status','verified_archive_members','restored_source_files','CPU_seconds','wall_seconds','maxrss_kib')},sort_keys=True),flush=True)
if __name__=='__main__':main()
