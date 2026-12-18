import hashlib,json
from pathlib import Path
R=Path('/tmp/heptatorch-root-empty48-primary-v1/recovery')
ROOT=R.parent/'repository'
OLD=json.loads((R/'empty48-3271-source-request.json').read_bytes())
original=OLD['args'][-1]
text=original
edits=[]
for before,after in [
 ('BASE=Path("/tmp/HeptaTorch-training-union-empty48-source-v2/repository")','BASE=Path("/tmp/HeptaTorch-training-rankn3271-empty48-source-v1/repository")'),
 ('OUT=Path("/tmp/HeptaTorch-training-rankn3271-empty48-source-v1")','OUT=Path("/tmp/HeptaTorch-training-joint3368-empty48-source-v1")'),
 ('tests/training_rankn3271_empty48_v1','tests/training_joint3368_empty48_v1'),
 ('heptatorch.empty48.rankn3271.source-resource.v1','heptatorch.empty48.joint3368.source-resource.v1'),
 ('PASS_ALL597_SOURCE_AND_COMPLETE48_REFERENCE_WITH14_FAULT_CONTROLS','PASS_ALL652_SOURCE_AND_COMPLETE48_REFERENCE_WITH14_FAULT_CONTROLS'),
 ('FAIL_COMPLETE_EMPTY48_RANKN3271_SOURCE_RETAINED','FAIL_COMPLETE_EMPTY48_JOINT3368_SOURCE_RETAINED')]:
 count=text.count(before);assert count>0 and after not in text
 edits.append(dict(before=before,after=after,count=count));text=text.replace(before,after)
inverse=text
for e in reversed(edits):
 assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse==original
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(name,value):(R/name).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
files=[]
for relative in ['tests/training_joint3368_empty48_v1','tests/training_joint3368_shared_v1']:
 for path in sorted((ROOT/relative).iterdir()):
  if path.is_file():
   raw=path.read_bytes();files.append(dict(path=str(path.relative_to(ROOT)),content=raw.decode(),**pin(raw)))
lock=pin((ROOT/'tests/training_joint3368_empty48_v1/native-source-lock.json').read_bytes())
payload=dict(new_files=files,lock_sha256=lock['sha256'])
request=dict(OLD);request['args']=[*OLD['args'][:-1],text];request['stdin']=json.dumps(payload,sort_keys=True,separators=(',',':'))
assert len(request['stdin'].encode())<=1<<20
request['idempotency_key']='heptatorch-training-joint3368-empty48-source-v1-'+hashlib.sha256((text+request['stdin']).encode()).hexdigest()[:16]
for k in ('cpu_quota_percent','memory_max_bytes','nice','timeout_seconds','host','executable','cwd'):assert request[k]==OLD[k]
dump('joint3368-empty48-source-request.json',request)
dump('joint3368-empty48-source-bootstrap-inverse.json',dict(schema='heptatorch.training3368.empty48.original3271-bootstrap-inverse.v1',original=pin(original.encode()),derived=pin(text.encode()),edits=edits,complete_original_bootstrap_inverse=True,original_resource_and_process_limits_preserved=True,native_executed=False))
dump('joint3368-empty48-source-files.json',[dict(path=x['path'],content=x['content']) for x in files if x['path'].startswith('tests/training_joint3368_empty48_v1/')])
print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_SOURCE_BOOTSTRAP_INVERSE',inputs=len(files),stdin_bytes=len(request['stdin'].encode()),idempotency_key=request['idempotency_key'],source_lock=lock,edits=len(edits))))
