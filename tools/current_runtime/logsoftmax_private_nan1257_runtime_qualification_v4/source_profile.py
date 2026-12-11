#!/usr/bin/env python3
"""Fresh unchanged complete800 reconstruction plus explicit suffix fixture identity."""
import hashlib,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v3")
PARENT_PROFILE="4d8b069fcbb3a27dd14201e6fc6011ec08aedb4c2cdc8115291ba3bb71a564ba"
ADAPTER="90faf5230da5feb75d51e97ad979090142619a6a2d56ae3d635cf4f6b9e1c358"
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(path,pin,name,bind):
 raw=bind(path,pin)
 if sha(raw)!=pin:raise ValueError("whole explicit fixture source")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def admit(repository,directory,expected,inputs):
 adapter=load(HERE/"fixture_adapter.py",ADAPTER,"explicit1257_fixture_source",inputs.bind)
 c,identity,fixture,_,_=adapter.framework(inputs.bind)
 parent=load(PARENT/"source_profile.py",PARENT_PROFILE,"unchanged1257_full_scoped_source_profile",inputs.bind)
 built,canonical,proof=parent.admit(repository,directory,expected,inputs)
 adapter.need(built["source_sha256"]==c["source_sha256"]and built["native_sha256"]==c["native_sha256"]
  and proof["whole_actual_to_original800_source_chain_verified"]is True
  and proof["native_qualification_transferred"]is False,"unchanged actual full source result")
 c2,identity2,fixture2,_,_=adapter.framework(inputs.bind,identity["runtime_source_contract_sha256"])
 adapter.need((c,identity,fixture)==(c2,identity2,fixture2),"all complete new source identities unchanged")
 inputs.runtime_custody_identity=identity;inputs.runtime_fixture_identity=fixture
 return built,canonical,proof
