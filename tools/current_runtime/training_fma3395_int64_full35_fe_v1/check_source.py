#!/usr/bin/env python3
"""Check complete bridge/preparer/reader source identities and all inverses."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import types

HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value: raise ValueError('I64 FE complete source: '+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def definitions(raw):
    text=raw.decode();tree=ast.parse(text)
    return {x.name:ast.get_source_segment(text,x) for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    need(not args.output.exists(),'fresh independent output')
    args.output.mkdir(parents=True)
    lock=json.loads((HERE/'source-lock.json').read_bytes())
    need(lock['schema']=='heptatorch.full35-I64-FE.complete-source-lock.v1','complete source lock schema')
    raws={}
    for name,expected in lock['files'].items():
        need(Path(name).name==name,'closed source filename')
        raw=(HERE/name).read_bytes();need(pin(raw)==expected,'entire source '+name)
        if name.endswith('.py'):compile(raw,str(HERE/name),'exec',dont_inherit=True,optimize=0)
        raws[name]=raw
    result={}
    for journal,basis,candidate,allowed in (
        ('prepare-inverse.json','basis-prepare-memory.py','prepare_execution.py',['prepare']),
        ('fe-reader-inverse.json','basis-read_actual_fe.py','read_actual_fe.py',['main']),
        ('fe-routes-inverse.json','basis-fe_routes.py','prepared-fe_routes.py',['prove_bodies']),
    ):
        proof=json.loads(raws[journal]);old=raws[basis];new=raws[candidate]
        need(proof['basis']==pin(old) and proof['candidate']==pin(new),'complete inverse endpoints')
        text=old.decode()
        for edit in proof['edits']:
            need(text.count(edit['before'])==1 and edit['after'] not in text,'unique forward whole hunk')
            text=text.replace(edit['before'],edit['after'],1)
        need(text.encode()==new,'whole forward equality')
        for edit in reversed(proof['edits']):
            need(text.count(edit['after'])==1,'unique inverse whole hunk')
            text=text.replace(edit['after'],edit['before'],1)
        need(text.encode()==old,'complete original source recovered')
        a,b=definitions(old),definitions(new)
        need(a.keys()==b.keys() and sorted(n for n in a if a[n]!=b[n])==allowed,
             'only the declared complete function changes')
        result[journal]=dict(basis=pin(old),candidate=pin(new),edits=len(proof['edits']),
                            changed_definitions=allowed,whole_forward_and_inverse_equal=True)
    bridge_lock=json.loads(raws['bridge-lock.json'])
    need(set(bridge_lock['files'])=={'fe_domains_bridge.py','before.hepta','argument.hepta'},'complete bridge input set')
    for name,expected in bridge_lock['files'].items():need(pin(raws[name])==expected,'bridge source agrees with complete lock')
    bridge=types.ModuleType('_complete_I64_FE_bridge_source_check')
    bridge.__file__=str(HERE/'fe_domains_bridge.py')
    exec(compile(raws['fe_domains_bridge.py'],bridge.__file__,'exec',dont_inherit=True,optimize=0),bridge.__dict__)
    need((len(raws['before.hepta']),pin(raws['before.hepta'])['sha256'])==bridge.BEFORE
         and (len(raws['argument.hepta']),pin(raws['argument.hepta'])['sha256'])==bridge.AFTER,
         'the complete unique real I64 body endpoints')
    def calls(raw):return [x.decode() for x in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}',raw)]
    def body(name,callee=None):
        return ('fn '+name+'() -> u64\nb0:\n'+('  v1:u64 = call() {"function":"'+callee+'"}\n' if callee else '')+'  return()\nend\n').encode()
    old={'root':body('root','alias'),'alias':body('alias','end'),'end':body('end')}
    positive=bridge.full_closure(old,old,{},['root'],set(),calls)
    need(set(positive['functions'])==set(old) and positive['canonical_alias_stops']==[],
         'even a legacy-style alias terminal is fully traversed')
    cases={
        'changed-target-through-alias':({'root':body('root','alias'),'alias':body('alias',bridge.TARGET)},None),
        'missing-transitive-callee':({'root':body('root','absent')},None),
        'unchanged-name-but-changed-entire-callee':({'root':body('root','alias'),'alias':body('alias')},old),
        'unknown-linked-callee':({'root':body('root','external')},None),
    }
    rejected={}
    for name,(actual,parent) in cases.items():
        try:bridge.full_closure(actual,actual if parent is None else parent,{},['root'],set(),calls)
        except ValueError as exc:rejected[name]=str(exc)
        else:raise ValueError('I64 FE complete source: failed to reject '+name)
    for name,raw in raws.items():need((HERE/name).read_bytes()==raw,'entire source unchanged through check')
    report=dict(schema='heptatorch.full35-I64-FE.complete-source-check.v1',status='PASS_COMPLETE_SOURCE_INVERSES',
                inputs=lock['files'],inverses=result,synthetic_call_graph_control_scope=True,
                call_graph_positive=positive,call_graph_refusals=rejected,
                original_domain_guard_limits_unchanged=True,actual_FE_not_executed=True,
                original33_executed=False,original35_qualified=False,native_executed=False,Torch_executed=False)
    raw=enc(report)
    with (args.output/'report.json').open('xb') as stream:stream.write(raw)
    print(json.dumps(dict(status=report['status'],report=pin(raw),sources=len(raws),inverses=len(result),refusals=len(rejected)),sort_keys=True))
    return 0
if __name__=='__main__':raise SystemExit(main())
