"""Stage complete immutable review records after the streaming seal finishes."""
import argparse,base64,hashlib,json,os,shutil
from pathlib import Path
NS='reports/f64_contiguous_leaf_reshape_peer_v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644)
def dump(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--work',type=Path,required=True);ap.add_argument('--sealed',type=Path,required=True);ap.add_argument('--sources',type=Path,required=True);ap.add_argument('--repository',type=Path,required=True);a=ap.parse_args();r=a.repository/NS;r.mkdir(parents=True,exist_ok=False)
 meta=json.loads((a.sealed/'archive-report.json').read_bytes());parts=[];h=hashlib.sha256();total=0
 with (a.sealed/'complete-review.tar.xz').open('rb') as f:
  number=0
  while True:
   raw=f.read(48000)
   if not raw:break
   encoded=base64.b64encode(raw);name='payload/part-%05d.b64'%number;write(r/name,encoded);parts.append(dict(path=name,encoded=dict(bytes=len(encoded),sha256=sha(encoded)),decoded=dict(bytes=len(raw),sha256=sha(raw))));h.update(raw);total+=len(raw);number+=1
 assert total==meta['archive']['bytes'] and h.hexdigest()==meta['archive']['sha256'];meta['parts']=parts;dump(r/'container.json',meta)
 for name in ['restore_review.py','seal_archive.py','stage_public.py','seal_observations.py']:write(r/name,(a.sources/name).read_bytes())
 copies={'README-original.md':'README.md','review-summary.json':'review-summary.json','cold-verification.json':'verification/cold-report.json','retained-original-limitations.json':'verification/retained-original-limitations.json','post-reset-custody.json':'post-reset-custody-v1/report.json','prior-seal-incomplete-custody.json':'failed-seal-observations-v1/observations.json','processes/restoration-terminal.json':'restoration-process/terminal.json','processes/materialization-terminal.json':'materialization-process/terminal.json','processes/cold-terminal.json':'cold-build-process/terminal.json','processes/flatten46-terminal.json':'tests/flatten46-v1/terminal.json','processes/shape68-terminal.json':'tests/shape68-v1/terminal.json','flatten46-report.json':'tests/flatten46-v1/actual/report.json','shape68-report.json':'tests/shape68-v1/actual/report.json'}
 for dest,src in copies.items():write(r/'evidence'/dest,(a.work/src).read_bytes())
 for name in ['prepare_review.py','prepare_review_v2.py','check_custody.py','verify_cold.py','finalize_review.py','finalize_review_v2.py']:write(r/'reviewer-sources'/name,(a.work/name).read_bytes())
 summary=json.loads((a.work/'review-summary.json').read_bytes());assert summary['total_new_numerical_cases']==114 and summary['total_new_native_frames']==2338
 readme='''# Independent cold-build review of the F64 contiguous leaf reshape candidate

This is a complete independent review of `cd13f5fceff12887e1219ba73b24cd2e1eeb6d49`. The unchanged materializer reconstructed all 33 source/manifest files. A new cold build ran all 31 compilers and its linker with the original 14 limits, producing the exact expected ELF. The frozen flatten46 and shape68 suites then passed 114/114 cases and 2,338 frames on that distinct physical executable.

The fresh build receipt is 48,581 bytes / `85f0eff74e7a477fd0cc1e524d4d4c5fb102ede89d08a1603bb748f3a5e3e2d5`. The ELF is 13,803,520 bytes / `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b`. Source runtime is `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53`; its complete inverse is the original `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`. No old objects were reused.

The archive contains **MEMBERS complete original files / LOGICAL_BYTES bytes**, preserving the 1,205 upstream originals, all independent source/native products, entire process streams and 114 case traces, complete physical ledgers, and the review-only failed preparer/finalizer iterations. Content duplicates are stored once and restored as separate files at their original logical paths and modes.

The original focused suite remains **19/20**, with its clone-parent-release status 9 failure, exit -15 and incomplete close. All four original release observation controls remain included. This review did not rerun that suite, the controls, or the root's seven Torch comparisons. It executed no Torch. Source33, original35, default-image promotion, complete PyTorch replacement and transfer of old 0613 owner-proof qualification all remain **false**.

## Restore and inspect

Run `python3 -I -S -B restore_review.py --output NEW_DIRECTORY`. This checks every encoded and decoded part, a single complete CRC64 XZ stream, the full raw tar, every original file and mode, and fresh readback physical ledgers. It runs no native process. The restored independent work tree is `NEW_DIRECTORY/originals/work`; additional archive/reader source bytes are in `originals/publication-sources`.

The complete unchanged materializer, old 0613 source, builder, compiler, linker, inspector, frozen Python bindings and 46/68 test runners are present under `originals/work/restored`. To repeat independently, use the materializer with its original basis and a new output directory, then the original builder and archived toolchain in another new directory; finally run both unchanged test controllers against that fresh executable. Full command arguments and unchanged 120/1200-second limits are retained in the corresponding `*-process/request.json` and `tests/*/request.json` files. Historic absolute paths are records and are not treated as current dependencies.

## Archive interruption and recovery

The first temporary archive attempt terminated with exit 137. Its /dev/shm index, raw tar and partial XZ were subsequently unavailable after an executor reset; no complete archive report or old container digest was recovered. The available historic observations and this explicit custody gap are retained in `evidence/prior-seal-incomplete-custody.json`. They are not relabelled as a successful archive.

All 2,282 numeric review files remained in persistent workspace. A new complete byte/mode/physical checkpoint verified 309,627,664 bytes before this separate archival attempt. Neither the native build nor the numerical suites were rerun for the archive failure. This archive uses bounded-memory streaming XZ preset 0. The numeric result scope is unchanged.
'''.replace('MEMBERS',str(meta['members'])).replace('LOGICAL_BYTES',str(meta['logical_bytes']))
 write(r/'README.md',readme.encode());print(json.dumps(dict(namespace=NS,files=sum(p.is_file() for p in r.rglob('*')),parts=len(parts),archive=meta['archive']),sort_keys=True))
if __name__=='__main__':main()
