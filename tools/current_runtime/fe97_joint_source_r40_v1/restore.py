#!/usr/bin/env python3
"""Restore every byte of the frozen joint-v6 FE99 source package."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,tarfile
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(b):return dict(bytes=len(b),sha256=sha(b))
def need(ok,message):
 if not ok:raise ValueError("FE99 public restore: "+message)
def safe(name):
 p=PurePosixPath(name)
 need(isinstance(name,str)and name and not p.is_absolute()and".."not in p.parts and str(p)==name,
  "closed canonical relative path")
 return p
def checked(root,name,pin):
 safe(name);p=root/name;need(p.is_file()and not p.is_symlink(),"regular whole input "+name)
 raw=p.read_bytes();need(ident(raw)==pin,"complete input "+name);return raw
def verified(root,expected):
 root=Path(root).resolve();raw=(root/"PUBLIC_INPUTS.json").read_bytes()
 need(sha(raw)==expected,"whole caller-pinned public manifest")
 lock=json.loads(raw);need(lock["schema"]=="heptatorch.fe99-public-source-inputs.v1","public schema")
 blobs={n:checked(root,n,p)for n,p in lock["files"].items()}
 need(len(blobs)==lock["file_count"],"complete public file inventory")
 return lock,blobs
def restore(destination,expected,root=HERE):
 lock,blobs=verified(root,expected);destination=Path(destination).absolute()
 need(not destination.exists()and not destination.is_symlink(),"fresh restore directory")
 manifest=json.loads(blobs["MEMBERS.json"]);members=manifest["files"]
 need(manifest["file_count"]==len(members)==206 and manifest["total_bytes"]==25438104,
  "every complete archived member")
 parts=lock["archive"]["parts"]
 need(parts==[f"archive/part-{i:04}.b64"for i in range(len(parts))],"ordered closed archive parts")
 archive=b"".join(base64.b64decode(blobs[n],validate=True)for n in parts)
 need(ident(archive)==dict(bytes=7860710,sha256="03921e4ae14dfcd859840a01d45a6092f5ef823765fe1520e6b1e2ed45352c1f")
  and ident(archive)==lock["archive"]["identity"],"entire original7.86MB archive")
 extracted={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz")as tar:
  allmembers=tar.getmembers();need(len(allmembers)==len(members),"every archive entry")
  for m in allmembers:
   safe(m.name);need(m.isfile()and m.name in members and m.name not in extracted,"regular unique archived source")
   raw=tar.extractfile(m).read();need(ident(raw)==members[m.name],"whole archived member "+m.name);extracted[m.name]=raw
 need(set(extracted)==set(members),"no omitted or extra archived files")
 inner=json.loads(extracted["INPUTS.json"])
 need(ident(extracted["INPUTS.json"])==dict(bytes=36716,sha256="cf08e0a5dce476b5caed94ebba5f860c55ed22b6ac5dac477dedafffcf33a90f"),
  "entire original handoff manifest")
 need(set(inner["files"])==set(extracted)-{"INPUTS.json"},"all205 original input paths")
 for n,pin in inner["files"].items():need(ident(extracted[n])==pin,"all original full input pins")
 old=json.loads(blobs["ORIGINAL171.json"])
 need(old["file_count"]==len(old["files"])==171,"all171 unchanged original component files")
 for n,pin in old["files"].items():need(ident(extracted["component/"+n])==pin,"whole original component retained "+n)
 overlay=json.loads(extracted["OVERLAY.json"])
 need(sorted(old["files"])==sorted(overlay["unchanged_files"])and overlay["changed_existing_files"]==["current_fe_domains.py"]
  and len(overlay["added_files"])==14,"whole original component delta")
 destination.mkdir(parents=True,exist_ok=False)
 for name,raw in extracted.items():
  p=destination/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 for name,pin in members.items():checked(destination,name,pin)
 verified(root,expected)
 return dict(status="PASS_COMPLETE_FE99_PUBLIC_RESTORE",destination=str(destination),archive=ident(archive),
  files=206,bytes=25438104,all_members_full_readback=True,unchanged_original_component_files=171,
  changed_existing_component_files=["current_fe_domains.py"],added_component_files=14,
  native_executed=False,numerical_qualification_transferred=False)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--inputs-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__,"assertions enabled");print(json.dumps(restore(a.output,a.inputs_sha256),sort_keys=True))
if __name__=="__main__":main()
