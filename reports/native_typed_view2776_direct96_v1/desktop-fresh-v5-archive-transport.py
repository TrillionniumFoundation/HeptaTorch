#!/usr/bin/env python3
"""Transport every new96 byte; reference only four independently preserved upstream members."""
import hashlib,json,lzma,os,stat,tarfile,zipfile
from pathlib import Path
ROOT=Path('/data/heptatorch-view2776-c10d')
FULL=ROOT/'checkpoints-desktop-v5-complete'
SOURCE=FULL/'HeptaTorch_TypedView2776_DesktopFresh96_CompleteNativeAndPureRaw_v5.zip'
OUT=ROOT/'checkpoints-desktop-v5-transport'
CHUNK=1<<20
def need(v,m):
 if not v:raise ValueError(m)
def sha_file(p):
 before=p.stat()
 with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 after=p.stat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'whole stable archive')
 return {'bytes':before.st_size,'sha256':sha}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(sha_file(SOURCE)=={'bytes':430651163,'sha256':'9da4800c05a663e4da68bcb6c7f5c58857e6a917c40692a3f5751532cbfdb548'},'whole original complete archive')
OUT.mkdir(exist_ok=False)
config=json.loads((ROOT/'fresh-directview96-v2/desktop-complete96-v5-config.json').read_bytes())
byid={r['id']:r for r in config['artifacts']}
specs=[
 (16999675490,'original-49777691222.part-003.bin',125829120,'e25a036746f36a7f5000a6cad54acbb95fc85711d822539a5172ec44015d5249'),
 (16999780419,'original-49777691222.part-005.bin',125829120,'bf10f714b1372fa8f16ce9877e19b2c693445814a7c5d7b16a5ec8827f0f63f9'),
 (16998044129,'original-49777691222.part-006.bin',125829120,'a6ce3246b68c69f1e7640e448c1e7cffa70856b97bf940bdc6090a67cc6a25bb'),
 (16999585935,'all-original-members.jsonl.gz',7725866,'b1c08525e9d6ad5d738b2395c147e5b9d3263dbc7ac50f61e91ed35a7433c2ae')]
excluded={}
with zipfile.ZipFile(SOURCE) as z:
 manifest_raw=z.read('archive-manifest.json');original=json.loads(manifest_raw)
 need(len(original['files'])==10672 and sum(r['bytes'] for r in original['files'].values())==1206508952,'complete original inventory')
 for identity,name,size,sha in specs:
  origin=byid[identity]
  key='execution/complete-environment/environment/official-extracted/'+origin['name']+'/'+name
  record=original['files'][key]
  need(record['bytes']==size and record['sha256']==sha,'exact duplicate upstream member identity')
  with z.open(key) as stream:need(hashlib.file_digest(stream,'sha256').hexdigest()==sha and stream.read()==b'','whole duplicate original member through ZIP CRC/EOF')
  cache=ROOT/'fresh-directview96-v2/official-artifacts'/(str(identity)+'.zip')
  need(sha_file(cache)=={'bytes':origin['bytes'],'sha256':origin['sha256']},'whole existing exact Library ZIP')
  with zipfile.ZipFile(cache) as official:
   info=official.getinfo(name)
   need(info.file_size==size and stat.S_IMODE(info.external_attr>>16)==record['mode'],'exact upstream member extent/mode')
   with official.open(info) as stream:need(hashlib.file_digest(stream,'sha256').hexdigest()==sha and stream.read()==b'','entire official member CRC/EOF')
  excluded[key]={'bytes':size,'sha256':sha,'mode':record['mode'],'library_file_id':origin['library_file_id'],'official_zip':{'bytes':origin['bytes'],'sha256':origin['sha256']},'member':name,'entire_original_and_official_member_bytes_independently_equal':True}
 included={k:v for k,v in original['files'].items() if k not in excluded}
 need(len(excluded)==4 and len(included)==10668,'only four exact upstream duplicates excluded')
 need(all(not any(piece in key for piece in ('/native96/','/native96-complete-pure/','/actual-reference96/')) for key in excluded),'no new numerical/reference/pure member excluded')
 new_manifest={'schema':'heptatorch.typed-view2776.complete96-transport.v5','status':'ALL_NEW_NUMERICAL_AND_PURE_RAW_BYTES_PRESERVED',
  'original_complete_zip':dict(path=str(SOURCE),**sha_file(SOURCE)),
  'original_files':10672,'original_file_bytes':1206508952,'entire_new_reference_native_and_pure_members_unchanged':True,
  'all_native_and_pure_aggregate_report_fields_and_case_files_retained':True,
  'complete_original_inventory_preserved_as':'complete-original-full-archive-manifest.json',
  'upstream_duplicate_members':excluded,'included_files':included,
  'source':config['source_sha256'],'native':config['native_sha256'],
  'cases':96,'frames':5232,'owners':7152,'complete_logical_owner_bytes':4999419648,
  'new_runtime_qualification_added_by_archiving':False,'full_pytorch_rewrite_complete':False}
 extras={'transport-manifest.json':encode(new_manifest),
 'complete-original-full-archive-manifest.json':manifest_raw,
 'complete-original-full-archive-readback.json':(FULL/'complete-readback.json').read_bytes(),
 'transport_archive_v5.py':Path(__file__).read_bytes()}
 archive=OUT/'HeptaTorch_TypedView2776_DesktopFresh96_CompleteNativeAndPureRaw_v5.tar.xz'
 expected={k:{'bytes':v['bytes'],'sha256':v['sha256'],'mode':v['mode']} for k,v in included.items()}
 expected.update({k:{'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest(),'mode':0o600} for k,v in extras.items()})
 class Hashed:
  def __init__(self,f):self.f=f;self.hash=hashlib.sha256();self.count=0
  def read(self,n=-1):
   b=self.f.read(n);self.hash.update(b);self.count+=len(b);return b
 with archive.open('xb') as disk,lzma.LZMAFile(disk,mode='w',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6) as compressed:
  with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as tar:
   for name,data in extras.items():
    import io
    info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o600
    tar.addfile(info,io.BytesIO(data))
   for name,row in sorted(included.items()):
    info=tarfile.TarInfo(name);info.size=row['bytes'];info.mode=row['mode']
    with z.open(name) as f:
     reader=Hashed(f);tar.addfile(info,reader)
     need(reader.count==row['bytes'] and reader.hash.hexdigest()==row['sha256'] and reader.read(1)==b'','every included original byte through ZIP CRC/EOF')
 seen=set();total=0
 with lzma.open(archive,'rb') as stream:
  with tarfile.open(fileobj=stream,mode='r|') as tar:
   for info in tar:
    need(info.isfile() and info.name in expected and info.name not in seen,'exact complete transported member census')
    row=expected[info.name];seen.add(info.name)
    need(info.size==row['bytes'] and info.mode==row['mode'],'entire transported extent and POSIX mode')
    with tar.extractfile(info) as file:
     need(hashlib.file_digest(file,'sha256').hexdigest()==row['sha256'] and file.read()==b'','every entire transported member hash/EOF')
    total+=row['bytes']
  while True:
   tail=stream.read(CHUNK)
   if not tail:break
   need(not any(tail),'only normal zero TAR padding through complete XZ checksum/EOF')
 need(seen==set(expected),'all original included files with every field retained')
 (OUT/'transport-manifest.json').write_bytes(extras['transport-manifest.json'])
 proof={'status':'PASS_COMPLETE_NEW96_TRANSPORT_ARCHIVE_AND_EVERY_MEMBER_READ_BACK',
  'archive':dict(path=str(archive),**sha_file(archive)),'original_complete_zip':dict(path=str(SOURCE),**sha_file(SOURCE)),
  'included_original_files':len(included),'transport_metadata_files':len(extras),'archive_members':len(expected),
  'archive_uncompressed_member_bytes':total,'exact_upstream_duplicate_members':len(excluded),
  'complete_new_reference_native_and_pure_raw_files_unchanged':True,
  'every_member_sha256_size_and_mode_and_full_XZ_CRC_EOF_checked':True,
  'transport_manifest':sha_file(OUT/'transport-manifest.json'),
  'full_pytorch_rewrite_complete':False}
 (OUT/'complete-readback.json').write_bytes(encode(proof))
 print(json.dumps(proof,sort_keys=True),flush=True)
