"""Package the new public entry, actual run, and complete archived originals."""
from pathlib import Path
import base64,gzip,hashlib,io,json,lzma,os,shlex,stat,subprocess,sys,tarfile,time
B=Path('/run/heptatorch-f64-clone-dirty-public-v1')
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
C=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-clone-dirty-public-custody-v1')
O=B/'publication-v2'
PREFIX=Path('tools/current_runtime/f64_clone_dirty_public_v1')
PKG=O/'repository'/PREFIX
E=Path('evidence/actual-public-clone-dirty-v1')
RESTORE=B/'independent-restored-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def file_pin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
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
 assert file_pin(C/'complete-originals.tar.gz')==result['archive']==index['archive']
 recovery=json.loads((C/'post-reset-input-recovery.json').read_bytes())
 assert recovery['status']=='PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_SELECTED_INPUT_RECOVERY'
 assert recovery['original_archive']==index['archive'] and not recovery['original_physical_identities_restored']
 assert index['process_success'] and index['complete_member_readback'] and index['complete_population_unchanged']
 expected={r['path']:r for r in index['members']};seen=set();total=0
 assert len(expected)==len(index['members'])==index['member_count']
 O.mkdir();PKG.mkdir(parents=True)
 source=B/'repository'/PREFIX
 for p in sorted(source.rglob('*')):
  if p.is_file():write(PKG/p.relative_to(source),p.read_bytes())
 profile_raw=(PKG/'profile.json').read_bytes();profile=json.loads(profile_raw)
 assert len(profile['files'])==242
 for r in profile['files']:assert pin((B/'repository'/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')}
 write(PKG/E/'package.executed.py',Path(__file__).read_bytes())
 for name in ['verify_archives.py','verify_actual.py']:
  write(PKG/name,(B/'publisher'/name).read_bytes())
 for name in ['parent-verify-actual.py','actual-auditor-derivation.json','derive_auditor.py','derive_package.py','parent-package.py','package-derivation.json','README.template.md','README.template.initial.md','package.py','derive_package_resume.py','package-resume-derivation.json','initial-packaging-interruption.json','post-reset-input-recovery.json','recover-packaging.py','recover-packaging.syntax-error.py','publisher-sources-index.json']:
  write(PKG/E/'publication-source'/name,(B/'publisher'/name).read_bytes())
 source_stages=['source-integrated']+['source-'+r['name']for r in profile['stages']]
 native_stages=['native-first','native-second']
 matrices=[('strided16',16),('permutation8',8),('binary9',9),('regressions260',260),('f64-lifecycle52',52),('matmul18',18),('clone36',36),('clone-matmul36',36),('dirty32',32),('lifecycle22',22),('f64-controls4',4),('interactions42',42)]
 wanted={'artifact-0/report.json':'actual-report.json','artifact-0/paired-readback.json':'paired-readback.json','control/runner.json':'outer-runner.json','control/terminal.json':'outer-terminal.json'}
 for n in source_stages:wanted['artifact-0/'+n+'/source-report.json']=n+'-report.json'
 for n in native_stages+['numerical-'+n for n,c in matrices]:
  auxiliary=n in('numerical-lifecycle22','numerical-f64-controls4')
  wanted['artifact-0/'+n+('/receipt.json'if auxiliary else '/report.json')]=n+'-report.json'
  if auxiliary:wanted['artifact-0/'+n+'/actual/report.json']=n+'-nested-report.json'
 reports={}
 with tarfile.open(C/'complete-originals.tar.gz',mode='r|gz')as archive:
  for member in archive:
   assert member.isfile() and member.name in expected and member.name not in seen
   r=expected[member.name];b=archive.extractfile(member).read()
   assert pin(b)=={k:r[k]for k in('bytes','sha256')} and member.mode==r['mode']
   # The original controller already pinned these physical records.
   # Its /run originals were lost after reset; only archive bytes and modes
   # are reverified here. New restored inodes never replace old metadata.
   assert len(r['physical'])==6 and r['physical'][2]==len(b) and r['physical'][5]==member.mode
   seen.add(member.name);total+=len(b)
   if member.name in wanted:
    n=wanted[member.name];write(PKG/E/'reports'/n,b);reports[n]=json.loads(b)
 assert seen==set(expected) and total==index['original_bytes'] and len(reports)==len(wanted)==27
 gzip_identity=file_pin(C/'complete-originals.tar.gz')
 xz_dir=B/'xz-transfer-v2';xz_dir.mkdir(exist_ok=False)
 xz_path=xz_dir/'complete-originals.tar.xz'
 h=hashlib.sha256();raw_size=0
 with gzip.open(C/'complete-originals.tar.gz','rb')as original,lzma.open(xz_path,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1)as output:
  while True:
   b=original.read(1048576)
   if not b:break
   output.write(b);h.update(b);raw_size+=len(b)
 raw_tar=dict(bytes=raw_size,sha256=h.hexdigest())
 verify_hash=hashlib.sha256();verify_size=0
 with gzip.open(C/'complete-originals.tar.gz','rb')as original,lzma.open(xz_path,'rb')as transported:
  while True:
   left=original.read(1048576);right=transported.read(1048576)
   assert left==right
   if not left:break
   verify_hash.update(left);verify_size+=len(left)
 assert dict(bytes=verify_size,sha256=verify_hash.hexdigest())==raw_tar
 assert file_pin(C/'complete-originals.tar.gz')==gzip_identity
 assert raw_tar==recovery['original_raw_tar']
 raw=xz_path.read_bytes()
 equivalence=dict(schema='heptatorch.f64-clone-dirty-public.original-container-equivalence.v1',status='PASS_COMPLETE_RAW_TAR_BYTE_EQUALITY',
  original_gzip=gzip_identity,xz=pin(raw),raw_tar=raw_tar,original_members=index['member_count'],original_bytes=total,
  original_gzip_preserved_path=str(C/'complete-originals.tar.gz'),original_gzip_preserved=True,
  original_gzip_bytes_in_Git=False,raw_tar_compared_byte_for_byte=True,original_member_bytes_and_modes_unchanged=True,native_executed=False,
  original_run_directory_lost_after_executor_reset=True,original_physical_identities_restored=False,
  initial_packaging_exit_code=137,initial_exit_reason_not_proven=True,xz_preset=1)
 write(PKG/E/'container-equivalence.json',equivalence);write(C/'container-equivalence.json',equivalence)
 actual=reports['actual-report.json'];pair=reports['paired-readback.json']
 assert actual['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_535_CASES' and actual['numerical_cases']==535
 assert len(actual['phases'])==22 and actual['native']==profile['native'] and actual['profile']==pin(profile_raw)
 assert actual['source']==profile['projected_source'] and actual['full_source']==profile['full_source']
 assert pair['compared_native_products']==34 and pair['complete_link_requests_reconstructed']==2
 folder=E/'archives/public-actual-v1'
 write(PKG/folder/'index.json',index_raw);write(PKG/folder/'result.json',(C/'result.json').read_bytes())
 parts=[]
 for i,offset in enumerate(range(0,len(raw),180000)):
  b=raw[offset:offset+180000];encoded=base64.b64encode(b)
  rel=folder/'parts'/(str(i).zfill(5)+'.b64');write(PKG/rel,encoded)
  parts.append(dict(path=rel.as_posix(),offset=offset,decoded=pin(b),encoded=pin(encoded)))
 transfer=dict(schema='heptatorch.f64-clone-dirty-public.complete-originals-xz-transfer.v1',archives=[dict(name='public-actual-v1',transport='xz-of-identical-original-raw-tar',archive=pin(raw),original_gzip=gzip_identity,raw_tar=raw_tar,index_path=(folder/'index.json').as_posix(),index=pin(index_raw),member_count=len(seen),original_bytes=total,parts=parts)],native_replayed_by_publication=False)
 write(PKG/E/'archive-transfer.json',transfer)
 for n in ['derive_entry.py','derivation-result.json','Git-ng-manifest.txt','frozen535-sources-before.json','frozen535-sources-after.json','original535-controller.py','original535-report.json','composition-report.json']:
  write(PKG/E/'preparation'/n,(B/'preparation'/n).read_bytes())
 verify_report=PKG/E/'archive-verification.json'
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_archives.py'),'--package',str(PKG),'--original-gzip',str(C/'complete-originals.tar.gz'),'--restore',str(RESTORE),'--report',str(verify_report)]
 run_record('archive-verifier-execution',argv,O)
 verified=json.loads(verify_report.read_bytes())
 assert verified['status']=='PASS' and verified['members']==index['member_count'] and verified['original_bytes']==total
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_actual.py'),'--package',str(PKG),'--restored',str(RESTORE/'public-actual-v1'),'--report',str(PKG/E/'restored-actual-audit.json')]
 run_record('actual-audit-execution',argv,O)
 audit=json.loads((PKG/E/'restored-actual-audit.json').read_bytes());assert audit['status']=='PASS_COMPLETE_RESTORED_PUBLIC_EXECUTION_AUDIT' and audit['numerical_cases']==535
 public_argv=reports['outer-runner.json']['argv']
 for target,reproduce in [('native-f64-clone-dirty-build',False),('native-f64-clone-dirty-reproduce',True)]:
  argv=['make','-n','--no-print-directory','-f','Makefile','-f',str(PREFIX/'Makefile.inc'),target,
   'HT_F64_CLONE_DIRTY_BASIS='+str(B/'inputs/basis'),'HT_F64_CLONE_DIRTY_AGGREGATE='+str(B/'inputs/full-aggregate.hepta'),
   'HT_F64_CLONE_DIRTY_OUTPUT='+str(B/'actual-v1'),'HT_F64_CLONE_DIRTY_PYTHON='+public_argv[0],'HT_F64_CLONE_DIRTY_WORKERS=4']
  dry=run_record('make-dry-run-'+('reproduce'if reproduce else'build'),argv,B/'repository',120)
  commands=dry.decode().replace('\\\n','').splitlines()
  lines=[shlex.split(line)for line in commands if line.startswith('"'+public_argv[0]+'" ')]
  want=public_argv if reproduce else public_argv[:-1]
  assert len(lines)==1 and lines[0]==want,(target,lines,want)
 readme=(B/'publisher/README.template.md').read_text().format(elapsed=result['elapsed_seconds'],members=index['member_count'],original_bytes=total,archive_bytes=len(raw),archive_sha=pin(raw)['sha256'],gzip_bytes=gzip_identity['bytes'],gzip_sha=gzip_identity['sha256'],raw_tar_bytes=raw_tar['bytes'],raw_tar_sha=raw_tar['sha256'])
 write(PKG/'README.md',readme.encode())
 rows=[row(p)for p in sorted((O/'repository').rglob('*'))if p.is_file()]
 manifest=dict(schema='heptatorch.f64-clone-dirty-public.complete-publication.v1',namespace=PREFIX.as_posix(),member_count=len(rows),
  members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],
  actual_cases=535,actual_phases=22,cold_builds=2,units_per_build=31,compared_products=34,source_inputs=242,fixed_inputs=69,
  complete_originals=dict(members=index['member_count'],bytes=total,archive=pin(raw),original_gzip=gzip_identity,raw_tar=raw_tar),complete_payload=True,
  transport='xz-of-identical-original-raw-tar',original_gzip_preserved=True,original_gzip_bytes_in_Git=False,
  native_replayed_by_publication=False,old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,refs_updated=False,
  original_run_directory_lost_after_executor_reset=True,original_physical_identities_restored=False,
  initial_packaging_exit_code=137,initial_exit_reason_not_proven=True,xz_preset=1)
 path=PKG/'publication-manifest.json';manifest_raw=write(path,manifest);rows.append(row(path))
 write(O/'prepared-rows.json',rows);write(C/'publication-manifest.json',manifest_raw)
 outcome=dict(status='PASS_COMPLETE_PUBLIC_ENTRY_AND_535_ACTUALS',files=len(rows),bytes=sum(r['bytes']for r in rows),
  source_inputs=242,fixed_inputs=69,source_phases=7,phases=22,passed_cases=535,original_members=index['member_count'],
  original_bytes=total,archive=pin(raw),original_gzip=gzip_identity,raw_tar=raw_tar,manifest=pin(manifest_raw),manifest_git_blob=row(path)['git_blob'],package=str(PKG))
 write(O/'package-result.json',outcome);write(C/'package-result.json',outcome)
 print(json.dumps(outcome,sort_keys=True))
if __name__=='__main__':main()

