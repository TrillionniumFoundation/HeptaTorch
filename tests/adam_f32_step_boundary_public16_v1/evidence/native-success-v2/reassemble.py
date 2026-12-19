#!/usr/bin/env python3
"""Reassemble exactly pinned original bytes from bounded Git transport pieces."""
import argparse,base64,hashlib,json
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--index',type=Path,default=HERE/'transport-index.json');p.add_argument('--output',type=Path);p.add_argument('--report',type=Path,required=True);a=p.parse_args();index=json.loads(a.index.read_bytes());parts=[];offset=0
 for row in index['parts']:
  path=PurePosixPath(row['path']);assert not path.is_absolute()and '..'not in path.parts
  encoded=a.index.parent.joinpath(*path.parts).read_bytes();assert pin(encoded)=={k:row[k]for k in('bytes','sha256')}
  b=base64.b64decode(encoded.strip(),validate=True);assert len(b)==row['decoded_bytes']and hashlib.sha256(b).hexdigest()==row['decoded_sha256']and row['offset']==offset;parts.append(b);offset+=len(b)
 raw=b''.join(parts);expected={k:index['archive'][k]for k in('bytes','sha256')};assert pin(raw)==expected
 output=a.output or a.index.parent/index['archive']['path'];assert output.name==Path(index['archive']['path']).name
 if output.exists():assert output.is_file()and not output.is_symlink()and pin(output.read_bytes())==expected
 else:
  output.parent.mkdir(parents=True,exist_ok=True)
  with output.open('xb')as f:f.write(raw)
  assert pin(output.read_bytes())==expected
 report=dict(status='PASS_ALL_TRANSPORT_AND_WHOLE_ARCHIVE_BYTES',parts=len(parts),archive=expected,original_archive_recreated_without_resampling=True)
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
