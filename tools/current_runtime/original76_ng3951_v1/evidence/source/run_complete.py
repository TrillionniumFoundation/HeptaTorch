"""Run all original76 assertions with an explicit borrowed-gradient transport."""
from pathlib import Path, PurePosixPath
import hashlib, importlib.util, io, json, lzma, os, stat, sys, tarfile, time, traceback

ROOT = Path('/var/tmp/HeptaTorch-root-original76-NG3951-getters-v5')
BASE = Path('/var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1/ng-f64-candidate-v3/candidate')
OLD = Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
BUILD = Path('/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/native-first')
REFERENCES = Path('/tmp/HeptaTorch-original35-retain800-ai395-original35-execution-v1/actual-v1/native/references/original76')
BUILD_SHA = '872bee9770de02a9713d53b165525298c06df0256aedf968400be30dea3f72b0'
SOURCE_SHA = '0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
IMAGE_SHA = '866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac'
SUPERVISOR_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
INTENT = 'continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json'
PINS = {
 'tests/current_runtime_legacy/run.py': (14963, 'e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42'),
 'tools/current_runtime/qualification.py': (7806, 'e1369043489fad5aca8a6291f24187f564e4571774eb33b378df022587315dba'),
 'tools/current_runtime/build.py': (18797, '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),
 'tools/stack_budget/inspect_stack.py': (4962, '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),
}
DEPENDENCIES = {
 'protocol.py':'tests/differentiable_view_native_review/protocol.py',
 'owner_client.py':'tests/differentiable_view_native_review/owner_client.py',
 'replay_direct_view14.py':'tests/differentiable_view_native_review/replay_direct_view14.py',
 'native_observer_shape02.py':'tests/differentiable_view_shape_review/native_observer_shape02.py',
 'identity_epochs.py':'tests/differentiable_view_shape_review/identity_epochs.py',
 'replay_shape26_r3.py':'tests/differentiable_view_shape_review/replay_shape26_r3.py',
}
INPUTS = {}

def need(value, message):
 if not value: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s): return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path, expected=None):
 path=Path(path); need(path.is_absolute() and path.resolve(strict=True)==path,'canonical input '+str(path))
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary single-link file')
 raw=path.read_bytes();b=path.lstat();need(physical(a)==physical(b),'complete stable read')
 record=dict(**pin(raw),mode=stat.S_IMODE(b.st_mode),physical=physical(b))
 if expected is not None:
  need(record['sha256']==(expected if isinstance(expected,str)else expected['sha256']),'complete SHA '+str(path))
  if isinstance(expected,dict) and 'bytes'in expected:need(record['bytes']==expected['bytes'],'complete bytes '+str(path))
 if str(path) in INPUTS:need(INPUTS[str(path)]==record,'unchanged bound input '+str(path))
 INPUTS[str(path)]=record;return raw
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,'whole saved bytes/mode')
def rel(name):
 p=PurePosixPath(name)
 need(isinstance(name,str) and name and not p.is_absolute() and '..'not in p.parts and p.as_posix()==name,'relative closed name')
 return p
def copy(source,destination,expected=None):
 raw=read(source,expected);save(destination,raw,INPUTS[str(source)]['mode']);return raw
def load(path,raw,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module

def prepare():
 candidate=ROOT/'candidate';candidate.mkdir();rows=[]
 for name,(size,digest)in PINS.items():
  if name == 'tests/current_runtime_legacy/run.py':
   read(BASE/name,dict(bytes=size,sha256=digest))
   copy(ROOT/'source/run.py',candidate/name,dict(bytes=15589,sha256='c1181a8f4bd3625a9d4c059bce7a34e104b64bdd96984a0d03ba94d2da2293c3'))
  else:copy(BASE/name,candidate/name,dict(bytes=size,sha256=digest))
  rows.append(name)
 helper_name='tools/current_runtime/successor_admission/original76_observer_transport_v3.py'
 copy(ROOT/'source/original76_observer_transport_v3.py',candidate/helper_name,dict(bytes=15319,sha256='5c6fc1086bf3b89478b78cfae118c622e28a780efa174fed8f43861c659552f7'));rows.append(helper_name)
 raw=copy(BASE/'tools/current_runtime/source/manifest.json',candidate/'tools/current_runtime/source/manifest.json')
 manifest=json.loads(raw)
 need(manifest['runtime']['sha256']==SOURCE_SHA and manifest['expected_native_sha256']==IMAGE_SHA
      and len(manifest['units'])==31,'exact current source and image')
 for entry in [manifest['runtime']]+manifest['units']:
  name='tools/current_runtime/source/'+rel(entry['path']).as_posix()
  copy(BASE/name,candidate/name,entry['sha256']);rows.append(name)
 iraw=copy(OLD/INTENT,candidate/INTENT,dict(bytes=328866,sha256='2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8'))
 intent=json.loads(iraw);configuration=json.loads(intent['source_payloads']['configuration.json']['text'])
 need([(r['name'],r['cases'])for r in configuration['suites']]==[('view26',26),('scalar32',32),('view14',14),('input4',4)],'original four complete suites')
 for name,relative in DEPENDENCIES.items():
  copy(OLD/relative,candidate/relative,configuration['fixed_dependencies'][name]['sha256']);rows.append(relative)
 for suite in configuration['suites']:
  for kind,basename in [('reference','actual.json'),('probe','probe.py')]:
   expected=suite[kind];raw=read(REFERENCES/suite['name']/basename,expected['sha256'])
   need(len(raw)==expected['bytes'],'entire frozen reference/probe')
 p=candidate/'tools/current_runtime/qualification.py'
 q=load(p,read(p,PINS['tools/current_runtime/qualification.py'][1]),'root_original76_exact_current_profile')
 built=q.admit_build(BUILD,read,BUILD_SHA)
 need(built['source_sha256']==SOURCE_SHA and built['native_sha256']==IMAGE_SHA and len(built['units'])==31,'actual full build admitted')
 report=dict(schema='heptatorch.original76.NG3951.complete-preparation.v1',status='PASS_UNCHANGED_COMPARATORS_WITH_EXPLICIT_BORROWED_TRANSPORT_AND_ACTUAL_BUILD',
   original_runner=PINS['tests/current_runtime_legacy/run.py'],actual_runner=dict(bytes=15589,sha256='c1181a8f4bd3625a9d4c059bce7a34e104b64bdd96984a0d03ba94d2da2293c3'),explicit_borrowed_gradient_transport=True,source=SOURCE_SHA,native=IMAGE_SHA,actual_build=BUILD_SHA,
   original_case_counts=[26,32,14,4],all_original_payloads_and_dependencies_preserved=True,
   original_assertions_changed=False,native_or_Torch_executed=False,source33_complete=False,whole_original35_qualified=False,
   staged_inputs=rows+[INTENT,'tools/current_runtime/source/manifest.json'],inputs=dict(INPUTS))
 save(ROOT/'preparation'/'report.json',enc(report))
 return candidate

class HashWriter:
 def __init__(self, target):self.target=target;self.sha=hashlib.sha256();self.count=0
 def write(self,b):self.sha.update(b);self.count+=len(b);return self.target.write(b)
 def flush(self):self.target.flush()

def seal():
 target=ROOT/'archive';target.mkdir()
 paths={}
 for name in ('source','candidate','preparation','control','native'):
  base=ROOT/name
  if base.exists():
   for p in sorted(base.rglob('*')):
    if p.is_dir() and not p.is_symlink():continue
    need(not p.is_symlink() and p.is_file(),'ordinary archived original')
    paths[p.relative_to(ROOT).as_posix()]=p
 actual=ROOT/'native/report.json'
 if actual.is_file():
  value=json.loads(read(actual))
  for spelling,want in value.get('inputs',{}).items():read(Path(spelling),want)
 for spelling in list(INPUTS):read(Path(spelling),INPUTS[spelling])
 external=[]
 for spelling in sorted(INPUTS):
  p=Path(spelling)
  if p.is_relative_to(ROOT):continue
  name='external/%04d/%s'%(len(external),p.name);paths[name]=p
  external.append(dict(path=name,original_path=spelling,**INPUTS[spelling]))
 rows=[];cas={}
 for name,p in sorted(paths.items()):
  raw=read(p);entry=INPUTS[str(p)];rows.append(dict(path=name,original_path=str(p),**entry))
  previous=cas.setdefault(entry['sha256'],p);need(read(previous)==raw,'whole duplicate equality')
 manifest=dict(schema='heptatorch.original76.NG3951.complete-originals.v1',files=rows,logical_files=len(rows),
  logical_bytes=sum(x['bytes']for x in rows),unique_blobs=len(cas),external_inputs=external,
  assertions_changed=False,old_pass_transferred=False,source33_complete=False,full_rewrite_complete=False)
 mraw=enc(manifest);save(target/'manifest.json',mraw)
 archive=target/'complete-originals.tar.xz'
 with archive.open('xb')as out:
  with lzma.LZMAFile(out,'w',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1)as xz:
   writer=HashWriter(xz)
   with tarfile.open(mode='w|',fileobj=writer,format=tarfile.USTAR_FORMAT)as tar:
    ti=tarfile.TarInfo('manifest.json');ti.size=len(mraw);ti.mode=0o644;tar.addfile(ti,io.BytesIO(mraw))
    for digest,p in sorted(cas.items()):
     raw=read(p,digest);ti=tarfile.TarInfo('blobs/'+digest);ti.size=len(raw);ti.mode=0o644;tar.addfile(ti,io.BytesIO(raw))
   raw_tar=dict(bytes=writer.count,sha256=writer.sha.hexdigest())
  out.flush();os.fsync(out.fileno())
 decoder=lzma.LZMADecompressor();rh=hashlib.sha256();count=0
 with archive.open('rb')as f:
  for block in iter(lambda:f.read(65536),b''):
   raw=decoder.decompress(block);rh.update(raw);count+=len(raw)
   if decoder.eof:need(not decoder.unused_data and not f.read(1),'single entire XZ stream');break
 need(decoder.eof and decoder.check==lzma.CHECK_CRC64 and dict(bytes=count,sha256=rh.hexdigest())==raw_tar,'entire raw tar and XZ CRC EOF')
 with tarfile.open(archive,'r:xz')as t:
  members=t.getmembers();expected={'manifest.json'}|{'blobs/'+d for d in cas}
  need(len(members)==len(expected) and {m.name for m in members}==expected,'closed original member set')
  for m in members:
   need(m.isfile() and m.mode==0o644,'ordinary full member');b=t.extractfile(m).read()
   need(b==(mraw if m.name=='manifest.json'else read(cas[m.name[6:]],m.name[6:])),'entire archived original bytes')
 result=dict(status='PASS_COMPLETE_ORIGINALS_ARCHIVE',archive=pin(archive.read_bytes()),raw_tar=raw_tar,
  manifest=pin(mraw),logical_files=len(rows),logical_bytes=manifest['logical_bytes'],unique_blobs=len(cas),
  every_original_byte_and_mode_retained=True,full_crc_and_single_eof=True,assertions_changed=False)
 save(target/'verification.json',enc(result));return result

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original assertions')
 started=time.monotonic();failure=None;native=None;receipt=None;archive=None
 try:
  candidate=prepare();print('Complete original76 inputs and original actual-build reader PASS.',flush=True)
  source=copy(BASE/'tests/current_runtime_process.py',ROOT/'source'/'supervisor.py',SUPERVISOR_SHA)
  supervisor=load(ROOT/'source'/'supervisor.py',source,'root_original76_original_supervisor')
  control=ROOT/'control';control.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(candidate/'tests/current_runtime_legacy/run.py'),'--build-directory',str(BUILD),
    '--expected-build-sha256',BUILD_SHA,'--references',str(REFERENCES),'--output',str(ROOT/'native')]
  save(control/'request.json',enc(dict(argv=argv,cwd=str(candidate),timeout_seconds=30000,
    original_per_suite_timeout_seconds=7200,original_cases=[26,32,14,4],assertions_changed=False)))
  receipt=supervisor.execute(argv,control,30000,cwd=candidate,mirror_stderr=False)
  save(control/'terminal.json',enc(receipt))
  native=json.loads(read(ROOT/'native/report.json'))
  need(receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and not receipt.get('timed_out')
    and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors')
    and not receipt.get('running_descendants_after_cleanup'),'natural complete original runner terminal')
  need(native['source_sha256']==SOURCE_SHA and native['native_sha256']==IMAGE_SHA
    and native['actual_build_sha256']==BUILD_SHA and native['assertions_or_expectations_modified'] is False,'exact complete native/report scope')
  print(json.dumps({k:native.get(k)for k in ('status','cases','passed_cases','failed_cases','frames','assertions')},sort_keys=True),flush=True)
  need(native.get('native_executed') is True and native['cases']==76 and native['all_inputs_unchanged'] is True
    and [r['expected_cases']for r in native['native_suites']]==[26,32,14,4],'all original 76 cases actually completed')
 except BaseException:failure=traceback.format_exc()
 save(ROOT/'preparation'/'execution-summary.json',enc(dict(native_summary={k:native.get(k)for k in('status','cases','passed_cases','failed_cases','frames','assertions')}if native else None,
  error=failure,source33_complete=False,whole_original35_qualified=False,full_rewrite_complete=False)))
 try:archive=seal()
 except BaseException:
  archive_error=traceback.format_exc();save(ROOT/'archive-error.json',enc(dict(error=archive_error)))
  if failure is None:failure=archive_error
 passed=failure is None and native is not None and native['status']=='PASS' and native.get('passed_cases')==76 and receipt['exit_code']==0
 result=dict(schema='heptatorch.original76.NG3951.sealed-actual.v1',
  status='PASS_ACTUAL_ORIGINAL76_AND_COMPLETE_ORIGINALS'if passed else'FAIL_WITH_COMPLETE_AVAILABLE_ORIGINALS',
  source_sha256=SOURCE_SHA,native_sha256=IMAGE_SHA,actual_build_sha256=BUILD_SHA,
  cases=native.get('cases',0)if native else 0,passed_cases=native.get('passed_cases',0)if native else 0,
  failed_cases=native.get('failed_cases',0)if native else 0,original_assertions_changed=False,
  source33_complete=False,whole_original35_qualified=False,full_rewrite_complete=False,
  default_runtime_promoted=False,archive=archive,error=failure,elapsed_seconds=time.monotonic()-started)
 save(ROOT/'result.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if passed else 1

if __name__=='__main__':raise SystemExit(main())
