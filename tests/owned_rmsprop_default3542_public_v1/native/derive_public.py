#!/usr/bin/env python3
"""Extend the complete public producers while retaining exact whole-file inverses."""
from pathlib import Path
import ast
import hashlib
import json

HERE=Path(__file__).resolve().parent
SOURCE="{'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}"
NATIVE="{'bytes':12963840,'sha256':'266cb8e34ee4a0c676731d37447022e346daf30238bed7c68ca4d582cf1ae881'}"
OLD_SOURCE="{'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}"
OLD_NATIVE="{'bytes':12943360,'sha256':'8b4f5f6923440b2e0bea4b0b789c24833454a1d1189ad8ece3c31ddacfc8206c'}"
PINS={
 'basis-reference.py':(6868,'d1435d5560e22cb2485ae9a532419e26d55528bbd7b6c944d852cb5f9c521e49'),
 'basis-native.py':(15728,'a2cbcccd7a668cc0df6a517deb786598d87e155444fae2b6f67f3916d2f2cf80'),
 'basis-public-wire.py':(7908,'7d785bbfbe1baaaeb8c14c1f2ec764b3598fbc79bd521379e1044190bbb302ff'),
 'basis-run-native.py':(6996,'6cca0e7459fc13e15e666d93b6f1324d6346438f09cd660aae88971d84db8343'),
 'basis-run-reference.py':(5803,'8b276d591475edc1ce92c3c01bb3b3928a7046966ba7ce0b5416f95efa27f386')}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(source,target,changes):
    raw=(HERE/source).read_bytes();want=PINS[source]
    if pin(raw)!=dict(bytes=want[0],sha256=want[1]):raise ValueError('whole original public producer '+source)
    text=raw.decode();steps=[]
    for before,after in changes:
        count=text.count(before)
        if count<1:raise ValueError('missing complete producer transform '+before)
        text=text.replace(before,after);steps.append(dict(before=before,after=after,occurrences=count))
    restored=text
    for row in reversed(steps):
        if restored.count(row['after'])!=row['occurrences']:raise ValueError('complete inverse transform count '+row['after'])
        restored=restored.replace(row['after'],row['before'])
    if restored.encode()!=raw:raise ValueError('complete original producer inverse')
    ast.parse(text);(HERE/target).write_text(text)
    proof=dict(source=source,target=target,original=pin(raw),derived=pin(text.encode()),
        complete_original_file_inverse=True,no_original_case_removed=True,changes=steps)
    (HERE/(target.replace('.py','')+'-derivation.json')).write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    return proof
def main():
    reference=[
      ("def observe(spec):\n    params=",'''def observe(spec):
    torch.set_default_dtype(torch.float32)
    default_dtype_trace=[]
    def default_dtype():
        value={torch.float32:0,torch.float64:4}[torch.get_default_dtype()]
        default_dtype_trace.append(value);return value
    need(default_dtype()==0,'fresh reference default scalar dtype')
    target=spec.get('default_scalar_dtype',0)
    if target:torch.set_default_dtype({0:torch.float32,4:torch.float64}[target])
    need(default_dtype()==target,'actual reference initial scalar dtype setting')
    params='''),
      ("need(t.dtype==torch.float32 and t.device.type=='cpu' and bool(torch.isfinite(t).all()),'finite actual CPU F32 tensor')",
       "need(t.dtype in (torch.float32,torch.float64) and t.device.type=='cpu' and bool(torch.isfinite(t).all()),'finite actual CPU F32/F64 scalar-state tensor')"),
      ("value=dict(dtype=0,element_size=t.element_size()", "value=dict(dtype={torch.float32:0,torch.float64:4}[t.dtype],element_size=t.element_size()"),
      ("    for index,cycle in enumerate(spec['cycles']):\n        for g",'''    for index,cycle in enumerate(spec['cycles']):
        if 'default_scalar_dtype' in cycle:
            torch.set_default_dtype({0:torch.float32,4:torch.float64}[cycle['default_scalar_dtype']])
        default_dtype()
        for g'''),
      ("before=phase();group_rows=inventory();opt.step();after=phase()",
       "before=phase();group_rows=inventory();opt.step();after=phase();default_dtype()"),
      ("    del opt\n    released_states", "    del opt\n    default_dtype()\n    released_states"),
      ("held_states_after_optimizer_release=released_states,snapshots=snapshots,status='PASS_FIXED_PUBLIC_REFERENCE_OBSERVATION')",
       "held_states_after_optimizer_release=released_states,snapshots=snapshots,status='PASS_FIXED_PUBLIC_REFERENCE_OBSERVATION',default_dtype_trace=default_dtype_trace)"),
      ("plan['case_count']==29 and len(plan['cases'])==29", "plan['case_count']==31 and len(plan['cases'])==31"),
      ("cases=29,cycles=plan['cycles']", "cases=31,cycles=plan['cycles']"),
      ('heptatorch.owned-rmsprop-f32.fixed-public-reference.v1','heptatorch.owned-rmsprop-default-scalar.fixed-public-reference.v1')]
    wire=[
      ("rank<=4 and dtype==0 and width==4 and generation>0", "rank<=4 and (dtype,width) in ((0,4),(4,8)) and generation>0"),
      ("'declared CPU F32 low-rank public profile'", "'declared CPU F32 parameters and F32/F64 scalar-state public profile'"),
      ("len(data['payload'])==4*count", "len(data['payload'])==width*count"),
      ("struct.unpack('<'+'f'*count,data['payload'])", "struct.unpack('<'+('f' if dtype==0 else 'd')*count,data['payload'])")]
    native=[
      (OLD_SOURCE,SOURCE),(OLD_NATIVE,NATIVE),
      ("held_states={};opt=None;events=[]", "held_states={};opt=None;events=[];default_dtype_trace=[];step_dtypes={};current_default=0"),
      ("    def keep(token):",'''    def default_dtype():
        row=n.one((60081,));need(row['value'] in (0,4) and not row['payload'],'actual public scalar dtype getter')
        default_dtype_trace.append(row['value']);return row['value']
    def set_default_dtype(dtype):
        row=n.one((60080,dtype));need(row['value']==1 and not row['payload'],'actual public scalar dtype setter')
    def keep(token):'''),
      ("                    states[name]=n.tensor(token)",'''                    states[name]=n.tensor(token)
                    if name=='step':
                        if index not in step_dtypes:step_dtypes[index]=current_default
                        need(states[name]['dtype']==step_dtypes[index] and states[name]['shape']==[] and states[name]['numel']==1,
                             'lazy step uses current default and existing state keeps actual dtype')
                    else:need(states[name]['dtype']==0,'RMSprop moments retain parameter F32 dtype')'''),
      ("            p=n.tensor(token);g=n.tensor(grad) if grad else None",'''            p=n.tensor(token);g=n.tensor(grad) if grad else None
            need(p['dtype']==0 and (g is None or g['dtype']==0),'all declared parameters and gradients remain F32')'''),
      ("        need(n.one((53,))['value']==1,'ordinary full runtime audit before construction')",
       "        need(n.one((53,))['value']==1,'ordinary full runtime audit before construction')\n        need(default_dtype()==0,'fresh public scalar dtype setting')\n        target=spec.get('default_scalar_dtype',0)\n        if target:set_default_dtype(target)\n        current_default=default_dtype();need(current_default==target,'actual initial scalar dtype setting')"),
      ("        for index,cycle in enumerate(spec['cycles']):\n            for g",'''        for index,cycle in enumerate(spec['cycles']):
            if 'default_scalar_dtype' in cycle:set_default_dtype(cycle['default_scalar_dtype'])
            current_default=default_dtype()
            for g'''),
      ("            after=phase()", "            after=phase();need(default_dtype()==current_default,'step preserves ambient scalar dtype')"),
      ("        opt=None\n        released_states", "        opt=None\n        need(default_dtype()==current_default,'normal optimizer release preserves ambient scalar dtype')\n        released_states"),
      ("            normal_public_releases_complete=True)", "            normal_public_releases_complete=True,default_dtype_trace=default_dtype_trace)"),
      ('whole_3532_runtime_built','whole_3542_runtime_built'),("['functions']==3532","['functions']==3542"),
      ("proof['unchanged_parent_functions']==3485","proof['unchanged_parent_functions']==3528"),
      ("plan['case_count']==29 and len(plan['cases'])==29 and plan['cycles']==144", "plan['case_count']==31 and len(plan['cases'])==31 and plan['cycles']==154"),
      ('cases=29,cycles=144','cases=31,cycles=154'),
      ('heptatorch.owned-rmsprop-f32.public-native-observation.v1','heptatorch.owned-rmsprop-default-scalar.public-native-observation.v1')]
    run_native=[
      ("actual['cases']==29 and actual['cycles']==144","actual['cases']==31 and actual['cycles']==154"),
      ('heptatorch.owned-rmsprop-f32.public-native-resource.v1','heptatorch.owned-rmsprop-default-scalar.public-native-resource.v1')]
    run_reference=[('heptatorch.owned-rmsprop-f32.fixed-public-reference-custody.v1',
                    'heptatorch.owned-rmsprop-default-scalar.fixed-public-reference-custody.v1')]
    rows=[derive('basis-reference.py','reference.py',reference),derive('basis-public-wire.py','public_wire.py',wire),
          derive('basis-native.py','native.py',native),derive('basis-run-native.py','run_native.py',run_native),
          derive('basis-run-reference.py','run_reference.py',run_reference)]
    print(json.dumps([dict(path=r['target'],identity=r['derived'],whole_inverse=True) for r in rows]))
if __name__=='__main__':main()
