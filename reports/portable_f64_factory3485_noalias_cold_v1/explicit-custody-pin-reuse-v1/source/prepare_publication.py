"""Create complete finite-control originals and the failed 633f receipt increment."""
from pathlib import Path
import base64,gzip,hashlib,json,os,stat,zipfile

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'publication-v1'
assert not OUT.exists();OUT.mkdir()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def save(path,raw):
    assert not path.exists();path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(raw);path.chmod(0o644);assert path.read_bytes()==raw
    return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode='100644')
files={}
def add(relative,raw):
    record=save(OUT/relative,raw);files[relative]=dict(record,path=relative,content_base64=base64.b64encode(raw).decode())
pkg='tools/current_runtime/portable_f64_factory3485_custody_pin_v1/'
for source,name in [('custody_read_once.py','derive.py'),('basis-custody.py','basis-custody.py')]:add(pkg+name,(ROOT/source).read_bytes())
lock=dict(schema='heptatorch.noalias3485.custody-pin-reuse-fixed-source-inputs.v1',profile='SOURCE_ONLY_EXPLICIT_PIN_REUSE',files={name:{key:files[pkg+name][key] for key in ('bytes','sha256','mode')} for name in ['derive.py','basis-custody.py']},native_qualification=False,performance_qualification=False)
add(pkg+'inputs.json',encoded(lock))
prefix='reports/portable_f64_factory3485_noalias_cold_v1/explicit-custody-pin-reuse-v1/'
for name in ['controls.py','controls-v2.py','controls-v2-inverse.json','execute_controls.py','execute_controls_v2.py','prepare_publication.py']:
    add(prefix+'source/'+name,(ROOT/name).read_bytes())
for version in ['execution-v1','execution-v2']:
    for name in ['report.json','inputs-before.json','inputs-after.json','derived/source-inverse.json','derive-process/request.json','derive-process/terminal.json','derive-process/stdout','derive-process/stderr','controls-process/request.json','controls-process/terminal.json','controls-process/stdout','controls-process/stderr']:
        add(prefix+version+'/'+name,(ROOT/version/name).read_bytes())
    raw=(ROOT/version/'controls/report.json').read_bytes()
    add(prefix+version+'/controls/report.json.gz',gzip.compress(raw,mtime=0))
    add(prefix+version+'/controls/report-identity.json',encoded(dict(original=dict(bytes=len(raw),sha256=sha(raw)),gzip_unambiguously_complete=True)))
    assert gzip.decompress((OUT/prefix/version/'controls/report.json.gz').read_bytes())==raw
members=[]
archive=OUT/'finite-complete-originals.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
    chosen=[ROOT/name for name in ['basis-custody.py','custody_read_once.py','controls.py','controls-v2.py','controls-v2-inverse.json','execute_controls.py','execute_controls_v2.py','prepare_publication.py']]
    chosen+=list((ROOT/'execution-v1').rglob('*'))+list((ROOT/'execution-v2').rglob('*'))
    for path in sorted(chosen):
        if path.is_dir():continue
        info=path.lstat();relative=path.relative_to(ROOT).as_posix()
        if stat.S_ISLNK(info.st_mode):raw=os.readlink(path).encode();kind='symlink'
        else:assert stat.S_ISREG(info.st_mode);raw=path.read_bytes();kind='file'
        zi=zipfile.ZipInfo(relative);zi.create_system=3;zi.external_attr=info.st_mode<<16;zi.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(zi,raw)
        members.append(dict(path=relative,kind=kind,mode=stat.S_IMODE(info.st_mode),bytes=len(raw),sha256=sha(raw)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and sorted(z.namelist())==sorted(x['path'] for x in members)
    for row in members:
        raw=z.read(row['path']);assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
add(prefix+'complete-originals.zip',archive.read_bytes())
add(prefix+'complete-originals-manifest.json',encoded(dict(schema='heptatorch.finite-controls-complete-originals.v1',members=members,files=len(members),whole_members_verified=True,native_executed=False,Torch_executed=False)))
latest=json.loads((ROOT/'execution-v2/controls/report.json').read_bytes())
assert (latest['accepted_cases'],latest['rejected_read_cases'],latest['source_mutations_rejected'])==(33,29,4)
readme='''# Explicit custody pin reuse — source-only finite controls\n\nThe fixed original 10,024-byte custody module remains unchanged. `derive.py` creates a distinct 10,090-byte source with exactly three reversible edits inside `read`. A successful fixed expected-byte comparison retains its already computed pin for the returned record. No bytes are cached across calls; every open, full read, identity check, mode check and canonical JSON comparison remains. With no expected pin, hashing remains after the original mode check. All other functions are byte-identical.\n\nThe isolated ordinary-Python v2 controls actually passed 33 successful reads, 29 refused reads, and four refused source mutations. They compare the whole return value or exception type/message and all instrumented non-pin events in their original order. Successful expected-pin reads perform one SHA instead of two; other paths retain the original pin count. The full outputs and all source/requests/terminals/streams are preserved. The v1 controls are retained: its fault positions did not match the repeated fstat comprehension, and two intended faults actually succeeded. v2 explicitly corrects positions 2/9 and asserts each expected outcome.\n\nThis is not a full bind, pair, compiler, native or Torch run. No runtime or performance qualification is transferred, and neither the original consumer nor its physical receipts is modified. The API is `derive(original_bytes) -> (derived_bytes, complete_inverse_proof)` and `inverse(derived_bytes, original_bytes)`. A later reader must bind the complete three-file package and declare the derivation explicitly before using it.\n'''
add(prefix+'README.md',readme.encode())
records=Path('/dev/shm/heptatorch-noalias-pair633f-recovery-c10d-v1')
failed='reports/portable_f64_factory3485_noalias_cold_v1/isolated-pair-reader-v2/actual-execution-v1/'
for name in ['terminal-original.json','streams-original.json','health-original.json','first-before-terminal.json','second-before-terminal.json','first-after-terminal.json','second-after-terminal.json','plan.json','report.json','complete-original96-comparison.json']:
    add(failed+'observed633f/'+name,(records/name).read_bytes())
terminal=json.loads((records/'terminal-original.json').read_bytes())
assert terminal['exit_code']==1 and terminal['state']=='failed' and terminal['timed_out'] is False
last=json.loads((records/'second-after-terminal.json').read_bytes())
assert last['returncode']==-15 and last['timed_out'] is True
add(failed+'observed633f/README.md',b'# Original 633f failed execution receipts\n\nThe authoritative outer result is failed/exit 1 with complete durable 0-byte stdout and 1,599-byte stderr. Three complete original single-bind children passed. The fourth child had only the remaining aggregate budget and was terminated with SIGTERM after 8.277 seconds while preserving the final 15-second cleanup reserve. Its own terminal records timeout and -15; the outer supervisor did not time out. The full pair did not pass and no profile or numerical qualification is claimed. These are the complete small original records; the three full binding reports and complete execution tree are preserved in the separately managed complete-originals-v1 archive.\n')
save(OUT/'publication-inputs.json',encoded(dict(files=[{k:v for k,v in row.items() if k!='content_base64'} for row in files.values()])))
save(ROOT/'publication-payload.json',encoded(files))
print(json.dumps(dict(files=len(files),bytes=sum(row['bytes'] for row in files.values()),archive_bytes=archive.stat().st_size,archive_members=len(members),v2=[33,29,4]),sort_keys=True))
