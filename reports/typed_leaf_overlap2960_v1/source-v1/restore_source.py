#!/usr/bin/env python3
"""Restore the complete frozen HIA source; no runtime or build execution."""
import argparse,hashlib,json,lzma,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 manifest=json.loads((HERE/'aggregate-archive.json').read_bytes());pieces=[];position=0
 for i,row in enumerate(manifest['parts']):
  assert row['path']=='aggregate.hepta.xz.%03d'%i and row['offset']==position
  raw=(HERE/row['path']).read_bytes();assert pin(raw)=={k:row[k]for k in('bytes','sha256')};pieces.append(raw);position+=len(raw)
 compressed=b''.join(pieces);assert pin(compressed)==manifest['compressed']
 decoder=lzma.LZMADecompressor();source=decoder.decompress(compressed)
 assert decoder.eof and decoder.unused_data==b''and pin(source)==manifest['source']
 assert pin(source)==dict(bytes=9798409,sha256='2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6')and len(re.findall(rb'^fn ',source,re.M))==2960
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'aggregate.hepta').write_bytes(source)
 assert (a.output/'aggregate.hepta').read_bytes()==source
 report=dict(status='PASS_COMPLETE_FROZEN2960_SOURCE_RESTORE_ONLY',source=pin(source),compressed=pin(compressed),parts=len(pieces),functions=2960,complete_xz_eof=True,native_executed=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
