"""Admit the complete bounded opcode58 extension of exact3204."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PARENT={'bytes':10443083,'sha256':'95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188'}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(n):
    s=importlib.util.spec_from_file_location(n.replace('-','_').replace('.','_'),HERE/n);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated source gate')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    indexraw=(HERE/'source-index.json').read_bytes();index=json.loads(indexraw)
    names={'compose.py','emit_partial.py','basis-hia-dsl.py','basis-call-checker.py','basis-source-checker.py'}
    need(set(index['files'])==names and {p.name for p in HERE.iterdir() if p.is_file()}==names|{'source-index.json'},'exact frozen complete source inventory')
    for n,w in index['files'].items():
        b=(HERE/n).read_bytes();need(pin(b)==w,'whole source pin '+n);ast.parse(b,filename=n)
    B=load('basis-hia-dsl.py');C=load('basis-call-checker.py');S=load('basis-source-checker.py');E=load('emit_partial.py')
    parent=C.read(a.parent);need(pin(parent)==PARENT,'complete exact3204 parent')
    old=C.functions(parent.decode());need(len(old)==3204,'complete original function census')
    added,changed,inverses=E.emit_partial(B,old)
    need(len(added)==3 and not set(added)&set(old) and set(changed)=={'partial_command'},'bounded new helpers and exact one public dispatch')
    current={**old,**added,**changed}
    for n in set(added)|set(changed):S.check_function(n,current[n].encode())
    calls=C.check_calls(old,current)
    source=parent.decode()
    for n,b in changed.items():
        need(source.count(old[n])==1,'one whole original dispatch');source=source.replace(old[n],b,1)
    suffix=''.join(added.values());source+=suffix
    need(C.functions(source)==current,'entire emitted source equals checked bodies')
    restored=source[:-len(suffix)]
    for n,b in changed.items():
        need(restored.count(b)==1,'one whole new wrapper');restored=restored.replace(b,old[n],1)
    need(restored.encode()==parent,'complete original3204 source inverse')
    untouched=set(old)-set(changed);need(all(current[n]==old[n] for n in untouched),'every unrelated complete body unchanged')
    for n in ['backward_command','ranknmmad3128_backward','ranknmmad3128_contribution','public_node','private_tensor','so_audit','u1524_rankn_fill_admit','graph_collect_since']:
        need(current[n]==old[n],'complete existing behavior preserved '+n)
    for n,w in index['files'].items():need(pin(C.read(HERE/n))==w,'whole source reread '+n)
    need(C.read(a.parent)==parent and (HERE/'source-index.json').read_bytes()==indexraw,'parent and manifest stable reread')
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'aggregate.hepta').write_text(source)
    report=dict(schema='heptatorch.rankn-partial3207.source.v1',status='PASS_COMPLETE_SOURCE_SSA_DAG_ARITY_AND_INVERSE_ONLY',parent=PARENT,source=pin(source),functions=len(current),new_names=sorted(added),modified_names=sorted(changed),unchanged_whole_bodies=len(untouched),whole_parent_inverse=True,whole_function_inverses=inverses,source_inputs=index,source_index=pin(indexraw),external_calls=calls,native_executed=False,numerical_qualified=False,allocation_failure_atomicity_qualified=False,full_pytorch_rewrite_complete=False)
    (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    (a.output/'whole-function-delta.json').write_text(json.dumps(dict(parent=PARENT,source=pin(source),new={n:pin(b) for n,b in added.items()},modified={n:dict(before=pin(old[n]),after=pin(b)) for n,b in changed.items()}),indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:report[k] for k in ['status','source','functions','new_names','modified_names','unchanged_whole_bodies']}))
if __name__=='__main__':main()
