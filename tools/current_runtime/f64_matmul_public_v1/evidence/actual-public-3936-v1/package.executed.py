"""Publish the exact public source entry and complete records of its actual run."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,subprocess,sys,tarfile,time

W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
D=W/'f64-matmul-public-v1'
ACTUAL=Path('/run/heptatorch-f64-matmul-public-build-v1')
OUT=Path('/run/heptatorch-f64-matmul-public-entry-publication-v1')
PERSIST=W/'f64-matmul-public-entry-publication-v1'
CUSTODY=Path('/run/heptatorch-f64-matmul-public-custody-v1')
PREFIX=Path('tools/current_runtime/f64_matmul_public_v1')
PKG=OUT/'repository'/PREFIX
E=Path('evidence/actual-public-3936-v1')

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,value):
 raw=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as output:output.write(raw);output.flush();os.fsync(output.fileno())
 assert path.read_bytes()==raw
 return raw
def row(path):
 raw=path.read_bytes();raw.decode('utf-8')
 return dict(path=path.relative_to(OUT/'repository').as_posix(),source=str(path),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),**pin(raw))

def main():
 assert not OUT.exists()and not PERSIST.exists()
 OUT.mkdir();PERSIST.mkdir();PKG.mkdir(parents=True)
 source=ACTUAL/'repository'/PREFIX
 profile=json.loads((source/'profile.json').read_bytes())
 assert len(profile['files'])==182
 for entry in profile['files']:
  raw=(ACTUAL/'repository'/entry['path']).read_bytes()
  assert pin(raw)=={k:entry[k]for k in('bytes','sha256')}
 for path in sorted(source.rglob('*')):
  if path.is_file():write(PKG/path.relative_to(source),path.read_bytes())
 for name in ('README.md','verify_archives.py'):write(PKG/name,(D/name).read_bytes())
 write(PKG/E/'package.executed.py',Path(__file__).read_bytes())
 old=(source/'parent-run.py').read_bytes();new=(source/'run.py').read_bytes()
 deriv=json.loads((source/'entry-derivation.json').read_bytes())
 assert pin(old)==deriv['before']and pin(new)==deriv['after']
 text=old.decode()
 for before,after in deriv['edits']:
  assert text.count(before)==1;text=text.replace(before,after)
 assert text.encode()==new
 for before,after in reversed(deriv['edits']):
  assert text.count(after)==1;text=text.replace(after,before)
 assert text.encode()==old
 index_raw=(CUSTODY/'archive/index.json').read_bytes();index=json.loads(index_raw)
 raw=(CUSTODY/'archive/complete-originals.tar.gz').read_bytes()
 result=json.loads((CUSTODY/'archive/result.json').read_bytes())
 assert result['status']=='PASS'and result['exit_code']==0 and result['stderr_bytes']==0
 assert pin(raw)==index['archive']==result['archive']
 expected={r['path']:r for r in index['members']};seen=set();total=0
 assert len(expected)==3418 and index['original_bytes']==320720539
 wanted={'artifact-0/actual/report.json':'actual-report.json','artifact-0/actual/paired-readback.json':'paired-readback.json','control/runner.json':'outer-runner.json'}
 for name in ('source-integrated','source-permutation','source-binary','source-strided','source-matmul'):
  wanted['artifact-0/actual/'+name+'/source-report.json']=name+'-report.json'
 for name in ('native-first','native-second','numerical-strided16','numerical-permutation8','numerical-binary9','numerical-regressions260','numerical-f64-lifecycle52','numerical-matmul18'):
  wanted['artifact-0/actual/'+name+'/report.json']=name+'-report.json'
 reports={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as archive:
  for member in archive:
   assert member.isfile()and member.name in expected and member.name not in seen
   entry=expected[member.name];b=archive.extractfile(member).read()
   assert pin(b)=={k:entry[k]for k in('bytes','sha256')}and member.mode==entry['mode']
   assert Path(entry['source']).read_bytes()==b
   seen.add(member.name);total+=len(b)
   if member.name in wanted:
    name=wanted[member.name];write(PKG/E/'reports'/name,b);reports[name]=json.loads(b)
 assert seen==set(expected)and total==index['original_bytes']and len(reports)==len(wanted)
 with gzip.GzipFile(fileobj=io.BytesIO(raw))as stream:
  while stream.read(1048576):pass
 actual=reports['actual-report.json'];pair=reports['paired-readback.json']
 assert actual['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_363_CASES'
 assert actual['native']==profile['native']and actual['source']==profile['projected_source']and actual['full_source']==profile['full_source']
 assert actual['numerical_cases']==363 and len(actual['phases'])==14
 assert pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR'and pair['compared_native_products']==34
 assert actual['all_inputs_unchanged']and not actual['old_physical_qualification_transferred']
 for phase in actual['phases']:
  r=phase['receipt'];assert r['exit_code']==0 and r['stderr_bytes']==0 and r['stdout_EOF']and r['stderr_EOF']
  assert not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup']
 folder=E/'archives'/'public-actual-v1'
 write(PKG/folder/'index.json',index_raw)
 write(PKG/folder/'result.json',(CUSTODY/'archive/result.json').read_bytes())
 parts=[]
 for number,offset in enumerate(range(0,len(raw),180000)):
  decoded=raw[offset:offset+180000];encoded=base64.b64encode(decoded)
  relative=folder/'parts'/(str(number).zfill(5)+'.b64');write(PKG/relative,encoded)
  parts.append(dict(path=relative.as_posix(),offset=offset,decoded=pin(decoded),encoded=pin(encoded)))
 transfer=dict(schema='heptatorch.f64-matmul-public.complete-originals-transfer.v1',archives=[dict(name='public-actual-v1',archive=pin(raw),index_path=(folder/'index.json').as_posix(),index=pin(index_raw),member_count=len(seen),original_bytes=total,parts=parts)],native_replayed_by_publication=False)
 write(PKG/E/'archive-transfer.json',transfer)
 report_path=PKG/E/'archive-verification.json'
 argv=[sys.executable,'-I','-S','-B',str(PKG/'verify_archives.py'),'--package',str(PKG),'--report',str(report_path)]
 write(PERSIST/'verifier-request.json',dict(argv=argv,timeout_seconds=1200))
 started=time.monotonic();process=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,check=False)
 write(PERSIST/'verifier-stdout.bin',process.stdout);write(PERSIST/'verifier-stderr.bin',process.stderr)
 write(PERSIST/'verifier-terminal.json',dict(exit_code=process.returncode,elapsed_seconds=time.monotonic()-started,stdout=pin(process.stdout),stderr=pin(process.stderr),native_executed=False))
 assert process.returncode==0 and not process.stderr
 verified=json.loads(report_path.read_bytes());assert verified['status']=='PASS'and verified['members']==3418 and verified['original_bytes']==320720539
 for name in ('verifier-request.json','verifier-stdout.bin','verifier-stderr.bin','verifier-terminal.json'):write(PKG/E/name,(PERSIST/name).read_bytes())
 rows=[row(p)for p in sorted((OUT/'repository').rglob('*'))if p.is_file()]
 manifest=dict(schema='heptatorch.f64-matmul-public.complete-publication.v1',member_count=len(rows),members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],native_replayed_by_publication=False,refs_updated=False)
 path=PKG/'publication-manifest.json';b=write(path,manifest);rows.append(row(path))
 write(PERSIST/'prepared-rows.json',rows);write(PERSIST/'publication-manifest.json',b)
 result=dict(status='PASS_COMPLETE_PUBLIC_ENTRY_AND_363_ACTUALS',files=len(rows),bytes=sum(r['bytes']for r in rows),source_inputs=182,phases=14,passed_cases=363,original_members=3418,original_bytes=total,manifest=pin(b),package=str(PKG))
 write(PERSIST/'package-result.json',result);print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
