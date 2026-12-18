import base64,gzip,hashlib,json
from pathlib import Path
R=Path('/tmp/heptatorch-root-empty48-primary-v1/recovery');ROOT=R.parent/'repository';HERE=ROOT/'tests/training_joint3368_original_applications_v1'
old=json.loads((R/'applications3271-source-v2-request.json').read_bytes());original=old['args'][-1];text=original;edits=[]
for a,b in [
 ("out=Path('/tmp/HeptaTorch-training-rankn3271-applications-source-v2')","out=Path('/tmp/HeptaTorch-training-joint3368-applications-source-v1')"),
 ('assert len(before)==60','assert len(before)==76'),
 ('heptatorch.training-rankn3271.applications-source-resource.v1','heptatorch.training-joint3368.applications-source-resource.v1'),
 ('tests/training_rankn3271_original_applications_v1','tests/training_joint3368_original_applications_v1'),
 ('PASS_COMPLETE60_APPLICATION_SOURCES_AND_ORIGINAL_CLI','PASS_COMPLETE76_APPLICATION_SOURCES_AND_ORIGINAL_CLI'),
 ('application_files=60','application_files=76')]:
 n=text.count(a);assert n>0 and b not in text;edits.append(dict(before=a,after=b,count=n));text=text.replace(a,b)
inverse=text
for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse==original
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(name,v):(R/name).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
files=[]
for p in sorted(HERE.rglob('*')):
 if p.is_file():
  b=p.read_bytes();files.append(dict(path=p.relative_to(ROOT).as_posix(),content=b.decode(),**pin(b)))
assert len(files)==76
index=pin((HERE/'source-index.json').read_bytes());payload=dict(files=files,source_index_sha256=index['sha256']);raw=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
stdin=json.dumps(dict(gzip_base64=base64.b64encode(gzip.compress(raw,mtime=0)).decode(),uncompressed=pin(raw)),sort_keys=True,separators=(',',':'))
request=dict(old);request['args']=[*old['args'][:-1],text];request['stdin']=stdin;request['idempotency_key']='heptatorch-training-joint3368-applications-source-v1-'+hashlib.sha256((text+stdin).encode()).hexdigest()[:18]
assert len(stdin.encode())<=1<<20 and {k:v for k,v in request.items() if k not in ('args','stdin','idempotency_key')}=={k:v for k,v in old.items() if k not in ('args','stdin','idempotency_key')}
dump('applications3368-source-request.json',request);dump('applications3368-source-bootstrap-inverse.json',dict(original=pin(original.encode()),derived=pin(text.encode()),edits=edits,complete_original_source_bootstrap_inverse=True,original_process_and_resource_limits_unchanged=True))
dump('applications3368-source-files.json',[dict(path=x['path'],content=x['content']) for x in files])
print(json.dumps(dict(files=76,source_index=index,stdin_bytes=len(stdin.encode()),idempotency_key=request['idempotency_key'],complete_original_bootstrap_inverse=True)))
