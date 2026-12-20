"""Prepare complete immutable UTF-8 Git transport, without updating any ref."""
from pathlib import Path
import base64,hashlib,json,os,stat
J=Path(__file__).resolve().parent
F=Path('/run/heptatorch-public61ee-full480-v3')
OUT=Path('/run/heptatorch-public61ee-publication-v1')
NAMESPACE='tests/floating_scan_autograd480_v1/public-lifecycle3940-full480-v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def whole(path):
 s=path.lstat();assert stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1
 raw=path.read_bytes();t=path.lstat();assert(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns);return raw
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(0o644);assert whole(path)==raw
def main():
 os.umask(0o022);OUT.mkdir(exist_ok=False);T=OUT/'transport';(T/'parts').mkdir(parents=True)
 journal=whole(J/'actual-v3-complete-custody.hcj');assert pin(journal)==dict(bytes=39947461,sha256='f99d25056492fef5b0516f09021cdbf410cc0c7363c05672f57b540c118ba229');parts=[]
 for index,offset in enumerate(range(0,len(journal),49152)):
  raw=journal[offset:offset+49152];name='parts/part-%06d.json'%index;stored=enc(dict(schema='public61ee.journal-part.v1',index=index,offset=offset,raw=pin(raw),data_base64=base64.b64encode(raw).decode()));put(T/name,stored);parts.append(dict(path=name,offset=offset,raw=pin(raw),stored=pin(stored)))
 index=dict(schema='public61ee.complete-journal-transport.v1',journal=pin(journal),chunk_bytes=49152,parts_count=len(parts),parts=parts);put(T/'index.json',enc(index))
 rows=[]
 def add(source,relative):
  raw=whole(source);raw.decode('utf-8');path=NAMESPACE+'/'+relative;assert not any(r['path']==path for r in rows);rows.append(dict(path=path,source=str(source),mode='100644',**pin(raw),git_blob=git(raw)))
 for folder in('controller','observer','pure'):
  for p in sorted((F/folder).rglob('*')):
   if p.is_file():add(p,folder+'/'+p.relative_to(F/folder).as_posix())
 for p in sorted(J.iterdir()):
  if p.is_file()and p.suffix in('.py','.json'):add(p,'preparation-and-recovery/'+p.name)
 for folder in('independent-recovery-v3-report','independent-recovery-v3-control'):
  for p in sorted((J/folder).rglob('*')):
   if p.is_file():add(p,folder+'/'+p.relative_to(J/folder).as_posix())
 for name in('preparation.json','prepare.py','run-phases-v1.py','basis-run-phases-v1.py','phase-runner-inverse.json','actual-phase-receipts-v1.json','pure-request-v1.json','native-actual-v1/report.json','native-actual-v1/current-physical-admission.json','native-actual-v1/physical-before.json','pure-actual-v1/report.json','pure-actual-v1/summary.json'):
  add(F/name,'actual/'+name)
 for folder in('native-process-v1','pure-process-v1','collection-v3','native-actual-v1/original'):
  for p in sorted((F/folder).rglob('*')):
   if p.is_file():add(p,'actual/'+p.relative_to(F).as_posix())
 for p in sorted(T.rglob('*')):
  if p.is_file():add(p,'transport/'+p.relative_to(T).as_posix())
 doc='''# Complete original480 and pure25 on actual public lifecycle3940

This packet binds the unchanged original480 observation and original25 controls
to the actual public Make product `61ee5e72dd842d913c52c66713c55aad7087332fb7d53702005ec91f0f7cad03`.
The closed33 controller explicitly admits the current31-unit /34-product /64-tool
public cold pair. The old c0 seven-report physical gate is preserved as source
ancestry and is not claimed as newly executed or transferred qualification.

The native phase passed all480 cases in156.2051581759988 seconds. The unchanged
pure phase passed in16.857562449000397 seconds:40,656 public frames,5,976 complete
snapshots,83,664 exact fields,zero differences,zero missing snapshots,zero
observation failures,and all25 negative controls. The fixed10,241,724-byte Torch
reference was reused byte-for-byte; Torch was not executed.

Both phases keep their original1200-second limits. There is no extra1200-second
total deadline. Before producer startup,the collector reserved64MiB of persistent
space. It fsynced all415 complete inputs before observing cases,then each case's
seven complete raw files. The39,947,461-byte journal contains3,468 files and3,952
checksummed records,including every raw case,full reports,sources,and controls.
The inner input archive contains415 input records,268 unique blobs,and all source,
compiler/linker,31-unit,34-product and original control bytes used by admission.

Independent recovery actually passed in30.541384834999917 seconds. It restored
every complete payload and original mode,checked all historical input records,
reconstructed both full link requests,and reran the unchanged frame replay,
exact14 comparison,and25 controls. No native process,Torch import,or network was
used. Newly restored filesystem identities are recorded separately; historical
physical identities are not reused as current admission.

## Reproduce the independent recovery

Use fresh absolute output paths. From this packet directory:

```sh
python3 -I -S -B preparation-and-recovery/restore-journal-transport-v1.py \\
  --index transport/index.json --output /absolute/fresh/actual.hcj
python3 -I -S -B preparation-and-recovery/recover-durable-journal-v3.py \\
  --journal /absolute/fresh/actual.hcj \\
  --output /absolute/fresh/recovered --reports /absolute/fresh/recovery-report
```

`actual/native-actual-v1/current-physical-admission.json` identifies the original
physical producer. `independent-recovery-v3-report/report.json` describes the
completed independent recovery. The full11,123,645-byte aggregate native report
and every per-case result/frame/terminal are recovered from the journal.

Earlier attemptV1 failed before native cases because its adapter looked for a
nonexistent control terminal filename. Its one-edit successor uses the actual
runner receipt. AttemptV2 then hit shared-disk ENOSPC after135 complete case
results. Their full original directories remain separately preserved; their SDK
failure records and exact source inverses are included here. They contribute no
cases or qualification to this fresh480 run. This packet's complete-originals
claim concerns V3,not a claim that V1/V2 full raw directories are embedded.

The3844 default is unchanged. This finite regression does not grant original35,
production,full-PyTorch-rewrite,or later-image qualification. The17 project gates
remain HOLD. This evidence does not change HIA source or any numerical tolerance.
'''
 put(OUT/'README.md',doc.encode());add(OUT/'README.md','README.md')
 pure=json.loads(whole(F/'pure-actual-v1/report.json'));native=json.loads(whole(F/'native-actual-v1/native/report.json'));outer=json.loads(whole(F/'native-actual-v1/report.json'));recovery=json.loads(whole(J/'independent-recovery-v3-report/report.json'));admission=json.loads(whole(F/'native-actual-v1/current-physical-admission.json'))
 assert pure['status']==outer['status']==native['status']=='PASS'and recovery['status']=='PASS_COMPLETE_CUSTODY_AND_ORIGINAL480_PURE25_REPLAY'
 manifest=dict(schema='public61ee.complete-original480-publication.v1',status='PASS_COMPLETE_CURRENT_PUBLIC480_PURE25_AND_INDEPENDENT_CUSTODY',namespace=NAMESPACE,scope='PRIMARY_PUBLIC_LIFECYCLE3940_CURRENT_PAIRED_IMAGE',native=outer['native'],source=admission['source'],projected=admission['projected'],cases=480,raw_frames=40656,snapshots=5976,compared_fields=83664,difference_fields=0,missing_snapshots=0,observation_failures=0,negative_controls=25,successful_backward=outer['successful_backward'],Saved_errors=outer['Saved_errors'],controller_files=33,observer_files=19,pure_files=7,actual_current_units=31,actual_current_paired_products=34,actual_tools=64,original14_limits_unchanged=True,original480_and25_unchanged=True,original_phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,journal=pin(journal),transport_index=pin(whole(T/'index.json')),transport_parts=len(parts),whole_records=recovery['records'],whole_files=recovery['data_files'],pre_native_input_records=recovery['historical_input_records'],pre_native_unique_blobs=recovery['historical_input_blobs'],pre_native_logical_bytes=recovery['historical_input_logical_bytes'],native_outer=pin(whole(F/'native-actual-v1/report.json')),native_report=pin(whole(F/'native-actual-v1/native/report.json')),pure_report=pin(whole(F/'pure-actual-v1/report.json')),actual_physical_admission=pin(whole(F/'native-actual-v1/current-physical-admission.json')),independent_recovery=pin(whole(J/'independent-recovery-v3-report/report.json')),reference=pure['reference'],legacy_c0_seven_report_physical_admission_executed=False,old_physical_qualification_transferred=False,Torch_executed=False,original35_qualified=False,production_qualification_granted=False,full_PyTorch_rewrite_complete=False,default_runtime_changed=False,project_gates_remain_HOLD=17,earlier_failure_cases_contributed=0,files=[{k:r[k]for k in('path','mode','bytes','sha256','git_blob')}for r in rows])
 put(OUT/'publication-manifest.json',enc(manifest));add(OUT/'publication-manifest.json','publication-manifest.json');put(OUT/'prepared-rows.json',enc(rows));put(J/'publication-prepared-v1.json',enc(dict(root=str(OUT),namespace=NAMESPACE,rows=len(rows),logical_bytes=sum(r['bytes']for r in rows),prepared_rows=pin(enc(rows)),manifest=pin(enc(manifest)),manifest_blob=git(enc(manifest)),journal=pin(journal))))
 print(json.dumps(dict(status='PASS_COMPLETE_PACKET_PREPARED',rows=len(rows),logical_bytes=sum(r['bytes']for r in rows),journal=pin(journal),parts=len(parts),manifest=pin(enc(manifest)),manifest_blob=git(enc(manifest)),root=str(OUT)),sort_keys=True))
if __name__=='__main__':main()
