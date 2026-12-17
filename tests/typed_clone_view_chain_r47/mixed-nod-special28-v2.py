#!/usr/bin/env python3
"""Exercise mixed transpose-to-empty/expanded views on a preserved clone layout."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys

BASIS_SHA='f1e1bece3691c64d389f9f19bce90da5948ef71f4155b488a11c328e25153155'
SOURCE='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def recipe(b,dtype,rank,kind,offset):
    value=b.recipe(dtype,rank,'CVCV','transpose')
    parent=value['layouts'][-2]
    assert parent['shape'][-2:]==[3,2] and parent['strides'][-2:]==[1,3]
    n=math.prod(parent['shape'])
    assert n==6 and parent['storage_offset']==0
    shape=[1]*(rank-2)+([0,3] if kind=='empty' else [2,2])
    strides=b.dense(shape) if kind=='empty' else [6]*(rank-2)+[0,0]
    inverse={address:i for i,address in enumerate(b.logical_offsets(parent['shape'],parent['strides']))}
    addresses=b.logical_offsets(shape,strides,offset)
    assert all(address in inverse for address in addresses)
    mapping=[inverse[address] for address in addresses]
    layout=dict(shape=shape,strides=strides,storage_offset=offset,storage_elements=6)
    edge=dict(operation='V',input_shape=parent['shape'],output_shape=shape,strides=strides,
      storage_offset=offset,parent_index_map=mapping,parent_layout=parent,output_layout=layout,
      parent_logical_storage_offsets=b.logical_offsets(parent['shape'],parent['strides']),
      output_logical_storage_offsets=addresses)
    value['edges'][-1]=edge;value['shapes'][-1]=shape;value['layouts'][-1]=layout
    seed=[(1,-2,3,-1)[i%4] for i in range(math.prod(shape))]
    gradients=[None]*len(value['shapes']);gradients[-1]=seed
    for i in range(len(value['edges'])-1,-1,-1):
        result=[0]*math.prod(value['shapes'][i])
        for element,at in zip(gradients[i+1],value['edges'][i]['parent_index_map']):result[at]+=element
        gradients[i]=result
    for gradient in gradients:b.packed(dtype,gradient)
    if kind=='zero_stride':
        assert gradients[-2][inverse[offset]]==sum(seed)
        assert sum(abs(x) for x in gradients[-2])==abs(sum(seed))
    else:assert all(not any(g) for g in gradients)
    value.update(kind='transpose-to-'+kind+'-offset'+str(offset),seed=seed,derivatives=gradients,
                 original_requested_view_geometries_preserved=False,
                 explicit_new_mixed_layout_population=True,independent_exact_integer_reference=True)
    return value
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--basis',type=Path,required=True);p.add_argument('--build',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=a.basis.read_bytes();assert pin(raw)['sha256']==BASIS_SHA
    spec=importlib.util.spec_from_file_location('original_full_integer100_driver',a.basis)
    b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    build_raw=(a.build/'report.json').read_bytes();build=json.loads(build_raw)
    assert build['status']=='PASS_TYPED_CLONE_VIEW_CHAIN2774_PAIRED_COLD_BUILD_ONLY'
    assert build['source']['sha256']==SOURCE and build['complete_products_identical'] and build['all_inputs_unchanged']
    binary=(a.build/'native-first/heptatorch').resolve(strict=True)
    native=pin(binary.read_bytes());assert native==build['builds']['native-first']['artifacts']['heptatorch']
    text=raw.decode();start=text.index('def execute(');end=text.index('\ndef main():',start)
    old=text[start:end]
    before="g=geometry(dtype,edge['output_shape'],edge['strides'],0,math.prod(edge['input_shape']))"
    after="g=geometry(dtype,edge['output_shape'],edge['strides'],edge.get('storage_offset',0),math.prod(edge['input_shape']))"
    assert old.count(before)==1 and after not in old
    changed=old.replace(before,after,1);assert changed.replace(after,before,1)==old
    namespace=dict(vars(b));exec(compile(changed,'mixed-layout-full-original-executor','exec'),namespace)
    execute=namespace['execute']
    protocol=a.basis.parent/'protocol.py';assert pin(protocol.read_bytes())['sha256']==b.PROTOCOL
    assert pin((a.basis.parent/'owner_client.py').read_bytes())['sha256']==b.CLIENT
    spec=importlib.util.spec_from_file_location('mixed_layout_original_protocol',protocol)
    wire=importlib.util.module_from_spec(spec);spec.loader.exec_module(wire)
    a.output.mkdir(parents=True,exist_ok=False)
    dump(a.output/'complete-executor-inverse.json',dict(before=old,after=changed,complete_inverse=True,
         edit=dict(before=before,after=after,count=1),all_gradient_release_and_owner_assertions_unchanged=True))
    cases=[recipe(b,d,r,k,o) for d in (5,6) for r in (5,64)
           for k,o in [('empty',0)]+[('zero_stride',i) for i in range(6)]]
    assert len(cases)==28
    results=[];failures=[]
    for i,case in enumerate(cases):
        try:results.append(execute(binary,a.output,wire,i,case));error=None
        except Exception as caught:
            error=dict(type=type(caught).__name__,message=str(caught))
            failures.append(dict(index=i,case=case,error=error))
        print(json.dumps(dict(index=i,dtype=case['dtype'],rank=case['rank'],kind=case['kind'],
          status='FAIL' if error else 'PASS',error=error),sort_keys=True),flush=True)
    assert a.basis.read_bytes()==raw and (a.build/'report.json').read_bytes()==build_raw and pin(binary.read_bytes())==native
    report=dict(status='FAIL_MIXED_NONCONTIGUOUS_SPECIAL_VIEWS' if failures else 'PASS_MIXED_NONCONTIGUOUS_SPECIAL_VIEWS',
      cases=28,passed=len(results),failed=len(failures),results=results,failures=failures,source_sha256=SOURCE,
      native=native,basis=pin(raw),paired_report=pin(build_raw),actual_pid=os.getpid(),actual_argv=sys.orig_argv,
      actual_PyTorch_reference_executed=False,qualification_transferred=False,full_PyTorch_rewrite_complete=False)
    dump(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','passed','failed')},sort_keys=True))
    assert not failures, ('actual new mixed-layout failures preserved',len(failures))
if __name__=='__main__':main()
