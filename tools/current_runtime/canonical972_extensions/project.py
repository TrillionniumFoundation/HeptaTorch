#!/usr/bin/env python3
"""Admit all original extension matrices on the exact complete canonical972 source."""
import argparse
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
REPOSITORY=RUNTIME.parents[1]
FUNCTIONS=972
OBJECTS=21
PARENT="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
OLD_PROJECT="273f5f94e7c2d1f28add4b0cfa6f079a65e8b50e9b688effd684770df7ee6f6c"
CORE_PROJECT="b036dbdc143d4cbd0fed69f48a0564dbf0d5e0618fae19acd74166ec9b2e25d6"
OWNER_PROJECT="e2f1ae3eaecd4df3093b5e0362880325b544f2dccb90256807cf03c649c18724"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def read(path,digest=None):
 p=Path(path);s=p.lstat()
 need(p.is_file() and not p.is_symlink(),"regular source input: "+str(p))
 raw=p.read_bytes();t=p.lstat()
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),
      "source changed while read: "+str(p))
 need(digest is None or sha(raw)==digest,"source identity differs: "+str(p))
 return raw
def module(path,name,digest=None):
 raw=read(path,digest);spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
@lru_cache(maxsize=1)
def parent_module():
 return module(RUNTIME/"parameterized_threshold_integration/project.py","c972ext_historical938",OLD_PROJECT)
@lru_cache(maxsize=1)
def core():
 return module(RUNTIME/"canonical972_integration/project.py","c972ext_complete_source",CORE_PROJECT)
def component():return core()
def contract():
 c=json.loads(read(HERE/"source-contract.json"))
 need(c["schema"]=="heptatorch.canonical972.extensions-source.v1" and c["source_sha256"]==SOURCE
      and c["functions"]==FUNCTIONS and c["objects"]==OBJECTS,"exact extensions source contract")
 return c
def input_inventory():
 need(not sys.flags.optimize,"source assertions enabled")
 c=contract();result={}
 actual=dict(parent_module().input_inventory());actual.update(core().input_inventory())
 need(actual==c["inherited_input_inventory"],"complete original938 plus canonical972 source closure unchanged")
 result.update(actual)
 for relative,digest in c["additional_inputs"].items():
  p=REPOSITORY/relative;read(p,digest);result[str(p)]=digest
 for spelling,digest in c["frozen_admission_inputs"].items():
  p=Path(spelling);read(p,digest);result[spelling]=digest
 for name,digest in c["own_inputs"].items():
  p=HERE/name;read(p,digest);result[str(p)]=digest
 result[str(HERE/"source-contract.json")]=sha(read(HERE/"source-contract.json"))
 return dict(sorted(result.items()))
def pins():
 result=dict(parent_module().pins())
 for path,digest in input_inventory().items():
  p=Path(path)
  if p.is_relative_to(RUNTIME):result[p.relative_to(RUNTIME).as_posix()]=digest
 return result
def pinned(relative):
 need(isinstance(relative,str) and not Path(relative).is_absolute() and ".." not in Path(relative).parts,
      "explicit relative runtime source role")
 c=contract();path=RUNTIME/relative
 if relative.startswith("canonical972_extensions/"):
  name=relative.split("/",1)[1]
  if name=="source-contract.json":return read(HERE/name)
  need(name in c["own_inputs"],"declared new source input required")
  return read(HERE/name,c["own_inputs"][name])
 digest=c["inherited_input_inventory"].get(str(path))
 if digest is None:digest=c["additional_inputs"].get(path.relative_to(REPOSITORY).as_posix())
 if digest is None:digest=c["frozen_admission_inputs"].get(str(path))
 need(digest is not None,"declared original or complete972 source input required")
 return read(path,digest)
def load(relative):return parent_module().load(relative)
def project(parent):
 need(sha(parent)==PARENT,"exact fixed858 source required")
 result=core().project(parent);need(sha(result)==SOURCE,"exact canonical972 source")
 return result
def owner_parent(parent):
 result=project(parent)
 owner=module(RUNTIME/"half_view_owner_audit/geometry_v2/project.py","c972ext_original_owner",OWNER_PROJECT)
 candidate_bodies=core().bodies(result)
 old933=parent_module().parent_module().component().project(parent)
 original_body=core().bodies(old933)[owner.FUNCTION]
 need(sha(original_body)==owner.OLD_BODY and sha(candidate_bodies[owner.FUNCTION])==owner.NEW_BODY,
      "exact original and repaired owner bodies")
 need(result.count(candidate_bodies[owner.FUNCTION])==1,"unique actual972 owner body")
 intermediate=result.replace(candidate_bodies[owner.FUNCTION],original_body,1)
 proof=module(HERE/"owner_admission.py","c972ext_owner_context").verify(intermediate,result)
 need(proof["whole_source_inverse_verified"] and proof["functions"]==FUNCTIONS,"whole actual owner inverse")
 return intermediate
def verify(parent,candidate):
 before=input_inventory();proof=core().verify(parent,candidate)
 need(proof["functions"]==FUNCTIONS and proof["source_sha256"]==SOURCE
      and proof["complete_fixed858_to972_source_chain_verified"],"complete fixed858-to972 source proof")
 historical=parent_module().project(parent)
 inherited=parent_module().verify(parent,historical)
 need(inherited["functions"]==938 and inherited["complete_source_inverse_chain_verified"],
      "complete historical938 source-only inverse")
 owner=owner_parent(parent)
 proof=dict(proof,schema="heptatorch.canonical972.extensions-source-admission.v1",
  parent_sha256=sha(parent),whole_source_inverse_verified=True,
  actual972_owner_parent_sha256=sha(owner),inherited938_source_admission=inherited,
  historical938_source_sha256=sha(historical),historical_source_proof_only=True,
  numerical_qualification_transferred=False,canonical_credit=False,full_pytorch_rewrite_complete=False)
 need(before==input_inventory(),"complete source inputs unchanged during verification")
 return proof
def from_half_scalar(source):
 return core().apply_extension(parent_module().parent_module().from_half_scalar(source))
def from_half_rank2(source):
 return core().apply_extension(parent_module().parent_module().from_half_rank2(source))
def from_sign_frac(source):
 return core().apply_extension(parent_module().parent_module().from_sign_frac(source))
def predecessor(parent,name=None):return parent_module().predecessor(parent,name)
def unextended_bodies(source):return core().bodies(source)
def derivation(name):
 c=contract();data=json.loads(read(HERE/"derivations.json",c["own_inputs"]["derivations.json"]))
 need(name in data["files"],"declared source derivation")
 return data["files"][name]
def snapshot_inputs(output,watched):
 directory=Path(output)/"source-input-snapshots";directory.mkdir()
 rows=[]
 for spelling,digest in sorted(watched.items()):
  raw=read(Path(spelling),digest);target=directory/(digest+".bin")
  if target.exists():need(target.read_bytes()==raw,"equal digest means equal full bytes")
  else:target.write_bytes(raw)
  rows.append(dict(path=spelling,bytes=len(raw),sha256=digest,snapshot=str(target.relative_to(output))))
 path=Path(output)/"source-input-snapshots.json"
 path.write_text(json.dumps(rows,sort_keys=True,indent=2)+"\n")
 return dict(items=len(rows),manifest_sha256=sha(path.read_bytes()),all_original_bytes_saved=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--parent-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 p.add_argument("--expected-build",type=Path)
 p.add_argument("--predecessor",choices=("base898","abs","activation"))
 a=p.parse_args();parent=read(a.parent_source,PARENT)
 if a.predecessor:
  source=predecessor(parent,None if a.predecessor=="base898" else a.predecessor)
  report=dict(status="SOURCE_CHECKED_NATIVE_NOT_RUN",source_sha256=sha(source),functions=len(unextended_bodies(source)),
              native_execution_performed=False,explicit_historical_predecessor=True)
  name,prefix="parameterized-threshold-integration","thresholdintegration"
 else:
  source=project(parent);report=verify(parent,source)
  name,prefix="canonical972-integrated-public-runtime","canonical972"
 a.output.mkdir(parents=True,exist_ok=False)
 if not a.predecessor:
  stages=load("native_integration/project.py").compose(parent)[1]
  (a.output/"stages").mkdir()
  for stage,raw in stages.items():(a.output/"stages"/(stage+".hepta")).write_bytes(raw)
 (a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"projection.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 command=[sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(a.output/"aggregate.hepta"),
          "--name",name,"--prefix",prefix,"--output",str(a.output/"source")]
 if a.expected_build:command+=["--expected-build",str(a.expected_build)]
 subprocess.run(command,check=True)
 need(read(a.parent_source,PARENT)==parent,"fixed858 source unchanged")
 input_inventory()
 print(json.dumps({k:report[k] for k in ("status","source_sha256","functions")}),flush=True)
if __name__=="__main__":main()
