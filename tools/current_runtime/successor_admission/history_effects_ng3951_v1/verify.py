from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,lzma,tarfile
R=Path(__file__).resolve().parent;p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--basis',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(b,row):assert pin(b)=={k:row[k]for k in('bytes','sha256')}
c=json.loads((R/'container.json').read_text());archive=a.output/'complete-originals.tar.xz';h=hashlib.sha256();n=0
with archive.open('wb')as f:
 for row in c['parts']:
  b=(R/row['path']).read_bytes();check(b,row['encoded']);raw=base64.b64decode(b,validate=True);check(raw,row['decoded']);f.write(raw);h.update(raw);n+=len(raw)
assert c['archive']==dict(bytes=n,sha256=h.hexdigest());z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
with archive.open('rb')as f:
 for b in iter(lambda:f.read(65536),b''):
  assert not z.eof;z.decompress(b);assert not z.unused_data
assert z.eof and z.check==lzma.CHECK_CRC64
seen=set();index=None;by_hash={}
with tarfile.open(archive,'r|xz')as t:
 for m in t:
  assert m.isfile();b=t.extractfile(m).read()
  if m.name=='index.json':
   assert index is None;check(b,c['index']);index=json.loads(b);assert len(index['members'])==c['members'];(a.output/'original-member-index.json').write_bytes(b)
   for row in index['members']:
    name=PurePosixPath(row['path']);assert not name.is_absolute()and'..'not in name.parts;by_hash.setdefault(row['sha256'],[]).append(row)
  else:
   digest=m.name.removeprefix('objects/');assert index is not None and digest in by_hash and digest not in seen
   for row in by_hash[digest]:
    check(b,row);p=a.output/'restored'/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(row['mode'])
   seen.add(digest)
assert seen==set(by_hash)and len(seen)==c['unique_objects']
dep=json.loads((R/'dependency-lock.json').read_text());assert dep['members']==34 and len(dep['native_source_members'])==34
for name,row in dep['native_source_members'].items():
 p=a.basis/name;check(p.read_bytes(),row);assert p.stat().st_mode&511==row['mode']
report=dict(status='PASS_ALL_ORIGINAL_MEMBERS_AND_DEPENDENCY_BYTES',members=c['members'],unique_objects=len(seen),logical_bytes=c['logical_bytes'],dependency_members=34,container=c['archive'],xz_crc64_single_eof=True,native_executed=False,source33_admitted=False);(a.output/'verification-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True)
