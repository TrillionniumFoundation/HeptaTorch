from pathlib import Path
import json,hashlib
root=Path('/tmp/heptatorch_root_v325_integration')
review=json.loads((root/'generated-v1/review.json').read_bytes())
locations=json.loads((root/'local-locations.json').read_bytes())['found']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
public=review['publication_files'];known={n:r['text'].encode()for n,r in public.items()}
for n,r in review['formal_complete11'].items():known[n]=(r if isinstance(r,str)else r['text']).encode()
manifest={n:r['identity']for n,r in public.items()}
(root/'generated-v1/publication-manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
for n,r in public.items():
 b=r['text'].encode();assert pin(b)==r['identity'];p=root/'generated-v1/files'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert pin(p.read_bytes())==r['identity']
expected=dict(review['complete_source_lock']['files'])
for n in ['tools/ci/typed_chain2075_metadata_v2_native_ci_v1/source-lock.json','.github/workflows/typed-chain2075-metadata-v2-native.yml']:expected[n]=manifest[n]
assert len(expected)==70
rows={}
for n,wanted in expected.items():
 b=known[n] if n in known else Path(locations[n]['path']).read_bytes()
 assert pin(b)==wanted,n
 p=root/'source-only-checkout'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert pin(p.read_bytes())==wanted
 rows[n]=wanted
(root/'source-only-output').mkdir()
out=dict(status='RESTORED_COMPLETE70_SOURCE_INPUTS_WITH_NEW_PHYSICAL_IDENTITIES',files=rows,publications=len(public),original_inode_claimed=False)
(root/'root-source-restore.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=out['status'],source_inputs=len(rows),publications=len(public))))
