#!/usr/bin/env python3
"""Restore every available member; preserve the separately listed history gaps."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,lzma,tarfile
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
def check(b,r):assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
index=json.loads((ROOT/'archive-index.json').read_text());archive=a.output/'available-originals.tar.xz';h=hashlib.sha256();size=0
with archive.open('wb')as f:
 for row in index['parts']:
  b=(ROOT/row['path']).read_bytes();check(b,row['encoded']);raw=base64.b64decode(b,validate=True);check(raw,row['decoded']);f.write(raw);h.update(raw);size+=len(raw)
assert {'bytes':size,'sha256':h.hexdigest()}==index['container']
z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);decoded=0
with archive.open('rb')as f:
 for b in iter(lambda:f.read(65536),b''):
  assert not z.eof;decoded+=len(z.decompress(b));assert not z.unused_data
assert z.eof and z.check==lzma.CHECK_CRC64
expected={x['path']:x for x in index['members']};assert len(expected)==index['member_count'];seen=set();dest=a.output/'restored'
with tarfile.open(archive,'r|xz')as t:
 for m in t:
  assert m.isfile() and m.name in expected and m.name not in seen
  name=PurePosixPath(m.name);assert not name.is_absolute() and '..'not in name.parts
  b=t.extractfile(m).read();row=expected[m.name];check(b,row);assert m.mode==row['mode'];q=dest/m.name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(m.mode);seen.add(m.name)
assert seen==set(expected)
ledger=json.loads((dest/'recovery/exact-member-recovery.json').read_text());assert ledger['present_members']==213 and len(ledger['missing_members'])==18
r=dict(status='PASS_ALL_AVAILABLE_MEMBERS_EXACT',members=len(seen),logical_bytes=sum(x['bytes']for x in expected.values()),container=index['container'],xz_crc64_single_eof=True,decoded_tar_bytes=decoded,original_history_complete=False,history_missing_members=18,native_executed=False,source33_admitted=False)
(a.output/'verification-report.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True))
