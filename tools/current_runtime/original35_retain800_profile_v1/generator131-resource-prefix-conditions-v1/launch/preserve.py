"""Preserve the complete conditional analysis without rerunning any application."""
import base64,hashlib,io,json,lzma,pathlib,stat,tarfile
if not __debug__:raise RuntimeError('assertion-enabled complete preservation required')
BASE=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-resource-prefix-conditions-v1')
ROOT=pathlib.Path('/var/tmp/HeptaTorch-generator131-resource-prefix-conditions-preserved-v1');ROOT.mkdir(exist_ok=False)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path,links=False):
 assert path.resolve(strict=True)==path
 a=path.lstat();assert stat.S_ISREG(a.st_mode) and (links or a.st_nlink==1)
 raw=path.read_bytes();b=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink');before={k:getattr(a,k) for k in fields};assert before=={k:getattr(b,k) for k in fields};return raw,before
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
report_raw,report_physical=stable(BASE/'actual-v1/report.json');assert identity(report_raw)==dict(bytes=1107883,sha256='3a8ad3cfa78d6a5963b21da4afb131183d4d151b17fb02586d34477125cf005f')
report=json.loads(report_raw);assert report['source_cases']==6 and report['conditional_worlds']==72 and len(report['negative_controls'])==10 and report['classification_pending'] is True
rows=[];archive=ROOT/'complete-resource-conditions.tar.xz'
with archive.open('xb') as output,lzma.LZMAFile(output,'w',format=lzma.FORMAT_XZ,preset=6) as compressed,tarfile.open(fileobj=compressed,mode='w|') as tar:
 def add(name,path,pin=None,links=False):
  raw,physical=stable(path,links)
  if pin is not None:assert identity(raw)=={k:pin[k] for k in ('bytes','sha256')}
  item=tarfile.TarInfo(name);item.size=len(raw);item.mode=stat.S_IMODE(physical['st_mode']);item.mtime=0
  if pin is not None and 'mode' in pin:assert item.mode==pin['mode']
  tar.addfile(item,io.BytesIO(raw));rows.append(dict(path=name,source=str(path),**identity(raw),mode=item.mode,physical=physical))
 for name,path in [('analysis/report.json',BASE/'actual-v1/report.json'),('analysis/summary.json',BASE/'actual-v1/summary.json'),('analysis/input-restoration.json',BASE/'input-restoration.json'),('analysis/source-manifest.json',BASE/'source-manifest.json')]:add(name,path)
 source_manifest=json.loads(stable(BASE/'source-manifest.json')[0]);assert len(source_manifest['files'])==7
 for row in source_manifest['files']:add('source/'+row['name'],BASE/'source'/row['name'],row)
 original_manifest_raw,original_manifest_physical=stable(pathlib.Path('/var/tmp/HeptaTorch-generator131-six-original-input-domain-v1/manifest.json'));assert identity(original_manifest_raw)==dict(bytes=27260,sha256='1151b7682f276cb59e9b0280bdd31cebeb2d769dcfecc85458a4483a65fdae6f')
 original_manifest=json.loads(original_manifest_raw);assert len(original_manifest['members'])==35
 for row in original_manifest['members']:add('input-domain/'+row['path'],BASE/'input-domain'/row['path'],row)
 job=pathlib.Path('/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a291c8f0e5-774e-b320')
 for name in ('request.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log','stdin.bin'):add('durable-job/'+name,job/name,links=True)
 for row in rows:
  raw,physical=stable(pathlib.Path(row['source']),row['path'].startswith('durable-job/'));assert identity(raw)=={k:row[k] for k in ('bytes','sha256')} and physical==row['physical']
raw=archive.read_bytes();decoder=lzma.LZMADecompressor();expanded=decoder.decompress(raw);assert decoder.eof and not decoder.unused_data
with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:') as tar:
 members=tar.getmembers();assert len(members)==len(rows)
 for item,row in zip(members,rows):assert item.name==row['path'] and item.isfile() and item.mode==row['mode'] and identity(tar.extractfile(item).read())=={k:row[k] for k in ('bytes','sha256')}
manifest=dict(schema='heptatorch.generator131.complete-resource-conditions-preservation.v1',status='PASS_ALL54_COMPLETE_MEMBERS_AND_XZ_FOOTER',archive=dict(path=str(archive),**identity(raw)),members=rows,member_count=len(rows),original_bytes=sum(r['bytes'] for r in rows),parts=[],source_cases=6,conditional_worlds=72,whole_model_inverse_verified=True,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False,native_or_Torch_executed=False)
assert len(rows)==54
parts=ROOT/'parts';parts.mkdir()
for number,offset in enumerate(range(0,len(raw),48000)):
 piece=raw[offset:offset+48000];encoded=base64.b64encode(piece);path=parts/(f'{number:06d}.b64');path.write_bytes(encoded);manifest['parts'].append(dict(path=str(path),offset=offset,raw=identity(piece),encoded=identity(encoded)))
save(ROOT/'manifest.json',manifest)
print(json.dumps(dict(status=manifest['status'],archive=manifest['archive'],manifest=dict(path=str(ROOT/'manifest.json'),**identity((ROOT/'manifest.json').read_bytes())),members=len(rows),original_bytes=manifest['original_bytes'],parts=len(manifest['parts']),classification_pending=True),sort_keys=True),flush=True)
