from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent
OUT=R/'repository'
D='reports/f64_factory3485_noalias_profile_execution_v1/desktop-deployment-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
names=['README.md','request.json','launch-tool.json','terminal-tool.json','streams-tool.json',
 'report-chunk.json','archive-write.json','initial-missing-directory-write.json',
 'source-64803-complete-remote-postread.json','deployment.json','stdout','stderr',
 'complete-consumer.zip','components-manifest.json','original-deploy-program.py','publish.py']
rows=[]
for name in names:
 raw=(R/name).read_bytes();p=OUT/D/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(0o644)
 assert p.read_bytes()==raw
 rows.append(dict(path=(Path(D)/name).as_posix(),bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),status='added'))
(R/'publication-manifest.json').write_bytes(enc(dict(repository='TrillionniumFoundation/HeptaTorch',files=rows,all_added_only=True)))
print(json.dumps(dict(files=len(rows),bytes=sum(x['bytes'] for x in rows))))
