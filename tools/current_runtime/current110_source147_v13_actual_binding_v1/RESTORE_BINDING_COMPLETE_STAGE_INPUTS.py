"""Restore exactly the two fully read v13 stage inputs using the verified installation report."""
from pathlib import Path
import hashlib,json,os
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
original=(R/'actual-install/REPORT.json').read_bytes()
assert pin(original)==dict(bytes=7294096,sha256='561765f1287f6904f4f324d4d28fbf3af64da373dd025213a055caf8a5fe1ea4')
installed=json.loads(original);published={x['name']:x['row']for x in installed['published_outputs']}
raw=(R/'actual-binding/H_STAGE_INPUTS.raw.json').read_bytes();supplied=json.loads(raw)
assert supplied['truncated']is False and len(supplied['files'])==2
expected={published['stage/'+n]['path']:n for n in ['CONTROL_MANIFEST.json','RUN_SOURCE_INPUTS.json']}
assert set(expected)=={x['path']for x in supplied['files']}
records=[]
for x in supplied['files']:
 name=expected[x['path']];b=x['text'].encode()
 assert x['eof']is True and pin(b)==dict(bytes=x['size'],sha256=x['sha256'])=={k:published['stage/'+name][k]for k in ['bytes','sha256']}
 target=R/'derived-values/stage'/name;put(target,b)
 records.append(dict(name=name,original_remote_path=x['path'],original_remote_version=x['version'],whole=pin(b),current_local_path=str(target),all_complete_bytes_equal=True))
manifest=json.loads((R/'derived-values/stage/CONTROL_MANIFEST.json').read_bytes());run=(R/'derived-values/stage/RUN_SOURCE_INPUTS.json').read_bytes()
assert len(manifest['files'])==26 and manifest['files']['RUN_SOURCE_INPUTS.json']==pin(run)
result=dict(schema='heptatorch.source147.v13.complete-binding-stage-input-restoration.v1',status='PASS_WHOLE_CURRENT_STAGE_INPUTS_MATCH_PREVIOUS_VERIFIED_INSTALLATION',installation_report=pin(original),complete_native_response=pin(raw),files=records,restored_now=True,remote_modified=False,historical_inode_changes_inferred=False,source_started=False)
put(R/'actual-binding/COMPLETE_STAGE_INPUT_RESTORATION.json',enc(result));print(json.dumps(result,sort_keys=True))
