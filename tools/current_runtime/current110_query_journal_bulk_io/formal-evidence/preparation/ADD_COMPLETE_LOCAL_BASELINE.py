#!/usr/bin/env python3
"""Materialize only exact canonical110 plus its pinned stack inspector for local checks."""
import hashlib,json
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-bulk-formal-v3')
WORK=Path('/tmp/heptatorch-owner-bulk-formal-v3')
CANONICAL=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    p=json.loads((ROOT/'original/profile.txt').read_bytes());out=WORK/'baseline';assert not out.exists();out.mkdir();rows=[]
    for name,row in p['files'].items():
        b=(CANONICAL/name).read_bytes();assert pin(b)==row;d=out/name;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b);assert d.read_bytes()==b;rows.append({'path':name,**pin(b)})
    b=(ROOT/'inputs/inspect_stack.py').read_bytes();row=p['stack_inspector'];assert pin(b)=={k:row[k]for k in ('bytes','sha256')};d=out/row['path'];d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b);assert d.read_bytes()==b
    target=ROOT/'PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py';old=target.read_bytes();a=("baseline=Path("+repr(str(CANONICAL))+")").encode();b=b"baseline=WORK/'baseline'";assert old.count(a)==1;o=old.index(a);new=old[:o]+b+old[o+len(a):];assert new[:o]+a+new[o+len(b):]==old
    (ROOT/'PREPARE_FORMAL_LOCAL_BASELINE.before.py').write_bytes(old)
    doc=json.loads((ROOT/'COMPLETE_PREPARATION_INVERSES.json').read_bytes());r=doc['factory'];assert r['after']['whole_utf8'].encode()==old
    r['steps'].append({'before':pin(old),'after':pin(new),'offset':o,'before_utf8':a.decode(),'after_utf8':b.decode()});r['after']=dict(pin(new),whole_utf8=new.decode())
    value=new
    for s in reversed(r['steps']):
        off=s['offset'];b=s['after_utf8'].encode();a=s['before_utf8'].encode();assert pin(value)==s['after']and value[off:off+len(b)]==b;value=value[:off]+a+value[off+len(b):];assert pin(value)==s['before']
    assert value==r['before']['whole_utf8'].encode()
    (ROOT/'COMPLETE_PREPARATION_INVERSES.before-baseline.json').write_bytes((ROOT/'COMPLETE_PREPARATION_INVERSES.json').read_bytes())
    target.write_bytes(new);(ROOT/'COMPLETE_PREPARATION_INVERSES.json').write_bytes(enc(doc))
    result={'schema':'heptatorch.owner-bulk-formal.complete-local-baseline.v1','status':'PASS_COMPLETE111_INPUT_RESTORATION_ONLY','source110':rows,'stack_inspector':row,'all_final_reads':all(pin((out/n).read_bytes())==r for n,r in p['files'].items()),'source_not_mutated':True,'native_or_original3043_qualification':None}
    (ROOT/'LOCAL_BASELINE_REPORT.json').write_bytes(enc(result));print(json.dumps({'status':result['status'],'source110':len(rows),'factory':pin(new)},sort_keys=True))
if __name__=='__main__':main()
