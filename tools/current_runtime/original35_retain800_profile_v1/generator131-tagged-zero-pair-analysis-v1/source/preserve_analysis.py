"""Read-only preservation of the two actual pure analysis attempts."""
import base64,hashlib,io,json,lzma,pathlib,stat,tarfile
if not __debug__:raise RuntimeError('assertion-enabled preservation required')
ROOT=pathlib.Path('/var/tmp/HeptaTorch-generator131-tagged-zero-pair-preserved-v1')
ROOT.mkdir(exist_ok=False)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path,allow_links=False):
 path=pathlib.Path(path);assert path.is_absolute() and path.resolve(strict=True)==path
 a=path.lstat();assert stat.S_ISREG(a.st_mode) and (allow_links or a.st_nlink==1)
 raw=path.read_bytes();b=path.lstat()
 keys=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 before={k:getattr(a,k) for k in keys};assert before=={k:getattr(b,k) for k in keys}
 assert len(raw)==a.st_size
 return raw,before
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
inputs=[
 ('read-summary-v3','/var/tmp/HeptaTorch-original-generator131-source-read-summary-analysis-v3','1a291a5d790-774e-b0b3',6152346,'cb986e061052d8232da2f94a3d65bd4502f95ceaac47712fe4793b0374a19c6e',{'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':3,'HOLD_SOURCE_INTERPRETATION':3}),
 ('zero-pair-v4','/var/tmp/HeptaTorch-original-generator131-source-zero-pair-analysis-v4','1a291bea5cc-774e-b269',6353905,'b300fd4b32eb17599f48abe6a0507a977076e7d255b52071b1b6971f41e90cf9',{'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':6})]
rows=[];raw_refs=[]
archive=ROOT/'complete-analysis-attempts.tar.xz'
with archive.open('xb') as output,lzma.LZMAFile(output,'w',format=lzma.FORMAT_XZ,preset=6) as compressed,tarfile.open(fileobj=compressed,mode='w|') as tar:
 def add(relative,path,expected=None,allow_links=False):
  raw,physical=stable(path,allow_links)
  if expected is not None:assert identity(raw)==expected,(path,identity(raw),expected)
  item=tarfile.TarInfo(relative);item.size=len(raw);item.mode=stat.S_IMODE(physical['st_mode']);item.mtime=0
  tar.addfile(item,io.BytesIO(raw));rows.append(dict(path=relative,source=str(path),**identity(raw),mode=item.mode,physical=physical))
 for label,directory,job,size,digest,counts in inputs:
  base=pathlib.Path(directory)
  raw,physical=stable(base/'analysis.json');assert identity(raw)==dict(bytes=size,sha256=digest)
  report=json.loads(raw);assert report['counts']==counts and report['all_original_inputs_analyzed']==4113 and report['classification_pending'] is True
  del raw,report
  add(label+'/analysis.json',base/'analysis.json',dict(bytes=size,sha256=digest))
  add(label+'/summary.json',base/'summary.json')
  add(label+'/source-manifest.json',base/'source-manifest.json')
  source_manifest=json.loads(stable(base/'source-manifest.json')[0])
  for member in source_manifest['files']:
   add(label+'/source/'+member['name'],base/'source'/member['name'],{k:member[k] for k in ('bytes','sha256')})
  duplicate,duplicate_physical=stable(base/'raw-readback.json')
  assert identity(duplicate)==dict(bytes=11859306,sha256='420db4d32fbc2ee90bd8487f9ecb8ce63b83a9bbb30e043851ae93cf85ae6f06')
  raw_refs.append(dict(analysis_label=label,path=str(base/'raw-readback.json'),**identity(duplicate),physical=duplicate_physical,whole_bytes_read=True,immutable_public_commit='3f9d142a61b6b7850382e45fbe387f3cfeb5e11e',immutable_public_namespace='tools/current_runtime/original35_retain800_profile_v1/generator131-source-entry-exclusion-v1',public_archive_member='analysis/raw-readback.json'))
  del duplicate
  jobroot=pathlib.Path('/home/qq/.local/state/hepta-runtime-mac-worker/jobs')/job
  for filename in ('request.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log','stdin.bin'):
   add(label+'/durable-job/'+filename,jobroot/filename,allow_links=True)
 for row in rows:
  raw,physical=stable(row['source'],allow_links='/durable-job/' in row['path'])
  assert identity(raw)=={k:row[k] for k in ('bytes','sha256')} and physical==row['physical']
manifest=dict(schema='heptatorch.generator131.tagged-zero-pair-complete-analysis-preservation.v1',status='PASS_COMPLETE_ANALYSIS_AND_DURABLE_JOB_READBACK',host='ai395',members=rows,member_count=len(rows),raw_member_bytes=sum(r['bytes'] for r in rows),raw_readback_immutable_references=raw_refs,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False,native_or_Torch_executed=False)
allraw=archive.read_bytes();manifest['archive']=dict(path=str(archive),**identity(allraw))
expanded=lzma.LZMADecompressor();tarraw=expanded.decompress(allraw);assert expanded.eof and not expanded.unused_data
with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:') as tar:
 members=tar.getmembers();assert len(members)==len(rows)
 for member,row in zip(members,rows):
  assert member.name==row['path'] and member.isfile() and member.mode==row['mode']
  assert identity(tar.extractfile(member).read())=={k:row[k] for k in ('bytes','sha256')}
manifest['complete_xz_footer_and_all_members_verified']=True
parts=ROOT/'parts';parts.mkdir();manifest['parts']=[]
for number,at in enumerate(range(0,len(allraw),48000)):
 raw=allraw[at:at+48000];encoded=base64.b64encode(raw);path=parts/(f'{number:06d}.b64');path.write_bytes(encoded)
 manifest['parts'].append(dict(number=number,path=str(path),offset=at,raw=identity(raw),encoded=identity(encoded)))
save(ROOT/'manifest.json',manifest)
print(json.dumps(dict(status=manifest['status'],member_count=len(rows),raw_member_bytes=manifest['raw_member_bytes'],archive=manifest['archive'],manifest=dict(path=str(ROOT/'manifest.json'),**identity((ROOT/'manifest.json').read_bytes())),parts=len(manifest['parts']),classification_pending=True),sort_keys=True),flush=True)
