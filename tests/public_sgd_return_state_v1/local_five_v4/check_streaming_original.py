#!/usr/bin/env python3
"""Read-only exact original-byte validation of bounded structural recording."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import sys
import time

def pin(path):
    h=hashlib.sha256(); n=0
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b); n+=len(b)
    return dict(bytes=n,sha256=h.hexdigest())

def need(ok,message):
    if not ok: raise AssertionError(message)

def digest(chunks):
    h=hashlib.sha256();n=0
    for b in chunks:h.update(b);n+=len(b)
    return dict(bytes=n,sha256=h.hexdigest())

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=a.root.resolve(strict=True);o=a.output.absolute();o.mkdir(exist_ok=False)
    sys.path.insert(0,str(r/'repository/tests/public_sgd_owned_state_v1'));sys.path.insert(0,str(r))
    sources={name:pin(r/name)for name in ['stream_rows.py','stream_inputs.py','stream_capture.py']}
    wanted={'stream_rows.py':'2e2348ee045a60e57fe5f88be1a36fde0e612d84ceb95dd878241b946d6d083e',
            'stream_inputs.py':'c2f734bd07d9d4f7eb0b55cab2e40500f9ce87fcd3ad4ee1208e5cb30a1d0b95',
            'stream_capture.py':'7f32fdab117982808908063b4a2958769977b4db3445bc5c1eee0c1158edba30f'}
    # Pin supplied below is the actual entire stream_capture body.
    wanted['stream_capture.py']='7f32fdab117982808908063b4a2958769977b4db344bc5c1eee0c1158edba30f'
    need(all(sources[k]['sha256']==v for k,v in wanted.items()),'three frozen complete bodies')
    from stream_rows import DiskRows,encoded
    from stream_inputs import observations,StreamInputs
    actual=r/'restored-original-actual/case-1/observations.json'
    original=pin(actual);start=time.monotonic()
    inputs=StreamInputs([actual]);value=inputs.json(actual,original)
    lazy=digest(encoded(value));need(lazy==original,'all original observations bytes reproduced from lazy input')
    disk=DiskRows(o/'whole-structural.zrows')
    for row in value['structural']:disk.append(row)
    disk.finish()
    need(disk==value['structural'],'every complete structural object equal in original order')
    substitute=dict(value,structural=disk)
    streamed=digest(encoded(substitute));need(streamed==original,'all original observations bytes reproduced from disk rows')
    need(inputs.recheck()==[],'complete original input identity and bytes unchanged')
    need({k:pin(r/k)for k in sources}==sources,'exact complete source bodies unchanged')
    report=dict(schema='heptatorch.public-state-migration.bounded-record-validation.v1',
       status='PASS_ALL_ORIGINAL_OBSERVATION_BYTES',original=original,lazy=lazy,disk=streamed,
       complete_structural_rows=len(disk),original_frames=len(value['frames']),original_whole_Owner=len(value['owners']),
       compressed_journal=pin(disk.path),sources=sources,elapsed_seconds=time.monotonic()-start,
       max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
       native_executed=False,Torch_executed=False,all_predicates_unchanged=True)
    with (o/'report.json').open('x')as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
