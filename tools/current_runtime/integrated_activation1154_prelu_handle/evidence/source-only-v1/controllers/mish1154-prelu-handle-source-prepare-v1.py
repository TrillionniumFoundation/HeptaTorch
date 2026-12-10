from pathlib import Path
import copy,hashlib,importlib.util,json,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
OLD=ROOT/"tools/current_runtime/integrated_activation1119_ssa_mish"
HERE=ROOT/"tools/current_runtime/integrated_activation1154_prelu_handle_mish"
OUT=B/"integrated-prelu-public-handle1154/mish-source-v1"
SOURCE=B/"integrated-prelu-public-handle1154/source-only-v1/sealed/aggregate.hepta"
MAT=B/"continuation-inputs/mish1154-prelu-handle-material-v1.json"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def data(v):return (json.dumps(v,indent=2,allow_nan=False)+"\n").encode()
def save(path,raw):
 with path.open("xb") as f:f.write(raw)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);p=importlib.util.module_from_spec(spec);sys.modules[name]=p
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),p.__dict__);return p
assert sha(MAT.read_bytes())=="41e7f6269a590107eafa35ffcd61c2f93f5e682870a706ea684902e6a512f54f"
m=json.loads(MAT.read_bytes())
originals={n:(OLD/n).read_bytes() for n in m["original_pins"]}
assert all(sha(raw)==m["original_pins"][n] for n,raw in originals.items())
assert sha((OLD/"source-contract.json").read_bytes())==m["original_contract_sha256"]
old=load(OLD/"binding.py","mish1154_actual_previous_binding")
old.admit()
HERE.mkdir(parents=True,exist_ok=False);OUT.mkdir(parents=True,exist_ok=False)
snapshot=OUT/"immediate-originals";snapshot.mkdir()
for n,raw in originals.items():save(snapshot/n,raw)
save(snapshot/"source-contract.json",(OLD/"source-contract.json").read_bytes())
save(OUT/"source-material.json",MAT.read_bytes())
for n,text in m["files"].items():
 raw=text.encode()
 if n.endswith(".py"):compile(raw,str(HERE/n),"exec")
 save(HERE/n,raw)
save(HERE/"immediate1119-inverse.json",originals["immediate1119-inverse.json"])
processes=[]
try:
 p=load(HERE/"binding.py","mish1154_actual_binding")
 assert sha((HERE/"binding.py").read_bytes())==m["binding_sha256"]
 for name in p.PINS:
  assert p.derive(name,p.read(p.ORIGINAL/name,p.PINS[name]))==(HERE/name).read_bytes()
 save(HERE/"derivation.json",data(p.expected_derivation()))
 records={}
 for n,pin in m["original_pins"].items():
  derived=(HERE/n).read_bytes();oldtext=originals[n].decode();newtext=derived.decode()
  edits=m["edits"].get(n,[] if oldtext==newtext else [dict(label="entire-derived-exact-metadata",before=oldtext,after=newtext,count=1)])
  inverse=newtext
  for edit in reversed(edits):
   assert inverse.count(edit["after"])==edit["count"]
   inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
  assert inverse==oldtext
  records[n]=dict(original_sha256=pin,original_text=oldtext,derived_sha256=sha(derived),replacements=edits)
 inverse=dict(schema="heptatorch.integrated1154-prelu-handle.mish-immediate-inverse.v1",
  original_directory="integrated_activation1119_ssa_mish",original_contract_sha256=m["original_contract_sha256"],
  files=records,whole_original_byte_inverse=True,numerical_predicates_unchanged=True)
 save(HERE/"immediate1119-ssa-inverse.json",data(inverse));p.verify_immediate()
 checks=[]
 for name in records:
  for kind in ("original-byte","derived-pin","unknown-row-key"):
   damaged=copy.deepcopy(inverse)
   if kind=="original-byte":damaged["files"][name]["original_text"]+="\n"
   elif kind=="derived-pin":damaged["files"][name]["derived_sha256"]="0"*64
   else:damaged["files"][name]["unknown"]=True
   try:p.verify_immediate(damaged)
   except ValueError:pass
   else:raise AssertionError("complete source inverse accepted corruption")
   checks.append(dict(name=name+"/"+kind,sha256=sha(data(damaged))))
 for kind in ("unknown","missing-role","wrong-directory","wrong-contract","inverse-false","predicates-false"):
  damaged=copy.deepcopy(inverse)
  if kind=="unknown":damaged["unknown"]=True
  elif kind=="missing-role":damaged["files"].pop("binding.py")
  elif kind=="wrong-directory":damaged["original_directory"]="unknown"
  elif kind=="wrong-contract":damaged["original_contract_sha256"]="0"*64
  elif kind=="inverse-false":damaged["whole_original_byte_inverse"]=False
  else:damaged["numerical_predicates_unchanged"]=False
  try:p.verify_immediate(damaged)
  except ValueError:pass
  else:raise AssertionError("complete envelope accepted corruption")
  checks.append(dict(name=kind,sha256=sha(data(damaged))))
 assert len(checks)==30
 save(OUT/"immediate-inverse-controls.json",data(dict(status="PASS_ALL30_IMMEDIATE_SOURCE_INVERSE_REFUSALS_ONLY",controls=checks,
  complete_original8_source_files_restored=True,numerical_predicates_unchanged=True,native_execution_performed=False)))
 frozen={n:(HERE/n).read_bytes() for n in p.LOCAL}
 for name,argv in [
  ("complete-source-binding",[sys.executable,"-I","-S","-B",str(HERE/"seal.py"),"--source",str(SOURCE),"--output",str(OUT/"source-binding")]),
  ("complete-original27-controls",[sys.executable,"-I","-S","-B",str(HERE/"source_controls.py"),"--output",str(OUT/"source-controls.json")])]:
  begin=time.monotonic()
  with (OUT/(name+".stdout")).open("xb") as out,(OUT/(name+".stderr")).open("xb") as err:
   child=subprocess.run(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=1800)
  row=dict(name=name,argv=argv,exit_code=child.returncode,seconds=time.monotonic()-begin,
   timeout_seconds=1800,timed_out=False,stdout_EOF=True,stderr_EOF=True,
   stdout_sha256=sha((OUT/(name+".stdout")).read_bytes()),stderr_sha256=sha((OUT/(name+".stderr")).read_bytes()))
  processes.append(row);save(OUT/(name+".process.json"),data(row));print(json.dumps(row,sort_keys=True),flush=True)
  assert child.returncode==0,name
 assert all((HERE/n).read_bytes()==raw for n,raw in frozen.items())
 result=dict(status="PASS_MISH1154_SOURCE_BINDING_AND_ALL_ORIGINAL_CONTROLS_ONLY",
  candidate_source_sha256=p.SOURCE,candidate_project_sha256=p.PROJECT,candidate_contract_sha256=p.CONTRACT,
  qualification_contract_sha256=sha((HERE/"source-contract.json").read_bytes()),functions=1154,
  local_inputs={n:sha(raw) for n,raw in frozen.items()},original_source_controls=27,immediate_inverse_controls=30,
  processes=processes,native_execution_performed=False,numerical_qualification_transferred=False)
 save(OUT/"report.json",data(result));print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",data(dict(status="FAIL_SOURCE_ONLY",traceback=traceback.format_exc(),processes=processes,native_execution_performed=False)));raise
