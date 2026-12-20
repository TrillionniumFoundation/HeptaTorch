"""Package the new public entry, actual run, and complete archived originals."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,shlex,stat,subprocess,sys,tarfile,time
B=Path('/run/heptatorch-f64-clone-parent-public-v1')
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
C=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-clone-parent-public-custody-v1')
O=B/'publication-v1'
PREFIX=Path('tools/current_runtime/f64_clone_parent_public_v1')
PKG=O/'repository'/PREFIX
E=Path('evidence/actual-public-clone-v1')
RESTORE=B/'independent-restored-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return b
def row(p):
 b=p.read_bytes();b.decode('utf-8')
 return dict(path=p.relative_to(O/'repository').as_posix(),source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b))
def run_record(name,argv,cwd,timeout=1200):
 control=PKG/E/name;control.mkdir(parents=True,exist_ok=False)
 write(control/'request.json',dict(argv=argv,cwd=str(cwd),timeout_seconds=timeout))
 started=time.monotonic();r=subprocess.run(argv,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
 write(control/'stdout.txt',r.stdout);write(control/'stderr.txt',r.stderr)
 write(control/'terminal.json',dict(exit_code=r.returncode,elapsed_seconds=time.monotonic()-started,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True,native_executed=False))
 assert r.returncode==0 and not r.stderr,(name,r.returncode,r.stderr.decode(errors='replace'))
 return r.stdout
def main():
 assert not O.exists() and not RESTORE.exists()
 result=json.loads((C/'result.json').read_bytes())
 assert result['status']=='PASS' and result['exit_code']==0 and result['stderr_bytes']==0
 index_raw=(C/'index.json').read_bytes();index=json.loads(index_raw)
 raw=(C/'complete-originals.tar.gz').read_bytes()
 assert pin(raw)==result['archive']==index['archive']
 assert index['process_success'] and index['complete_member_readback'] and index['complete_population_unchanged']
 expected={r['path']:r for r in index['members']};seen=set();total=0
 assert len(expected)==len(index['members'])==index['member_count']
 O.mkdir();PKG.mkdir(parents=True)
 source=B/'repository'/PREFIX
 for p in sorted(source.rglob('*')):
  if p.is_file():write(PKG/p.relative_to(source),p.read_bytes())
 profile_raw=(PKG/'profile.json').read_bytes();profile=json.loads(profile_raw)
 assert len(profile['files'])==207
 for r in profile['files']:assert pin((B/'repository'/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')}
 write(PKG/E/'package.executed.py',Path(__file__).read_bytes())
 parent=(W/'f64-matmul-public-v1/verify_archives.py').read_bytes()
 text=parent.decode();edits=[]
 for old,new in [('actual-public-3936-v1','actual-public-clone-v1'),('heptatorch.f64-matmul-public.complete-archive-verification.v1','heptatorch.f64-clone-parent-public.complete-archive-verification.v1')]:
  assert text.count(old)==1;text=text.replace(old,new,1);edits.append([old,new])
 after=text.encode();inverse=text
 for old,new in reversed(edits):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode()==parent
 write(PKG/'verify_archives.py',after)
 write(PKG/E/'parent-verify-archives.py',parent)
 write(PKG/E/'archive-verifier-derivation.json',dict(before=pin(parent),after=pin(after),edits=edits,complete_inverse=True))
 write(PKG/'verify_actual.py',(B/'publisher/verify_actual.py').read_bytes())
 source_stages=['source-integrated']+['source-'+r['name']for r in profile['stages']]
 native_stages=['native-first','native-second']
 matrices=[('strided16',16),('permutation8',8),('binary9',9),('regressions260',260),('f64-lifecycle52',52),('matmul18',18),('clone36',36),('clone-matmul36',36)]
 wanted={'artifact-0/report.json':'actual-report.json','artifact-0/paired-readback.json':'paired-readback.json','control/runner.json':'outer-runner.json','control/terminal.json':'outer-terminal.json'}
 for n in source_stages:wanted['artifact-0/'+n+'/source-report.json']=n+'-report.json'
 for n in native_stages+['numerical-'+n for n,c in matrices]:wanted['artifact-0/'+n+'/report.json']=n+'-report.json'
 reports={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as archive:
  for member in archive:
   assert member.isfile() and member.name in expected and member.name not in seen
   r=expected[member.name];b=archive.extractfile(member).read()
   assert pin(b)=={k:r[k]for k in('bytes','sha256')} and member.mode==r['mode']
   original=Path(r['source']);s=original.stat()
   assert [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)]==r['physical']
   assert original.read_bytes()==b
   seen.add(member.name);total+=len(b)
   if member.name in wanted:
    n=wanted[member.name];write(PKG/E/'reports'/n,b);reports[n]=json.loads(b)
 assert seen==set(expected) and total==index['original_bytes'] and len(reports)==len(wanted)==20
 with gzip.GzipFile(fileobj=io.BytesIO(raw))as z:
  while z.read(1048576):pass
 actual=reports['actual-report.json'];pair=reports['paired-readback.json']
 assert actual['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_435_CASES' and actual['numerical_cases']==435
 assert len(actual['phases'])==17 and actual['native']==profile['native'] and actual['profile']==pin(profile_raw)
 assert actual['source']==profile['projected_source'] and actual['full_source']==profile['full_source']
 assert pair['compared_native_products']==34 and pair['complete_link_requests_reconstructed']==2
 folder=E/'archives/public-actual-v1'
 write(PKG/folder/'index.json',index_raw);write(PKG/folder/'result.json',(C/'result.json').read_bytes())
 parts=[]
 for i,offset in enumerate(range(0,len(raw),180000)):
  b=raw[offset:offset+180000];encoded=base64.b64encode(b)
  rel=folder/'parts'/(str(i).zfill(5)+'.b64');write(PKG/rel,encoded)
  parts.append(dict(path=rel.as_posix(),offset=offset,decoded=pin(b),encoded=pin(encoded)))
 transfer=dict(schema='heptatorch.f64-clone-parent-public.complete-originals-transfer.v1',archives=[dict(name='public-actual-v1',archive=pin(raw),index_path=(folder/'index.json').as_posix(),index=pin(index_raw),member_count=len(seen),original_bytes=total,parts=parts)],native_replayed_by_publication=False)
 write(PKG/E/'archive-transfer.json',transfer)
 for n in ['derive_entry.py','derivation-result.json','local-input-recovery.json','fixed-N-publication-manifest.json']:
  write(PKG/E/'preparation'/n,(B/'preparation'/n).read_bytes())
 verify_report=PKG/E/'archive-verification.json'
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_archives.py'),'--package',str(PKG),'--restore',str(RESTORE),'--report',str(verify_report)]
 run_record('archive-verifier-execution',argv,O)
 verified=json.loads(verify_report.read_bytes())
 assert verified['status']=='PASS' and verified['members']==index['member_count'] and verified['original_bytes']==total
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_actual.py'),'--package',str(PKG),'--restored',str(RESTORE/'public-actual-v1'),'--report',str(PKG/E/'restored-actual-audit.json')]
 run_record('actual-audit-execution',argv,O)
 audit=json.loads((PKG/E/'restored-actual-audit.json').read_bytes());assert audit['status']=='PASS_COMPLETE_RESTORED_PUBLIC_EXECUTION_AUDIT' and audit['numerical_cases']==435
 public_argv=reports['outer-runner.json']['argv']
 for target,reproduce in [('native-f64-clone-parent-build',False),('native-f64-clone-parent-reproduce',True)]:
  argv=['make','-n','--no-print-directory','-f','Makefile','-f',str(PREFIX/'Makefile.inc'),target,
   'HT_F64_CLONE_PARENT_BASIS='+str(B/'inputs/basis'),'HT_F64_CLONE_PARENT_AGGREGATE='+str(B/'inputs/full-aggregate.hepta'),
   'HT_F64_CLONE_PARENT_OUTPUT='+str(B/'actual-v1'),'HT_F64_CLONE_PARENT_PYTHON='+public_argv[0],'HT_F64_CLONE_PARENT_WORKERS=4']
  dry=run_record('make-dry-run-'+('reproduce'if reproduce else'build'),argv,B/'repository',120)
  commands=dry.decode().replace('\\\n','').splitlines()
  lines=[shlex.split(line)for line in commands if line.startswith('"'+public_argv[0]+'" ')]
  want=public_argv if reproduce else public_argv[:-1]
  assert len(lines)==1 and lines[0]==want,(target,lines,want)
 readme=r'''# Public F64 clone-parent view source build

This entry reconstructs the F64 clone-parent view runtime from the completed
3924-function basis. It composes the integrated scan/view lifecycle source,
permutation views, binary view gradients, bounded strided views, view matmul,
and the published dense-clone parent extension. Tensor arithmetic and reverse
propagation execute in HIA. Python checks complete source identities, supervises
the original compiler/linker, and evaluates independent scalar expectations.

## Build and reproduce

From a repository checkout containing this entry and its pinned source inputs:

```sh
make -f Makefile \
  -f tools/current_runtime/f64_clone_parent_public_v1/Makefile.inc \
  native-f64-clone-parent-reproduce \
  HT_F64_CLONE_PARENT_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_CLONE_PARENT_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_CLONE_PARENT_OUTPUT=/absolute/path/to/new-output \
  HT_F64_CLONE_PARENT_PYTHON=python3 \
  HT_F64_CLONE_PARENT_WORKERS=4
```

The output must be new. `native-f64-clone-parent-build` performs all source
stages, both cold builds and complete pair readback without numerical matrices.
The Makefile include is explicit. The repository default, old matmul entry and
old strided entry retain their separate identities and original behavior.

The profile admits 207 repository files: the 182 fixed matmul-entry inputs,
20 published clone-parent source/checker inputs, and five new entry files.
The parent profile and the entry's eleven reversible textual edits are retained.
The clone-parent source comes from commit
`39da4fefb083cecd6f2686aa6de6dc0a3a146927`; the source and checker files are unchanged.
The 19 frozen binding/test inputs match the earlier public matrices.

All 69 fixed basis materials are retained in the complete archive. Six source
stages preserve complete inverses, signatures, original source bodies outside
the explicit changes, and all 14 compiler/linker/stack limits. Both cold builds
compile all 31 units; no objects are reused. The 64 original tool processes
produce 34 byte-identical products, with both full link requests reconstructed.
Each source and numerical phase retains a 1200-second timeout. Native phases
retain the original 1200-second total, 120-second per-tool and 60-second outer
cleanup budgets. The whole invocation uses the unchanged 4980-second controller.

## New actual execution

The public Python entry completed in {elapsed:.9f} seconds: exit 0, zero stderr,
17 successful phases and 435 passing cases. The two Makefile target expansions
were independently checked against that actual invocation, without executing a
second numerical run.

| Matrix | Actual result |
| --- | ---: |
| Existing integration regressions | 260 / 260 |
| Existing F64 lifecycle cases | 52 / 52 |
| F64 strided gradients and refusal controls | 16 / 16 |
| F64 permutation gradients | 8 / 8 |
| Binary permutation gradients | 9 / 9 |
| F64 view matmul | 18 / 18 |
| Dense clone-parent views, tested at depths 1 and 2 | 36 / 36 |
| Dense clone-parent view matmul, tested at depths 1 and 2 | 36 / 36 |
| Total | 435 / 435 |

Each new matrix uses its previously published checker unchanged. The cases cover
overlap, zero strides, scalar and empty views, rank-four geometry, the existing
256-element boundary, rejected capacity and bounds, independent clone storage,
view aliasing, signed zero, sums and products, retained gradients, repeated
backward, stale Saved versions, rollback and freed-graph retries. Matmul also
covers shared and independent clone parents, identical views, vectors and batch
broadcasting. Reference values and gradients use scalar coordinate enumeration.

Both fresh native images are 13,783,040 bytes with SHA256
`6035a774219f89be4a979812e636b1885abb78b3a6a20364cb5006e270cb4a81`.
The full source is 13,008,559 bytes / 3950 functions:
`72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8`.
The reachable source is 11,867,580 bytes / 3746 functions:
`4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5`.
The 32,353 external calls and 358,816-byte maximum stack path remain within the
original bounds; the original 4,096-byte reserve remains active.

## Complete originals and independent readback

`evidence/actual-public-clone-v1` retains the complete reports, command lines,
receipts, and one exact gzip container. Its {members} original files total
{original_bytes} bytes. The {archive_bytes}-byte container has SHA256
`{archive_sha}`. Every encoded part, decoded range, original member, mode and
complete gzip stream was read back. A separate process restored every member.
A further independent reader checked all 17 receipts, fixed inputs, six source
stages, both 31-unit builds, all 34 products, both full link requests and all
eight matrix reports from the restored originals.

```sh
python3 -I -S -B tools/current_runtime/f64_clone_parent_public_v1/verify_archives.py \
  --restore /absolute/path/to/new-restore
python3 -I -S -B tools/current_runtime/f64_clone_parent_public_v1/verify_actual.py \
  --restored /absolute/path/to/new-restore/public-actual-v1
```

The restored `artifact-1` directory contains every frozen repository input and
the entry. `artifact-2/basis` contains the completed basis, and
`artifact-2/full-aggregate.hepta` contains its full source. These paths can be
supplied to a fresh invocation with an unused output directory. Restoration and
readback do not execute native tensor operations or confer a new physical
execution qualification.

## Scope

This entry admits bounded F64 views whose dense clone-parent chain ends in a
leaf. The finite matrices test clone depths 1 and 2, ranks through four and the
existing 256-element boundary. Arbitrary other nonleaf parents, other dtypes,
additional operators, device backends, distributed behavior and complete
PyTorch parity remain separate work. Existing refusal controls stay active.
No historical physical qualification is transferred, the default runtime is
not promoted, and full-rewrite acceptance remains open.
'''.format(elapsed=result['elapsed_seconds'],members=index['member_count'],original_bytes=total,archive_bytes=len(raw),archive_sha=pin(raw)['sha256'])
 write(PKG/'README.md',readme.encode())
 rows=[row(p)for p in sorted((O/'repository').rglob('*'))if p.is_file()]
 manifest=dict(schema='heptatorch.f64-clone-parent-public.complete-publication.v1',namespace=PREFIX.as_posix(),member_count=len(rows),
  members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],
  actual_cases=435,actual_phases=17,cold_builds=2,units_per_build=31,compared_products=34,source_inputs=207,fixed_inputs=69,
  complete_originals=dict(members=index['member_count'],bytes=total,archive=pin(raw)),complete_payload=True,
  native_replayed_by_publication=False,old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,refs_updated=False)
 path=PKG/'publication-manifest.json';manifest_raw=write(path,manifest);rows.append(row(path))
 write(O/'prepared-rows.json',rows);write(C/'publication-manifest.json',manifest_raw)
 outcome=dict(status='PASS_COMPLETE_PUBLIC_ENTRY_AND_435_ACTUALS',files=len(rows),bytes=sum(r['bytes']for r in rows),
  source_inputs=207,fixed_inputs=69,source_phases=6,phases=17,passed_cases=435,original_members=index['member_count'],
  original_bytes=total,archive=pin(raw),manifest=pin(manifest_raw),manifest_git_blob=row(path)['git_blob'],package=str(PKG))
 write(O/'package-result.json',outcome);write(C/'package-result.json',outcome)
 print(json.dumps(outcome,sort_keys=True))
if __name__=='__main__':main()

