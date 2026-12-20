"""Close the complete failed-entry preservation packet without updating a Git ref."""
from pathlib import Path
import hashlib,json,stat
P=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-portable-v1')
O=P/'entry86359-publication-complete-v1'
PREFIX='tools/current_runtime/scan3924_portable_entry_v1/evidence/entry86359-complete-extant-failure-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 O.mkdir(exist_ok=False)
 rows=json.loads((P/'entry86359-publication-v1/prepared-rows.json').read_bytes());assert len(rows)==1253
 def add(p,name):
  b=p.read_bytes();b.decode('utf-8');s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
  path=PREFIX+'/'+name;assert path not in{r['path']for r in rows}
  rows.append(dict(path=path,source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 def tree(root,name):
  assert root.is_dir()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():add(p,name+'/'+p.relative_to(root).as_posix())
 for n,d in [('entry86359-independent-recovery-report-v1','independent-recovery-v1/reports'),('entry86359-independent-recovery-report-v2','independent-recovery-v2/reports'),('entry86359-independent-recovery-control-v2','independent-recovery-v2/control'),('entry86359-retirement-v1','retirement/failed-preparation-v1'),('entry86359-retirement-v2','retirement/verified-old-site-v2'),('entry86359-duplicate-gzip-retirement-v1','retirement/duplicate-gzip-v1')]:tree(P/n,d)
 for n,d in [('entry86359-independent-recovery-sdk-start.json','independent-recovery-v1/sdk-start.json'),('entry86359-independent-recovery-sdk-terminal.json','independent-recovery-v1/sdk-terminal.json'),('entry86359-independent-recovery-sdk-start-v2-preserved.json','independent-recovery-v2/sdk-start.json'),('entry86359-independent-recovery-sdk-terminal-v2-preserved.json','independent-recovery-v2/sdk-terminal.json'),('retire-entry86359-v1.py','retirement/source-v1.py'),('retire-entry86359-v2.py','retirement/source-v2.py'),('entry86359-retirement-v2-inverse.json','retirement/whole-inverse-v2.json')]:add(P/n,d)
 add(Path(__file__),'source/prepare-complete-publication.py')
 note=dict(schema='entry86359.independent-recovery-custody.v1',original_entry_status='FAIL',original_entry_exit_code=-9,original_entry_outer_timeout_seconds=1200,original_first_cold_status='PASS_NATIVE_BUILD_ONLY',original_second_cold_status='COMPILING',independent_recovery_v1_status='PASS',independent_recovery_v1_original_control_directory_lost_after_executor_reset=True,independent_recovery_v1_complete_sdk_output_retained=True,independent_recovery_v2_status='PASS',independent_recovery_v2_all_control_files_persistent=True,physical_identities_in_each_recovery_are_fresh_not_transferred=True,retired_duplicate_gzip_losslessly_reconstructible_from_all1241_persistent_parts=True,producer_reexecuted=False,Torch_reexecuted=False,numerical_qualification_granted=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False)
 save(O/'custody-notes.json',enc(note));add(O/'custody-notes.json','custody-notes.json')
 readme='''# Complete preservation of failed public-entry attempt 86359

The original entry failed: an additional external total 1200-second supervisor terminated it with exit code -9. Its first cold build completed all 32 tools, while the second build remained at COMPILING after 3 recorded tools. No paired-build, public-entry, numerical, or original35 qualification is granted by this packet.

The archive preserves all 1,138 extant original files (597,273,743 logical bytes), represented by 429 unique byte blobs. The complete 60,981,436-byte gzip is transported by 1,241 canonical base64 parts. Its exact manifest, compressed identity, raw-tar identity, both read-time mutable build snapshots, final build reports, full original control streams, source files, tool inputs and extant products are retained.

Two independent recoveries checked every part, every archive member, all original bytes and modes, the full restored census, both complete original stdout/stderr streams, the failed terminal, the first cold tool products, and the partial second cold report. Recovery v1 completed before an executor reset; its complete SDK output and reports survive. Recovery v2 ran after the reset with its reports and all five process-control files written directly to persistent storage. Both recoveries forbid native processes, Torch, and network operations. Fresh restoration identities are recorded separately from original identities.

Run the independent reader from a checkout with an isolated Python interpreter:

```sh
python3 -I -S -B source/recover.py --archive-root archive --output /path/to/new-restored-files --report-root /path/to/new-recovery-report
```

Both destinations must be absent. The reader reconstructs the gzip from the complete transport. The extra local gzip copy was retired only after all 1,241 parts and an independently reconstructed gzip matched it byte for byte; the retirement record is included. This is storage deduplication after execution. Original compiler invocations and build inputs were not reused or changed by this operation.

The separately completed AD84 and reshape36 finite observations used this first cold image. Their independent packet can reference this complete source and product archive, but cannot acquire paired or public-entry qualification from a failed entry.
'''
 save(O/'README.md',readme.encode());add(O/'README.md','README.md')
 for r in rows:
  b=Path(r['source']).read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')}
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob']
 manifest=dict(schema='entry86359.complete-failure-publication.v1',scope='COMPLETE_PRESERVATION_AND_INDEPENDENT_RECOVERY_OF_FAILED_ENTRY_ONLY',original_entry_status='FAIL',original_entry_exit_code=-9,original_entry_outer_timeout_seconds=1200,whole_original_files=1138,original_logical_bytes=597273743,unique_original_blobs=429,transport_parts=1241,archive=dict(bytes=60981436,sha256='a292eb4e98ffd60a4381d086933e469d017bbb0129833d1d9652814f43962f6c'),original_manifest=dict(bytes=614274,sha256='55771ff4d2b631637d4cdac09733793d6dab9fa287be433df0095d3d098ef5f7'),independent_recovery_v1='PASS',independent_recovery_v2='PASS',published_file_count_with_manifest=len(rows)+1,files=[{k:r[k]for k in('path','mode','bytes','sha256','git_blob')}for r in rows],paired_qualification_granted=False,public_entry_qualification_granted=False,numerical_qualification_granted=False,original35_qualified=False)
 save(O/'publication-manifest.json',enc(manifest));add(O/'publication-manifest.json','publication-manifest.json')
 save(O/'prepared-rows.json',enc(rows));print(json.dumps(dict(status='PASS_WHOLE_PACKET_PREPARED',files=len(rows),bytes=sum(r['bytes']for r in rows),manifest=rows[-1]),sort_keys=True))
if __name__=='__main__':main()
