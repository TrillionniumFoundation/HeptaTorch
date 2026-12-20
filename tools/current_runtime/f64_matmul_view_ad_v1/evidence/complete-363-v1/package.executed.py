"""Publish complete frozen matmul-view originals without replaying any producer."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,subprocess,sys,tarfile,time

R=Path('/workspace/scratch/d5c0a953b5f8')
W=R/'HeptaTorch-root-recovery-v1'; I=W/'scan-view-integration-v1'
F=W/'f64-matmul-view-ad-v1'; C=Path('/run/heptatorch-f64-matmul-view-custody-v1')
WORK=Path('/run/heptatorch-f64-matmul-publication-work-v1')
OUT=Path('/run/heptatorch-f64-matmul-complete-publication-v1')
CONTROL=WORK/'publication-control'
PREFIX='tools/current_runtime/f64_matmul_view_ad_v1'
PKG=OUT/'repository'/PREFIX; E=Path('evidence/complete-363-v1')

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitblob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b;return b
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return b

def main():
 assert not OUT.exists()and not CONTROL.exists()
 OUT.mkdir();CONTROL.mkdir();PKG.mkdir(parents=True)
 prior=json.loads((F/'source-publication-prepared-rows.json').read_bytes())
 assert len(prior)==24
 for row in prior:
  b=Path(row['source']).read_bytes()
  assert pin(b)=={k:row[k]for k in('bytes','sha256')}and gitblob(b)==row['git_blob']
  assert row['mode']=='100644'and row['path'].startswith(PREFIX+'/')
  write(OUT/'repository'/row['path'],b)
 assert(PKG/'README.md').read_bytes()==(F/'README.md').read_bytes()
 write(PKG/E/'prior-source-publication-rows.json',(F/'source-publication-prepared-rows.json').read_bytes())
 for p in sorted((F/'delta-v1').rglob('*')):
  if p.is_file():write(PKG/E/'historical-source/delta-v1'/p.relative_to(F/'delta-v1'),p.read_bytes())
 for n in('run-integrated-regressions.py','run-f64-lifecycle-regressions.py','original-supervisor.py'):
  write(PKG/n,(I/n).read_bytes())
 for n in('verify_archives.py','verifier-derivation.json'):
  write(PKG/n,(WORK/n).read_bytes())
 write(PKG/E/'README.md',(WORK/'README.md').read_bytes())
 write(PKG/E/'package.executed.py',Path(__file__).read_bytes())
 capture(prior)

def capture(prior):
 archives=[
  ('baseline18',F/'baseline-archive-v1','FAIL_PROCESS_WITH_COMPLETE_ARCHIVE'),
  ('source-v1',F/'source-archive-v1','PASS'),
  ('source-v2',C/'source-archive-v2','PASS'),
  ('native-startup-failed-v1',C/'native-archive-v1','FAIL_PROCESS_WITH_COMPLETE_ARCHIVE'),
  ('native-v2',C/'native-archive-v2','PASS'),
  ('native-v3',C/'native-archive-v3','PASS'),
  ('checks18-failed-v1',C/'checks18-archive-v1','FAIL_PROCESS_WITH_COMPLETE_ARCHIVE'),
  ('checks18-v2',C/'checks18-archive-v2','PASS'),
  ('strided16',C/'strided16-archive-v1','PASS'),
  ('permutation8',C/'permutation8-archive-v1','PASS'),
  ('binary9',C/'binary9-archive-v1','PASS'),
  ('regressions260',C/'regressions260-archive-v1','PASS'),
  ('f64-52',C/'f64-52-archive-v1','PASS')]
 reports={};frozen={};transfer=[]
 for name,root,status in archives:
  ib=(root/'index.json').read_bytes();idx=json.loads(ib)
  rb=(root/'result.json').read_bytes();result=json.loads(rb);assert result['status']==status
  raw=(root/'complete-originals.tar.gz').read_bytes();assert pin(raw)==idx['archive']==result['archive']
  assert idx['complete_member_readback']and idx['complete_population_unchanged']and not idx['native_replayed_by_archive']
  expected={r['path']:r for r in idx['members']};assert len(expected)==idx['member_count']
  seen=set();total=0
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as t:
   for m in t:
    assert m.isfile()and m.name in expected and m.name not in seen
    row=expected[m.name];b=t.extractfile(m).read()
    assert pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode']
    seen.add(m.name);total+=len(b)
    target='artifact-0/source-report.json'if name.startswith('source-')else'artifact-0/report.json'
    if m.name==target:
     reports[name]=json.loads(b);write(PKG/E/'reports'/(name+'.json'),b)
    marker='artifact-0/executed-sources/'
    if name in('regressions260','f64-52')and m.name.startswith(marker):
     rel=m.name[len(marker):];assert rel.endswith('.py')and '..'not in Path(rel).parts
     write(PKG/'frozen-test-repository'/rel,b)
     assert rel not in frozen or frozen[rel]==pin(b);frozen[rel]=pin(b)
    if name in('strided16','permutation8','binary9')and m.name=='artifact-0/executed-sources/0-check_native.py':
     write(PKG/'frozen-runners'/('check_'+name+'.py'),b)
  assert seen==set(expected)and total==idx['original_bytes']
  with gzip.GzipFile(fileobj=io.BytesIO(raw))as z:
   while z.read(1024*1024):pass
  folder=E/'archives'/name;write(PKG/folder/'index.json',ib);write(PKG/folder/'result.json',rb)
  parts=[]
  for i,offset in enumerate(range(0,len(raw),180000)):
   decoded=raw[offset:offset+180000];encoded=base64.b64encode(decoded)
   rel=folder/'parts'/(str(i).zfill(5)+'.b64');write(PKG/rel,encoded)
   parts.append(dict(path=rel.as_posix(),offset=offset,decoded=pin(decoded),encoded=pin(encoded)))
  assert(root/'complete-originals.tar.gz').read_bytes()==raw
  transfer.append(dict(name=name,process_result_status=result['status'],process_success=idx['process_success'],original_exit_code=result['exit_code'],archive=pin(raw),index_path=(folder/'index.json').as_posix(),index=pin(ib),member_count=idx['member_count'],original_bytes=total,parts=parts))
 assert len(transfer)==13 and len(reports)==12
 write(PKG/E/'archive-transfer.json',dict(schema='heptatorch.f64-matmul-view.complete-originals-transfer.v1',archives=transfer,native_replayed_by_publication=False))
 finish(prior,reports,frozen,transfer)

def finish(prior,reports,frozen,transfer):
 source=reports['source-v2'];native=reports['native-v3']
 assert source['source']==dict(bytes=11857640,sha256='717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b')
 assert source['full_source']==dict(bytes=12998619,sha256='c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52')
 assert set(source['changed_functions'])=={'f64mmad2806_leaf_base','f64mmunary2845_input_check','trainingf64_input_layout_step'}and source['new_functions']==[]
 assert source['full_functions']==3949 and source['projected_functions']==3745 and source['current_unit_count']==31 and source['whole_function_relocations']==[]
 assert source['external_calls']==32337 and source['limits']==native['limits']
 assert native['source']==source['source']and native['full_source']==source['full_source']
 assert native['native']==dict(bytes=13774848,sha256='393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91')
 assert native['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and native['tool_processes']==32 and not native['object_reuse']
 baseline=reports['baseline18'];failed=reports['checks18-failed-v1']
 assert baseline['status']=='FAIL'and baseline['passed']==0 and baseline['total']==18
 assert baseline['native']['sha256']=='ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626'
 assert all('status 7'in c['error']for c in baseline['cases'])
 assert failed['status']=='FAIL'and failed['passed']==1 and failed['total']==18
 assert failed['native']==reports['native-v2']['native']and failed['native']!=native['native']
 checker=str(F/'check_native.py');checkpin=pin((PKG/'check_native.py').read_bytes())
 assert baseline['sources'][checker]==failed['sources'][checker]==reports['checks18-v2']['sources'][checker]==checkpin
 for n,total in [('checks18-v2',18),('strided16',16),('permutation8',8),('binary9',9)]:
  j=reports[n];assert j['status']=='PASS'and j['passed']==j['total']==total and j['native']==native['native']and j['all_inputs_unchanged']
 reg=reports['regressions260'];assert reg['status']=='PASS'and reg['expected_cases']==260 and reg['native_before']==reg['native_after']==native['native']
 f64=reports['f64-52'];assert f64['status']=='PASS'and f64['expected_cases']==52 and f64['native']==native['native']
 for relative,want in reg['executed_sources'].items():assert pin((PKG/'frozen-test-repository'/relative).read_bytes())==want
 for text,want in f64['sources'].items():
  rel=Path(text).relative_to(W/'repository');assert pin((PKG/'frozen-test-repository'/rel).read_bytes())==want
 published={'source-report.json':'source-v2','native-report.json':'native-v3','matmul18-report.json':'checks18-v2','strided16-report.json':'strided16','permutation8-report.json':'permutation8','binary9-report.json':'binary9','regressions260-report.json':'regressions260','f64-52-report.json':'f64-52'}
 for old,new in published.items():assert(PKG/'evidence/source-and-363-v1'/old).read_bytes()==(PKG/E/'reports'/(new+'.json')).read_bytes()
 summary=dict(schema='heptatorch.f64-matmul-view.complete-published-scope.v1',status='PASS_DECLARED_363_CASE_SCOPE',
  source=source['source'],full_source=source['full_source'],native=native['native'],parent_source=source['previous_source'],parent_full_source=source['full_previous'],
  changed_functions=source['changed_functions'],new_functions=[],whole_function_relocations=[],full_functions=3949,projected_functions=3745,units=31,external_calls=32337,limits=source['limits'],stack=native['stack'],
  passed_cases=363,expected_cases=363,suites=dict(matmul_view18=18,strided16=16,permutation8=8,binary9=9,regressions260=260,f64_lifecycle52=52),
  historical_baseline=dict(passed=0,total=18,status='FAIL',native=baseline['native']),historical_intermediate=dict(passed=1,total=18,status='FAIL',native=failed['native']),
  original_checker_identical=True,existing_small_package_files_preserved=len(prior),existing_small_package_parent_commit='4c73672568e7ef38910a9f2478af1d71d2cefdfb',
  archive_process_results={r['name']:r['process_result_status']for r in transfer},frozen_test_sources=frozen,
  complete_archive_members=sum(x['member_count']for x in transfer),complete_original_bytes=sum(x['original_bytes']for x in transfer),
  dtype='F64',maximum_rank=4,maximum_count=256,operand='admitted view of dense tracked leaf',late_enable_view_semantics_qualified=False,
  native_replayed_by_publication=False,old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 write(PKG/E/'summary.json',summary);write(CONTROL/'scope-summary.json',summary)
 verify(summary)

def verify(summary):
 report_path=PKG/E/'archive-verification.json'
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_archives.py'),'--package',str(PKG),'--report',str(report_path)]
 write(CONTROL/'verifier-request.json',dict(argv=argv,timeout_seconds=1200,native_executed=False))
 begin=time.monotonic();r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,check=False)
 write(CONTROL/'verifier-stdout.bin',r.stdout);write(CONTROL/'verifier-stderr.bin',r.stderr)
 write(CONTROL/'verifier-terminal.json',dict(exit_code=r.returncode,seconds=time.monotonic()-begin,stdout=pin(r.stdout),stderr=pin(r.stderr),native_executed=False))
 assert r.returncode==0 and not r.stderr
 actual=json.loads(report_path.read_bytes());assert actual['status']=='PASS'and actual['members']==summary['complete_archive_members']
 write(CONTROL/'archive-verification.json',report_path.read_bytes())
 for n in('verifier-request.json','verifier-stdout.bin','verifier-stderr.bin','verifier-terminal.json'):write(PKG/E/n,(CONTROL/n).read_bytes())
 rows=[]
 for p in sorted((OUT/'repository').rglob('*')):
  if p.is_file():
   b=p.read_bytes();b.decode('utf-8');rows.append(dict(path=p.relative_to(OUT/'repository').as_posix(),source=str(p),mode='100644',git_blob=gitblob(b),**pin(b)))
 manifest=dict(schema='heptatorch.f64-matmul-view.source-and-complete-actual-publication.v1',member_count=len(rows),members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],native_replayed_by_publication=False,refs_updated=False)
 p=PKG/'complete-publication-manifest.json';b=write(p,manifest)
 rows.append(dict(path=p.relative_to(OUT/'repository').as_posix(),source=str(p),mode='100644',git_blob=gitblob(b),**pin(b)))
 write(CONTROL/'prepared-rows.json',rows);write(CONTROL/'complete-publication-manifest.json',b)
 result=dict(status='PASS_COMPLETE_F64_MATMUL_SOURCE_AND_363_CASE_PACKET',files=len(rows),bytes=sum(x['bytes']for x in rows),original_members=actual['members'],original_bytes=actual['original_bytes'],manifest=pin(b),package=str(PKG),control=str(CONTROL))
 write(CONTROL/'package-result.json',result);print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
