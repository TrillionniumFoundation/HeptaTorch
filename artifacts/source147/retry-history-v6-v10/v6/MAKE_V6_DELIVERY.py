"""Index complete v6 controls and actual native originals; do not change Git refs."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
DERIVED=pathlib.Path('/tmp/heptatorch-source147-query-context-repair-v6/derived-values')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 files={}
 def add(name,p):
  b=p.read_bytes();b.decode('utf-8');sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
  files[name]=dict(name=name,path=str(p),**pin(b),git_blob_sha=sha,receipt_root=str(ROOT/'git-receipts'))
 for p in sorted(ROOT.rglob('*')):
  if p.is_file()and p.suffix in ['.py','.json','.jsonl','.log','.txt']and not any(x in ['git-receipts','local-partial-writes','__pycache__']for x in p.relative_to(ROOT).parts)and p.name not in ['PUBLICATION.local.json','MISSING.local.json','DELIVERY_LEDGER.json','DELIVERY_LEDGER.row.json']:
   add(p.relative_to(ROOT).as_posix(),p)
 for directory in ['stage','proofs','metadata']:
  for p in sorted((DERIVED/directory).rglob('*')):
   if p.is_file():add('derived/'+p.relative_to(DERIVED).as_posix(),p)
 add('derived/inputs/CURRENT_LOCATION_ALIASES.json',DERIVED/'inputs/CURRENT_LOCATION_ALIASES.json')
 receiptroots=[pathlib.Path('/workspace')/x for x in ['heptatorch-source147-stage-repair-v2','heptatorch-source147-profile-repair-v3','heptatorch-source147-profile-repair-v4','heptatorch-source147-entity-repair-v5']]+[pathlib.Path('/tmp/heptatorch-source147-entity-repair-v5/working'),ROOT,ROOT.parent]
 receipts={}
 for root in receiptroots:
  for directory in ['git-receipts','actual-git-receipts','delivery-git-receipts']:
   for p in (root/directory).glob('*.json'):
    j=json.loads(p.read_bytes());r=j['row'];assert j['whole_utf8_equal']is True and j['fetched_blob_sha']==r['git_blob_sha'];receipts[r['git_blob_sha']]=dict(path=str(p),row=r,**pin(p.read_bytes()))
 out=[];missing={}
 for name,r in sorted(files.items()):
  x=receipts.get(r['git_blob_sha'])
  if x:
   assert all(x['row'][k]==r[k]for k in ['bytes','sha256','git_blob_sha']);r['whole_git_readback_verified']=True;r['git_readback_receipt']={k:x[k]for k in ['path','bytes','sha256']}
  else:missing.setdefault(r['git_blob_sha'],r)
  out.append(r)
 (ROOT/'PUBLICATION.local.json').write_bytes(enc(out));(ROOT/'MISSING.local.json').write_bytes(enc(sorted(missing.values(),key=lambda r:r['bytes'])))
 print(json.dumps(dict(files=len(out),bytes=sum(r['bytes']for r in out),unique_blobs=len({r['git_blob_sha']for r in out}),missing=len(missing),missing_bytes=sum(r['bytes']for r in missing.values())),sort_keys=True))
if __name__=='__main__':main()
