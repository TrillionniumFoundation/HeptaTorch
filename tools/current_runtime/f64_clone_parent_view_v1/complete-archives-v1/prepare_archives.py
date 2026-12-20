"""Encode every preserved clone-view stage archive for exact Git transport."""
from pathlib import Path
import base64,hashlib,json
N=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1/f64-clone-parent-view-v1')
O=Path('/run/heptatorch-root-source-recovery2-v1/clone-complete-publication-v1')
PREFIX='tools/current_runtime/f64_clone_parent_view_v1/complete-archives-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 O.mkdir(exist_ok=False);repository=O/'repository';repository.mkdir();rows=[];archives=[]
 def add(relative,raw):
  p=repository/relative;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(raw)
  rows.append(dict(path=PREFIX+'/'+relative,source=str(p),mode='100644',**pin(raw),git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
 for record in json.loads((N/'publication-v1/preserved-archive-inventory.json').read_bytes()):
  d=Path(record['preserved_path']);raw=(d/'complete-originals.tar.gz').read_bytes();assert pin(raw)==record['archive']
  parts=[]
  for offset in range(0,len(raw),393216):
   block=raw[offset:offset+393216];encoded=base64.b64encode(block);relative='archives/'+record['name']+'/parts/%05d.b64'%(offset//393216)
   assert base64.b64decode(encoded,validate=True)==block;add(relative,encoded)
   parts.append(dict(path=relative,offset=offset,decoded=pin(block),encoded=pin(encoded)))
  index=(d/'index.json').read_bytes();result=(d/'result.json').read_bytes()
  index_path='archives/'+record['name']+'/index.json';result_path='archives/'+record['name']+'/result.json'
  add(index_path,index);add(result_path,result)
  archives.append(dict(name=record['name'],archive=record['archive'],parts=parts,index=dict(path=index_path,**pin(index)),result=dict(path=result_path,**pin(result)),members=record['members'],status=record['status']))
 manifest=dict(schema='heptatorch.f64-clone-parent-view.complete-archives.v1',source_commit='39da4fefb083cecd6f2686aa6de6dc0a3a146927',archives=archives,archive_bytes=sum(r['archive']['bytes']for r in archives),archive_count=9,original_members=sum(r['members']for r in archives),all_payload_bytes_included=True,native_executed_by_transport=False,full_pytorch_rewrite_complete=False)
 add('manifest.json',(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode())
 add('verify.py',(N/'verify_complete_archives.py').read_bytes())
 (O/'prepared-rows.json').write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n')
 (N/'publication-v1/complete-archives-prepared-rows.json').write_bytes((O/'prepared-rows.json').read_bytes())
 print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes']for r in rows),archive_bytes=manifest['archive_bytes'],members=manifest['original_members']),sort_keys=True))
if __name__=='__main__':main()
