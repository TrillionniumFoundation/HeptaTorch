import base64,hashlib,json,stat
from pathlib import Path
root=Path("/home/agent/heptatorch-root-continuation-v13/native2732-cloud-git52")
config=json.loads((root/'recovery-config-normalized.json').read_bytes());files=[]
for number,row in enumerate(config['files']):
 parts=sorted((root/'transport').glob('%05d.*.b64'%number));assert parts
 encoded=b''.join(p.read_bytes() for p in parts);compact=b''.join(encoded.split());raw=base64.b64decode(compact,validate=True)
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],('full size/SHA256',row['path'],len(raw))
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob'],('full Git blob',row['path'])
 target=root/'repository'/row['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);target.chmod(row['mode']);assert target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==row['mode']
 files.append(dict(row,complete_original_and_Git_equal=True,complete_local_readback_equal=True))
result=dict(status='PASS_COMPLETE_PINNED_GIT_FILES_AND_LOCAL_READBACK',files=files,repository=config['repository'],ref=config['ref'],complete_bytes=sum(r['bytes'] for r in files),native_executed=False,Torch_executed=False)
(root/'root-complete-readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='files'},sort_keys=True))
