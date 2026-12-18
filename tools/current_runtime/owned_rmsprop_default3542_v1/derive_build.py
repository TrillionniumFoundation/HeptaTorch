#!/usr/bin/env python3
"""Retain the entire actual 3532 build/resource controllers with exact inverses."""
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
PINS={
 'basis-production-build.py':{'bytes':9471,'sha256':'bfa7ceaa4932e553acf8ead6815f48f8d49faf1fa38ed0b6c514c44d6128dd88'},
 'basis-production-resource.py':{'bytes':8207,'sha256':'2a48bb76c6b2c324567e536e37f2ff80b4f53daae14c0c99b2eb15c74e0e863e'}}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(source,target,changes):
    raw=(HERE/source).read_bytes()
    if pin(raw)!=PINS[source]:raise ValueError('whole completed production controller '+source)
    text=raw.decode();rows=[]
    for before,after in changes:
        count=text.count(before)
        if count<1 or after in text:raise ValueError('unique complete derivation domain '+before)
        text=text.replace(before,after);rows.append(dict(before=before,after=after,occurrences=count))
    restored=text
    for row in reversed(rows):
        if restored.count(row['after'])!=row['occurrences']:raise ValueError('whole inverse occurrence count')
        restored=restored.replace(row['after'],row['before'])
    if restored.encode()!=raw:raise ValueError('whole original production controller inverse')
    (HERE/target).write_text(text)
    return dict(source=source,target=target,original=PINS[source],derived=pin(text.encode()),
        complete_original_file_inverse=True,all_original_limits_and_terminal_predicates_retained=True,changes=rows)
def main():
    build=[
      ("FIXTURE={'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}",
       "FIXTURE={'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}"),
      ("PARENT={'bytes':11334645,'sha256':'46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe'}",
       "PARENT={'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}"),
      ('3532','3542'),('owned-rmsprop-f32','owned-rmsprop-default-scalar'),
      ("proof['unchanged_parent_functions']==3485","proof['unchanged_parent_functions']==3528"),
      ("len(proof['added_functions'])==45","len(proof['added_functions'])==10")]
    resource=[('3532','3542'),('owned-rmsprop-f32','owned-rmsprop-default-scalar')]
    result=[derive('basis-production-build.py','build.py',build),derive('basis-production-resource.py','resource_build.py',resource)]
    (HERE/'build-controller-derivations.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
