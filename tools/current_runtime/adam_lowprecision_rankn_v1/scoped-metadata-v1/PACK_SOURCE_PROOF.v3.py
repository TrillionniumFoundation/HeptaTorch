#!/usr/bin/env python3
import base64,hashlib,json,resource,signal,time,zlib
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);started=time.monotonic();cpu=time.process_time()
 source=H/'metadata-transpose-first-refusal-v1/actual-source-v3/result/COMPLETE_SOURCE_RELATION.json.zlib';raw=source.read_bytes();assert(len(raw),pin(raw)['sha256'])==(530543,'af9361bef0991a3c266926e9d748e976a009c00d95252539893d9ecb4b52e1e4')
 d=zlib.decompressobj();body=d.decompress(raw)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and(len(body),pin(body)['sha256'])==(3477511,'bc53ef3a1862e0d38c7586a2e394652b9a6cc9d1d834076a146739ec33f2691a')
 proof=json.loads(body);assert len(proof['body_relations'])==3 and len(proof['clone_relations'])==1 and proof['whole_runtime_inverse_equal']is True and len(proof['all113_before'])==len(proof['all113_after'])==113
 out=H/'metadata-transpose-first-refusal-v1/source-proof-v3';out.mkdir(exist_ok=False);parts=[]
 for i,at in enumerate(range(0,len(raw),65536)):
  piece=raw[at:at+65536];name='part-%04d.json'%i;payload=enc(dict(schema='heptatorch.lossless.bytes-part.v1',index=i,offset=at,bytes=len(piece),sha256=pin(piece)['sha256'],base64=base64.b64encode(piece).decode()));put(out/name,payload);parts.append(dict(path=name,content=pin(payload),offset=at,decoded=pin(piece)))
 joined=b''.join(base64.b64decode(json.loads((out/x['path']).read_bytes())['base64'],validate=True)for x in parts);assert joined==raw and source.read_bytes()==raw
 result=dict(schema='heptatorch.adam-lowp-rankn.scoped-metadata.source-proof-transport.v3',status='PASS_COMPLETE_RELATION_TRANSPORT',encoded=pin(raw),decoded=pin(body),parts=parts,source_functions=4630,complete113=113,whole_zlib_EOF=True,whole_part_inverse=True,VM_native_Torch_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
 put(out/'INDEX.json',enc(result));print(json.dumps({k:result[k]for k in('status','encoded','decoded','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
