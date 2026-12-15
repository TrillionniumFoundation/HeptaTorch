#!/usr/bin/env python3
"""Frozen-source derivation plus synthetic codec checks; never fetch or execute the product."""
import argparse
import ast
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sqlite3
import struct
import subprocess
import tempfile
import yaml

PREFIX='tools/ci/public_sgd283_original_records_v1/'
WORKFLOW='.github/workflows/public-sgd283-recovery.yml'

def need(value,message):
    if not value:raise AssertionError(message)

def pin(data):
    if isinstance(data,str):data=data.encode()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest())

def dump(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def segments(text):
    return {node.name:ast.get_source_segment(text,node)
            for node in ast.parse(text).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}

def inverse(row):
    text=row['before']
    for item in row['edits']:
        n=item.get('count',1)
        need(text.count(item['before'])==n,'exact forward edit population')
        text=text.replace(item['before'],item['after'])
    need(text==row['after'],'whole forward body equals final source')
    for item in reversed(row['edits']):
        n=item.get('count',1)
        need(text.count(item['after'])==n,'exact inverse edit population')
        text=text.replace(item['after'],item['before'])
    need(text==row['before'],'whole inverse body equals immutable ancestor')
    return len(row['edits'])

def expect_failure(call,label):
    try:call()
    except (ValueError,AssertionError,KeyError,TypeError,RuntimeError):return label
    raise AssertionError('negative fixture accepted: '+label)

def select_fixture(controller,config):
    root=config['selected_root']
    paths={root[:-1]:dict(path=root[:-1],kind='directory')}
    def file(name,sha='0'*64,size=8):paths[name]=dict(path=name,kind='file',sha256=sha,size=size)
    for name in ('original-report.json','report.json','identity-adapter.json','observer-report.json',
                 'observer-report.before-build-binding.json','native-stage.json','strict-stage.json','controls-stage.json'):
        file(root+name,'9d7da8cca70a2e70dcc59030283a5a8424a90270afb044f0f803f0e7a291a843' if name=='original-report.json' else '0'*64)
    for case,steps,key in config['cases']:
        for folder,leaves in (('wire/'+key,('requests.frames.bin','responses.frames.bin')),
                              ('observer/owners/'+key,('events.json','snapshots.jsonl.gz'))):
            paths[root+folder]=dict(path=root+folder,kind='directory')
            for leaf in leaves:file(root+folder+'/'+leaf)
    for folder in ('native_and_live_reference-execution','strict_report-execution','copied_controls-execution'):
        paths[root+folder]=dict(path=root+folder,kind='directory')
        for leaf in ('runner.json','runner.stdout','runner.stderr'):file(root+folder+'/'+leaf)
    for name,row in config['selected_sources'].items():file(name,row['sha256'],row['bytes'])
    file(root+'observer/common-profile.json')
    unrelated=root+'wire/unselected-original-case/requests.frames.bin';file(unrelated)
    def run(current,configuration=config):
        db=sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE members(seq INTEGER PRIMARY KEY,record TEXT NOT NULL)')
            db.executemany('INSERT INTO members VALUES(?,?)',((i,json.dumps(row)) for i,row in enumerate(current.values())))
            return controller.select_original_sgd(db,configuration)
        finally:db.close()
    selected=run(paths)
    need(unrelated not in selected and len(selected)==49,'complete five-case selection excludes unrelated case')
    checks=[]
    victim=root+'wire/'+config['cases'][0][2]+'/responses.frames.bin'
    changed=copy.deepcopy(paths);del changed[victim]
    checks.append(expect_failure(lambda:run(changed),'missing-response'))
    changed=copy.deepcopy(paths);del changed[root+'observer/owners/'+config['cases'][0][2]]
    checks.append(expect_failure(lambda:run(changed),'missing-Owner-root'))
    changed=copy.deepcopy(paths);changed[victim]['kind']='symlink'
    checks.append(expect_failure(lambda:run(changed),'selected-symlink'))
    changed=copy.deepcopy(paths);changed[root+'original-report.json']['sha256']='1'*64
    checks.append(expect_failure(lambda:run(changed),'original-report-SHA'))
    changed=copy.deepcopy(paths);changed[next(iter(config['selected_sources']))]['sha256']='2'*64
    checks.append(expect_failure(lambda:run(changed),'original-source-SHA'))
    changed=copy.deepcopy(paths);changed[victim]['size']=167772161
    checks.append(expect_failure(lambda:run(changed),'selected-byte-cap'))
    changed=copy.deepcopy(config);changed['cases'][0][1]=63
    checks.append(expect_failure(lambda:run(paths,changed),'changed-original-step-plan'))
    return dict(selected_files=len(selected),negative_fixtures=checks,all_original_source_roles=11)

def make_case(directory,case,steps,verifier):
    key=hashlib.sha256(case.encode()).hexdigest()[:16]
    root=verifier.ROOT
    pactual=(1<<32)|(1<<24)|1;sactual=(1<<32)|(1<<24)|2
    pstore=(1<<32)|(2<<24)|1;sstore=(1<<32)|(2<<24)|2
    pversion=(1<<32)|(3<<24)|1;sversion=(1<<32)|(3<<24)|2
    requests=[];responses=[];events=[];snapshot_rows={};metadata=[];observations=[];unequal=[]
    bindings=[dict(logical_client_id=1,actual_native_id=pactual,generation=1,slot=1,request_record=1),
              dict(logical_client_id=2,actual_native_id=sactual,generation=1,slot=2,request_record=2)]
    def snapshot(sequence):
        value=dict(synthetic_codec_fixture=True,sequence=sequence,tables={str(k):[] for k in range(1,9)})
        sha=hashlib.sha256(dump(value)).hexdigest()
        snapshot_rows[sha]=value
        return sha
    def raw_meta(logical,version):
        actual,storage,counter_id=(pactual,pstore,pversion) if logical==1 else (sactual,sstore,sversion)
        words=[0]*16;words[11:]=[storage,counter_id,version,0,12]
        metadata.append(dict(logical_client_id=logical,actual_native_id=actual,StorageID=storage,
                             VersionID=counter_id,counter=version,storage_offset_bytes=0,storage_bytes=12))
        return actual,struct.pack('<16Q',*words)
    def result(op,value=1,payload=b''):
        return struct.pack('<4Q',op,0,value,len(payload))+payload
    def frame(step):
        if step==0:
            logical=[[1,0,0,0,0,0,0,0],[1,0,0,0,0,0,0,0],
                     [13,1,0,0,0,0,0,0],[13,2,0,0,0,0,0,0]]
            commands=copy.deepcopy(logical);commands[2][1]=0xfe000001;commands[3][1]=0xfe000002
            tickets=[dict(record=0,opcode=1,count=1,logical=1),dict(record=1,opcode=1,count=1,logical=2)]
            pv,pp=raw_meta(1,0);sv,sp=raw_meta(2,0)
            records=result(1,pactual)+result(1,sactual)+result(13,pv,pp)+result(13,sv,sp)
            payload=b''
        else:
            logical=[[25,1,2,0,step,224,0,0],[13,1,0,0,0,0,0,0],[13,2,0,0,0,0,0,0]]
            commands=copy.deepcopy(logical)
            commands[0][1:3]=[pactual,sactual];commands[1][1]=pactual;commands[2][1]=sactual
            tickets=[]
            pv,pp=raw_meta(1,step);sv,sp=raw_meta(2,step)
            records=result(25)+result(13,pv,pp)+result(13,sv,sp)
            payload=struct.pack('<5Q',0x3c23d70a,0x3f666666,0,0,0)
        size=32+len(commands)*64+len(payload)
        request=struct.pack('<8sQQQ',b'HTORCH03',len(commands),size,0)+b''.join(struct.pack('<8Q',*c) for c in commands)+payload
        response=struct.pack('<8sQQQ',b'HTORSP03',3,len(commands),0)+records
        requests.append(struct.pack('<8sQ',b'HTOWNR01',len(request))+request)
        responses.append(struct.pack('<8sQ',b'HTOWNS01',len(response))+response)
        events.append(dict(before=snapshot(step),after=snapshot(step+1),tickets=tickets,
                           commands=logical,expected_status=0,result={'synthetic_codec_fixture':True},error=None))
        parameter=dict(native_handle=1,native_owner=pstore,native_version=step,pytorch_version=step,equal=True)
        state=dict(state='momentum_buffer',native_handle=2,native_version=step,
                   pytorch_version=None if step==0 else 2*(step-1),pytorch_state_exists=step!=0,
                   native_lifecycle='synthetic public-state codec fixture',pytorch_lifecycle='synthetic lazy-state codec fixture',
                   absolute_versions_equal=None if step==0 else step==2)
        observations.append(dict(optimizer='SGD',step=step,parameters=[parameter],states=[state]))
        if step and not state['absolute_versions_equal']:unequal.append(dict(state,step=step,optimizer='SGD'))
    for step in range(steps+1):frame(step)
    req=b''.join(requests);res=b''.join(responses);digest=bytes(32)
    for a,b in zip(requests,responses):digest=hashlib.sha256(digest+a+b).digest()
    row=dict(case=case,status='PASS',optimizer_steps=steps,frames=len(requests),request_bytes=len(req),response_bytes=len(res),
             v3_bridge=dict(ordered_wire_sha256=digest.hex(),raw_metadata_records=metadata,actual_typed_bindings=bindings),
             optimizer_version_observations=observations,explicit_state_version_differences=unequal,
             private_node_observer=dict(status='PASS',frames_checked=len(requests),snapshot_directory=
                '/home/runner/work/_temp/successor2044-original35-ci/qualification/original35/observer/owners/'+key))
    bodies={root+'wire/'+key+'/requests.frames.bin':req,
            root+'wire/'+key+'/responses.frames.bin':res,
            root+'observer/owners/'+key+'/events.json':dump(events)+b'\n',
            root+'observer/owners/'+key+'/snapshots.jsonl.gz':gzip.compress(b''.join(dump({'sha256':s,'snapshot':v})+b'\n' for s,v in snapshot_rows.items()),mtime=0)}
    roles={}
    for index,(name,data) in enumerate(bodies.items()):
        target=directory/(key+'-'+str(index)+'.bin');target.write_bytes(data);roles[name]=target
    return row,roles,events,requests,responses,snapshot_rows

def codec_fixtures(verifier,codec,output):
    rows=[];roles={};cases=[]
    for case,steps in verifier.PLAN:
        item=make_case(output,case,steps,verifier);cases.append(item);rows.append(item[0]);roles.update(item[1])
    report=verifier.verify_cases(roles,rows)
    need(report['cases']==5 and report['optimizer_steps']==288 and report['historical_Version_differences']==283,
         'all five complete synthetic parser schedules and untouched comparison rules')
    negative=[]
    changed=copy.deepcopy(rows);changed[0]['optimizer_version_observations'][1]['states'][0]['native_version']=0
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,changed),'counter-does-not-match-wire'))
    changed=copy.deepcopy(rows);changed[0]['v3_bridge']['raw_metadata_records'].pop()
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,changed),'missing-metadata-record'))
    changed=copy.deepcopy(rows);changed[0]['v3_bridge']['actual_typed_bindings'][0]['actual_native_id']+=1
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,changed),'creation-binding-mismatch'))
    changed=copy.deepcopy(rows);changed[0]['explicit_state_version_differences'].pop()
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,changed),'missing-unequal-observation'))
    changed=copy.deepcopy(rows);changed[0]['optimizer_steps']-=1
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,changed),'schedule-truncation'))
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,rows[:-1]),'missing-entire-case'))
    first=cases[0];key=hashlib.sha256(rows[0]['case'].encode()).hexdigest()[:16]
    eventpath=roles[verifier.ROOT+'observer/owners/'+key+'/events.json'];raw=eventpath.read_bytes()
    changed=copy.deepcopy(first[2]);changed[1]['commands'][0][4]=99;eventpath.write_bytes(dump(changed)+b'\n')
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,rows),'logical-wire-step-mismatch'))
    eventpath.write_bytes(raw)
    snapath=roles[verifier.ROOT+'observer/owners/'+key+'/snapshots.jsonl.gz'];raw=snapath.read_bytes()
    value=list(first[5].items())[0];bad=copy.deepcopy(value[1]);del bad['tables']['8']
    snapath.write_bytes(gzip.compress(dump({'sha256':hashlib.sha256(dump(bad)).hexdigest(),'snapshot':bad})+b'\n',mtime=0))
    negative.append(expect_failure(lambda:verifier.verify_cases(roles,rows),'missing-eighth-Owner-table'))
    snapath.write_bytes(raw)
    # Exercise the unchanged lossless carrier on all synthetic raw files.
    packed=codec.encode_roles(roles,output/'fixture.stream.xz')
    decoded=codec.decode_roles(output/'fixture.stream.xz',packed['compressed'],output/'fixture-decoded')
    need([{k:r[k] for k in ('role','bytes','sha256')} for r in decoded['roles']]==packed['roles'],
         'whole synthetic carrier file roundtrip')
    need(verifier.verify_cases(roles,rows)==report,'negative fixtures restore every original synthetic byte')
    return dict(schema='MECHANICAL_SYNTHETIC_RECORDS_NOT_TORCH_OR_NATIVE',cases=5,steps=288,
                frames=sum(row['frames'] for row in rows),codec_originals=20,negative_fixtures=negative,
                carrier=packed['compressed'],original_historical_records_used=False,original283_closed=False)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--repository',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    data=json.loads(args.inputs.read_bytes());repo=args.repository.resolve(strict=True)
    args.output.mkdir()
    actual={}
    for name,text in data['production'].items():
        raw=(repo/name).read_bytes();need(raw==text.encode(),'complete physical frozen production '+name);actual[name]=pin(raw)
    need(len(actual)==8,'all eight complete deployment leaves')
    derivations={name:inverse(row if 'before' in row and isinstance(row['before'],str) else
        dict(before=row['before']['text'],after=row['after']['text'],edits=row['edits']))
        for name,row in data['derivations'].items()}
    src=data['production'];ancestor=data['frozen']['parents']
    need(src[PREFIX+'bounded_zip_reader.py']==ancestor['bounded_zip_reader.py'] and
         src[PREFIX+'carrier.py']==ancestor['carrier.py'],'two full reader/carrier ancestors unchanged')
    old,new=segments(ancestor['controller.py']),segments(src[PREFIX+'controller.py'])
    need(set(old)-set(new)=={'select_original_packet'} and set(new)-set(old)=={'select_original_sgd'},'one complete selector replacement')
    altered=[name for name in old.keys() & new.keys() if old[name]!=new[name]]
    need(set(altered)=={'api_json','main'},'all other original controller functions/classes unchanged')
    immutable_helpers=sorted(name for name in old.keys() & new.keys() if old[name]==new[name])
    bridge=data['original_sources']['tests/tensor_object_oracle/bridge.py']['text']
    fields=lambda text:next(ast.literal_eval(n.value) for n in ast.parse(text).body
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TENSOR_FIELDS' for t in n.targets))
    need(fields(bridge)==fields(src[PREFIX+'verify_original.py']),'complete original typed-ID field table unchanged')
    python_count=0
    for name,text in {**src,**{name:row['text'] for name,row in data['original_sources'].items() if name.endswith('.py')}}.items():
        if name.endswith('.py'):ast.parse(text,filename=name);python_count+=1
    config=json.loads(src[PREFIX+'config.json'])
    for role in ('reader','carrier','controller','verifier'):
        name={'reader':'bounded_zip_reader.py','carrier':'carrier.py','controller':'controller.py','verifier':'verify_original.py'}[role]
        need(config[role]=={k:actual[PREFIX+name][k] for k in ('bytes','sha256')},'complete self/reader/verifier config pin')
    w=yaml.load(src[WORKFLOW],Loader=yaml.BaseLoader)
    need(w['permissions']=={'contents':'read','actions':'read'},'read-only GitHub permissions')
    need(w['on']=={'push':{'branches':['codex/hia-native-20261210-closure'],'paths':list(w['on']['push']['paths'])}},'only selected branch push trigger')
    need(set(w['on']['push']['paths'])==set(src),'exact eight triggering leaves')
    job=w['jobs']['original-sgd-records'];need(job['timeout-minutes']=='30','original workflow time limit')
    need(len(job['steps'])==4,'original four-stage GET-only workflow remains')
    need(job['steps'][0]['uses']=='actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683' and
         job['steps'][2]['uses']=='actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02','unchanged actions')
    run=job['steps'][1]['run']
    need(config['controller']['sha256']==actual[PREFIX+'controller.py']['sha256'] and
         '--config-sha256 '+actual[PREFIX+'config.json']['sha256'] in run and '--verifier '+PREFIX+'verify_original.py' in run,
         'complete real CLI and exact full config hash')
    shells=0
    for step in job['steps']:
        if 'run' in step:
            script=re.sub(r'\$\{\{[^\n]*?\}\}','FROZEN_GITHUB_EXPRESSION',step['run'])
            result=subprocess.run(['bash','-n'],input=script.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            need(result.returncode==0,'complete shell syntax: '+step['name']);shells+=1
    controller=load_module(repo/(PREFIX+'controller.py'),'public283_controller_static')
    verifier=load_module(repo/(PREFIX+'verify_original.py'),'public283_verifier_static')
    codec=load_module(repo/(PREFIX+'carrier.py'),'public283_carrier_static')
    selection=select_fixture(controller,config)
    fixtures=codec_fixtures(verifier,codec,args.output)
    need({name:pin((repo/name).read_bytes()) for name in src}==actual,'all complete production sources unchanged after synthetic checks')
    report=dict(schema='heptatorch.public283.transport.complete-source-static.v1',status='PASS_STATIC_AND_SYNTHETIC_CODECS',
        production=actual,whole_inverse_edits=derivations,unchanged_controller_functions=immutable_helpers,
        Python_AST_sources=python_count,shell_syntax=shells,selector=selection,codec=fixtures,
        original_run=49446551338,original_job=152209093233,original_artifact=16836126791,
        original_download_not_repeated=True,original_artifact_replayed=False,
        original_historical_data_received=False,original283_Version_gap_closed=False,
        H=False,CI=False,SOURCE=False,cold=False,native=False,Torch=False)
    (args.output/'report.json').write_bytes(json.dumps(report,sort_keys=True,indent=2).encode()+b'\n')
    print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
