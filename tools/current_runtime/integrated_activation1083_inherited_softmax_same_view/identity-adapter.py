#!/usr/bin/env python3
"""Identity-only final1083 binding of the frozen sixty plus twelve inherited same-view fixtures."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
PROJECT="427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d"
CONTRACT="611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b"
PACKAGES={
 "integrated_activation1052_inherited_same_view":(
  "a5761dc4d53aa7e2e2fb5470f7a19eeb9809c2d1b70b889c492370c6f7acbb96",
  "integrated_activation1083_inherited_same_view",60,"04046915fe4d039b05a62e2baf8aef616a1ab6447161f1fa405eaf9ceeff0f0c"),
 "integrated_activation1052_inherited_softmax_same_view":(
  "5c17677a0c291376de2b81ee94ad6ab4e50474fecd9a494fac536a4fbb5a83be",
  "integrated_activation1083_inherited_softmax_same_view",12,"bc34ea07196b61d77d8c67300941d38e21ef68ffb3566e02513daf74a234830b")}
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 a=path.lstat();need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable declared bytes: "+str(path))
 return raw
SEAL_PREFIX = r''' identity_proof=json.loads((HERE/"candidate-derivation.json").read_bytes())
 allowed={
  "integrated_activation1052_inherited_same_view":"a5761dc4d53aa7e2e2fb5470f7a19eeb9809c2d1b70b889c492370c6f7acbb96",
  "integrated_activation1052_inherited_softmax_same_view":"5c17677a0c291376de2b81ee94ad6ab4e50474fecd9a494fac536a4fbb5a83be"}
 old_name=identity_proof["original_directory"]
 need(old_name in allowed,"one complete fixed inherited fixture package")
 original_inherited=HERE.with_name(old_name)
 old_contract=(original_inherited/"source-contract.json").read_bytes()
 need(sha(old_contract)==allowed[old_name]==identity_proof["original_contract_sha256"],"complete old diagnostic contract")
 restored_sources={}
 for name,row in identity_proof["members"].items():
  raw=(HERE/name).read_bytes();need(sha(raw)==row["derived_sha256"],"complete candidate-bound local source")
  text=raw.decode()
  for edit in reversed(row["changes"]):
   i=edit["offset"];need(text[i:i+len(edit["after"])]==edit["after"],"exact inverse byte position")
   text=text[:i]+edit["before"]+text[i+len(edit["after"]):]
  need(text.encode()==(original_inherited/name).read_bytes()==row["original_utf8"].encode()
       and sha(text.encode())==row["original_sha256"],"complete original inherited source inverse")
  restored_sources[name]=text.encode()
 for name,pin in json.loads(old_contract)["inputs"].items():
  raw=restored_sources.get(name,(HERE/name).read_bytes())
  need(sha(raw)==pin and raw==(original_inherited/name).read_bytes(),"all and only explicit candidate-binding changes")
 need(sha((HERE/"identity-adapter.py").read_bytes())==identity_proof["generator_sha256"],"whole executed identity adapter")
 reader_raw=(HERE/"evidence/read_record.py").read_bytes()
 reader_proof=json.loads((HERE/"evidence/read_record.derivation.json").read_bytes())
 need(sha(reader_raw)==reader_proof["derived_sha256"],"predeclared complete inherited pure reader")
 text=reader_raw.decode()
 for edit in reversed(reader_proof["changes"]):
  i=edit["offset"];need(text[i:i+len(edit["after"])]==edit["after"],"exact pure reader framework inverse")
  text=text[:i]+edit["before"]+text[i+len(edit["after"]):]
 need(text.encode()==reader_proof["original_utf8"].encode()
      and sha(text.encode())==reader_proof["original_sha256"]=="d83c98381b8a39f61b1ed8cfe54d4b8cade17bdf1a5f5ae45ecea9032f852331"
      and text.encode()==(HERE.parent/"integrated_activation1052_same_view_v2/evidence/read_record.py").read_bytes(),
      "complete frozen original pure replay framework preserved")
'''
def derive(name,before,entry,new_name):
 text=before.decode();edits=[]
 def change(old,new):
  nonlocal text
  need(text.count(old)==1,"one exact candidate identity site in "+name+": "+old[:80])
  i=text.index(old);text=text[:i]+new+text[i+len(old):]
  edits.append(dict(before=old,after=new,offset=i))
 if name=="qualify.py":
  change('admission.name == "integrated_activation1052_mixed"','admission.name == "integrated_activation1052_mixed_ownership1083"')
  change('"the exact original unchanged 1052 mixed admission; no qualification transfer"',
         '"the exact unchanged full1092 admission on final1083; no qualification transfer"')
  change('            need(not (ROOT.parent / "integrated-activation1063/attempt-v1/chain.json").exists(),\n                 "the final1063 dependency has priority over old1052 diagnosis")',
   '            final_root = ROOT.parent / "integrated-activation1083/attempt-v1"\n'
   '            need(not (final_root / "failure.json").exists(), "unique final1083 cold has no failure")\n'
   '            final_chain = json.loads((final_root / "chain.json").read_bytes())\n'
   '            need(final_chain["status"] == "PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY"\n'
   '                 and final_chain["source_sha256"] == state["candidate_entry"]["source_sha256"]\n'
   '                 and final_chain["native_sha256"] == state["candidate_entry"]["native_sha256"],\n'
   '                 "the actual final1083 cold chain matches this admitted candidate")')
 elif name=="seal.py":
  change(' original=HERE.with_name("integrated_activation1052_same_view_v2")',
         SEAL_PREFIX+' original=HERE.with_name("integrated_activation1052_same_view_v2")')
  change('raw=(HERE/name).read_bytes();need(sha(raw)==row["derived_sha256"],"complete derived source")',
         'raw=restored_sources.get(name,(HERE/name).read_bytes());need(sha(raw)==row["derived_sha256"],"complete derived source")')
  change('candidate.name=="integrated_activation1052" and admission.name=="integrated_activation1052_mixed"',
         'candidate.name=="integrated_activation1083" and admission.name=="integrated_activation1052_mixed_ownership1083"')
  change('"only the predeclared original1052 identity"','"only the predeclared final1083 identity"')
  change('  older_candidate_diagnostics_only=True,qualification_transferred=False,full_native_qualification_claimed=False)',
         '  older_candidate_diagnostics_only=False,historical_kernel_identity_proof_only=True,\n'
         '  qualification_transferred=False,full_native_qualification_claimed=False)')
 elif name=="run.py":
  change('old1052','final1083') if text.count('old1052')==1 else None
  change('RUNNING_OLD1052_SOURCE_ADMISSION_THEN_SAME_POOL3_LOCK','RUNNING_FINAL1083_SOURCE_ADMISSION_THEN_SAME_POOL3_LOCK')
  change('older1052_candidate_only=True','single_final1083_candidate=True')
  change('qualification_transferred_to1063=False','qualification_transferred_to1083=False')
 elif name=="registry.json":
  registry=json.loads(before);need(set(registry["candidates"])=={"all"},"one original inherited candidate")
  registry["schema"]="heptatorch.inherited-same-view.exact-final1083-registry.v1"
  registry["candidates"]={"all":entry};change(text,data(registry).decode())
 elif name=="README.md":
  new="# Unchanged inherited same-view fixtures on final1083\n\nThis fresh package changes only the actual candidate/admission identity and adds a predeclared pure reader. All original fixtures, observers, numeric, metadata, alias, Saved-version, release and Owner rollback predicates remain byte-identical. The retained kernel-inputs proof describes the historical old1052/1063 failure sources only; final1083 source eligibility is independently checked by the whole actual-source inverse and both cold receipts.\n\n## Historical diagnostic description\n\n"+text
  change(text,new)
 else:return before,None
 restored=text
 for e in reversed(edits):
  i=e["offset"];need(restored[i:i+len(e["after"])]==e["after"],"complete unambiguous source inverse")
  restored=restored[:i]+e["before"]+restored[i+len(e["after"]):]
 need(restored.encode()==before,"entire original inherited source bytes restored")
 if name.endswith(".py"):compile(text,name,"exec",dont_inherit=True,optimize=0)
 return text.encode(),dict(original_sha256=sha(before),original_utf8=before.decode(),derived_sha256=sha(text.encode()),changes=edits)
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,
  "isolated source-only CPython3.12")
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--same-view-contract-sha256",required=True)
 parser.add_argument("--expected-generator-sha256",required=True)
 parser.add_argument("--expected-reader-sha256",required=True)
 parser.add_argument("--expected-reader-derivation-sha256",required=True)
 args=parser.parse_args();this=read(Path(__file__).resolve(),args.expected_generator_sha256)
 parent=ROOT/"tools/current_runtime"
 same=parent/"integrated_activation1083_same_view"
 own=json.loads(read(same/"source-contract.json",args.same_view_contract_sha256))
 for name,pin in own["inputs"].items():read(same/name,pin)
 registry=json.loads(read(same/"registry.json",own["inputs"]["registry.json"]))
 values=list(registry["candidates"].values())
 need(len(values)==4 and len({json.dumps(x,sort_keys=True) for x in values})==1,"all original24 share one final candidate")
 entry=values[0]
 need(entry["directory"]=="tools/current_runtime/integrated_activation1083" and entry["source_sha256"]==SOURCE
  and entry["project_sha256"]==PROJECT and entry["contract_sha256"]==CONTRACT and entry["functions"]==1083
  and entry["admission_directory"]=="tools/current_runtime/integrated_activation1052_mixed_ownership1083",
  "exact final1083 source and original full1092 admission identity")
 candidate=ROOT/entry["directory"];admission=ROOT/entry["admission_directory"]
 read(candidate/"project.py",PROJECT);read(candidate/"source-contract.json",CONTRACT)
 mixed=json.loads(read(admission/"source-contract.json",entry["admission_contract_sha256"]))
 read(admission/"qualify.py",entry["qualifier_sha256"])
 need(mixed["candidate_source_sha256"]==SOURCE and mixed["candidate_functions"]==1083,
  "candidate-bound full1092 source contract")
 for role,key in (("build","first_build_sha256"),("second_build","second_build_sha256")):
  path=Path(entry[role]);read(path/"build.json",entry[key]);read(path/"heptatorch",entry["native_sha256"]);read(path/"runtime.hepta",SOURCE)
 reader=read(HERE/"read_inherited1083.py",args.expected_reader_sha256)
 reader_proof=read(HERE/"read_inherited1083.derivation.json",args.expected_reader_derivation_sha256)
 outputs=[]
 for old_name,(old_pin,new_name,count,gate_pin) in PACKAGES.items():
  old=parent/old_name;new=parent/new_name
  need(not new.exists(),"never overwrite an existing inherited qualification")
  old_raw=read(old/"source-contract.json",old_pin);old_own=json.loads(old_raw)
  files={};members={}
  for name,pin in old_own["inputs"].items():
   raw=read(old/name,pin);derived,row=derive(name,raw,entry,new_name);files[name]=derived
   if row is not None:members[name]=row
  need(files["gate.py"]==read(old/"gate.py",gate_pin),"entire frozen inherited fixture and predicate source unchanged")
  proof=dict(schema="heptatorch.inherited-same-view.final1083-identity.v1",original_directory=old_name,
   original_contract_sha256=old_pin,original_contract_utf8=old_raw.decode(),generator_sha256=sha(this),
   members=members,candidate=entry,all_original_cases_and_gate_predicates_byte_identical=True,
   numerical_qualification_transferred=False,native_executed=False,Torch_executed=False)
  files["candidate-derivation.json"]=data(proof);files["identity-adapter.py"]=this
  files["evidence/read_record.py"]=reader;files["evidence/read_record.derivation.json"]=reader_proof
  new.mkdir()
  for name,raw in files.items():
   path=new/name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb") as f:f.write(raw)
  process=subprocess.run([sys.executable,"-I","-S","-B",str(new/"seal.py")],capture_output=True,text=True)
  process_raw=data(dict(argv=process.args,exit_code=process.returncode,stdout=process.stdout,stderr=process.stderr))
  log=ROOT.parent/"integrated-activation1083"/(new_name+"-source-seal-process.json")
  with log.open("xb") as f:f.write(process_raw)
  need(process.returncode==0,"actual inherited candidate source seal: "+new_name)
  sealed_raw=read(new/"source-contract.json");sealed=json.loads(sealed_raw)
  need(sealed["inputs"]=={name:sha(raw) for name,raw in files.items()}
   and sealed["generated_cases_sha256"]==old_own["generated_cases_sha256"]
   and sealed["total_cases"]==count and sealed["inputs"]["gate.py"]==gate_pin,
   "all original fixture hashes and complete premeasurement source census unchanged except explicit identity and reader")
  outputs.append(dict(directory=str(new),source_contract_sha256=sha(sealed_raw),cases=count,
   gate_sha256=gate_pin,actual_source_seal_exit_code=0,source_inputs=len(files)))
 print(json.dumps(dict(status="PASS_FINAL1083_INHERITED72_SOURCE_BINDING_ONLY",outputs=outputs,
  source_sha256=SOURCE,native_sha256=entry["native_sha256"],functions=1083,
  original_cases_unchanged=72,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False),
  sort_keys=True),flush=True)
if __name__=="__main__":main()
