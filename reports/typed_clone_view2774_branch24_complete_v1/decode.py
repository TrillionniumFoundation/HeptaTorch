#!/usr/bin/env python3
"""Decode the fixed complete branch24 archive from the seven Git ASCII payloads."""
import argparse,base64,hashlib,json
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
p=argparse.ArgumentParser();p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
raw=(a.packet/'manifest.json').read_bytes()
need(len(raw)==3342 and hashlib.sha256(raw).hexdigest()=='e9a0cdf5a1a6e9c5e7f27a9fe0c68f4d8486457710268647cac89c6a5e82deda','whole fixed packet manifest')
m=json.loads(raw);need(len(m['parts'])==7,'full seven parts')
n=0;h=hashlib.sha256()
with a.output.open('xb') as out:
 for i,row in enumerate(m['parts']):
  need(row['path']=='complete.part%03d.b64'%i and row['raw_offset']==n,'exact original part order and offsets')
  text=(a.packet/row['path']).read_bytes()
  need(len(text)==row['bytes'] and hashlib.sha256(text).hexdigest()==row['sha256'] and text.endswith(b'\n') and text.count(b'\n')==1,'whole exact ASCII part')
  data=base64.b64decode(text[:-1],validate=True)
  need(len(data)==row['raw_bytes'] and base64.b64encode(data)+b'\n'==text,'canonical whole raw part')
  out.write(data);h.update(data);n+=len(data)
need(dict(bytes=n,sha256=h.hexdigest())==m['archive'],'whole complete original archive')
print(json.dumps(dict(status='PASS_COMPLETE_BRANCH24_ARCHIVE_DECODE',bytes=n,sha256=h.hexdigest()),sort_keys=True))
