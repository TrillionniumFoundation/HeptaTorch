#!/usr/bin/env python3
"""Archive the original complete local relation bytes without recompression."""
import base64,hashlib,json,sys,zlib
from pathlib import Path

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def verify(raw):
 e=json.loads(raw);assert e['schema']=='heptatorch.current110.complete-owner147-chain-original-transport.v1'
 compressed=base64.b64decode(e['complete_original_compressed_base64'],validate=True);assert pin(compressed)==e['compressed']==dict(bytes=326179,sha256='67b0708704c56c4faab7dd1adc2c2b8dbd7c6f7f329d6c81718ed2e3f7ede539')
 d=zlib.decompressobj();decoded=d.decompress(compressed,e['decoded']['bytes']+1);assert d.eof and not d.unused_data and not d.unconsumed_tail;decoded+=d.flush();assert pin(decoded)==e['decoded']==dict(bytes=14811258,sha256='055c2a6e51050e427114f7d6ba963a31606bf8b6a6a5b064b7d1d5a90703aa44')
 x=json.loads(decoded);assert x['current147_to134']['counts']==dict(source=37,calls=10,steps=5)
 y=x['complete_original134_to70'];assert y['original130_to70']['counts']==dict(source=134,calls=474,steps=25)
 assert y['original633_relation_callable_unchanged'] is True and x['all_original_relation_callables_unchanged'] is True and x['all_original_counter_and_observational_fields_retained'] is True
 assert x['full_SOURCE_admission'] is None and x['native_qualification'] is None
 return decoded

def main():
 r=Path('/tmp/heptatorch-source32-ci-recovery-v2/owner147-complete-chain-v2');decoded=(r/'COMPLETE_OWNER147_CHAIN_RELATION.json').read_bytes();packed=(r/'COMPLETE_OWNER147_CHAIN_RELATION.json.zlib').read_bytes()
 e=dict(schema='heptatorch.current110.complete-owner147-chain-original-transport.v1',encoding='original-single-zlib-base64',compressed=pin(packed),decoded=pin(decoded),complete_original_compressed_base64=base64.b64encode(packed).decode(),recompression_performed=False,actual_model_reexecution_in_this_check=False,full_SOURCE_admission=None,original32_admission=None)
 raw=enc(e);assert verify(raw)==decoded;p=r/'COMPLETE_CHAIN_PROOF.envelope.json'
 with p.open('xb')as f:f.write(raw)
 print(json.dumps(dict(path=str(p),**pin(raw))))
if __name__=='__main__':main()
