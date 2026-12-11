#!/usr/bin/env python3
"""Fresh original scoped800 admission with an explicit complete custody-reader identity."""
import hashlib,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ADAPTER="b575b0a5900bee46ec93f2edbb9add26400e7d9094860b942a9074130086065a"
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v2")
PARENT_PROFILE="f8db9027b1140f0d31a0275b6c5580ace0e61cbce0db516f9b87a0a96622f63c"
ROOT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch")
BUILD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/logsoftmax-private-nan1257-native-v2/full-native-build")
BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("explicit1257 runtime source/custody bridge: "+message)
def load(path,pin,name,bind):
 raw=bind(path,pin);need(sha(raw)==pin,"entire explicitly pinned module")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def verify_framework(bind):
 adapter=load(HERE/"custody_reader.py",ADAPTER,"logsoftmax1257_explicit_custody_source",bind)
 c,identity=adapter.framework(bind)
 parent=load(PARENT/"source_profile.py",PARENT_PROFILE,"logsoftmax1257_unchanged_scoped_source",bind)
 old,_,baseline=parent.verify_framework(bind)
 need(old["source_sha256"]==c["source_sha256"]and old["functions"]==c["functions"]==1257
  and old["build_sha256"]==c["build_sha256"]and old["native_sha256"]==c["native_sha256"]
  and old["whole_runtime_timeout_seconds"]==c["whole_runtime_timeout_seconds"]==1800
  and old["reference_timeout_seconds"]==c["reference_timeout_seconds"]==300,
  "same complete source build and original deadlines")
 return c,parent,baseline,identity
def admit(repository,directory,expected,inputs):
 c,parent,baseline,identity=verify_framework(inputs.bind)
 built,canonical,proof=parent.admit(repository,directory,expected,inputs)
 need(Path(repository)==ROOT and Path(directory).resolve(strict=True)==BUILD and expected==BUILD_SHA,
  "unchanged fixed source/build role")
 need(built["source_sha256"]==SOURCE and built["native_sha256"]==c["native_sha256"]
  and canonical==baseline["canonical800.hepta"]and parent.enc(proof)==baseline["source-proof.json"],
  "actual complete source re-executed without numerical acceptance transfer")
 adapter=load(HERE/"custody_reader.py",ADAPTER,"logsoftmax1257_explicit_custody_final_source_read",inputs.bind)
 c2,identity2=adapter.framework(inputs.bind,identity["runtime_source_contract_sha256"])
 need(c2==c and identity2==identity,"all explicit source and runner identities unchanged")
 inputs.runtime_custody_identity=identity
 return built,canonical,proof
