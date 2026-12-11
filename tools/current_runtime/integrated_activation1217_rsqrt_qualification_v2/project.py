#!/usr/bin/env python3
"""Bind all native qualification inputs to one original complete Rsqrt-to800 source chain."""
from pathlib import Path,PurePosixPath
import hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def load(path,name,pin):
 raw=path.read_bytes();need(sha(raw)==pin,"whole module "+str(path))
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def contract():
 c=json.loads((HERE/"source-contract.json").read_bytes())
 need(c["schema"]=="heptatorch.rsqrt-f32.native-candidate-admission.v1" and c["native_qualification_transferred"] is False,"one declared unqualified candidate")
 return c
def candidate():
 c=contract();r=PurePosixPath(c["candidate_directory"])
 need(not r.is_absolute() and ".." not in r.parts and r.parts[:2]==("tools","current_runtime"),"one repository candidate")
 p=ROOT/r;need(sha((p/"source-contract.json").read_bytes())==c["candidate_contract_sha256"],"whole native source contract")
 return load(p/"project.py","rsqrt_actual_candidate",c["candidate_project_sha256"])
def verify_framework():
 d=json.loads((HERE/"framework-derivation.json").read_bytes())
 for row in d["complete_text_derivations"]:
  original=(HERE/row["original"]).read_bytes();derived=(HERE/row["derived"]).read_bytes()
  need(sha(original)==row["original_sha256"] and sha(derived)==row["derived_sha256"],"whole framework source identities")
  back=derived.decode()
  for edit in reversed(row["edits"]):
   need(back.count(edit["after"])==edit["count"],"whole inverse framework anchor")
   back=back.replace(edit["after"],edit["before"],edit["count"])
  need(back.encode()==original,"entire original framework recovered")
 r=d["exact_numeric_helpers"];original=(HERE/r["original"]).read_text();derived=(HERE/r["derived"]).read_text()
 start=original.index("def counter():");end=original.index("def command(handle):")
 block=original[start:end]
 need(sha(block.encode())==r["block_sha256"] and derived.count(block)==1,"all original raw-word and full metadata predicates preserved")
 need((HERE/"cases.py").read_bytes()==(HERE/"originals/cases.py").read_bytes(),"all original premeasurement case generator bytes")
 old=json.loads((HERE/"originals/input-contract.json").read_bytes());new=json.loads((HERE/"input-contract.json").read_bytes())
 for key in ("cases_sha256","matrix","lifecycle_sha256"):
  need(old[key]==new[key],"entire original input declaration "+key)
 need(new["lifecycle_cases"]==42,"all original42 lifecycle cases declared")
 need((HERE/"reference.py").read_bytes()==(HERE/"originals/reference.py").read_bytes(),"entire original fixed reference observer bytes")
 need(set(new)==set(old)|{"shared_sources","lifecycle_cases"},"only declared native-envelope additions")
 recovered={key:new[key] for key in old};recovered["schema"]=old["schema"]
 need(recovered==old,"every complete original input declaration preserved")
 return d
def verify_inputs():
 c=contract();rows={}
 for name,pin in c["local_inputs"].items():
  r=PurePosixPath(name);need(not r.is_absolute() and ".." not in r.parts,"canonical local input")
  p=HERE/r;need(p.is_file() and not p.is_symlink(),"complete regular local input")
  raw=p.read_bytes();need(sha(raw)==pin,"whole declared qualification input "+name);rows[p.resolve()]=raw
 rows[(HERE/"source-contract.json").resolve()]=(HERE/"source-contract.json").read_bytes()
 verify_framework()
 for p,raw in candidate().verify_inputs().items():
  p=Path(p).resolve(strict=True);need(p not in rows or rows[p]==raw,"one inherited complete source identity");rows[p]=raw
 for relative,pin in c["shared_sources"].items():
  p=ROOT/relative;raw=p.read_bytes();need(sha(raw)==pin and (p not in rows or rows[p]==raw),"whole original common helper source");rows[p]=raw
 return rows
def verify_source(source,bind=None):
 c=contract()
 for path,raw in verify_inputs().items():
  if bind is not None:need(bind(path,sha(raw))==raw,"complete source capture")
 raw=source if isinstance(source,bytes) else Path(source).read_bytes()
 need(sha(raw)==c["candidate_source_sha256"],"actual complete HIA source")
 result=candidate().verify_source(raw,bind=bind)
 protocol=load(HERE/"common_protocol.py","rsqrt_original_source_tuple","bf6642c5bac104b5633706da09491ec40bb3c7278112c116a6c8f4876d1d1ea0")
 return protocol.validate(result,c["candidate_source_sha256"],c["candidate_functions"])
