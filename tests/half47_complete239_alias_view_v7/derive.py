"""All original v4 source bytes and exact three-source forward/inverse edits."""
import ast
import hashlib
import json
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())
def definitions(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def context_methods(raw):
    cls=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef) and n.name=='Context')
    return {n.name:ast.dump(n,include_attributes=False) for n in cls.body if isinstance(n,ast.FunctionDef)}
def generate(C,root):
    root=Path(root)
    source_map=json.loads(C.read(root/'basis-source43-publication-map.json',
        dict(bytes=24531,sha256='07d53f086067ad22f09c1d8e6a5aa904d2cd2c358267ea412a62cfc617cfd194')))
    rows=[r for r in source_map['files'] if r['path'].startswith('tests/unified_sqrt_l9_half47_v4/')]
    need(len(rows)==13,'complete original v4 source13')
    sources={}
    for r in rows:
        name=Path(r['path']).name
        raw=C.read(root/('basis-v4-'+name),dict(bytes=r['bytes'],sha256=r['sha256']))
        need(pin(raw)['blob']==r['git_sha'],'entire source matches original immutable Git ID')
        sources[name]=raw
    plan=json.loads(C.read(root/'edits.json'))
    need(set(plan['files'])=={'entry.py','run.py','read.py'} and plan['original47_denominator']==47
         and plan['original239_denominator']==239 and plan['original_entry_bytes']==7497
         and plan['original_entry_sha256']=='7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a',
         'only explicit source orchestration plus complete original47/239')
    outputs={};proofs={}
    for name,edits in plan['files'].items():
        old=sources[name];current=old
        for item in edits:
            before=item['before'].encode();after=item['after'].encode()
            need(pin(before)==item['original'] and pin(after)==item['derived']
                 and item['count']==1 and current.count(before)==1,'exact complete original source edit')
            current=current.replace(before,after,1)
        inverse=current
        for item in reversed(edits):
            before=item['before'].encode();after=item['after'].encode()
            need(inverse.count(after)==1,'one whole inverse occurrence')
            inverse=inverse.replace(after,before,1)
        need(inverse==old,'all complete predecessor bytes restored')
        a,b=definitions(old),definitions(current)
        need(set(a)==set(b) and sorted(n for n in a if a[n]!=b[n])==plan['expected_changed_declarations'][name],
             'all unchanged original declaration bodies retained; only explicit source/dispatch changes')
        if name=='entry.py':
            a,b=context_methods(old),context_methods(current)
            need(set(a)<=set(b) and sorted(set(b)-set(a))==plan['expected_added_Context_methods']
                 and sorted(n for n in a if a[n]!=b[n])==plan['expected_changed_existing_Context_methods'],
                 'only reference binding and explicit lowrank Owner methods added')
        outputs[name]=current
        proofs[name]=dict(original=pin(old),current=pin(current),inverse=pin(inverse),
            complete_predecessor_bytes_recovered=True,changed_declarations=plan['expected_changed_declarations'][name],edits=edits)
    for name in ('reference_routes.py','shared_reference.py','sqrt_controls.py'):
        outputs[name]=sources[name]
    return outputs,dict(schema='heptatorch.original47.alias-view8.whole-v4-source-inverse.v7',
        source13={name:pin(raw) for name,raw in sources.items()},derived=proofs,
        whole_original239_request_code_changed=False,original_numerical_comparison_functions_changed=False,
        original90_arithmetic_dispatch_predicates_changed=False,added_alias4_view4_slots=True,
        native_executed=False,Torch_executed=False,original47_qualified=False,original239_qualified=False)
