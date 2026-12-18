from pathlib import Path
import base64,gzip,hashlib,json,stat,zipfile
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'optimized-publication-v1'
assert not OUT.exists();OUT.mkdir()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def js(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
files={}
def add(path,raw):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(raw);p.chmod(0o644);assert p.read_bytes()==raw
 files[path]=dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode='100644',content_base64=base64.b64encode(raw).decode())
package='tools/current_runtime/portable_f64_factory3485_optimized_bind_v1/'
for p in sorted((ROOT/'optimized-bind-package-v2').iterdir()):add(package+p.name,p.read_bytes())
prefix='reports/portable_f64_factory3485_noalias_cold_v1/explicit-local-reader-reuse-v1/'
sources=['retained_graphs.py','retained_graphs_controls.py','execute_graphs_controls.py','optimized_adapter.py',
 'optimized_bind.py','optimized_bind_v2.py','derive_optimized_entry_v2.py','optimized-entry-v2-inverse.json',
 'prepare_optimized_bind.py','prepare_optimized_bind_v2.py','prepare-optimized-v2-inverse.json',
 'run_optimized_source_controls.py','run_optimized_source_controls_v2.py','reference_controls.py','prepare_optimized_publication.py']
for name in sources:add(prefix+'source/'+name,(ROOT/name).read_bytes())
for name in ['graph-execution-v1','optimized-source-execution-v1','optimized-source-execution-v2']:
 for p in sorted((ROOT/name).rglob('*')):
  if p.is_file() and 'actual' not in p.relative_to(ROOT/name).parts:
   add(prefix+name+'/'+p.relative_to(ROOT/name).as_posix(),p.read_bytes())
for name in ['graph-execution-v1/actual/report.json','optimized-bind-source-controls-v1/report.json',
 'optimized-bind-source-controls-v1/declared-source-inverse.json','optimized-bind-source-controls-v2/report.json',
 'optimized-bind-source-controls-v2/declared-source-inverse.json','optimized-reference-controls-v2/report.json']:
 raw=(ROOT/name).read_bytes();compressed=gzip.compress(raw,mtime=0);assert gzip.decompress(compressed)==raw
 add(prefix+name+'.gz',compressed)
 add(prefix+name+'.identity.json',js(dict(bytes=len(raw),sha256=sha(raw),whole_gzip_unambiguously_reconstructs_original=True)))
members=[];archive=OUT/'complete-originals.zip'
chosen=[ROOT/name for name in sources+['basis-binding.py','basis-source.py','basis-custody.py','custody_read_once.py']]
for name in ['graph-execution-v1','optimized-source-execution-v1','optimized-source-execution-v2',
 'optimized-bind-source-controls-v1','optimized-bind-source-controls-v2','optimized-bind-package-v1',
 'optimized-bind-package-v2','optimized-reference-controls-v2']:chosen+=list((ROOT/name).rglob('*'))
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for path in sorted(chosen):
  if path.is_dir():continue
  st=path.lstat();assert stat.S_ISREG(st.st_mode)
  raw=path.read_bytes();name=path.relative_to(ROOT).as_posix();zi=zipfile.ZipInfo(name);zi.create_system=3;zi.external_attr=st.st_mode<<16;zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,raw)
  members.append(dict(path=name,bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(st.st_mode),original_nlink=st.st_nlink,original_device=st.st_dev,original_inode=st.st_ino))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and sorted(z.namelist())==sorted(r['path'] for r in members)
 for row in members:
  raw=z.read(row['path']);assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
add(prefix+'complete-originals.zip',archive.read_bytes())
add(prefix+'complete-originals-manifest.json',js(dict(schema='heptatorch.noalias3485.explicit-reader-reuse-complete-originals.v1',members=members,all_members_verified=True,control_hardlink_aliases_preserved_as_original_metadata_not_new_inode_qualification=True)))
readme='''# Explicit reader optimizations — finite source admission only

The first published eight-file package is the reviewed development v2. It creates a separate single-bind entry, checks the entire fixed original 66-file consumer, and retains its paths, records, source gates, artifact reader and complete output schema. The original consumer and cold results remain unchanged. The original main, pair and artifact_bind function bodies are byte-identical in the constructed binding module. The explicitly derived custody loader executes the separately published one-pin helper; bind releases consumed ordinary JSON/bytes locals, reuses one canonical current-operand string, and selects the separately derived source reader. Source verify only releases consumed locals after every original syntactic use. All original source bytes remain recoverable by whole-file inverse.

Actual finite source controls passed three complete original comparison-block accepts, eight refuses with identical read/check order, four whole-source refuses, fourteen adapter/input-closure refuses, and four original-reference/evidence accepts plus eleven refuses. The full original serializer parameters, both source-file reads before comparison, saved-before-child short circuit and every complete result field remain. The optional original result must exist and have the complete expected SHA, mode and physical identity before main starts. Later comparison requires the same record and a separate result inode. Partial execution records main-attempted and normal-return separately. The unexecuted v1 draft and complete repair inverse remain in the archive.

The loader was exercised only through definition loading. No full bind, source verify, pair, compiler, native or Torch execution is claimed here. The equivalence scope is fixed unmodified helpers and their ordinary JSON/immutable-byte values. It does not cover arbitrary monkeypatches, reflective objects/destructors, nondeterministic hashing, or resource exceptions caused only by redundant allocations. Full-reader correctness and net performance require a new bounded execution; this package does not yet replace the four-child pair reader.

CLI: optimized_bind.py --original-package ORIGINAL_COLD_CONSUMER --build ACTUAL_COLD_ROOT --source-package ORIGINAL77_PACKAGE --expected-lock-sha256 ORIGINAL_COLD_LOCK --expected-source-report-sha256 ACTUAL_PARENT_REPORT --expected-successor-report-sha256 ACTUAL_SUCCESSOR_REPORT --expected-optimization-lock-sha256 NEW_LOCK --output NEW_JSON. Optional --original-result-reference OLD_COMPLETE_RESULT --expected-original-result-sha256 OLD_SHA adds a full independent byte comparison. Complete original result fields remain in NEW_JSON; declared executed source and proofs are in NEW_JSON.optimization/. Original 1200-second/4-GiB source-reader limits remain required by the execution caller.
'''
add(prefix+'README.md',readme.encode())
correction=Path('/dev/shm/heptatorch-noalias-pair633f-recovery-c10d-v1/raw-transport-decoded')
failed='reports/portable_f64_factory3485_noalias_cold_v1/isolated-pair-reader-v2/actual-execution-v1/observed633f/'
for p in sorted(correction.iterdir()):add(failed+'raw-transport-decoded/'+p.name,p.read_bytes())
for name in ['first-terminal-transport.json','second-terminal-transport.json']:add(failed+'raw-transport-decoded/'+name,(correction.parent/name).read_bytes())
payload=ROOT/'optimized-publication-payload.json';payload.write_bytes(js(files));payload.chmod(0o644)
print(json.dumps(dict(files=len(files),bytes=sum(r['bytes'] for r in files.values()),archive_members=len(members),archive_bytes=archive.stat().st_size),sort_keys=True))
