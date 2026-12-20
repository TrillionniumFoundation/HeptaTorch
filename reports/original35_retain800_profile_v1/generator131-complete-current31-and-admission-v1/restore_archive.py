import base64,hashlib,json,sys
from pathlib import Path,PurePosixPath
from verify_archive import verify

def main():
 if len(sys.argv)!=2:raise SystemExit('usage: python restore_archive.py OUTPUT_DIRECTORY')
 here=Path(__file__).resolve().parent;out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
 index=json.loads((here/'archive-parts.json').read_bytes());target=out/'complete-current31-and-admission.tar.xz';h=hashlib.sha256();offset=0
 with target.open('xb') as f:
  for row in index['parts']:
   relative=PurePosixPath(row['path']);assert not relative.is_absolute() and '..' not in relative.parts
   text=(here/row['path']).read_bytes();assert len(text)==row['text_bytes'] and hashlib.sha256(text).hexdigest()==row['text_sha256']
   raw=base64.b64decode(text,validate=True);assert row['offset']==offset and len(raw)==row['raw_bytes'] and hashlib.sha256(raw).hexdigest()==row['raw_sha256']
   f.write(raw);h.update(raw);offset+=len(raw)
 assert offset==index['archive']['bytes'] and h.hexdigest()==index['archive']['sha256']
 result=verify(target,here/'original-manifest.json');report=out/'independent-complete-readback.json';report.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
