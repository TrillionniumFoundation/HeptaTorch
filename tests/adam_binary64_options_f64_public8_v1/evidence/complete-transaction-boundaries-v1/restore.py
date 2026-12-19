#!/usr/bin/env python3
"""Verify and restore a complete, content-addressed component evidence archive."""
import argparse,gzip,hashlib,json,os,shutil,stat,tarfile
from pathlib import Path,PurePosixPath

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 out=a.output.absolute();assert not out.exists();out.mkdir(parents=True);blobs=out/'.verified-blobs';blobs.mkdir();manifest=None;seen=set()
 with gzip.open(a.archive,'rb') as complete:
  while complete.read(1048576):pass
 with tarfile.open(a.archive,'r|gz') as tf:
  for member in tf:
   assert member.isfile() and not member.issym() and not member.islnk();raw=tf.extractfile(member).read();assert len(raw)==member.size
   if manifest is None:
    assert member.name=='manifest.json';manifest=json.loads(raw);(out/'archive-manifest.json').write_bytes(raw);continue
   parts=PurePosixPath(member.name).parts;assert len(parts)==2 and parts[0]=='blobs';digest=parts[1]
   assert len(digest)==64 and all(c in '0123456789abcdef' for c in digest) and digest not in seen
   assert hashlib.sha256(raw).hexdigest()==digest;seen.add(digest);(blobs/digest).write_bytes(raw)
 assert manifest is not None and seen=={f['sha256'] for f in manifest['files']}
 names=set()
 for row in manifest['files']:
  rel=PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts and str(rel)==row['path'] and row['path'] not in names
  names.add(row['path']);src=blobs/row['sha256'];assert src.stat().st_size==row['bytes'];dst=out.joinpath(*rel.parts);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);os.chmod(dst,row['mode'])
 assert len(names)==manifest['files_count'];shutil.rmtree(blobs)
 print(json.dumps(dict(status='PASS_ALL_ARCHIVE_BYTES_RESTORED',files=len(names),unique_blobs=len(seen)),sort_keys=True))
if __name__=='__main__':main()
