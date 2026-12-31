"""Collect exact current v4 files and immutable v2/v3 history without replaying jobs."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
V2=pathlib.Path('/workspace/heptatorch-source147-stage-repair-v2')
V3=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v3')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def main():
 files={}
 def add(name,path):
  p=pathlib.Path(path);b=p.read_bytes();b.decode('utf-8');sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
  row=dict(name=name,path=str(p),**pin(b),git_blob_sha=sha,receipt_root=str(ROOT/'delivery-git-receipts'))
  assert name not in files or files[name]==row;files[name]=row
 for prefix,root,manifest in [('history/v3/preparation',V3,'PUBLICATION.local.json'),('current/v4/preparation',ROOT,'PUBLICATION.local.json')]:
  for x in json.loads((root/manifest).read_bytes()):add(prefix+'/'+x['name'],x['path'])
 add('history/v2/PREPARED_DELIVERY_LEDGER.json',V2/'DELIVERY_LEDGER.json')
 for x in json.loads((V2/'ACTUAL_ALL_PUBLICATION.local.json').read_bytes()):add('history/v2/'+x['name'],x['path'])
 for prefix,root,dirs in [('history/v3',V3,['actual-install','actual-source','unit-release']),('current/v4',ROOT,['actual-install','actual-binding','actual-source','proposal-source','actual-entity-diagnosis'])]:
  for directory in dirs:
   for p in sorted((root/directory).rglob('*')):
    if p.is_file()and p.suffix in['.json','.jsonl','.log','.txt','.py']:add(prefix+'/'+p.relative_to(root).as_posix(),p)
 for name in ['PREPARE_ACTUAL_CHECKER_V3.py','VERIFY_ACTUAL_SOURCE147.v3.py','ACTUAL_CHECKER_WHOLE_INVERSE.json','RELEASE_TERMINATED_V2_UNIT.py']:
  add('history/v3/'+name,V3/name)
 for name in ['REVIEW_ACTUAL_INSTALL_V4.py','VERIFY_ACTUAL_SOURCE147.v4.py','ACTUAL_CHECKER_WHOLE_INVERSE.json','VERIFY_ACTUAL_BINDING_V4.py','MAKE_CURRENT_DELIVERY_V4.py','DIAGNOSE_COMPLETE_ENTITY_CUSTODY.py','VERIFY_ENTITY_DIAGNOSIS_V1.py']:
  add('current/v4/'+name,ROOT/name)
 receipts={}
 for root in[V2,V3,ROOT]:
  for directory in ['git-receipts','actual-git-receipts','delivery-git-receipts']:
   for p in(root/directory).glob('*.json'):
    j=json.loads(p.read_bytes());row=j['row'];assert j['whole_utf8_equal']is True and j['fetched_blob_sha']==row['git_blob_sha'];receipts[row['git_blob_sha']]=dict(path=str(p),**pin(p.read_bytes()),row=row)
 missing={};out=[]
 for name,row in sorted(files.items()):
  r=receipts.get(row['git_blob_sha'])
  if r is not None:
   assert all(r['row'][k]==row[k]for k in['bytes','sha256','git_blob_sha']);row['whole_git_readback_verified']=True;row['git_readback_receipt']=dict(path=r['path'],bytes=r['bytes'],sha256=r['sha256'])
  else:missing.setdefault(row['git_blob_sha'],row)
  out.append(row)
 (ROOT/'CURRENT_DELIVERY_FILES.local.json').write_bytes(enc(out))
 (ROOT/'CURRENT_DELIVERY_MISSING.local.json').write_bytes(enc(list(missing.values())))
 print(json.dumps(dict(files=len(out),bytes=sum(x['bytes']for x in out),unique_blobs=len({x['git_blob_sha']for x in out}),missing_unique_blobs=len(missing),missing_bytes=sum(x['bytes']for x in missing.values())),sort_keys=True))
if __name__=='__main__':main()
