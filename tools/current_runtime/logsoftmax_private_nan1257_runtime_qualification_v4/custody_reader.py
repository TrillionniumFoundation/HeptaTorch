#!/usr/bin/env python3
"""Exact original fixed-reference custody reader with separately declared v4 runner."""
import hashlib,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ADAPTER="90faf5230da5feb75d51e97ad979090142619a6a2d56ae3d635cf4f6b9e1c358"
def read(original,repository,directory,execution,report,bind,script_relative,allow,declared_identity):
 path=HERE/"fixture_adapter.py";raw=bind(path,ADAPTER)
 if hashlib.sha256(raw).hexdigest()!=ADAPTER:raise ValueError("whole explicit fixture identity adapter")
 m=types.ModuleType("explicit1257_fixture_custody_source");m.__file__=str(path);sys.modules[m.__name__]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 m.need(Path(repository)==m.ROOT and script_relative=="tests/forward_nograd/reference.py"and allow is False,
  "same strict original reference role")
 c,identity,fixture,parent,files=m.framework(bind,declared_identity["runtime_source_contract_sha256"])
 m.need(identity==declared_identity,"entire actual new supervisor identity")
 raw=parent.capture(bind,parent.CUSTODY,parent.CUSTODY_SHA)
 reader=parent.derive_reader(original,raw,c["runner_relative"],c["local_inputs"]["run.py"])
 proof=reader(repository,directory,execution,report,bind,script_relative,allow)
 m.need(proof["installed_wheel_members_verified"]==12567 and len(proof["original_checks"])==11
  and all(x is True for x in proof["original_checks"].values()),"all original strict wheel custody predicates")
 return proof
