#!/usr/bin/env python3
"""Restore all bytes of the f11 HIA source from fixed gzip/base64 parts."""
import argparse,base64,gzip,hashlib,json,os,re
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())
def need(v,m):
    if not v:raise AssertionError(m)
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--packet-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
packet_raw=(a.package/'aggregate-packet.json').read_bytes();need(hashlib.sha256(packet_raw).hexdigest()==a.packet_sha256,'entire caller-fixed source packet');packet=json.loads(packet_raw)
need(packet['schema']=='heptatorch.complete-HIA-source-gzip-parts.v1','explicit source-only packet')
need({x.name for x in (a.package/'aggregate-parts').iterdir()}=={Path(r['path']).name for r in packet['parts']},'all and only source parts')
chunks=[]
for row in packet['parts']:
    path=a.package/row['path'];need(not path.is_symlink() and path.is_file(),'ordinary source part')
    raw=path.read_bytes();need(pin(raw)==row['encoded'],'whole encoded part')
    need(raw.endswith(b'\n') and b'\n' not in raw[:-1],'one terminal newline')
    block=base64.b64decode(raw[:-1],validate=True);need(pin(block)==row['raw'],'whole decoded part');chunks.append(block)
z=b''.join(chunks);need(pin(z)==packet['gzip'],'entire compressed source')
raw=gzip.decompress(z);need(pin(raw)==packet['source'],'all original HIA source bytes')
need(len(re.findall(rb'^fn ',raw,re.M))==packet['functions']==2774,'complete source function count')
with a.output.open('xb') as f:f.write(raw)
os.chmod(a.output,packet['mode'])
need(a.output.read_bytes()==raw,'whole restored source readback')
print(json.dumps(dict(status='PASS_COMPLETE_HIA_SOURCE_RESTORE_ONLY',source=pin(raw),mode=packet['mode'],numerical_qualification_reexecuted=False),sort_keys=True))
