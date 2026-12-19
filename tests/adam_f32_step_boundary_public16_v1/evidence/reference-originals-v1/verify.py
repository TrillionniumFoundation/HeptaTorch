#!/usr/bin/env python3
"""Verify all complete fixed-reference originals without loading Torch or executing native code."""
import argparse,hashlib,json,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
EXPECTED=dict(bytes=2092378,sha256='b4cbff6792729937a21e02fa8981b007476bd1f7c779b4f1405ea0014885baad')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',type=Path,default=HERE/'complete-originals.tar.gz');p.add_argument('--report',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args()
 assert pin(a.archive.read_bytes())==EXPECTED
 if a.output is not None:a.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(a.archive,'r:gz')as t:
  members=t.getmembers();assert len({m.name for m in members})==len(members)and all(m.isfile()for m in members)
  raw=t.extractfile('manifest.json').read();assert pin(raw)==dict(bytes=6919,sha256='4a7e310b159425a0b92f870a7098c80a34b9613433fc7ee6d24467eb65e2f842')
  m=json.loads(raw);assert m['original_files']==10 and m['unique_blobs']==9
  assert {i.name for i in members}=={'manifest.json'}|{'blobs/'+s for s in m['blobs']}
  saved={};seen=set()
  for r in m['files']:
   path=PurePosixPath(r['path']);assert not path.is_absolute()and '..'not in path.parts and r['path']not in seen;seen.add(r['path'])
   b=t.extractfile('blobs/'+r['sha256']).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')};saved[r['path']]=b
   if a.output is not None:
    q=a.output.joinpath(*path.parts);q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb')as f:f.write(b)
    q.chmod(r['identity']['mode']);assert pin(q.read_bytes())=={k:r[k]for k in('bytes','sha256')}
  assert len(saved)==10 and sum(map(len,saved.values()))==29022350
  assert saved['complete-private-before.json']==saved['complete-private-after.json']
  outer=json.loads(saved['report.json']);assert outer['status']=='PASS_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16_AND_FULL_CUSTODY'
  assert outer['all_inputs_unchanged']and outer['entire_before_after_custody_equal']and outer['lock_released_before_native_join']
  eleven=json.loads(saved['actual-provenance/report.json']);checks=eleven['oracle_provenance']['checks'];assert len(checks)==11 and all(v is True for v in checks.values())
  assert eleven['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
  math=json.loads(saved['actual-provenance/adam-f32-step-boundary-report.json']);assert math['status']=='OBSERVED_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16'
  assert math['cases']==16 and math['cycles']==128 and math['snapshots']==3168 and math['inputs_unchanged']and math['rng_unchanged']
  terminal=json.loads(saved['process/runner.json']);assert terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['forced_cleanup']and not terminal['cleanup_errors']and terminal['timeout_seconds']==1200
  assert saved['process/runner.stderr']==b''
 report=dict(status='PASS_ALL10_COMPLETE_REFERENCE_ORIGINALS',files=10,unique_blobs=9,original_bytes=29022350,archive=EXPECTED,mathematical_reference=m['oracle'],original11_predicates=checks,full_before_after_custody_equal=True,cases=16,cycles=128,snapshots=3168,original_process_exit_code=0,original_process_seconds=terminal['elapsed_seconds'],physical_metadata_record_retained=True,physical_H_environment_recreated=False,restored=a.output is not None,Torch_executed=False,native_executed=False)
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
