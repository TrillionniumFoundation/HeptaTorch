#!/usr/bin/env python3
"""Restore and check the complete Scalar/bulk HIA candidate; launch no native tool."""
import argparse,base64,hashlib,io,json,os,resource,runpy,signal,tarfile,time,zlib
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def pairs(items):
 out={}
 for k,v in items:need(k not in out,'duplicate JSON key');out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def read(path,want=None):
 need(path.is_file()and not path.is_symlink(),'regular input')
 before=path.stat();raw=path.read_bytes();after=path.stat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'stable complete input')
 if want is not None:need(pin(raw)=={k:want[k]for k in ('bytes','sha256')},'whole fixed input')
 return raw
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--capsule',type=Path,default=Path(__file__).resolve().parent/'source-capsule');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);started=time.monotonic()
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 eraw=read(a.capsule/'ENVELOPE.json',dict(bytes=3229,sha256='5764f83d12af801208586647f54eb1605b9b63c4d56b44ac21d7031783f8606e'));e=parse(eraw)
 mraw=read(a.capsule/'MANIFEST.json',e['complete_manifest']);m=parse(mraw);parts=[];offset=0
 for i,row in enumerate(e['parts']):
  raw=read(a.capsule/row['name'],row);need(git(raw)==row['git_blob_sha'],'whole transport Git identity');p=parse(raw);b=base64.b64decode(p['data_base64'],validate=True)
  need(base64.b64encode(b).decode()==p['data_base64']and p['index']==i and p['offset']==offset and pin(b)==p['raw'],'whole ordered canonical part');parts.append(b);offset+=len(b)
 compressed=b''.join(parts);need(pin(compressed)==e['compressed'],'whole source gzip');d=zlib.decompressobj(31);decoded=d.decompress(compressed,e['decoded_tar']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==e['decoded_tar'],'one complete bounded gzip CRC/EOF');content={}
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as archive:
  for member in archive:
   need(member.isfile()and not member.sparse and member.name not in content,'unique ordinary member');b=archive.extractfile(member).read();need(len(b)==member.size,'whole member EOF');content[member.name]=b
 need(content.pop('MANIFEST.json')==mraw and set(content)=={r['member']for r in m['files']}and len(content)==e['unique_payloads']==102,'complete unique source population')
 need(len(m['files'])==e['logical_files']==112,'complete logical source population');written=[]
 for row in m['files']:
  rel=Path(row['logical']);need(not rel.is_absolute()and '..'not in rel.parts,'ordinary output path');b=content[row['member']];need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'entire original source body')
  p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(read(p)==b,'whole materialized body');written.append(dict(path=rel.as_posix(),**pin(b),git_blob_sha=git(b)))
 package=out/'package';profile=parse(read(package/'PROFILE.json',dict(bytes=28507,sha256='2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59')))
 need(len(profile['files'])==110 and profile['runtime_qualified']is False and profile['expected_native_sha256']is None,'source-only profile')
 for name,want in profile['files'].items():read(package/name,want)
 read(package/profile['builder']['path'],profile['builder'])
 ns=runpy.run_path(str(package/'source82/tools/current_runtime/build.py'));need(ns['LIMITS']==profile['original14_limits'],'all original limits')
 mf=package/profile['source_manifest'];manifest=parse(read(mf));_,units,summary=ns['check_sources'](manifest,mf.parent,ns['read_file'])
 need({k:summary[k]for k in ('functions','blocks','instructions','units_planned')}==profile['source_counts'],'complete original source gate')
 report=dict(schema='heptatorch.scalar-bulk.complete-source-restoration.v1',status='PASS_COMPLETE112_AND_ORIGINAL_SOURCE_GATE',files=written,source_summary=summary,all14_limits=ns['LIMITS'],elapsed_seconds=time.monotonic()-started,original_recorded_versions_not_assigned_to_new_files=True,native_executed=False,model_executed=False,qualification_transferred=False)
 (out/'RESTORATION_REPORT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(status=report['status'],files=len(written),source_counts=profile['source_counts'],seconds=report['elapsed_seconds'])));return 0
if __name__=='__main__':raise SystemExit(main())
