#!/usr/bin/env python3
"""Derive parameterized F32 ELU from the exact canonical972 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
REPOSITORY=RUNTIME.parents[1]
FIXED858='6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PARENT='4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464'
BASE_PROJECT='b036dbdc143d4cbd0fed69f48a0564dbf0d5e0618fae19acd74166ec9b2e25d6'
KERNELS=('math.hepta','words.hepta','unary.hepta','forward.hepta','backward.hepta','partial_apply.hepta')
CHANGED={'command','partial_apply_node','record_body','gradient_direct','to_original_incoming_describe'}
REPLACEMENTS={
 'command':[(b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_threshold_unary"}\n',
             b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_elu_unary"}\n')],
 'gradient_direct':[(b'  direct_edge:bool = bool.or(v11,threshold_or_previous)\n',
  b'  elu_graph:u64 = const() {"value":66}\n  elu_selected:bool = compare.eq(v6,elu_graph)\n  elu_or_previous:bool = bool.or(threshold_or_previous,elu_selected)\n  direct_edge:bool = bool.or(v11,elu_or_previous)\n')],
 'record_body':[(b'  v378:u64 = select(threshold_or_previous,v377,v363)\n',
  b'  elu_graph:u64 = const() {"value":66}\n  elu_selected:bool = compare.eq(v357,elu_graph)\n  elu_or_previous:bool = bool.or(threshold_or_previous,elu_selected)\n  v378:u64 = select(elu_or_previous,v377,v363)\n')],
 'to_original_incoming_describe':[(b'  owned_contribution:bool = bool.or(v352,threshold_or_previous)\n',
  b'  elu_graph:u64 = const() {"value":66}\n  elu_selected:bool = compare.eq(v311,elu_graph)\n  elu_or_previous:bool = bool.or(threshold_or_previous,elu_selected)\n  owned_contribution:bool = bool.or(v352,elu_or_previous)\n')],
}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)
def read(path,expected=None):
    path=Path(path)
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1,'regular single-link input')
    raw=path.read_bytes()
    need(expected is None or sha(raw)==expected,'source digest changed: '+str(path))
    return raw
def bodies(raw):
    out={}
    matches=list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(',raw))
    need(raw[:matches[0].start()]==b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n','exact aggregate header')
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else len(raw)
        name=m[1].decode();value=raw[m.start():end]
        need(name not in out and value.endswith(b'end\n'),'unique full function body')
        out[name]=value
    return out
def base():
    path=RUNTIME/'canonical972_integration/project.py'
    raw=read(path,BASE_PROJECT)
    spec=importlib.util.spec_from_file_location('elu_canonical972_parent',path)
    result=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result
def contract():return json.loads(read(HERE/'source-contract.json'))
def verify_inputs(repository=REPOSITORY):
    need(repository==REPOSITORY and __debug__ and not sys.flags.optimize,'exact source root and enabled assertions')
    c=contract();values=dict(base().verify_inputs())
    values[RUNTIME/'canonical972_integration/project.py']=read(RUNTIME/'canonical972_integration/project.py',BASE_PROJECT)
    values[HERE/'source-contract.json']=read(HERE/'source-contract.json')
    for name,digest in c['local_inputs'].items():
        need(Path(name).name==name,'component-local input only')
        values[HERE/name]=read(HERE/name,digest)
    return values
def replace(raw,before,after):
    need(before and raw.count(before)==1,'one exact full-source replacement')
    return raw.replace(before,after,1)
def _construct(parent,kernels):
    need(sha(parent)==PARENT,'exact immutable canonical972 parent')
    old=bodies(parent);need(len(old)==972,'complete parent function inventory')
    candidate=parent;changed={}
    for name,edits in REPLACEMENTS.items():
        body=old[name]
        for before,after in edits:body=replace(body,before,after)
        candidate=replace(candidate,old[name],body);changed[name]=body
    wrapped=replace(old['partial_apply_node'],b'fn partial_apply_node(',b'fn parameterized_elu_previous_apply_node(')
    candidate=replace(candidate,old['partial_apply_node'],wrapped)
    suffix=b''.join(kernels[name] for name in KERNELS)
    need(suffix and suffix.endswith(b'end\n'),'complete ordered native suffix')
    candidate+=suffix
    actual=bodies(candidate)
    need(len(actual)==994 and set(old)<=set(actual),'complete994 functions retain all972 names')
    need({name for name in old if actual[name]!=old[name]}==CHANGED,'exact five changed parent functions')
    need(len(set(actual)-set(old))==22,'exact22 private/public additions')
    inverse=candidate[:-len(suffix)]
    inverse=replace(inverse,wrapped,old['partial_apply_node'])
    for name in reversed(list(REPLACEMENTS)):
        body=changed[name]
        for before,after in reversed(REPLACEMENTS[name]):body=replace(body,after,before)
        need(body==old[name],'complete original hook body recovered')
        inverse=replace(inverse,changed[name],body)
    need(inverse==parent,'every byte of the original972 source recovered')
    proof=dict(schema='heptatorch.parameterized-elu-f32.source.v1',status='SOURCE_CHECKED_NATIVE_NOT_RUN',
        source_sha256=sha(candidate),parent_sha256=sha(parent),functions=994,parent_functions=972,
        changed_functions=sorted(CHANGED),added_functions=sorted(set(actual)-set(old)),unchanged_parent_functions=967,
        whole_source_inverse_verified=True,whole_body_inverses_verified=True,
        public_selector=65545,graph_operation=66,alpha_wire_format='raw IEEE754 binary64',
        native_execution_performed=False,numerical_qualification_transferred=False,
        public_exp_or_expm1_helpers_changed=False,full_pytorch_rewrite_complete=False,
        hook_bodies={name:dict(before_sha256=sha(old[name]),after_sha256=sha(actual[name])) for name in sorted(CHANGED)},
        added_body_sha256={name:sha(actual[name]) for name in sorted(set(actual)-set(old))})
    return candidate,proof
def apply_extension(parent):
    before=verify_inputs();c=contract()
    candidate,proof=_construct(parent,{name:read(HERE/name) for name in KERNELS})
    need(proof['source_sha256']==c['source_sha256'] and proof['added_body_sha256']==c['added_body_sha256'],'sealed complete candidate')
    need(all(read(p)==raw for p,raw in before.items()),'all inputs unchanged during projection')
    return candidate
def project(fixed858):
    need(sha(fixed858)==FIXED858,'exact original fixed858 source')
    return apply_extension(base().project(fixed858))
def verify(fixed858,candidate):
    parent=base().project(fixed858)
    need(candidate==apply_extension(parent),'exact complete ELU successor')
    _,proof=_construct(parent,{name:read(HERE/name) for name in KERNELS})
    ancestry=base().verify(fixed858,parent)
    need(ancestry['complete_fixed858_to972_source_chain_verified'],'complete parent ancestry')
    proof.update(inherited972_source_proof=ancestry,complete_source_inverse_chain_verified=True,
                 source_contract_sha256=sha(read(HERE/'source-contract.json')))
    return proof
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parent-source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();parent=read(a.parent_source,FIXED858);source=project(parent);proof=verify(parent,source)
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'aggregate.hepta').write_bytes(source)
    (a.output/'projection.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    subprocess.run([sys.executable,'-I','-S','-B',str(RUNTIME/'partition.py'),'--runtime',str(a.output/'aggregate.hepta'),
      '--name','parameterized-elu-f32','--prefix','parameterelu','--output',str(a.output/'source')],check=True)
    print(json.dumps({k:proof[k] for k in ('status','source_sha256','functions','complete_source_inverse_chain_verified')},sort_keys=True))
if __name__=='__main__':main()
