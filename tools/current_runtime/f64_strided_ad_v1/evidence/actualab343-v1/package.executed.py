"""Package frozen F64 permutation code and complete successful originals."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,subprocess,sys,tarfile,time
R=Path('/workspace/scratch/d5c0a953b5f8');W=R/'HeptaTorch-root-recovery-v1';I=W/'scan-view-integration-v1';F=I/'f64-strided-ad-v1';L=R/'compatibility776_lifecycle_revalidation_v1'
OUT=Path('/run/heptatorch-f64-strided-publication-v1');PERSIST=W/'f64-strided-publication-v1'
PREFIX='tools/current_runtime/f64_strided_ad_v1';PKG=OUT/'repository'/PREFIX;E=Path('evidence/actualab343-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b;return b
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return b
def main():
 assert not OUT.exists()and not PERSIST.exists();OUT.mkdir();PERSIST.mkdir();PKG.mkdir(parents=True)
 for n in ('generate.py','generate.v1.py','prepare.py','prepare-derivation.json','ssa-renaming-inverse.json','check_native.py','verify_archives.py','README.md'):write(PKG/n,(F/n).read_bytes())
 for p in sorted((F/'delta-v2').rglob('*')):
  if p.is_file():write(PKG/'delta-v2'/p.relative_to(F/'delta-v2'),p.read_bytes())
 for n in ('run-integrated-regressions.py','run-f64-lifecycle-regressions.py','original-supervisor.py'):write(PKG/n,(I/n).read_bytes())
 write(PKG/'check_permutation.py',(I/'f64-permute-v1/check_native.py').read_bytes())
 write(PKG/'check_binary.py',(I/'f64-binary-permute-v1/check_native.py').read_bytes())
 write(PKG/E/'package.executed.py',Path(__file__).read_bytes())
 capture_archives()

def capture_archives():
 archives=[('source-v2',F/'source-archive-v2'),('native-v2',F/'native-archive-v2'),('checks16',F/'checks16-archive-v1'),('checks8',F/'checks8-archive-v1'),('checks9',F/'checks9-archive-v1'),('regressions260',F/'regressions260-archive-v1'),('f64-52',F/'f64-52-archive-v1'),('baseline16-failed',F/'baseline-archive-v1'),('native-v1-failed',F/'native-archive-v1'),('source-v1',F/'source-archive-v1')]
 wanted={'prepared-f64-strided-ad-v2/source-report.json':'source-report.json','native-f64-strided-ad-v2/report.json':'native-report.json','checks16-f64-strided-ad-v1/report.json':'checks16-report.json','checks8-f64-strided-ad-v1/report.json':'checks8-report.json','checks9-f64-strided-ad-v1/report.json':'checks9-report.json','regressions260-f64-strided-ad-v1/report.json':'regressions260-report.json','f64-52-f64-strided-ad-v1/report.json':'f64-52-report.json'}
 transfer=[];reports={};frozen={}
 for name,root in archives:
  ib=(root/'index.json').read_bytes();idx=json.loads(ib);result=json.loads((root/'result.json').read_bytes());assert result['status']in('PASS','FAIL_PROCESS_WITH_COMPLETE_ARCHIVE')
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
  transfer.append(dict(name=name,archive=pin(raw),index_path=(folder/'index.json').as_posix(),index=pin(ib),member_count=idx['member_count'],original_bytes=total,parts=parts))
 write(PKG/E/'archive-transfer.json',dict(schema='heptatorch.f64-strided-view.complete-originals-transfer.v1',archives=transfer,native_replayed_by_publication=False))
 finish(reports,frozen,transfer)

def finish(reports,frozen,transfer):
 assert len(reports)==7
 source=reports['source-report.json'];native=reports['native-report.json']
 assert source['source']['sha256']=='926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8'
 assert source['full_source']['sha256']=='d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e'
 assert len(source['changed_functions'])==3 and len(source['new_functions'])==2
 assert source['full_functions']==3949 and source['projected_functions']==3745
 assert native['native']==dict(bytes=13770752,sha256='ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626')
 assert native['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and native['tool_processes']==32
 for name,total in [('checks16-report.json',16),('checks8-report.json',8),('checks9-report.json',9)]:
  j=reports[name];assert j['status']=='PASS'and j['passed']==j['total']==total and j['native']==native['native']
 reg=reports['regressions260-report.json'];assert reg['status']=='PASS'and reg['expected_cases']==260 and reg['native_before']==reg['native_after']==native['native']
 f64=reports['f64-52-report.json'];assert f64['status']=='PASS'and f64['expected_cases']==52 and f64['native']==native['native']
 for relative,want in reg['executed_sources'].items():assert pin((PKG/'frozen-test-repository'/relative).read_bytes())==want
 for text,want in f64['sources'].items():
  rel=Path(text).relative_to(W/'repository');assert pin((PKG/'frozen-test-repository'/rel).read_bytes())==want
 summary=dict(schema='heptatorch.f64-strided-view.published-scope.v1',status='PASS_DECLARED_SCOPE',source=source['source'],full_source=source['full_source'],native=native['native'],parent_source=source['previous_source'],parent_full_source=source['full_previous'],changed_functions=source['changed_functions'],new_functions=source['new_functions'],full_functions=3949,projected_functions=3745,units=31,successful_native_cold_builds=1,native_build_attempts=2,successful_build_tool_processes=32,limits=source['limits'],stack=native['stack'],external_calls=source['external_calls'],suites=dict(regressions260=260,f64_lifecycle52=52,permutation_vjp8=8,binary_permutation_vjp9=9,strided_vjp16=16),passed_cases=345,expected_cases=345,frozen_test_sources=frozen,scope=dict(dtype='F64',parent='dense tracked leaf',maximum_rank=4,maximum_parent_count=256,maximum_view_count=256,view_addresses='within the parent logical address set',direct_as_strided=True,overlapping_gradient_scatter=True),baseline_new_matrix=dict(passed=1,total=16,native='ee294e5464c3b3f03e06faaf0436f7224775d01e933bf9b4f32d66dd16acac4e'),full_pytorch_rewrite_complete=False,old_physical_qualification_transferred=False,historical_missing_originals_restored=False,complete_archive_members=sum(x['member_count']for x in transfer),complete_original_bytes=sum(x['original_bytes']for x in transfer))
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
 manifest=dict(schema='heptatorch.f64-strided-view.source-and-complete-actual-publication.v1',member_count=len(rows),members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],native_replayed_by_publication=False,refs_updated=False)
 p=PKG/'publication-manifest.json';b=write(p,manifest)
 rows.append(dict(path=p.relative_to(OUT/'repository').as_posix(),source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 write(PERSIST/'prepared-rows.json',rows);write(PERSIST/'publication-manifest.json',b)
 result=dict(status='PASS_COMPLETE_F64_SOURCE_AND_345_CASE_PACKET',files=len(rows),bytes=sum(x['bytes']for x in rows),original_members=actual['members'],original_bytes=actual['original_bytes'],manifest=pin(b),package=str(PKG),persistent=str(PERSIST))
 write(PERSIST/'package-result.json',result);print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
