#!/usr/bin/env python3
"""Create exactly the new reference source and run its source-only preparer."""
from pathlib import Path,PurePosixPath
import hashlib,json,os,runpy,stat,sys,zlib
CFG=json.loads("{\"payload\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-masked-select160-complete-reference-payload-v1.json.zlib\",\"compressed\":{\"bytes\":170328,\"sha256\":\"f625677fdc856fccf9fc74277e46800c9b366a59b8c42439eca447f9b2b0f284\",\"git_blob_sha1\":\"9531e33702a8d8970ef0886d917c875e70626f85\"},\"decoded\":{\"bytes\":1227123,\"sha256\":\"531893f0bf3431f90fb2d19d9b1ef55d0213b77c479949a4b806dfa9e26c83d7\",\"git_blob_sha1\":\"b2285f8547a4afaff25ec1db4f71aa0a1bc0ec90\"},\"directory\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1\",\"files\":26,\"preparer\":{\"bytes\":22601,\"git_blob_sha1\":\"32c79485552ed3b561568744635b04faa1951329\",\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-masked-select160-fixed-reference-v1.py\",\"sha256\":\"7120a983927285044843d91d7ac27d9b4542555f678867388e50629d41bd4192\"},\"derivation\":{\"bytes\":40961,\"git_blob_sha1\":\"e66f400bcb70dfd9436031b169583fbdc68be610\",\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-masked-select160-fixed-reference-v1-derivation.json\",\"sha256\":\"3a3cb1d47c72e7d02607c35be4efdbdc92d54430ce3187f34d06d2f4b95346fa\"},\"ancestor_preparer\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-count-nonzero158-fixed-reference-v1.py\",\"bytes\":17498,\"sha256\":\"1db9ad0dede1ca3612fd9684cb1bce8c2f70965bbe8e86adf52a1fab512307bc\"},\"expected_contract\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/reference-contract.json\",\"bytes\":11844,\"sha256\":\"82036704ec47d12d99b1d86f7feb50d9e1bc8e3df183f615ff7ac65538f81b04\",\"git_blob_sha1\":\"8a7758954b5bdd0ae005b261c2f1086eda1e67d5\"}}")
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(p,pin):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular source")
 b=p.read_bytes();z=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable source")
 need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"whole source bytes "+str(p));return b
def checked_text(item):
 b=item["text"].encode();need(len(b)==item["bytes"]and sha(b)==item["sha256"],"complete embedded source")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==item["git_blob_sha1"],"complete source Git blob");return b
def create(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"whole created source readback")
encoded=stable(CFG["payload"],CFG["compressed"])
decoder=zlib.decompressobj();raw=decoder.decompress(encoded,CFG["decoded"]["bytes"]+1)+decoder.flush()
need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one complete zlib stream")
need(len(raw)==CFG["decoded"]["bytes"]and sha(raw)==CFG["decoded"]["sha256"],"complete payload restore")
data=json.loads(raw);need(data["new_directory"]==CFG["directory"]and len(data["files"])==CFG["files"],"exact new namespace")
names=[];files=[]
for item in data["files"]:
 name=item["name"];p=PurePosixPath(name)
 need(type(name)is str and not p.is_absolute()and p.as_posix()==name and all(part not in(".","..","")for part in p.parts),"safe exact source path")
 need(name not in names,"unique source path");names.append(name);b=checked_text(item)
 if name.endswith(".py"):compile(b,name,"exec",dont_inherit=True,optimize=0)
 files.append((name,b))
preparer=checked_text(data["source_preparer"]);derivation=checked_text(data["source_preparer_inverse"])
for item,key in((data["source_preparer"],"preparer"),(data["source_preparer_inverse"],"derivation")):
 need(all(item[k]==CFG[key][k]for k in("path","bytes","sha256","git_blob_sha1")),"exact controller destination and pin")
parent=stable(CFG["ancestor_preparer"]["path"],CFG["ancestor_preparer"]);proof=json.loads(derivation)
need(proof["original_sha256"]==sha(parent)and proof["derived_sha256"]==sha(preparer),"whole preparer lineage pins")
restored=preparer
for e in reversed(proof["edits"]):
 before=e["before"].encode();after=e["after"].encode();need(e["count"]==1 and restored.count(after)==1,"preparer inverse occurrence");restored=restored.replace(after,before,1)
need(restored==parent,"whole original source preparer inverse")
forward=parent
for e in proof["edits"]:
 before=e["before"].encode();after=e["after"].encode();need(e["count"]==1 and forward.count(before)==1,"preparer forward occurrence");forward=forward.replace(before,after,1)
need(forward==preparer,"whole new source preparer forward")
compile(preparer,CFG["preparer"]["path"],"exec",dont_inherit=True,optimize=0)
need("torch"not in sys.modules,"no Torch in installer")
Q=Path(CFG["directory"]);need(not Q.exists(),"new reference namespace must not exist")
for key in("preparer","derivation"):need(not Path(CFG[key]["path"]).exists(),"new controller path must not exist")
Q.mkdir(parents=True,exist_ok=False)
for name,b in files:create(Q/name,b)
create(CFG["preparer"]["path"],preparer);create(CFG["derivation"]["path"],derivation)
runpy.run_path(CFG["preparer"]["path"],run_name="__main__")
stable(CFG["expected_contract"]["path"],CFG["expected_contract"])
need("torch"not in sys.modules,"source-only execution never imports Torch")
