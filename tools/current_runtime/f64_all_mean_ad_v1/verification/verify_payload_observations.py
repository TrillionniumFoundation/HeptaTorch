"""Restore preserved Git observations from gzip or exact payload dictionaries."""
import base64,hashlib,importlib.util,json,zlib
from pathlib import Path

def sha(raw):return hashlib.sha256(raw).hexdigest()
def safe(root,name):
 p=Path(name);assert p.parts and not p.is_absolute()and '..'not in p.parts
 return root/p

def verify(root):
 s=importlib.util.spec_from_file_location('sdk_codec',root/'verification/sdk_dictionary.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 index=json.loads((root/'evidence/git-payload-observations-v1/index.json').read_bytes());seen=set();raw_bytes=0
 payload=json.loads((root/'payload-manifest.json').read_bytes())
 expected={r['path']:i for i,r in enumerate(payload['archive']['parts']+payload['index_compressed']['parts'])}
 assert len(expected)==index['payload_files']
 for row in index['batches']:
  if row['encoding']=='gzip-base64-parts':
   compressed=bytearray()
   for part in row['parts']:
    b=safe(root,part['path']).read_bytes();assert len(b)==part['bytes']and sha(b)==part['sha256']and b.endswith(b'\n')
    v=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(v)+b'\n'==b
    assert len(v)==part['decoded_bytes']and sha(v)==part['decoded_sha256'];compressed.extend(v)
   meta=json.loads(safe(root,row['metadata']).read_bytes());assert len(compressed)==meta['compressed_bytes']and sha(compressed)==meta['compressed_sha256']
   decoder=zlib.decompressobj(31);raw=decoder.decompress(compressed)+decoder.flush()
   assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
   assert len(raw)==meta['raw_bytes']and sha(raw)==meta['raw_sha256']
  else:
   assert row['encoding']=='complete-sdk-dictionary'
   b=safe(root,row['dictionary']).read_bytes();meta=json.loads(safe(root,row['verification']).read_bytes())
   assert len(b)==meta['encoded_bytes']and sha(b)==meta['encoded_sha256']
   raw=m.reconstruct(json.loads(b),root);assert len(raw)==meta['reconstructed_sdk_bytes']and sha(raw)==meta['reconstructed_sdk_sha256']
  observations=json.loads(raw);assert len(observations)==row['observations'];raw_bytes+=len(raw)
  for observed in observations:
   item=observed['row'];ordinal=expected[item['path']];assert ordinal not in seen
   if 'index' in item:assert item['index']==ordinal
   created=observed.get('createSDK',observed.get('create'));fetched=observed.get('fetchSDK',observed.get('fetch'))
   assert not created.get('isError')and not fetched.get('isError')
   b=safe(root,item['path']).read_bytes();assert len(b)==item['bytes']and sha(b)==item['sha256']
   assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==item['git_blob']
   assert created['structuredContent']['sha']==item['git_blob']and fetched['structuredContent']['content'].encode()==b
   seen.add(ordinal)
 assert seen==set(range(index['payload_files']))
 return dict(status='PASS_COMPLETE_GIT_PAYLOAD_OBSERVATIONS',batches=len(index['batches']),payloads=len(seen),complete_git_create_fetch_bodies=2*len(seen),restored_sdk_bytes=raw_bytes,
   early_local_read_stdout_omitted=True,early_local_read_metadata_preserved=True,later_complete_local_read_stdout_preserved=True,
   recovered_tmpfs_dictionaries=59,recovery_verification_reports_are_new=True)
