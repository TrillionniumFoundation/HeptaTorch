"""Immediately freeze every byte of the successful arithmetic-candidate model proof."""
from pathlib import Path
import base64,hashlib,json,zlib
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/model-v1')
OUT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/model-transport-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def main():
 OUT.mkdir(parents=True,exist_ok=False);raw=(SOURCE/'COMPLETE_PROOF.json.gz').read_bytes();report=(SOURCE/'REPORT.json').read_bytes();r=json.loads(report)
 assert pin(raw)==r['proof']['compressed']==dict(bytes=2590434,sha256='efc20d7a269eece3845f2d5657277124463b9257b3be87182c8f3e9bca0805c5')
 d=zlib.decompressobj(31);decoded=d.decompress(raw,r['proof']['decoded']['bytes']+1);assert not d.unconsumed_tail;decoded+=d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==r['proof']['decoded']
 parts=[];back=bytearray()
 for i,offset in enumerate(range(0,len(raw),480000)):
  chunk=raw[offset:offset+480000];body=enc(dict(schema='heptatorch.complete-gzip-part.v1',name='COMPLETE_PROOF.json.gz',index=i,offset=offset,raw=pin(chunk),data_base64=base64.b64encode(chunk).decode()))
  name='part-%03d.json'%i;p=OUT/name;p.write_bytes(body);assert p.read_bytes()==body
  v=json.loads(body);piece=base64.b64decode(v['data_base64'],validate=True);assert pin(piece)==v['raw'];back.extend(piece)
  parts.append(dict(name=name,path=str(p),**pin(body),git_blob_sha=gitsha(body),install_target='tools/current_runtime/current110_physical_cursor_u8_increments_candidate_v1/model-transport/'+name))
 assert bytes(back)==raw
 m=enc(dict(schema='heptatorch.physical-cursor.u8-increments.complete-model-proof-transport.v1',compressed=pin(raw),decoded=pin(decoded),actual_report=pin(report),parts=parts,all_original_proof_bytes_present=True,whole_roundtrip_equal=True))
 p=OUT/'MANIFEST.json';p.write_bytes(m)
 rows=parts+[dict(name=p.name,path=str(p),**pin(m),git_blob_sha=gitsha(m),install_target='tools/current_runtime/current110_physical_cursor_u8_increments_candidate_v1/model-transport/'+p.name)]
 for name in('MODEL_REPORT.json','U8_INCREMENTS_MODEL_V1_PROCESS.json','U8_INCREMENTS_MODEL_V1.stdout','U8_INCREMENTS_MODEL_V1.stderr','CAPTURE_MODEL_PROOF.py'):
  p=ROOT/name;b=p.read_bytes();rows.append(dict(name=name,path=str(p),**pin(b),git_blob_sha=gitsha(b),install_target='tools/current_runtime/current110_physical_cursor_u8_increments_candidate_v1/'+name))
 (ROOT/'MODEL_TRANSPORT_FILES.json').write_bytes(enc(rows));print(json.dumps(rows))
if __name__=='__main__':main()
