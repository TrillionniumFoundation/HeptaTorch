"""Capture complete original members; deduplicate bytes, never observations."""
from pathlib import Path
import hashlib,io,json,lzma,os,stat,tarfile

ROOT=Path('/workspace/scratch/d5c0a953b5f8')
W=ROOT/'HeptaTorch-root-recovery-v1';I=W/'scan-view-integration-v1'
S=W/'public-lifecycle-build-v1';L=ROOT/'compatibility776_lifecycle_revalidation_v1'
OUT=S/'complete-evidence-v1';SCRATCH=Path('/run/heptatorch-complete-lifecycle-evidence-v1')

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def write(p,b):
 if not isinstance(b,bytes):b=encoded(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)]

def main():
 assert not OUT.exists()and not SCRATCH.exists()
 OUT.mkdir();SCRATCH.mkdir();blobroot=SCRATCH/'blobs';blobroot.mkdir()
 members=[];blobs={};names=set();disk_sources=[]
 def add(name,b,mode,source,original_physical=None):
  p=Path(name);assert not p.is_absolute()and '..'not in p.parts and name not in names
  names.add(name);q=pin(b);sha=q['sha256']
  if sha in blobs:assert (blobroot/sha).read_bytes()==b
  else:write(blobroot/sha,b);blobs[sha]=q
  members.append(dict(path=name,mode=mode,source=source,physical=original_physical,**q))
 archive_root=I/'public-make-actual-v1-archive'
 old_index_raw=(archive_root/'index.json').read_bytes();old_index=json.loads(old_index_raw)
 original_archive=archive_root/'complete-originals.tar.gz'
 assert pin(original_archive.read_bytes())==old_index['archive']
 expected={r['path']:r for r in old_index['members']};seen=set()
 with tarfile.open(original_archive,'r:gz')as t:
  for m in t:
   assert m.isfile()and m.name in expected and m.name not in seen
   row=expected[m.name];b=t.extractfile(m).read()
   assert pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode']
   add('public-make/'+m.name,b,m.mode,row['source'],row['physical']);seen.add(m.name)
 assert seen==set(expected)and len(seen)==498
 def capture(prefix,root):
  before=[]
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():
    identity=physical(p);b=p.read_bytes();assert physical(p)==identity
    add(prefix+'/'+p.relative_to(root).as_posix(),b,identity[-1],str(p),identity)
    before.append(str(p));disk_sources.append((p,identity,pin(b)))
  return before
 roots=[('original22',L/'native61ee-original22-v1'),
        ('reconstructed-f64-controls4',L/'native61ee-f64controls4-v3'),
        ('reconstructed-f64-controls-source',L/'f64-controls-reconstructed-v3'),
        ('diagnostic-native-first',Path('/run/heptatorch-lifecycle-recovery-v1/native-first')),
        ('diagnostic-prepared-source',I/'prepared-lifecycle-v1'),
        ('lifecycle-successor-source',I/'lifecycle-successor-source-v3')]
 populations={prefix:capture(prefix,root)for prefix,root in roots}
 extra={'public-stage-archive/index.json':archive_root/'index.json',
        'public-stage-archive/result.json':archive_root/'result.json',
        'capture.executed.py':Path(__file__),
        'run_once.py':L/'run_once.py',
        'public-source-git-receipt.json':S/'source-publication-v1/git-receipt.json'}
 for n in('run_native.py','cases.py','basis-shape-runner.py'):
  extra['frozen-original22-source/'+n]=ROOT/'compatibility776_scan_lifecycle_v1'/n
 for name,p in extra.items():
  identity=physical(p);b=p.read_bytes();assert physical(p)==identity
  add(name,b,identity[-1],str(p),identity);disk_sources.append((p,identity,pin(b)))
 report22=json.loads((L/'native61ee-original22-v1/receipt.json').read_bytes())
 report4=json.loads((L/'native61ee-f64controls4-v3/receipt.json').read_bytes())
 assert report22['passed']==report22['total']==22 and report22['status']=='PASS'
 assert report4['passed']==report4['total']==4 and report4['status']=='PASS'
 index=dict(schema='heptatorch.complete-lifecycle-content-custody.v1',
  member_count=len(members),original_bytes=sum(r['bytes']for r in members),
  distinct_contents=len(blobs),distinct_content_bytes=sum(r['bytes']for r in blobs.values()),
  members=sorted(members,key=lambda r:r['path']),contents=blobs,
  public_original_container=old_index['archive'],public_original_index=pin(old_index_raw),
  public_original_container_bytes_included=False,all_public_original_members_included=True,
  diagnostic_original22=report22,diagnostic_reconstructed_f64_controls4=report4,
  content_deduplication_only=True,observations_or_physical_identities_not_deduplicated=True,
  diagnostic_numerical_qualification_not_transferred_to_public_output=True,
  historical_missing_originals_restored=False,native_replayed_by_capture=False)
 index_raw=encoded(index);write(OUT/'custody-index.json',index_raw)
 finish(index,index_raw,blobs,blobroot,members,disk_sources,roots,populations)

def finish(index,index_raw,blobs,blobroot,members,disk_sources,roots,populations):
 archive=OUT/'complete-originals.tar.xz'
 with archive.open('xb')as output:
  with lzma.LZMAFile(output,'w',format=lzma.FORMAT_XZ,preset=6)as z:
   with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT)as t:
    for name,b in [('index.json',index_raw)]+[('blobs/'+s,(blobroot/s).read_bytes())for s in sorted(blobs)]:
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;t.addfile(info,io.BytesIO(b))
  output.flush();os.fsync(output.fileno())
 restored=SCRATCH/'roundtrip-blobs';restored.mkdir();seen=set();got_index=False
 with tarfile.open(archive,'r:xz')as t:
  for m in t:
   assert m.isfile()and m.mode==0o644
   b=t.extractfile(m).read()
   if m.name=='index.json':
    assert not got_index and b==index_raw;got_index=True;continue
   parts=Path(m.name).parts;assert len(parts)==2 and parts[0]=='blobs'
   sha=parts[1];assert sha in blobs and sha not in seen and pin(b)==blobs[sha]
   assert b==(blobroot/sha).read_bytes();write(restored/sha,b);seen.add(sha)
 assert got_index and seen==set(blobs)
 for row in members:
  b=(restored/row['sha256']).read_bytes()
  assert pin(b)=={k:row[k]for k in('bytes','sha256')}
  assert b==(blobroot/row['sha256']).read_bytes()
 for p,identity,want in disk_sources:
  assert physical(p)==identity and pin(p.read_bytes())==want
 for prefix,root in roots:
  assert sorted(str(p)for p in root.rglob('*')if p.is_file())==populations[prefix]
 with lzma.open(archive,'rb')as z:
  while z.read(1024*1024):pass
 report=dict(schema='heptatorch.complete-lifecycle-custody-readback.v1',status='PASS',
  archive=pin(archive.read_bytes()),index=pin(index_raw),member_count=index['member_count'],
  original_bytes=index['original_bytes'],distinct_contents=len(blobs),
  complete_member_decode_readback=True,complete_population_unchanged=True,
  original_modes_preserved_in_index=True,public_original_members=498,
  diagnostic_original22=22,diagnostic_reconstructed_f64_controls4=4,
  native_replayed_by_capture=False,historical_missing_originals_restored=False,
  diagnostic_numerical_qualification_not_transferred_to_public_output=True)
 write(OUT/'readback-report.json',report)
 print(json.dumps(report,sort_keys=True),flush=True)

if __name__=='__main__':main()
