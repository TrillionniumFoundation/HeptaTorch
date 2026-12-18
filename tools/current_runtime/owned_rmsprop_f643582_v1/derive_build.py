#!/usr/bin/env python3
"""Derive the full paired production builders with exact whole-file inverses."""
from pathlib import Path
import ast
import hashlib
import json

HERE=Path(__file__).resolve().parent
PINS={
 'basis-production-build.py':{'bytes':9482,'sha256':'135dfa068e3e8e988fd6611d7d0761ac142d6658eb7ef7766d678e03bd90de10'},
 'basis-production-resource.py':{'bytes':8218,'sha256':'bcee5ea99e68d9587354b9f7aa08ea31c17db9e7e627639314aaa600be16c3fe'}}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(source,target,changes):
    raw=(HERE/source).read_bytes()
    if pin(raw)!=PINS[source]:raise ValueError('entire qualified production controller '+source)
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
    rows=[derive('basis-production-build.py','build.py',[
        ("FIXTURE={'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}",
         "FIXTURE={'bytes':11553514,'sha256':'bfaa9c93aa329266fa5e6e13e3816650cbfd610949eb582ad84f99a821d38bf6'}"),
        ("PARENT={'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}",
         "PARENT={'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}"),
        ('3542','3582'),('owned-rmsprop-default-scalar','owned-rmsprop-parameter-f64'),
        ("proof['unchanged_parent_functions']==3528","proof['unchanged_parent_functions']==3535"),
        ("len(proof['added_functions'])==10","len(proof['added_functions'])==40")]),
        derive('basis-production-resource.py','resource_build.py',[
            ('3542','3582'),('owned-rmsprop-default-scalar','owned-rmsprop-parameter-f64')])]
    (HERE/'build-controller-derivations.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
    print(json.dumps([dict(path=r['target'],identity=r['derived'],whole_inverse=True) for r in rows]))
if __name__=='__main__':main()
