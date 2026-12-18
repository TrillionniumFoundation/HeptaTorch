#!/usr/bin/env python3
"""Rebuild the whole original fixed-Torch controller with only supplement inputs."""
from pathlib import Path
import ast,base64,gzip,hashlib,json
SOURCE=Path('/tmp/heptatorch-mse-same-parent-public-v2/source/reference')
BASIS=Path('/tmp/HeptaTorch-root-recovery-v1/mse3608-reference-preparation/controller-template.py')
OUT=Path('/tmp/heptatorch-mse-same-parent-public-v2/reference-request-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,b):
 with p.open('xb') as f:f.write(b)
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
OUT.mkdir(exist_ok=False)
files={p.name:p.read_bytes() for p in SOURCE.iterdir()};need(len(files)==29,'complete source-checked reference package')
manifest=files['source-index.json'];need(pin(manifest)==dict(bytes=4133,sha256='35ecac0e9f1dc62dea1ac60ee10bdd2f786fbc0f3b97e4b13608063723d6f566'),'entire frozen supplement index')
for name,want in json.loads(manifest)['files'].items():need(pin(files[name])==want,'all exact source files')
payload={name:dict(base64=base64.b64encode(raw).decode(),pin=pin(raw)) for name,raw in files.items()}
raw=data(payload);packed=gzip.compress(raw,mtime=0);encoded=base64.b64encode(packed).decode()
original=BASIS.read_bytes();text=original.decode();changes=[]
def change(before,after,count=1):
 global text
 need(text.count(before)==count,'whole original controller edit '+before[:80]);text=text.replace(before,after);changes.append(dict(before=before,after=after,count=count))
change('/tmp/HeptaTorch-mse-loss3608-public192-reference-H-v1','/tmp/HeptaTorch-mse-same-parent63-reference-H-v1')
change('INDEX={"bytes":2732,"sha256":"51b02fa4e89b01a63e66244285ebaa0407e65996cb578ef8fdf00e9ca86634f9"}',
       'INDEX='+json.dumps(pin(manifest),separators=(',',':')))
change('len(payload)==20','len(payload)==29')
change('heptatorch.mse-loss3608.fixed-reference-complete-stage.v1','heptatorch.mse-same-parent.fixed-reference-complete-stage.v1')
change('r["cases"]==192','r["cases"]==63')
change('r["cycles"]==288','r["cycles"]==126')
change('r["snapshots"]==1680','r["snapshots"]==756')
change('PASS_FIXED_MSE_PUBLIC192_REFERENCE','PASS_FIXED_MSE_SAME_PARENT63_REFERENCE',2)
change('cases=192,cycles=288,snapshots=1680','cases=63,cycles=126,snapshots=756')
template=text.encode();reverse=text
for e in reversed(changes):
 need(reverse.count(e['after'])==e['count'],'whole reverse controller occurrence');reverse=reverse.replace(e['after'],e['before'])
need(reverse.encode()==original,'whole complete original fixed controller inverse')
need(text.count('__PAYLOAD__')==1,'single complete literal payload');bootstrap=text.replace('__PAYLOAD__',encoded).encode()
need(bootstrap.decode().replace(encoded,'__PAYLOAD__').encode()==template,'whole payload insertion inverse')
ast.parse(bootstrap);compile(bootstrap,'bootstrap.py','exec',dont_inherit=True,optimize=0)
save(OUT/'basis-controller-template.py',original);save(OUT/'controller-template.py',template);save(OUT/'bootstrap.py',bootstrap)
save(OUT/'complete-reference-source.json.gz',packed)
proof=dict(schema='heptatorch.mse-same-parent.reference-controller-inverse.v1',original=pin(original),derived=pin(template),
 changes=changes,complete_original_file_inverse=True,bootstrap=pin(bootstrap),source_bundle_raw=pin(raw),source_bundle_gzip=pin(packed),
 source_index=pin(manifest),complete_payload_insertion_inverse=True,reference_sources=29,original_worker_timeout=1200,
 original_source_check_timeout=1200,original_reference_supervisor_timeout=1500,original_eleven_and_custody_unchanged=True,
 cases=63,cycles=126,snapshots=756,fields=9072,native_executed=False,Torch_executed=False)
save(OUT/'controller-inverse.json',data(proof));print(json.dumps({k:v for k,v in proof.items() if k!='changes'},sort_keys=True))
