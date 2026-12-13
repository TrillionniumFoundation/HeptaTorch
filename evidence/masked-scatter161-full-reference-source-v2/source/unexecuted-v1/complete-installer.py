#!/usr/bin/env python3
"""Create exactly the new reference source and run its source-only preparer."""
from pathlib import Path,PurePosixPath
import hashlib,json,os,runpy,stat,sys,zlib
CFG=json.loads("{\"payload\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-complete-reference-payload-v1.json.zlib\",\"compressed\":{\"bytes\":194028,\"git_blob_sha1\":\"013fa25aeedf3d2f11ffc770d5d96c6ea67aaced\",\"sha256\":\"e83449ee113d998f728ec210073a7168728a7aabfba08b27c9453564287c0210\"},\"decoded\":{\"bytes\":1345713,\"sha256\":\"ea0b922f9f5c7d34649b918522b5b4fcf8e01337c95df4e67a716c1a22241a95\",\"git_blob_sha1\":\"5aa89a25a91da0591780dc5c939e4be6b248af0b\"},\"directory\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_scatter_reference_v1\",\"files\":33,\"preparer\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-masked-scatter161-fixed-reference-v1.py\",\"bytes\":40588,\"sha256\":\"e7dcdc1be9b3b4d5fbdf9ab2b2dfd8fe5f74667885c41e8c977593e965e13b63\",\"git_blob_sha1\":\"1ad20211b765aafbfd49472f4a211656491255da\"},\"derivation\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-masked-scatter161-fixed-reference-v1-derivation.json\",\"bytes\":55149,\"sha256\":\"fe59f8525a57e895acdf1d6c7b4a46f0c4b6372d449a493993b92b673d9ad91e\",\"git_blob_sha1\":\"8f7826119c102e975a4a2f2e231243e3b63809d6\"},\"ancestor_preparer\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-masked-select160-fixed-reference-v1.py\",\"bytes\":22601,\"sha256\":\"7120a983927285044843d91d7ac27d9b4542555f678867388e50629d41bd4192\"},\"expected_contract\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_scatter_reference_v1/reference-contract.json\",\"bytes\":10421,\"sha256\":\"2413cdcf3235995ecd86f0a998ba995245fa732b0aa7efe6a56ed529ec4a4f21\",\"git_blob_sha1\":\"d6d926ece747fb4b199f943790e17750b18449f8\"}}")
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
