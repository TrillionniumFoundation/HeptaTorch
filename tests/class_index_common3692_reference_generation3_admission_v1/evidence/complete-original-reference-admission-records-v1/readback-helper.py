#!/usr/bin/env python3
"""Recover and validate every original72c5 record without executing any producer."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 here=Path(__file__).resolve().parent;s=json.loads((here/'reassembly.json').read_bytes())
 parts=[]
 for name,want in s['parts'].items():
  b=(here/name).read_bytes();need(pin(b)=={k:want[k] for k in ('bytes','sha256')},'whole published transport part')
  need(b.endswith(b'\n') and b.count(b'\n')==1,'one exact base64 part');parts.append(b[:-1])
 g=base64.b64decode(b''.join(parts),validate=True);need(pin(g)==s['compressed'],'whole original gzip')
 z=zlib.decompressobj(31);raw=z.decompress(g);raw+=z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==s['plain'],'one complete gzip CRC32/ISIZE/EOF and full SHA')
 c=json.loads(raw);need(len(c['files'])==s['files'] and len(c['contents_base64'])==s['contents'],'entire original population')
 out=a.output.absolute();need(not out.exists(),'fresh restored-copy output');out.mkdir(parents=True)
 (out/'complete-originals.json.gz').write_bytes(g);(out/'complete-originals.json').write_bytes(raw)
 content={h:base64.b64decode(v,validate=True) for h,v in c['contents_base64'].items()}
 need(all(hashlib.sha256(b).hexdigest()==h for h,b in content.items()),'every original content digest')
 for name,row in c['files'].items():
  rel=Path(name);need(rel.is_absolute() and '..' not in rel.parts,'ordinary absolute source path')
  b=content[row['content_sha256']];need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'entire original file')
  need(row['physical']['st_nlink']==1 and row['physical']['st_size']==len(b) and stat.S_IMODE(row['physical']['st_mode'])==row['mode'],'original exact physical metadata retained')
  target=out/'files'/name.lstrip('/');target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(b)
  target.chmod(row['mode']);need(target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==row['mode'],'whole restored bytes and mode')
 print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_REFERENCE_ADMISSION_RECORDS',files=len(c['files']),original_physical_identifiers_preserved_in_raw_archive=True,restored_copies_do_not_claim_original_inodes=True,old_current_custody_restored=False,original_fourteen_field_qualification=False),sort_keys=True))
if __name__=='__main__':main()
