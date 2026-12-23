#!/usr/bin/env python3
"""Restore the complete recorded public FE99 qualification and full original report."""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,io,json,tarfile
HERE=Path(__file__).resolve().parent
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
 if not ok:raise ValueError("FE99 qualification restore: "+message)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--inputs-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=(HERE/"GIT_INPUTS.json").read_bytes();need(ident(raw)["sha256"]==a.inputs_sha256,"complete caller-pinned Git manifest");lock=json.loads(raw)
 def checked(name):
  relative=PurePosixPath(name);need(name and not relative.is_absolute() and ".." not in relative.parts and str(relative)==name,"canonical input path")
  path=HERE/name;need(path.is_file() and not path.is_symlink(),"regular complete input");value=path.read_bytes();need(ident(value)==lock["files"][name],"complete Git input "+name);return value
 checked("restore_qualification.py")
 evidence=json.loads(checked("QUALIFICATION_MEMBERS.json"))
 archive=b"".join(base64.b64decode(checked(name),validate=True)for name in evidence["parts"])
 need(ident(archive)==evidence["archive"],"complete qualification archive")
 destination=a.output.absolute();need(not destination.exists() and not destination.is_symlink(),"fresh output")
 files={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz")as tar:
  for m in tar.getmembers():
   name=m.name;r=PurePosixPath(name)
   need(m.isfile() and not r.is_absolute() and ".." not in r.parts and str(r)==name and name not in files,"complete regular member")
   value=tar.extractfile(m).read();need(ident(value)==evidence["files"][name],"full qualification member "+name);files[name]=value
 need(set(files)==set(evidence["files"]),"complete qualification member inventory")
 report=gzip.decompress(files["original_gate/report.json.gz"]);need(ident(report)==evidence["full_report"],"full100MB source report decompression")
 destination.mkdir(parents=True,exist_ok=False)
 for name,value in files.items():
  path=destination/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(value)
 (destination/"original_gate/report.json").write_bytes(report)
 for name,value in files.items():need((destination/name).read_bytes()==value,"whole restored qualification readback")
 need((destination/"original_gate/report.json").read_bytes()==report,"whole decompressed report readback")
 value=dict(status="PASS_RESTORE_COMPLETE_RECORDED_FE99_QUALIFICATION",files=len(files),all_members_full_readback=True,full_report=ident(report),native_executed=False,numerical_qualification_transferred=False)
 (destination/"RESTORE_QUALIFICATION.json").write_text(json.dumps(value,indent=2,sort_keys=True)+"\n");print(json.dumps(value))
if __name__=="__main__":main()
