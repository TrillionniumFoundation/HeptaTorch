#!/usr/bin/env python3
"""Derive the exact215 runtime-input manifest from the complete209 parent and seven whole Git files."""
import argparse,base64,hashlib,json
from pathlib import Path
PARENT=(80560,"45f49dbcb3731be1bb8c432268694e634b00cf34e65780932cc07413d6b9ec4f")
PROFILE="tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py"
PAIR="tools/current_runtime/portable_f64_factory3485_noalias_pair_v2"
PROFILE_REF="a09bba87b7356dea6bbbda0c9048ad70c465fe36"
PAIR_REF="f7472b0173545bbf411371a722de9e89475b5e7c"
PAIR_NAMES={"basis-binding.py","basis-custody.py","inputs.json","isolation.py","read_pair.py","reader-inverse.json"}
def need(ok,message):
 if not ok:raise ValueError("explicit complete component update: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in("parent","replacements","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();parent_raw=a.parent.read_bytes();replacement_raw=a.replacements.read_bytes()
 need((len(parent_raw),sha(parent_raw))==PARENT,"whole original209 manifest")
 parent=json.loads(parent_raw);envelope=json.loads(replacement_raw)
 rows={r["path"]:r for r in parent["files"]};before=dict(rows)
 need(len(rows)==parent["files_count"]==209 and sum(r["bytes"]for r in rows.values())==parent["files_bytes"]==6170795,
  "complete original population")
 incoming=envelope["files"];names={PROFILE}|{PAIR+"/"+name for name in PAIR_NAMES}
 need(envelope["schema"]=="heptatorch.noalias-acceptance.integration-replacement-bytes.v1"
  and len(incoming)==7 and {r["path"]for r in incoming}==names,"exact one profile and six reader files")
 for row in incoming:
  raw=base64.b64decode(row["base64"],validate=True);name=row["path"]
  need((len(raw),sha(raw),git(raw),row["mode"])==(row["bytes"],row["sha256"],row["git_blob_sha1"],0o644)
   and row["source_path"]==name and row["source_commit"]==(PROFILE_REF if name==PROFILE else PAIR_REF),
   "every entire fixed original Git replacement")
  if name==PROFILE:
   need((len(raw),sha(raw))==(31627,"8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607"),
    "final explicit isolated profile")
  if name==PAIR+"/inputs.json":need(sha(raw)=="11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc","complete final reader lock")
  rows[name]={k:row[k]for k in("path","bytes","sha256","git_blob_sha1","mode","source_commit")}
 need(set(before)<=set(rows)and [n for n in before if before[n]!=rows[n]]==[PROFILE],"all208 other original records unchanged")
 value=dict(parent,files=[rows[n]for n in sorted(rows)],files_count=len(rows),files_bytes=sum(r["bytes"]for r in rows.values()))
 value["component_update"]=dict(parent_manifest_sha256=PARENT[1],original_records_unchanged=208,replaced_paths=[PROFILE],
  added_paths=sorted(names-{PROFILE}),actual_cold_receipts_added=False)
 for package in value["packages"]:
  if package["path"]==PROFILE.rsplit("/",1)[0]:
   package["runtime_file_overrides"]=[dict(path=PROFILE,source_commit=PROFILE_REF)]
 value["packages"].append(dict(path=PAIR,files=6,source_commit=PAIR_REF))
 need(value["files_count"]==215 and value["files_bytes"]==6290082,"complete runtime subset215")
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with a.output.open("xb")as stream:stream.write(raw)
 a.output.chmod(0o644)
 need(a.output.read_bytes()==raw and a.parent.read_bytes()==parent_raw and a.replacements.read_bytes()==replacement_raw,"entire input and output bytes unchanged")
 print(json.dumps(dict(files=215,bytes=6290082,manifest_bytes=len(raw),manifest_sha256=sha(raw),manifest_git_blob_sha1=git(raw),
  actual_deployment_performed=False,profile_admission_executed=False),sort_keys=True))
if __name__=="__main__":main()
