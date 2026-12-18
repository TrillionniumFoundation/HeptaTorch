#!/usr/bin/env python3
"""Reproduce the complete saved3595 parent, then correct two NaN operations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11610531,'sha256':'44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15'}
CHANGED=('classweight3471_backward','native_softmax_backward_add_f32')
STATUS='PASS_COMPLETE_WEIGHTED_NAN_SOURCE_CORRECTION_ONLY'

def need(value,message):
    if not value:raise ValueError(message)

def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,'ordinary complete single-link source '+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in
        ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable source '+str(path))
    return raw

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,HERE/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def source_inputs():
    original=load('basis-saved3595/compose.py','nan3595_whole_parent_composer')
    basis=original.source_inputs()
    raw=read(HERE/'source-lock.json');lock=json.loads(raw)
    expected={'basis-saved3595/'+n for n in basis}|{'compose.py','contract.json','function-inverses.json'}
    expected|={kind+'/'+name+'.hepta' for name in CHANGED for kind in ('original-functions','candidate-functions')}
    need(lock['schema']=='heptatorch.weighted-nll-nan3595.source-lock.v1' and set(lock['files'])==expected,'complete old and current source closure')
    result={'source-lock.json':raw}
    for name in sorted(expected):
        data=read(HERE/name);need(pin(data)==lock['files'][name],'complete source bytes '+name)
        if name.startswith('basis-saved3595/'):
            need(data==basis[name[len('basis-saved3595/'):]],'complete immutable parent producer '+name)
        result[name]=data
    contract=json.loads(result['contract.json'])
    need(contract['parent']==PARENT and contract['functions']==3595 and contract['changed_functions']==list(CHANGED),'fixed complete parent and two-function domain')
    return result

def apply_functions(parent,inputs):
    need(pin(parent)==PARENT,'whole reproduced saved3595 parent')
    original=load('basis-saved3595/compose.py','nan3595_parent_parsers')
    C=original.load('basis-call-checker.py','nan3595_original_call_parser')
    old=C.functions(parent.decode());need(len(old)==3595,'all parent functions')
    rules=json.loads(inputs['function-inverses.json'])
    need(rules['parent']==PARENT and [r['name'] for r in rules['functions']]==list(CHANGED),'complete frozen operation inverses')
    candidate=parent.decode();whole=[]
    for rule in rules['functions']:
        name=rule['name'];before=inputs['original-functions/'+name+'.hepta'];after=inputs['candidate-functions/'+name+'.hepta']
        need(old[name].encode()==before and rule['original']==pin(before) and rule['candidate']==pin(after),'entire original and candidate function '+name)
        need(rule['whole_original_function_inverse'] and len(rule['edits'])==1,'one declared arithmetic edit per whole function')
        forward=before.decode();reverse=after.decode()
        for edit in rule['edits']:
            need(edit['count']==1 and forward.count(edit['before'])==1 and reverse.count(edit['after'])==1,'unique entire-function arithmetic edit')
            forward=forward.replace(edit['before'],edit['after'],1)
        for edit in reversed(rule['edits']):reverse=reverse.replace(edit['after'],edit['before'],1)
        need(forward.encode()==after and reverse.encode()==before,'every original function byte recovered '+name)
        need(candidate.count(before.decode())==1,'unique complete original function occurrence')
        candidate=candidate.replace(before.decode(),after.decode(),1)
        whole.append(dict(name=name,original=pin(before),candidate=pin(after),whole_function_inverse=True))
    current=C.functions(candidate)
    need(set(current)==set(old) and len(current)==3595,'no added, removed, or renamed function')
    need({n for n in old if old[n]!=current[n]}==set(CHANGED),'exactly the two declared complete mathematical bodies changed')
    reverse=candidate
    for name in reversed(CHANGED):
        need(reverse.count(current[name])==1,'unique whole inverse function')
        reverse=reverse.replace(current[name],old[name],1)
    need(reverse.encode()==parent,'entire 11610531-byte parent inverse')
    contract=json.loads(inputs['contract.json'])
    for name in contract['unchanged_global_arithmetic']+contract['unchanged_runtime_apis']:
        need(current[name]==old[name],'entire generic arithmetic/Saved/public implementation unchanged '+name)
    actual_callers={name:sorted(n for n,body in old.items() if '"function":"'+name+'"' in body) for name in CHANGED}
    need(actual_callers==contract['callers'],'complete original caller census')
    for caller in set(n for callers in actual_callers.values() for n in callers):
        need(current[caller]==old[caller],'whole original call sites unchanged '+caller)
    B=original.load('basis-dense-builder.py','nan3595_original_dense_parser')
    S=original.load('basis-source-checker.py','nan3595_original_ssa_checker')
    A=original.load('basis-ssa-slot-checker.py','nan3595_original_slot_checker')
    dense=B.parse_source(candidate.encode())
    need(dense['functions']==3595 and {n:b.decode() for n,b in dense['definitions'].items()}==current,'original dense parser consumes every source byte')
    highest=0
    for name,body in sorted(current.items()):
        S.check_function(name,body.encode());slot=A.highest_slot(body.encode())
        need(slot<=2047,'original SSA slot capacity '+name);highest=max(highest,slot)
    calls=C.check_calls(old,current)
    proof=dict(parent=PARENT,whole_parent_byte_inverse=True,changed_functions=list(CHANGED),
        complete_function_inverses=whole,unchanged_functions=3593,functions=3595,new_functions=0,
        complete_callers=actual_callers,whole_callers_unchanged=True,all_original_SSA_checks=True,
        highest_SSA_slot=highest,original_SSA_ceiling=2047,original_max_block_arguments=16,
        original_call_ABI_and_DAG=True,complete_call_ABI_and_DAG=calls,
        complete_dense_envelope=True,dense_envelope={k:dense[k] for k in ('functions','blocks','instructions')},
        all_global_arithmetic_and_saved_apis_unchanged=True,
        finite_operation_order_unchanged_except_commutative_multiply_operands=True,
        prior_numerical_qualification_transferred=False,public_numerical_qualification_granted=False,
        original_fourteen_field_qualification=False,process_memory_accessed=False)
    return candidate.encode(),proof,(C,B,old,current)

def generate(raw,previous,paths=None,previous_path=None):
    inputs=source_inputs();P=load('basis-saved3595/compose.py','nan3595_complete_original_source_reproduction')
    original,prior_proof,context=P.generate(raw)
    need(pin(original)==PARENT,'all three parents reproduce the exact failed image source')
    prior_proof['saved_geometry_correction']=P.previous_combined_inverse(previous,original,context)
    controls=P.independent_rejections(original,context)
    need(len(controls)==4 and all(x['status']=='REJECTED' for x in controls),'all original saved3595 composition corruption controls')
    basis_inputs=P.source_inputs()
    original_report=dict(schema='heptatorch.weighted-rmsprop3595.source.v1',
        status='PASS_COMPLETE_WEIGHTED_AND_RMSPROP_SOURCE_COMPOSITION',source=PARENT,functions=3595,
        proof=prior_proof,rejection_controls=controls,source_inputs={n:pin(b) for n,b in sorted(basis_inputs.items())},
        parents={n:dict(path=str(paths[n]) if paths else None,**pin(b)) for n,b in raw.items()},
        previous3595=dict(path=str(previous_path) if previous_path else None,**pin(previous)),
        all_inputs_unchanged=True,parent_producers_reexecuted=False,
        native_compilation_executed=False,native_execution_performed=False,Torch_executed=False,
        inherited_numerical_qualification=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
    candidate,proof,current=apply_functions(original,inputs)
    return candidate,proof,current,original_report,inputs

def negative_controls(parent,candidate,context,inputs):
    C,B,old,current=context;controls=[]
    def reject(name,check):
        try:check()
        except (ValueError,AssertionError) as e:controls.append(dict(name=name,status='REJECTED',error=str(e)))
        else:raise ValueError('corrupted source accepted '+name)
    for name in CHANGED:
        damaged=candidate.decode().replace(current[name],old[name],1).encode()
        reject('reverted_'+name,lambda d=damaged:need(d==candidate,'whole declared arithmetic source'))
    bad=candidate+b'\nnot-a-function\n'
    reject('trailing_non_source',lambda:B.parse_source(bad))
    duplicate=candidate+current[CHANGED[0]].encode()
    reject('duplicate_complete_function',lambda:B.parse_source(duplicate))
    missing=dict(current);del missing['native_softmax_exact_add']
    reject('missing_complete_math_callee',lambda:C.check_calls(old,missing))
    rule=json.loads(inputs['function-inverses.json'])['functions'][0]
    reject('incorrect_parent_pin',lambda:need(pin(parent+b'\n')==PARENT,'exact original source'))
    for name in ('classweight3471_saved_weight','saved_release','command'):
        body=current[name];changed=body.replace('fn '+name+'(','fn '+name+'_invalid(',1)
        reject('unrelated_'+name+'_changed',lambda b=changed,n=name:need(b==old[n],'complete unrelated implementation'))
    need(len(controls)==9 and all(x['status']=='REJECTED' for x in controls),'all nine current complete-source controls')
    return controls

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'invoke Python -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('joint3471','weighted3483','rmsprop3583','previous3595','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();P=load('basis-saved3595/compose.py','nan3595_parent_interface')
    paths={n:getattr(a,n) for n in P.PARENTS};raw={n:read(path) for n,path in paths.items()};previous=read(a.previous3595)
    candidate,proof,context,parent_report,inputs=generate(raw,previous,paths,a.previous3595)
    # Recover the exact already reproduced parent through the declared full-body inverse.
    original=candidate.decode()
    for name in reversed(CHANGED):original=original.replace(context[3][name],context[2][name],1)
    original=original.encode();need(pin(original)==PARENT,'complete reproduced parent for corruption controls')
    controls=negative_controls(original,candidate,context,inputs)
    a.output.mkdir(parents=True,exist_ok=False)
    with (a.output/'aggregate.hepta').open('xb') as f:f.write(candidate)
    need(read(a.output/'aggregate.hepta')==candidate,'whole composed source reread')
    for n,path in paths.items():need(read(path)==raw[n],'whole parent input reread '+n)
    need(read(a.previous3595)==previous,'whole original combined input reread')
    for name,data in inputs.items():need(read(HERE/name)==data,'whole producer source reread '+name)
    report=dict(schema='heptatorch.weighted-nll-nan3595.source.v1',status=STATUS,source=pin(candidate),functions=3595,
        proof=proof,parent_source_admission=parent_report,
        rejection_controls=parent_report['rejection_controls']+controls,
        source_inputs={n:pin(b) for n,b in sorted(inputs.items())},
        all_inputs_unchanged=True,whole_original_parent_source_reexecuted=True,
        native_compilation_executed=False,native_execution_performed=False,Torch_executed=False,
        inherited_numerical_qualification=False,numerically_qualified=False,
        original_fourteen_field_qualification=False,process_memory_accessed=False,full_pytorch_rewrite_complete=False)
    encoded=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (a.output/'source-admission.json').open('xb') as f:f.write(encoded)
    need(read(a.output/'source-admission.json')==encoded,'whole source proof reread')
    print(json.dumps(dict(status=report['status'],source=pin(candidate),source_admission=pin(encoded),functions=3595,
        source_inputs=len(inputs),rejection_controls=len(report['rejection_controls']))),flush=True)

if __name__=='__main__':main()
