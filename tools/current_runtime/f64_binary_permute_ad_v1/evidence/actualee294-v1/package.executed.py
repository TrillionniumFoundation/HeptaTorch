"""Package frozen F64 permutation code and complete successful originals."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,subprocess,sys,tarfile,time
R=Path('/workspace/scratch/d5c0a953b5f8');W=R/'HeptaTorch-root-recovery-v1';I=W/'scan-view-integration-v1';F=I/'f64-binary-permute-v1';L=R/'compatibility776_lifecycle_revalidation_v1'
OUT=Path('/run/heptatorch-f64-binary-permute-publication-v1');PERSIST=Path('/run/heptatorch-f64-binary-publication-work-v1/publication-control')
PREFIX='tools/current_runtime/f64_binary_permute_ad_v1';PKG=OUT/'repository'/PREFIX;E=Path('evidence/actualee294-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b;return b
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return b
def main():
 assert not OUT.exists()and not PERSIST.exists();OUT.mkdir();PERSIST.mkdir();PKG.mkdir(parents=True)
 for n in('generate.py','prepare.py','check_native.py'):write(PKG/n,(F/n).read_bytes())
 write(PKG/'check_parent8.py',(I/'f64-permute-v1/check_native.py').read_bytes())
 for n in('prepare-derivation.json','recover-native-archive.py'):write(PKG/n,(F/n).read_bytes())
 for p in sorted((F/'archive-recovery-control-v1').iterdir()):
  if p.is_file():write(PKG/E/'native-archive-recovery-control'/p.name,p.read_bytes())
 for p in sorted((F/'delta-v1').rglob('*')):
  if p.is_file():write(PKG/'delta-v1'/p.relative_to(F/'delta-v1'),p.read_bytes())
 for n in('run-integrated-regressions.py','run-f64-lifecycle-regressions.py','original-supervisor.py'):write(PKG/n,(I/n).read_bytes())
 write(PKG/'verify_archives.py',Path('/run/heptatorch-f64-binary-publication-work-v1/verify_archives.py').read_bytes())
 write(PKG/'README.md',Path('/run/heptatorch-f64-binary-publication-work-v1/README.md').read_bytes())
 write(PKG/E/'package.executed.py',Path(__file__).read_bytes())
 write(PKG/E/'publication-derivation.json',Path('/run/heptatorch-f64-binary-publication-work-v1/initial-derivation.json').read_bytes())
 for n in('run_native.py','cases.py','basis-shape-runner.py'):write(PKG/'lifecycle-tests/original22'/n,(R/'compatibility776_scan_lifecycle_v1'/n).read_bytes())
 for p in sorted((L/'f64-controls-reconstructed-v3').iterdir()):
  if p.is_file():write(PKG/'lifecycle-tests/f64controls4'/p.name,p.read_bytes())
 write(PKG/'lifecycle-tests/run_once.py',(L/'run_once.py').read_bytes())
 write(PKG/E/'frozen-binding-source-identity.json',(L/'native588-inputs-v1/binding-source-identity.json').read_bytes())
 capture_archives()

def capture_archives():
 archives=[('source-failed-v1',F/'source-archive-v1','FAIL_PROCESS_WITH_COMPLETE_ARCHIVE'),('source-v2',F/'source-archive-v2','PASS'),('native-recovered-v1',F/'native-archive-recovered-v1','PASS_ARCHIVE_RECOVERY_ORIGINAL_PROCESS_ONLY'),('baseline9',F/'baseline-archive-v1','FAIL_PROCESS_WITH_COMPLETE_ARCHIVE'),('checks9',F/'checks9-archive-v1','PASS'),('checks8',F/'checks8-archive-v1','PASS'),('regressions260',F/'regressions260-archive-v1','PASS'),('f64-52',F/'f64-52-archive-v1','PASS'),('lifecycle26',L/'nativeee294-custody-v1','PASS')]
 wanted={'checks9-binary-baseline-v1/report.json':'baseline9-report.json','checks9-f64-binary-permute-v1/report.json':'checks9-report.json','prepared-f64-binary-permute-v2/source-report.json':'source-report.json','native-f64-binary-permute-v1/report.json':'native-report.json','checks8-f64-binary-permute-v1/report.json':'checks8-report.json','regressions260-f64-binary-permute-v1/report.json':'regressions260-report.json','f64-52-f64-binary-permute-v1/report.json':'f64-52-report.json','nativeee294-original22-v1/actual/report.json':'original22-report.json','nativeee294-f64controls4-v3/actual/report.json':'f64controls4-report.json'}
 transfer=[];reports={};frozen={}
 for name,root,expected_status in archives:
  ib=(root/'index.json').read_bytes();idx=json.loads(ib);result=json.loads((root/'result.json').read_bytes());assert result['status']==expected_status
  raw=(root/'complete-originals.tar.gz').read_bytes();assert pin(raw)==idx['archive']==result['archive']
  expected={r['path']:r for r in idx['members']};assert len(expected)==idx['member_count'];seen=set();total=0
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as t:
   for m in t:
    assert m.isfile()and m.name in expected and m.name not in seen
    row=expected[m.name];b=t.extractfile(m).read();assert pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode']
    seen.add(m.name);total+=len(b)
    for suffix,target in wanted.items():
     if row['source'].endswith('/'+suffix):write(PKG/E/'reports'/target,b);reports[target]=json.loads(b)
    marker='artifact-0/executed-sources/'
    if name in('regressions260','f64-52')and m.name.startswith(marker):
     rel=m.name[len(marker):];assert rel.endswith('.py')and '..'not in Path(rel).parts
     write(PKG/'frozen-test-repository'/rel,b)
     assert rel not in frozen or frozen[rel]==pin(b);frozen[rel]=pin(b)
  assert seen==set(expected)and total==idx['original_bytes']
  with gzip.GzipFile(fileobj=io.BytesIO(raw))as z:
   while z.read(1024*1024):pass
  folder=E/'archives'/name;write(PKG/folder/'index.json',ib);write(PKG/folder/'result.json',(root/'result.json').read_bytes());parts=[]
  for i,offset in enumerate(range(0,len(raw),180000)):
   decoded=raw[offset:offset+180000];encoded=base64.b64encode(decoded);rel=folder/'parts'/(str(i).zfill(5)+'.b64');write(PKG/rel,encoded)
   parts.append(dict(path=rel.as_posix(),offset=offset,decoded=pin(decoded),encoded=pin(encoded)))
  assert(root/'complete-originals.tar.gz').read_bytes()==raw
  transfer.append(dict(name=name,process_result_status=result['status'],process_success=idx.get('process_success'),original_exit_code=result.get('exit_code'),archive=pin(raw),index_path=(folder/'index.json').as_posix(),index=pin(ib),member_count=idx['member_count'],original_bytes=total,parts=parts))
 write(PKG/E/'archive-transfer.json',dict(schema='heptatorch.f64-binary-permutation.complete-originals-transfer.v1',archives=transfer,native_replayed_by_publication=False))
 finish(reports,frozen,transfer)

def finish(reports,frozen,transfer):
 assert len(reports)==9
 source=reports['source-report.json'];native=reports['native-report.json']
 assert source['source']['sha256']=='b217d6dd49a0024ace0bfd92a5c908cb6ab5d79228a9e9a76336bb3595bb6e2c'
 assert source['full_source']['sha256']=='62e39003d35c1521ea7e69b68270e8735f33d26fb8bc52ac7a41527e36b496a3'
 assert len(source['changed_functions'])==4 and len(source['new_functions'])==2
 assert source['full_functions']==3947 and source['projected_functions']==3743
 assert native['native']==dict(bytes=13766656,sha256='ee294e5464c3b3f03e06faaf0436f7224775d01e933bf9b4f32d66dd16acac4e')
 assert native['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and native['tool_processes']==32
 for n,total in [('checks9-report.json',9),('checks8-report.json',8),('original22-report.json',22),('f64controls4-report.json',4)]:
  j=reports[n];assert j['status']=='PASS'and j['passed']==j['total']==total
  assert j.get('native',j.get('native_before'))==native['native']
 baseline=reports['baseline9-report.json'];assert baseline['status']=='FAIL'and baseline['passed']==0 and baseline['total']==9
 assert baseline['native']['sha256']=='588ccc7ceb21c4c1410dac826f0d4ef3531804d88537640669fa7f93785570aa'
 assert all('status 5' in r['error']for r in baseline['cases'])
 checker=str(F/'check_native.py');assert baseline['sources'][checker]==reports['checks9-report.json']['sources'][checker]==pin((PKG/'check_native.py').read_bytes())
 reg=reports['regressions260-report.json'];assert reg['status']=='PASS'and reg['expected_cases']==260 and reg['native_before']==reg['native_after']==native['native']
 f64=reports['f64-52-report.json'];assert f64['status']=='PASS'and f64['expected_cases']==52 and f64['native']==native['native']
 for relative,want in reg['executed_sources'].items():assert pin((PKG/'frozen-test-repository'/relative).read_bytes())==want
 for text,want in f64['sources'].items():
  rel=Path(text).relative_to(W/'repository');assert pin((PKG/'frozen-test-repository'/rel).read_bytes())==want
 for p in (L/'native588-inputs-v1/bindings/python/heptatorch').glob('*.py'):
  assert(PKG/'frozen-test-repository/bindings/python/heptatorch'/p.name).read_bytes()==p.read_bytes()
 summary=dict(schema='heptatorch.f64-binary-permutation.published-scope.v1',status='PASS_DECLARED_SCOPE',baseline_unchanged_checker=True,baseline_passed=0,baseline_total=9,baseline_native=baseline['native'],baseline_status='FAIL',archive_process_results={r['name']:r['process_result_status']for r in transfer},
  source=source['source'],full_source=source['full_source'],native=native['native'],
  parent_source=source['previous_source'],parent_full_source=source['full_previous'],
  changed_functions=source['changed_functions'],new_functions=source['new_functions'],
  full_functions=3947,projected_functions=3743,units=31,native_cold_builds=1,tool_processes=32,
  limits=source['limits'],stack=native['stack'],external_calls=source['external_calls'],
  suites=dict(regressions260=260,f64_lifecycle52=52,binary_permutation9=9,permutation_vjp8=8,original22=22,frozen_reconstructed_f64controls4=4),
  passed_cases=355,expected_cases=355,frozen_test_sources=frozen,
  scope=dict(dtype='F64',operand='dense tracked leaf or admitted leaf permutation view',maximum_rank=4,maximum_count=256),
  binary_operations_on_admitted_permutation_views=True,permutations_of_arbitrary_binary_results_qualified=False,full_pytorch_rewrite_complete=False,
  old_physical_qualification_transferred=False,historical_missing_originals_restored=False,
  complete_archive_members=sum(x['member_count']for x in transfer),
  complete_original_bytes=sum(x['original_bytes']for x in transfer))
 write(PKG/E/'summary.json',summary);write(PERSIST/'scope-summary.json',summary)
 verify(summary)

def verify(summary):
 report_path=PKG/E/'archive-verification.json'
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_archives.py'),'--package',str(PKG),'--report',str(report_path)]
 write(PERSIST/'verifier-request.json',dict(argv=argv,timeout_seconds=1200,native_executed=False))
 begin=time.monotonic();r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,check=False)
 write(PERSIST/'verifier-stdout.bin',r.stdout);write(PERSIST/'verifier-stderr.bin',r.stderr)
 terminal=dict(exit_code=r.returncode,seconds=time.monotonic()-begin,stdout=pin(r.stdout),stderr=pin(r.stderr),native_executed=False)
 write(PERSIST/'verifier-terminal.json',terminal)
 assert r.returncode==0 and not r.stderr
 actual=json.loads(report_path.read_bytes());assert actual['status']=='PASS'and actual['members']==summary['complete_archive_members']
 write(PERSIST/'archive-verification.json',report_path.read_bytes())
 for n in('verifier-request.json','verifier-stdout.bin','verifier-stderr.bin','verifier-terminal.json'):write(PKG/E/n,(PERSIST/n).read_bytes())
 rows=[]
 for p in sorted((OUT/'repository').rglob('*')):
  if p.is_file():
   b=p.read_bytes();b.decode('utf-8');rows.append(dict(path=p.relative_to(OUT/'repository').as_posix(),source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 manifest=dict(schema='heptatorch.f64-binary-permutation.source-and-complete-actual-publication.v1',member_count=len(rows),members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],native_replayed_by_publication=False,refs_updated=False)
 p=PKG/'publication-manifest.json';b=write(p,manifest)
 rows.append(dict(path=p.relative_to(OUT/'repository').as_posix(),source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 write(PERSIST/'prepared-rows.json',rows);write(PERSIST/'publication-manifest.json',b)
 result=dict(status='PASS_COMPLETE_F64_SOURCE_AND_355_CASE_PACKET',files=len(rows),bytes=sum(x['bytes']for x in rows),original_members=actual['members'],original_bytes=actual['original_bytes'],manifest=pin(b),package=str(PKG),persistent=str(PERSIST))
 write(PERSIST/'package-result.json',result);print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
