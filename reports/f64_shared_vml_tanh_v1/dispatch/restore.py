#!/usr/bin/env python3
"""Restore all 47 original VML dispatch diagnostics; does not execute them."""
from pathlib import Path, PurePosixPath
import argparse,base64,hashlib,io,json,zipfile
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent
 manifest=json.loads((root/"manifest.json").read_bytes())
 raw=base64.b64decode((root/"complete-diagnostics.zip.base64").read_bytes(),validate=False)
 assert len(raw)==manifest["archive"]["bytes"] and sha(raw)==manifest["archive"]["sha256"]
 a.output.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  names=z.namelist();assert len(names)==len(set(names))==47 and set(names)==set(manifest["files"])
  for name in names:
   path=PurePosixPath(name);assert not path.is_absolute() and ".." not in path.parts
   data=z.read(name);expected=manifest["files"][name]
   assert len(data)==expected["bytes"] and sha(data)==expected["sha256"]
   target=a.output/Path(*path.parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  for name,expected in manifest["files"].items():
   data=(a.output/name).read_bytes();assert len(data)==expected["bytes"] and sha(data)==expected["sha256"]
 print(json.dumps({"status":"PASS_ALL_47_ORIGINAL_DIAGNOSTICS_RESTORED","files":47,"original_bytes":sum(x["bytes"] for x in manifest["files"].values()),"diagnostics_executed":False,"native_math_qualification":False}))
if __name__=="__main__": main()
