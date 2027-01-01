#!/usr/bin/env python3
"""Change only byte transport granularity; preserve the complete original ZIP/index."""
import base64,hashlib,json,resource,signal,time
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H/'custody-rebind-native12-v2';OUT=H/'custody-rebind-transport512k-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();start=time.monotonic()
 original=(ROOT/'COMPLETE_ORIGINAL_RECORDS.zip').read_bytes();raw_index=(ROOT/'INDEX.json').read_bytes();raw_report=(ROOT/'REPORT.json').read_bytes()
 assert(len(original),pin(original)['sha256'])==(4459482,'07a62e80bf3df45e8a948c21740830945fec9941f2b6f7e00ab260dfc848a90f')
 assert(len(raw_index),pin(raw_index)['sha256'])==(144484,'618a92e9a3fd5f75361f48ec61125fa45c9bad89201d22626dea7a6b405fde3f')
 observed=json.loads(raw_report);assert observed['status']=='PASS_COMPLETE_SELECTED_ROOTS_ARCHIVE_TRANSPORT_AND_RESTORE'and observed['members']==139 and observed['expanded_bytes']==12051441
 OUT.mkdir(exist_ok=False);parts=[]
 for i,offset in enumerate(range(0,len(original),524288)):
  body=original[offset:offset+524288];raw=enc(dict(index=i,offset=offset,**pin(body),base64=base64.b64encode(body).decode()));name='part-%04d.json'%i;put(OUT/name,raw);parts.append(dict(path=name,index=i,offset=offset,content=pin(raw),decoded=pin(body)))
 restored=b''.join(base64.b64decode(json.loads((OUT/x['path']).read_bytes())['base64'],validate=True)for x in parts);assert restored==original
 assert(ROOT/'COMPLETE_ORIGINAL_RECORDS.zip').read_bytes()==original and(ROOT/'INDEX.json').read_bytes()==raw_index and(ROOT/'REPORT.json').read_bytes()==raw_report
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;assert used<=10 and elapsed<15
 index=dict(schema='heptatorch.complete-custody.coarse-transport.v1',archive=pin(original),original_complete_census=pin(raw_index),original_custody_report=pin(raw_report),complete_members=139,expanded_bytes=12051441,parts=parts,coarse_parts_replace_only_original_fine_transport=True,original69_fine_parts_are_local_transport_history_not_required_for_this_delivery=True,complete_original_zip_unchanged=True,whole_transport_inverse=True,CPU_seconds=used,wall_seconds=elapsed,source_native_VM_Torch_executed=False)
 put(OUT/'INDEX.json',enc(index));signal.alarm(0);print(json.dumps(dict(status='PASS_EXACT_NINE_PART_ZIP_TRANSPORT',parts=len(parts),archive=pin(original),index=pin(enc(index)),CPU_seconds=used,wall_seconds=elapsed),sort_keys=True))
if __name__=='__main__':main()
