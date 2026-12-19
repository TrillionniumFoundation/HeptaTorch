#!/usr/bin/env python3
"""Independently verify the complete audit-tail inverse and narrowed acceptance."""
import argparse,hashlib,itertools,json
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 b=(a.source/'before.hepta').read_bytes();n=(a.source/'after.hepta').read_bytes();j=json.loads((a.source/'inverse.json').read_bytes());e=j['edit']
 assert pin(b)==j['basis'] and pin(n)==j['derived']
 old=b.decode();new=n.decode()
 assert e['occurrences']==1 and old.count(e['before'])==new.count(e['after'])==1
 assert old.replace(e['before'],e['after'])==new and new.replace(e['after'],e['before'])==old
 prefix,suffix=old.split(e['before']);assert new==prefix+e['after']+suffix
 rows=[]
 for earlier,view,requires,legacy in itertools.product((0,1),(0,1,2),(0,1,2),(0,1,2)):
  before=bool(earlier and legacy==1);after=bool(earlier and ((view==1 and requires==1)or legacy==1))
  assert not before or after
  assert not(after and not before)or(earlier and view==1 and requires==1)
  rows.append(dict(earlier_ok=earlier,full_view_result=view,requires=requires,legacy_result=legacy,before=before,after=after))
 result=dict(schema='scan3924-audit-tail-independent-v1',status='PASS_SOURCE_ONLY',basis=pin(b),derived=pin(n),whole_forward_and_inverse=True,original_prefix_bytes=len(prefix.encode()),original_suffix_bytes=len(suffix.encode()),guard_rows=rows,native_executed=False,qualification_granted=False)
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with a.output.open('xb')as f:f.write(raw)
 print(json.dumps(dict(status=result['status'],guard_rows=len(rows),report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
