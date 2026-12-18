#!/usr/bin/env python3
"""Derive the isolated deterministic-control source consumer; never run native."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

ROOT=Path(__file__).resolve().parent
HERE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_final_source_v2'
OLD=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/repository/tools/current_runtime/portable_f64_factory3485_final_source_v1')


def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(value,message):
    if not value:raise AssertionError(message)
def load(path,name):
    result=types.ModuleType(name);result.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result


def main():
    K=types.SimpleNamespace(need=need,pin=pin,same=lambda a,b:encoded(a)==encoded(b))
    order=load(HERE/'control_order.py','_source_order_deriver')
    original={name:(OLD/name).read_bytes() for name in order.ORIGINAL_CONSUMERS}
    need(all(pin(raw)==order.ORIGINAL_CONSUMERS[name] for name,raw in original.items()),'complete original three consumers')
    current=dict(original);changes={name:[] for name in original}
    def change(name,old,new,label):
        current[name],row=order.edit(K,current[name],old.encode(),new.encode(),label)
        changes[name].append(row)
    change('common.py','PROFILE="SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_SOURCE_ONLY"',
        'PROFILE="SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_ORDERED_CONTROLS_SOURCE_ONLY"','explicit source-control profile')
    change('common.py','SCHEMA="heptatorch.portable3485-final.complete-source-admission.v1"',
        'SCHEMA="heptatorch.portable3485-final.complete-source-admission.v2"','explicit source-admission revision')
    change('common.py','"stage-inverse.json","fixed-inputs.json"}',
        '"stage-inverse.json","fixed-inputs.json","control_order.py","consumer-inverse.json","basis-v1-common.py","basis-v1-source.py","basis-v1-layers.py"}',
        'complete deterministic-control consumer and inverse inputs')
    change('common.py','    S=K.load(Path(factory_consumer)/"source.py","_final3485_original_complete_factory_source")\n',
        '    order=K.load(HERE/"control_order.py","_final3485_control_order_consumer_inverse")\n    order.consumer_inverse(K,HERE)\n    S=K.load(Path(factory_consumer)/"source.py","_final3485_original_complete_factory_source")\n',
        'recompute complete original consumer inverse at bootstrap')
    change('layers.py','def specifications(C,K,out,python):\n',
        "def control_order(C,K,out,prepare=False):\n    module=K.load(Path(__file__).resolve().parent/'control_order.py','_final3485_explicit_control_DFS_order')\n    return module.derive(C,K,out,prepare=prepare)\n\n\ndef specifications(C,K,out,python):\n",
        'explicit complete source derivation for controls only')
    change('layers.py',"'fe-controls':row(f/'controls.py',", "'fe-controls':row(out/'ordered-fe-controls-producer/controls.py',",
        'only controls execute the separately admitted deterministic copy')
    change('layers.py',"    if name.startswith('fe-'):return C.fixed(K)['groups']['fe'][path.name]\n",
        "    if name=='fe-controls':return control_order(C,K,out)['derived_inputs'][path.name]\n    if name.startswith('fe-'):return C.fixed(K)['groups']['fe'][path.name]\n",
        'readback uses the actual complete derived control source pin')
    change('layers.py','    return dict(complete_original_reports=reports,whole_original_output_censuses=censuses,\n',
        '    return dict(complete_original_reports=reports,whole_original_output_censuses=censuses,\n        complete_FE_control_order_inverse=control_order(C,K,out),\n',
        'bind every original and derived control source and whole inverse')
    change('source.py',"COMMON_SHA='d6849fc78b0bce9861a4ac09863f208acc8a4745580eb8ad2d17de1401c236ec'",
        "COMMON_SHA='"+pin(current['common.py'])['sha256']+"'",'complete new common source pin')
    change('source.py',"    out.mkdir();C.copy_inputs(K,args,before['added_source_inputs']);L.final_fe(C,K,out,prepare=True)\n",
        "    out.mkdir();C.copy_inputs(K,args,before['added_source_inputs']);L.final_fe(C,K,out,prepare=True)\n    L.control_order(C,K,out,prepare=True)\n",
        'create distinct complete control sources before frozen process plan')
    proof=dict(schema='heptatorch.final3485.ordered-controls.consumer-whole-inverse.v1',
        files={name:order.inverse(K,original[name],current[name],changes[name]) for name in original},
        original_output_comparison_unchanged=True,original_source_gates_unchanged=True,
        changes_numeric_or_HIA_source=False,old_reports_modified=False)
    for name,raw in current.items():(HERE/name).write_bytes(raw)
    (HERE/'consumer-inverse.json').write_bytes(encoded(proof))
    C=load(HERE/'common.py','_derived_control_order_common')
    oldlock=json.loads((OLD/'inputs.json').read_bytes())
    lock=dict(oldlock,profile=C.PROFILE,files={name:pin((HERE/name).read_bytes()) for name in sorted(C.CODE_FILES)})
    (HERE/'inputs.json').write_bytes(encoded(lock))
    for path in HERE.iterdir():path.chmod(0o644)
    need(set(p.name for p in HERE.iterdir())==C.CODE_FILES|{'inputs.json'},'entire new17 source closure')
    for name in C.CODE_FILES:
        if name.endswith('.py'):ast.parse((HERE/name).read_bytes(),filename=str(HERE/name))
    for name in set(oldlock['files'])-set(current):need((HERE/name).read_bytes()==(OLD/name).read_bytes(),'all other original consumer bytes')
    original_fe=OLD.parents[3]/'fixed/fe'
    original_fe=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/fixed/fe')
    files={p.name:p.read_bytes() for p in original_fe.iterdir()}
    derived,control_proof=order.transform(K,files)
    report=dict(status='PASS_EXPLICIT_CONTROL_ORDER_SOURCE_DERIVATION_ONLY',
        consumer_files={p.name:pin(p.read_bytes()) for p in HERE.iterdir()},consumer_inverse=proof,
        controls_source_inverse=control_proof,complete_original_inputs=len(files),
        complete_derived_inputs=len(derived),full_source_chain_executed=False,native_or_Torch_executed=False)
    (ROOT/'generation.json').write_bytes(encoded(report))
    print(json.dumps(dict(status=report['status'],consumer_lock=pin((HERE/'inputs.json').read_bytes()),
        source=pin((HERE/'source.py').read_bytes()),common=pin((HERE/'common.py').read_bytes()),
        helper=pin((HERE/'control_order.py').read_bytes()),changed_control_files=sorted(control_proof['changed_files'])),sort_keys=True))


if __name__=='__main__':main()
