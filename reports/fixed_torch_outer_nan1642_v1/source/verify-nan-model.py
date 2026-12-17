"""Verify every recorded output bit against the fixed AVX2 operand-priority model."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parent
FILES=[ROOT/'actual-v1/report.json',ROOT/'boundary-actual-v1/report.json']

def pin(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def add(a,b):
    return a if a is not None else b

def cascade(values,first=False,last=False):
    accumulators=[None]*4
    for index,value in enumerate(values,1):
        accumulators[0]=add(accumulators[0],value)
        if index%16==0:
            for level in range(1,4):
                accumulators[level]=(add(accumulators[level-1],accumulators[level])
                    if level==3 and last else add(accumulators[level],accumulators[level-1]))
                accumulators[level-1]=None
                if index&(15<<(level*4)):
                    break
    for level in range(1,4):
        accumulators[0]=(add(accumulators[level],accumulators[0])
            if level==1 and first else add(accumulators[0],accumulators[level]))
    return accumulators[0]

def row(values,vector=False):
    groups=len(values)//4
    partials=[cascade([values[4*i+lane] for i in range(groups)],first=vector) for lane in range(4)]
    for value in values[groups*4:]:
        partials[0]=add(partials[0],value)
    for lane in range(1,4):
        partials[0]=(add(partials[lane],partials[0])
            if lane==1 and vector else add(partials[0],partials[lane]))
    return partials[0]

sources_before={str(p):pin(p) for p in [Path(__file__),*FILES]}
failures=[];cases=outputs=0
population_counts={}
for path in FILES:
    reference=json.loads(path.read_bytes())
    assert reference['actual_Torch_executed'] and not reference['native_executed']
    assert reference['loaded_members_before']==reference['loaded_members_after']
    assert reference['sources_before']==reference['sources_after']
    assert reference['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    assert reference['threads']==reference['interop_threads']==1
    assert reference['cpu_capability']=='AVX2'
    assert reference['cases']==len(reference['rows'])
    population_counts[str(path)]=reference['cases']
    for index,case in enumerate(reference['rows']):
        cases+=1
        values=[None]*case['extent']
        for position,value in zip(case['positions'],case['input_bits']):
            values[position]=value
        model=dict(scalar_row=row(values),vector_row=row(values,True),
                   regular_cascade=cascade(values),first_cascade=cascade(values,first=True),
                   last_cascade=cascade(values,last=True))
        tail=case['tail']
        for column,actual in enumerate(case['result_bits']):
            outputs+=1
            if tail<16:
                route='scalar_row'
            elif column<tail//32*32:
                slot=column%32//8
                route='first_cascade' if slot==0 else 'last_cascade' if slot==3 else 'regular_cascade'
            elif column<tail//8*8:
                route='vector_row'
            else:
                route='scalar_row'
            expected=model[route]
            if actual!=expected:
                failures.append(dict(path=str(path),case=index,extent=case['extent'],tail=tail,
                                     positions=case['positions'],column=column,route=route,
                                     actual=actual,model=expected))
sources_after={str(p):pin(p) for p in [Path(__file__),*FILES]}
assert sources_before==sources_after
report=dict(status='PASS_COMPLETE_FIXED_TORCH_NAN_PRIORITY_MODEL' if not failures else 'FAIL_NAN_PRIORITY_MODEL',
            cases=cases,output_words=outputs,population_counts=population_counts,failures=failures,
            sources_before=sources_before,sources_after=sources_after,
            all_recorded_original_output_bits_compared=True,
            evidence_scope='symbolic operand-priority verification of prior actual fixed-Torch diagnostics',
            actual_Torch_executed_by_this_reader=False,native_executed=False,
            numerical_HIA_qualification_added=False,full_pytorch_rewrite_complete=False)
(ROOT/'model-verification-v2.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['status','cases','output_words','failures']}),flush=True)
assert not failures and cases==1642 and outputs==52432
