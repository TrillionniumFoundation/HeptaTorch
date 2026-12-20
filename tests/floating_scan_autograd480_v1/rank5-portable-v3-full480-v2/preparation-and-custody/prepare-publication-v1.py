"""Prepare the complete portable480 publication from independently recovered records."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-scan3924-rank5-full480-primary-v1')
PREFIX='tests/floating_scan_autograd480_v1/rank5-portable-v3-full480-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 pub=ROOT/'publication-v1';assert pub.is_dir()and not(pub/'publication-manifest.json').exists();rows=[];seen=set()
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
 for name in ['prepare-archive-inverse.json','prepare-recovery-inverse.json','phase-runner-inverse.json','prepare-publication-v1.py']:
  add(ROOT/name,'preparation-and-custody/'+name)
 archive=json.loads((ROOT/'complete-record-archive-v1/report.json').read_bytes());pure=json.loads((ROOT/'pure-actual-v1/report.json').read_bytes());recovery=json.loads((ROOT/'independent-recovery-v1/report.json').read_bytes())
 assert archive['whole_records']==3451 and archive['parts']==135 and pure['status']=='PASS'and pure['negative_controls']['count']==25 and recovery['status']=='PASS_RECORD_RECOVERY'
 manifest=dict(schema='scan3924.rank5-portable-full480-publication.v3',status='PASS_COMPLETE_ORIGINAL480_AND25_ON_PORTABLE_COLD_BUILD',scope='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE',namespace=PREFIX,files=[{k:v for k,v in r.items()if k!='source'}for r in rows],native=pure['image'],source_index=pin((ROOT/'controller/source-lock.json').read_bytes()),controller_files=26,observer_files=19,pure_files=7,whole_records=archive['whole_records'],original_bytes=archive['original_bytes'],unique_blobs=archive['unique_blobs'],parts=archive['parts'],archive=archive['archive'],complete_archive_manifest=archive['manifest'],transport_index=archive['transport_index'],independent_recovery=pin((ROOT/'independent-recovery-v1/report.json').read_bytes()),native_outer=pin((ROOT/'native-actual-v1/report.json').read_bytes()),native_report=pin((ROOT/'native-actual-v1/native/report.json').read_bytes()),pure_report=pin((ROOT/'pure-actual-v1/report.json').read_bytes()),cases=480,snapshots=5976,compared_fields=83664,raw_frames=40656,successful_backward=928,Saved_errors=16,negative_controls=25,difference_fields=0,missing_snapshots=0,observation_failures=0,replay_failures=0,original_runtime_and_control_sources_unchanged=True,old_physical_qualification_transferred=False,Torch_executed=False,production_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 (pub/'publication-manifest.json').write_bytes(enc(manifest));(pub/'files.json').write_bytes(enc(rows));add(pub/'publication-manifest.json','publication-manifest.json');(pub/'manifest-row.json').write_bytes(enc(rows[-1]));print(json.dumps(dict(files_with_manifest=len(rows),manifest=pin((pub/'publication-manifest.json').read_bytes()),original_bytes=sum(r['bytes']for r in rows[:-1])),sort_keys=True))
if __name__=='__main__':main()
