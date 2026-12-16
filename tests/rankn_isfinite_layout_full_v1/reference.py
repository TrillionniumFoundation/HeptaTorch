"""Read all frozen actual rows; select every admitted floating noAD input."""
import collections
import gzip
import hashlib
import json
from pathlib import Path

REPORT_SHA='ffd67f4b3bf3f855c7c3c4659361e0e9299b3c1b671c4843d3bf48aba8b74ae3'
OBSERVATIONS_SHA='97887c6c2daa6d78aa46d39c1f8613fc90eac3727ae50e3067be501380a4cb8b'
DTYPES={'torch.float32':0,'torch.float64':4,'torch.float16':5,'torch.bfloat16':6}
ACTIONS={1:'isnan',2:'isinf',3:'isfinite'}

def identity(path):
    path=Path(path);raw=path.read_bytes();return dict(path=str(path.resolve()),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(directory):
    directory=Path(directory)
    rp,op=directory/'report.json',directory/'observations.jsonl.gz'
    before={str(p):identity(p) for p in (rp,op)}
    assert before[str(rp)]['sha256']==REPORT_SHA and before[str(op)]['sha256']==OBSERVATIONS_SHA,'whole actual reference identities'
    report=json.loads(rp.read_bytes())
    assert report['status']=='PASS_ACTUAL_UNARY_EXPLORATORY_REFERENCE' and report['fixtures']==648 and report['primary_calls']==2592
    assert report['torch_version']=='2.15.0+cpu' and report['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    assert report['cpu_capability']=='AVX2' and report['threads']==report['interop_threads']==1
    assert report['loaded_members_before']==report['loaded_members_after'] and len(report['loaded_members_before'])==3
    assert report['observations']['sha256']==OBSERVATIONS_SHA and report['observations']['bytes']==before[str(op)]['bytes']
    records={};order=[];rows=0
    with gzip.open(op,'rt') as f:
        for line in f:
            row=json.loads(line);key=row['id']
            if key not in records:records[key]={};order.append(key)
            assert row['operation'] not in records[key],'unique entire original fixture/action population'
            assert row['tracked_before']==row['tracked_after'],'every retained whole input/graph witness'
            records[key][row['operation']]=row;rows+=1
    assert rows==2592 and len(records)==648
    numerical=[];gradient=[];untouched=[]
    for key in order:
        ops=records[key];assert set(ops)=={'logical_not','isnan','isinf','isfinite'}
        row=ops['isfinite'];inp=row['input'];snap=inp['snapshot']
        assert all(v['input']==inp and v['tracked_before']==row['tracked_before'] for v in ops.values())
        item=dict(id=key,input=inp,tracked=row['tracked_before'],results={a:ops[n]['output']['snapshot'] for a,n in ACTIONS.items()})
        if snap['dtype'] not in DTYPES:untouched.append(item)
        elif inp['identity']['requires_grad']:gradient.append(item)
        else:
            assert inp['identity']['is_leaf'] and not inp['identity']['is_view']
            item['dtype']=DTYPES[snap['dtype']];numerical.append(item)
    assert len(numerical)==262 and len(gradient)==10 and len(untouched)==376
    assert dict(collections.Counter(x['dtype'] for x in numerical))=={0:65,4:65,5:66,6:66}
    assert before=={str(p):identity(p) for p in (rp,op)},'all actual reference bytes unchanged after full EOF read'
    proof=dict(schema='heptatorch.isfinite-layout.full-actual-population.v1',full_primary_rows=rows,full_fixtures=648,
        numerical_fixtures=len(numerical),numerical_calls=3*len(numerical),gradient_reference_fixtures=len(gradient),untouched_Bool_I64_fixtures=len(untouched),
        numerical_order=[x['id'] for x in numerical],gradient_order=[x['id'] for x in gradient],inputs=before,full_gzip_eof=True,
        complete_actual_input_population_preserved=True,torch_executed_here=False)
    return numerical,gradient,proof
