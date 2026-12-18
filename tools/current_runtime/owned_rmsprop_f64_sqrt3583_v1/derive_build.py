#!/usr/bin/env python3
"""Derive paired builders from complete 3582 controllers without changing gates."""
from pathlib import Path
import ast
import hashlib
import json

HERE=Path(__file__).resolve().parent
PINS={
 'basis-production-build.py':{'bytes':9481,'sha256':'934f9e5c745092206b85e22d607a3728fb095152d4e1689e164f2d31a2ef5617'},
 'basis-production-resource.py':{'bytes':8217,'sha256':'55ef1aa4e62b88c032cbf2bfa5403dc9f5b7add284b1a3363f72f961d2cb59e6'}}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(source,target,changes):
    raw=(HERE/source).read_bytes()
    if pin(raw)!=PINS[source]:raise ValueError('whole frozen production controller '+source)
    text=raw.decode();rows=[]
    for before,after in changes:
        count=text.count(before)
        if count<1 or after in text:raise ValueError('unambiguous full-file derivation '+before)
        text=text.replace(before,after);rows.append(dict(before=before,after=after,occurrences=count))
    restored=text
    for row in reversed(rows):
        if restored.count(row['after'])!=row['occurrences']:raise ValueError('whole inverse count')
        restored=restored.replace(row['after'],row['before'])
    if restored.encode()!=raw:raise ValueError('whole production controller inverse')
    ast.parse(text);(HERE/target).write_text(text)
    return dict(source=source,target=target,original=PINS[source],derived=pin(text.encode()),
        complete_original_file_inverse=True,all_original_limits_and_terminal_predicates_retained=True,changes=rows)
def main():
    source=json.loads((HERE/'source-v1/source-admission.json').read_text())['source']
    old="{'bytes':11553514,'sha256':'bfaa9c93aa329266fa5e6e13e3816650cbfd610949eb582ad84f99a821d38bf6'}"
    new="{'bytes':%d,'sha256':'%s'}"%(source['bytes'],source['sha256'])
    rows=[derive('basis-production-build.py','build.py',[
        ('FIXTURE='+old,'FIXTURE='+new),
        ("PARENT={'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}",'PARENT='+old),
        ('3582','3583'),('owned-rmsprop-parameter-f64','owned-rmsprop-f64-sqrt3583'),
        ("proof['unchanged_parent_functions']==3535","proof['unchanged_parent_functions']==3581"),
        ("len(proof['added_functions'])==40","len(proof['added_functions'])==1")]),
        derive('basis-production-resource.py','resource_build.py',[
            ('3582','3583'),('owned-rmsprop-parameter-f64','owned-rmsprop-f64-sqrt3583')])]
    (HERE/'build-controller-derivations.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
    print(json.dumps([dict(path=r['target'],identity=r['derived'],whole_inverse=True) for r in rows]))
if __name__=='__main__':main()
