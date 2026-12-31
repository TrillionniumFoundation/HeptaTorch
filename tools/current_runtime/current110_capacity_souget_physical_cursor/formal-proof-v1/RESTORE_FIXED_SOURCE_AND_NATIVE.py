"""Restore complete recorded source/native bytes; execute no HIA or prior stage."""
from pathlib import Path
import hashlib,importlib.util,json,os,time
ROOT=Path(__file__).resolve().parent
CONTROL=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2')
OUT=Path('/dev/shm/heptatorch-physical-cursor-formal-v1/root-fixed-inputs')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();raw=(ROOT/'ROOT_SOURCE_DELIVERY_LEDGER.json').read_bytes()
 need(pin(raw)==dict(bytes=108947,sha256='e98f76f5bface773f77a08a0e6072744c077950f7c658cd515ea61cd0406add7')and gitsha(raw)=='dd38486c68092e865f5f2c762b79a9144a4773c4','fixed published complete physical ledger')
 ledger=json.loads(raw);rows={x['path']:x for x in ledger['files']};reader=CONTROL/'VERIFY_COMPLETE_CANDIDATE_CAPSULES_V2.py';b=reader.read_bytes();r=rows[str(reader)]
 need(pin(b)=={k:r[k]for k in('bytes','sha256')}and gitsha(b)==r['git_blob_sha'],'complete fixed capsule reader')
 spec=importlib.util.spec_from_file_location('physical_fixed_capsule_reader',reader);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(not OUT.exists(),'create-only isolated recovery');OUT.mkdir(parents=True)
 stages=[]
 for stage in ('source','native'):
  summary,logical,report=m.inspect(stage);dest=OUT/stage;dest.mkdir();written=[]
  for n,b in sorted(logical.items()):
   p=dest/n;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:f.write(b)
   need(p.read_bytes()==b,'complete byte identity of restored '+n);written.append(dict(logical=n,**pin(b),git_blob_sha=gitsha(b)))
  stages.append(dict(summary=summary,restored_root=str(dest),files=written));del logical
 for r in m.READS:
  if r['path']in rows:
   want=rows[r['path']];need({k:r[k]for k in('bytes','sha256','git_blob_sha')}=={k:want[k]for k in('bytes','sha256','git_blob_sha')},'every consumed frozen ledger component')
 profile_raw=(OUT/'source/package/PROFILE.json').read_bytes();profile=json.loads(profile_raw)
 need(pin(profile_raw)==dict(bytes=25886,sha256='3af3ba7a0103b74dba3efdab9e8b9fc7f9c581f4f4ed6944aba8246df8b45da8'),'whole recovered original profile')
 need(len(profile['files'])==110 and profile['source_counts']==dict(functions=4470,blocks=44444,instructions=210388,units_planned=64),'all source population and actual physical counts')
 native=(OUT/'native/heptatorch').read_bytes();need(pin(native)==dict(bytes=16777216,sha256='8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241'),'whole original native image')
 result=dict(schema='heptatorch.physical-cursor-formal.fixed-source-native-restoration.v1',status='PASS_COMPLETE_RECORDED_BYTES_RESTORED',root_delivery_ledger=pin(raw),source_profile=pin(profile_raw),native=pin(native),stages=stages,complete_persistent_inputs=m.READS,source110_count=110,original_entity_continuity_claimed=False,native_or_previous_stage_executed=False,formal_qualification=None,elapsed_seconds=time.monotonic()-start)
 target=ROOT/'ACTUAL_FIXED_SOURCE_NATIVE_RESTORATION.json'
 with target.open('xb')as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(status=result['status'],report=pin(enc(result)),profile=result['source_profile'],source_counts=profile['source_counts'],derivation_metadata=profile['source_derivation'],native=result['native'],elapsed_seconds=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
