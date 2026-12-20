"""Publish complete actual v4 480/25 and original native physical admission custody."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-scan3924-rank5-full480-primary-v1')
PREFIX='tests/floating_scan_autograd480_v1/tracked-leaf-primary-v4-full480-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 pub=ROOT/'publication-v1';pub.mkdir(exist_ok=False);rows=[];seen=set()
 readme='''# Complete original 480 / 25 on the formal tracked-leaf v4 image

This package records one actual complete run of the unchanged 480-case observer and its unchanged 25 pure controls on the formal `c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf` image. The source is `64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5`. Both original 1200-second supervised phases exited 0 with both EOFs, no stderr, and no forced cleanup.

The 26-file controller preserves the complete original 20-file gate and all older gates. It retains the eight original runtime helpers, the entire original v3 source-predicate AST, the v2/base source checks, the original 14 limits, the 19-file observer, the 7-file pure package, and the fixed `a24c69bc` reference. All seven actual source/build/paired reports, all physical recorded inputs, all 31 objects on each side, and all 66 products are reread.

Actual results: 480 cases, 5,976 snapshots, 83,664 compared fields, 40,656 frames, 928 successful backward operations, 16 expected Saved errors, and all 25 refusal controls. Differences, missing snapshots, observation failures, and replay failures are zero. The complete archive contains 3,452 original records (75,122,444 bytes), 2,423 unique blobs, and 135 transport parts. Its independent recovery rereads every record and every raw frame, without executing a native producer or Torch.

The additional 15-file physical reader preserves the entire original native-products implementation and exact physical reader AST. Its actual read-only run reconstructs full linker request frames and recomputes whole-object stack bounds, alongside all 64 tool process receipts, 31 units per side, executable modes, and the complete seven-report source admission. Its own control streams and all resulting reports are included.

This is a finite source/image-specific qualification. It does not transfer physical authority to the later portable build, qualify the original35 layout, grant production qualification, or establish a complete PyTorch rewrite. Historical interrupted job 9e83 remains UNKNOWN. No reference producer was rerun.

To recover all complete original records, run the isolated `recovery-source/recover.py` with `--bundle archive --output <fresh-directory>`. The reader pins the entire transport index, validates gzip CRC and EOF, restores every file mode, and checks all 40,656 framed exchanges. Native object contents are preserved by the separate formal cold-build custody; this numerical archive includes the entire exact executed image.
'''
 (pub/'README.md').write_text(readme)
 def add(p,rel):
  assert p.is_file(),str(p);b=p.read_bytes();b.decode('utf-8');target=PREFIX+'/'+rel;assert target not in seen;seen.add(target)
  rows.append(dict(source=str(p),path=target,mode='100644',**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 for row in json.loads((OLD/'publication-v1/files.json').read_bytes()):
  rel=row['path'].split('/rank5-primary-v3-full480-v1/',1)[1]
  if rel.startswith('controller/')or rel.startswith('archive/parts/'):continue
  source=Path(row['source']);assert source.is_relative_to(OLD);add(ROOT/source.relative_to(OLD),rel)
 for p in sorted((ROOT/'controller').rglob('*')):
  if p.is_file():add(p,'controller/'+p.relative_to(ROOT/'controller').as_posix())
 for p in sorted((ROOT/'complete-record-archive-v1/parts').iterdir()):
  if p.is_file():add(p,'archive/parts/'+p.name)
 for name in ['prepare-archive-inverse.json','prepare-recovery-inverse.json','phase-runner-inverse.json','prepare-v4-custody.py','prepare-native-physical-reader.py','physical-session-terminal.json','prepare-publication-v4.py']:
  add(ROOT/name,'preparation-and-custody/'+name)
 for dirname,relative in [('physical-reader-v4','physical-reader/source'),('physical-reader-control-v4','physical-reader/control'),('physical-admission-v4','physical-reader/actual')]:
  for p in sorted((ROOT/dirname).rglob('*')):
   if p.is_file():add(p,relative+'/'+p.relative_to(ROOT/dirname).as_posix())
 archive=json.loads((ROOT/'complete-record-archive-v1/report.json').read_bytes());pure=json.loads((ROOT/'pure-actual-v1/report.json').read_bytes());recovery=json.loads((ROOT/'independent-recovery-v1/report.json').read_bytes());physical=json.loads((ROOT/'physical-admission-v4/admission.json').read_bytes())
 assert archive['whole_records']==3452 and archive['parts']==135 and pure['status']=='PASS'and pure['negative_controls']['count']==25 and recovery['status']=='PASS_RECORD_RECOVERY'
 assert physical['status']=='PASS_COMPLETE_SCAN3924_TRACKED_LEAF_SOURCE_AND_ORIGINAL_NATIVE_PHYSICAL_ADMISSION'and physical['native']==pure['image']and physical['full_original_linker_frames_reconstructed']and physical['whole_object_stack_recomputed']
 manifest=dict(schema='scan3924.tracked-leaf-full480-publication.v4',status='PASS_COMPLETE_ORIGINAL480_AND25_AND_FULL_NATIVE_PHYSICAL_ADMISSION',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',namespace=PREFIX,files=[{k:v for k,v in r.items()if k!='source'}for r in rows],native=pure['image'],source=physical['source'],source_index=pin((ROOT/'controller/source-lock.json').read_bytes()),controller_files=26,observer_files=19,pure_files=7,physical_reader_files=15,
  whole_records=archive['whole_records'],original_bytes=archive['original_bytes'],unique_blobs=archive['unique_blobs'],parts=archive['parts'],archive=archive['archive'],complete_archive_manifest=archive['manifest'],transport_index=archive['transport_index'],independent_recovery=pin((ROOT/'independent-recovery-v1/report.json').read_bytes()),native_outer=pin((ROOT/'native-actual-v1/report.json').read_bytes()),native_report=pin((ROOT/'native-actual-v1/native/report.json').read_bytes()),pure_report=pin((ROOT/'pure-actual-v1/report.json').read_bytes()),complete_native_physical_admission=pin((ROOT/'physical-admission-v4/admission.json').read_bytes()),
  cases=480,snapshots=5976,compared_fields=83664,raw_frames=40656,successful_backward=928,Saved_errors=16,negative_controls=25,difference_fields=0,missing_snapshots=0,observation_failures=0,replay_failures=0,original_runtime_and_control_sources_unchanged=True,old_physical_qualification_transferred=False,Torch_executed=False,production_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 (pub/'publication-manifest.json').write_bytes(enc(manifest));(pub/'files.json').write_bytes(enc(rows));add(pub/'publication-manifest.json','publication-manifest.json');(pub/'manifest-row.json').write_bytes(enc(rows[-1]));print(json.dumps(dict(files_with_manifest=len(rows),manifest=pin((pub/'publication-manifest.json').read_bytes()),original_bytes=sum(r['bytes']for r in rows[:-1])),sort_keys=True))
if __name__=='__main__':main()
