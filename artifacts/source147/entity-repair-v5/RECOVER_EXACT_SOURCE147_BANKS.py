"""Recover discarded temporary banks from complete previously frozen Git envelopes."""
import base64,hashlib,json,pathlib,types
V4=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v4')
OUT=pathlib.Path('/tmp/heptatorch-source147-reconnect')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 ledger=json.loads((V4/'inputs/SOURCE147_PREPARED76_LEDGER.json').read_bytes());q=json.loads((V4/'inputs/MATERIALIZATION_REQUEST.original.json').read_bytes())
 rows=[r for r in ledger['files']if r['name'].startswith('transport/BUNDLE')];assert len(rows)==13
 parts=[];offset=0;readbacks=[]
 for i,r in enumerate(rows):
  raw=(OUT/r['name']).read_bytes();assert pin(raw)=={k:r[k]for k in ['bytes','sha256']}and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_sha']
  j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True);assert j['part']==i and j['offset']==offset and j['source']==q['bundle_parts'][i]and pin(b)=={k:j['source'][k]for k in ['bytes','sha256']};parts.append(b);offset+=len(b);readbacks.append(dict(name=r['name'],**pin(raw),git_blob_sha=r['git_sha']))
 raw=(V4/'inputs/MATERIALIZE_SOURCE147.original.py').read_bytes();M=types.ModuleType('original_materializer');exec(compile(raw,'original_materializer','exec'),M.__dict__)
 values=M.decode_bundle(parts,q);assert len(values)==88
 restored=[]
 for version,dirname in [('v2','heptatorch-source147-stage-repair-v2'),('v3','heptatorch-source147-profile-repair-v3'),('v4','heptatorch-source147-profile-repair-v4')]:
  root=pathlib.Path('/workspace')/dirname;temp=pathlib.Path('/tmp')/dirname
  for name,b in values.items():
   p=temp/'original-values'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  controller=(root/'prepared'/('MATERIALIZE_SOURCE147.'+version+'.py')).read_bytes();N=types.ModuleType('recovered_'+version);exec(compile(controller,'recovered_'+version,'exec'),N.__dict__)
  request=json.loads((root/'prepared'/('MATERIALIZATION_REQUEST.'+version+'.json')).read_bytes())
  derived,review=N.derive_source147_retry(dict(values),request)
  assert enc(review)==(root/'prepared/DERIVATION.json').read_bytes()and pin(N.enc(review))==request['retry_derivation']
  spec,preflight=N.preflight(derived,request)
  for name,b in derived.items():
   p=temp/'derived-values'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  manifest=json.loads((root/'PUBLICATION.local.json').read_bytes())
  checked=0
  for r in manifest:
   p=pathlib.Path(r['path']);b=p.read_bytes();assert pin(b)=={k:r[k]for k in ['bytes','sha256']}
   if 'git_blob_sha'in r:assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha']
   checked+=1
  restored.append(dict(version=version,whole_manifest_entries_checked=checked,derived_member_count=len(derived),original_members=88,original_bundle_unchanged=True,whole_existing_derivation_identical=True,complete_original_preflight_pass=True))
 report=dict(schema='heptatorch.source147.exact-temporary-bank-recovery.v1',status='PASS_ALL_ORIGINAL88_AND_V2_V3_V4_DERIVATIONS_RECOVERED',complete_git_envelopes=readbacks,compressed_bundle=q['compressed_bundle'],decoded_bundle=q['decoded_bundle'],restored=restored,original_actual_jobs_relaunched=False)
 target=pathlib.Path('/workspace/heptatorch-source147-entity-repair-v5/EXACT_TEMPORARY_BANK_RECOVERY.json');target.write_bytes(enc(report));print(json.dumps(dict(status=report['status'],restored=restored),sort_keys=True))
if __name__=='__main__':main()
