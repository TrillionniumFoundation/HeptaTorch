#!/usr/bin/env python3
"""Independent source/inverse and lossless transport fixture checks; no API or product run."""
import ast
import base64
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import contextlib

BASE=Path(__file__).resolve().parent
REPO=BASE/'repository'
P=REPO/'tools/ci/f64_view2077_original_diagnostics_v1'
INPUT=json.loads((BASE/'check-inputs.json').read_text())
def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
        'git_blob_sha1':hashlib.sha1(('blob %d\0'%len(raw)).encode()+raw).hexdigest()}
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def only_functions(text):
    lines=text.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def rejected(call,label):
    try:call()
    except (ValueError,lzma.LZMAError) as e:return {'case':label,'type':type(e).__name__,'message':str(e)}
    raise AssertionError('expected rejection '+label)

manifest=INPUT['manifest']
for path,identity in manifest.items():
    raw=(REPO/path).read_bytes();assert pin(raw)==identity,(path,pin(raw),identity)
python=[]
for p in sorted(REPO.rglob('*.py')):
    raw=p.read_bytes();ast.parse(raw,filename=str(p));compile(raw,str(p),'exec')
    python.append(p.relative_to(REPO).as_posix())
d=INPUT['derivation']['controller']
assert (P/'controller.py').read_text()==d['after']
actual=d['before']
for row in d['edits']:
    assert actual.count(row['before'])==1,row['label']
    actual=actual.replace(row['before'],row['after'],1)
assert actual==d['after']
for row in reversed(d['edits']):
    assert actual.count(row['after'])==1,row['label']
    actual=actual.replace(row['after'],row['before'],1)
assert actual==d['before']
before=only_functions(d['before']);after=only_functions(d['after'])
unchanged=sorted(name for name in before if name not in ('main','api_json'))
assert all(before[name]==after[name] for name in unchanged)
assert set(after)-set(before)=={'load_carrier','select_original_packet'}
assert (P/'bounded_zip_reader.py').read_text()==INPUT['parent_reader']
config=json.loads((P/'config.json').read_text())
for key,file in [('controller','controller.py'),('reader','bounded_zip_reader.py'),('carrier','carrier.py')]:
    got=pin((P/file).read_bytes());assert config[key]=={x:got[x] for x in ('bytes','sha256')}
assert config['original']['run_id']==49486911778 and config['original']['job_id']==152343781186
assert config['artifact']=={'id':16856214237,'name':'f64-view2077-original1124-49486911778-1',
    'bytes':788981579,'sha256':'4a3f33538b10b4c32cd503a479a884df8a26c36bb8d97137c3e460c37f225455'}
controller=load('f64_diagnostic_source_fixture',P/'controller.py')
codec=load('f64_diagnostic_codec_fixture',P/'carrier.py')
receiver=load('f64_diagnostic_receiver_fixture',P/'receive_log.py')
import yaml
workflow=yaml.load((REPO/'.github/workflows/f64-view2077-original-diagnostics.yml').read_text(),Loader=yaml.BaseLoader)
assert workflow['permissions']=={'contents':'read','actions':'read'}
assert workflow['on']['push']['branches']==['codex/hia-native-20261210-closure']
assert set(workflow['on']['push']['paths'])==set(manifest)
assert 'workflow_dispatch' not in workflow['on'] and workflow['concurrency']['cancel-in-progress']=='false'
job=workflow['jobs']['original-packet-diagnostics']
assert job['runs-on']=='ubuntu-24.04' and job['timeout-minutes']=='30'
assert job['steps'][0]['uses']=='actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683'
assert job['steps'][2]['uses']=='actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'
bash=0
for step in job['steps']:
    if 'run' in step:
        run=step['run']
        assert subprocess.run(['/bin/bash','-n'],input=run.encode(),capture_output=True).returncode==0
        bash+=1
assert config['controller']['sha256'] in json.dumps(config)
assert hashlib.sha256((P/'config.json').read_bytes()).hexdigest() in job['steps'][1]['run']
assert 'rerun' not in [x for n in ast.walk(ast.parse(d['after'])) if isinstance(n,ast.Constant)
    and isinstance(n.value,str) for x in n.value.split('/') if x=='rerun']

fixture=BASE/'fixture';fixture.mkdir()
input_dir=fixture/'input';input_dir.mkdir()
data={
 'empty.bin':b'',
 'boundary.bin':hashlib.shake_256(b'non-product binary transport fixture').digest(1048577),
 'original-manifest.json':b'{"fixture":true,"not_original_run_evidence":true}\n',
 'report-fixture.json':b'{"fixture":"local transport development only","padding":"'+b'0123456789'*500000+b'"}\n',
 'packet/bytes.bin':bytes(range(256))*1025}
roles={}
for name,raw in data.items():
    p=input_dir/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);roles[name]=p
carrier=fixture/'original-selected.stream.xz'
packed=codec.encode_roles(roles,carrier)
decoded=codec.decode_roles(carrier,packed['compressed'],fixture/'decoded')
assert [{k:r[k] for k in ('role','bytes','sha256')} for r in decoded['roles']]==packed['roles']
for row in decoded['roles']:assert (fixture/'decoded'/row['body_file']).read_bytes()==data[row['role']]
class ShortRead:
    def __init__(self,raw):self.stream=io.BytesIO(raw)
    def read(self,n):return self.stream.read(min(n,7))
short=codec.BoundedXZ(ShortRead(carrier.read_bytes()));count=0;short_hash=hashlib.sha256()
while True:
    raw=short.read(113)
    if not raw:break
    count+=len(raw);short_hash.update(raw)
assert short.finished and count==packed['uncompressed_bytes']
assert short_hash.hexdigest()==hashlib.sha256(lzma.decompress(carrier.read_bytes())).hexdigest()
negative=[]
wrong=dict(packed['compressed'],sha256='0'*64)
negative.append(rejected(lambda:codec.decode_roles(carrier,wrong),'whole compressed SHA mismatch'))
truncated=fixture/'truncated.xz';truncated.write_bytes(carrier.read_bytes()[:-1])
negative.append(rejected(lambda:codec.decode_roles(truncated,codec.pin(truncated)),'truncated XZ EOF'))
extra=fixture/'extra.xz';extra.write_bytes(carrier.read_bytes()+lzma.compress(b'not-original'))
negative.append(rejected(lambda:codec.decode_roles(extra,codec.pin(extra)),'second XZ stream'))
need_header=fixture/'invalid-header.xz'
need_header.write_bytes(lzma.compress(codec.MAGIC+(codec.MAX_HEADER+1).to_bytes(8,'little')))
negative.append(rejected(lambda:codec.decode_roles(need_header,codec.pin(need_header)),'header bound before parser'))

database=sqlite3.connect(':memory:')
database.execute('CREATE TABLE members(seq INTEGER,path BLOB,record TEXT)')
prefix=config['selected_prefix'];selected_paths=config['selected_paths']
fake_rows=[{'path':prefix[:-1],'kind':'directory'}]
for i,name in enumerate(selected_paths):
    fake_rows.append({'path':name,'kind':'file','size':5353762 if i==0 else 1,
        'sha256':'2d1eab3b4b9f69ab955355d1e3c30c39d5138007aa6f1bddf11a4410fa637a0b' if i==0 else 'f'*64})
fake_rows.append({'path':prefix+'f'*64+'.owner.xz','kind':'file','size':12,'sha256':'e'*64})
fake_rows.append({'path':prefix[:-1]+'-outside/unrelated','kind':'file','size':1,'sha256':'d'*64})
for i,row in enumerate(fake_rows):database.execute('INSERT INTO members VALUES(?,?,?)',(i,row['path'].encode(),json.dumps(row)))
selected=controller.select_original_packet(database,config)
assert set(selected)==set(selected_paths)|{prefix+'f'*64+'.owner.xz'}
database.execute('DELETE FROM members WHERE path=?',(selected_paths[1].encode(),))
try:controller.select_original_packet(database,config)
except controller.InvariantError as e:negative.append({'case':'missing mandatory original frame path','type':type(e).__name__,'message':str(e)})
else:raise AssertionError('missing required packet file not rejected')
database.close()

head='f'*40;run={'id':1,'event':'push','head_sha':head,'head_branch':'codex/hia-native-20261210-closure',
 'path':'.github/workflows/f64-view2077-original-diagnostics.yml','status':'completed','conclusion':'success','run_attempt':1}
jobs={'jobs':[{'id':2,'run_id':1,'status':'completed','conclusion':'success'}]}
config_raw=(P/'config.json').read_bytes();role='original-selected.stream.xz'
nparts=(packed['compressed']['bytes']+8191)//8192
role_manifest={role:dict(packed['compressed'],parts=nparts)}
flags={x:False for x in ('SOURCE','cold','native','Torch','product_rerun')}
original_manifest=codec.pin(roles['original-manifest.json'])
full_tar={'bytes':1024,'sha256':'0'*64}
buffer=io.StringIO()
with contextlib.redirect_stdout(buffer):
    controller.emit({'kind':'start','schema':config['schema'],'config':receiver.pin(config_raw),
        'original':config['original'],'artifact':config['artifact'],'context':{
        'GITHUB_REPOSITORY':config['repository'],'GITHUB_SHA':head,'GITHUB_RUN_ID':'1','GITHUB_RUN_ATTEMPT':'1'},**flags})
    controller.emit({'kind':'manifest','roles':role_manifest,'original_roles':packed['roles'],
        'original_manifest':original_manifest,'full_tar':full_tar,'uncompressed_bytes':packed['uncompressed_bytes']})
    emitted=controller.emit_file(role,carrier,packed['compressed'])
    controller.emit({'kind':'complete','status':'PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT',
        'roles':role_manifest,'parts':{role:emitted},'original_roles':packed['roles'],
        'original_run_id':49486911778,'artifact_id':16856214237,**flags})
assert emitted==nparts
raw_log=b'\xef\xbb\xbf'+''.join('2026-01-01T00:00:00.0000000Z '+x+'\n' for x in buffer.getvalue().splitlines()).encode()
observed=receiver.receive(raw_log,run,jobs,head,config,config_raw,fixture/'received',codec)
assert observed['carrier']['roles']==decoded['roles']
bad=raw_log.replace(b'"offset":0',b'"offset":1',1)
negative.append(rejected(lambda:receiver.receive(bad,run,jobs,head,config,config_raw,fixture/'bad-offset',codec),'noncontiguous log part'))
result={'schema':'heptatorch.f64.original-diagnostics-static-and-fixture.v1','status':'PASS',
 'whole_source_pins':manifest,'controller_edits':len(d['edits']),'whole_inverse':True,
 'unchanged_original_controller_definitions':unchanged,'unchanged_reader':pin((P/'bounded_zip_reader.py').read_bytes()),
 'compiled_Python_sources':python,'bash_syntax_blocks':bash,
 'transport_fixture':{'qualification':'synthetic local transport fixture only','source_roles':len(data),
    'source_body_bytes':sum(len(x) for x in data.values()),'packed':packed,'short_read_bytes':7,
    'short_read_decoded_bytes':count,'log_frames':observed['frames'],'log_bytes':len(raw_log),
    'full_log_and_carrier_replay':True,'negative_cases':negative},
 'selection_fixture':{'actual_record_transport':False,'mandatory_paths':len(selected_paths),'included_extra_Owner_file':True,
    'outside_prefix_excluded':True,'missing_required_rejected':True},
 'original_failed_run_not_executed':True,'new_GitHub_workflow_not_executed':True,'new_product_execution':False}
(BASE/'static-result.json').write_text(json.dumps(result,ensure_ascii=True,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=True,sort_keys=True,indent=2))
