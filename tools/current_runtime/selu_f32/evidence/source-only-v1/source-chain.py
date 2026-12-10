import hashlib,importlib.util,json,pathlib,re,subprocess,sys,time,traceback
base=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
root=base/"HeptaTorch";owned=root/"tools/current_runtime/selu_f32"
out=base/"selu-source-v1";out.mkdir(exist_ok=False)
logs=out/"logs";logs.mkdir();processes=[]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def module(name,path):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
try:
 p=module("selu_preflight_projection",owned/"project.py")
 for path in owned.glob("*.py"):compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0)
 inputs={name:dict(sha256=sha((owned/name).read_bytes()),bytes=(owned/name).stat().st_size) for name in (*p.LOCAL,*p.KERNELS)}
 snap=out/"source-inputs";snap.mkdir()
 for name,row in inputs.items():
  data=(owned/name).read_bytes();target=snap/row["sha256"]
  if target.exists():assert target.read_bytes()==data
  else:target.write_bytes(data)
 save(out/"source-inputs.json",inputs)
 cases=module("selu_preflight_cases",owned/"cases.py").cases()
 assert len(cases)==2680 and sum(x["requires_grad"] for x in cases)==1344 and sum(x["direct_leaf"] for x in cases)==1232
 provenance=json.loads((owned/"upstream/provenance.json").read_bytes())
 for row in provenance["files"]:
  data=(owned/"upstream"/row["local"]).read_bytes()
  assert sha(data)==row["sha256"] and hashlib.sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()==row["git_blob"]
 parent_path=base/"integrated-activation1063/attempt-v1/sealed-v1/aggregate.hepta"
 parent=p.read(parent_path,p.PARENT);kernels=b"".join(p.read(owned/name) for name in p.KERNELS)
 candidate=p.construct(parent,kernels);bodies=p.bodies(candidate)
 signatures={n:len(re.match(rb"fn [^(]+[(]([^)]*)[)]",body)[1].split(b",")) for n,body in bodies.items()}
 call_count=0
 for n in p.ADDED:
  for args,target in re.findall(rb'call[(]([^)]*)[)] [{"]function["]:["]([^"]+)["][}]',bodies[n]):
   count=0 if not args else len(args.split(b","))
   assert count==signatures[target.decode()],(n,target,count,signatures[target.decode()])
   call_count+=1
 c=module("selu_preflight_own_controls",owned/"source_controls.py")
 variants=c.variants(p,candidate)
 save(out/"preflight.json",dict(status="PASS_PURE_SOURCE_PREFLIGHT_ONLY",source_sha256=sha(candidate),
  functions=len(bodies),cases=len(cases),first_backwards=1344,direct_leaf_cases=1232,
  owned_mutants=len(variants),new_function_native_calls_arity_checked=call_count,
  all_python_sources_compile=True,full_upstream_git_blob_bytes_verified=True,
  native_runtime_executed=False))
 print(json.dumps(dict(stage="pure-source-preflight",status="PASS",source_sha256=sha(candidate),functions=len(bodies))),flush=True)
 argv=[sys.executable,"-I","-S","-B",str(owned/"seal.py"),"--parent-source",str(parent_path),"--output-source",str(out/"sealed-v1/aggregate.hepta")]
 started=time.monotonic()
 with (logs/"seal.stdout").open("xb") as a,(logs/"seal.stderr").open("xb") as b:
  result=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=a,stderr=b,timeout=1800,check=False)
 row=dict(argv=argv,cwd=str(root),exit_code=result.returncode,seconds=time.monotonic()-started,
  stdout_EOF=True,stderr_EOF=True,stdout_sha256=sha((logs/"seal.stdout").read_bytes()),stderr_sha256=sha((logs/"seal.stderr").read_bytes()))
 processes.append(row);save(logs/"seal.process.json",row);print(json.dumps(row),flush=True)
 if result.returncode:raise RuntimeError("actual SELU complete original800 source seal failed")
 refusals=[]
 for name,damaged in variants:
  rejected=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except(ValueError,KeyError):rejected+=1
   else:raise AssertionError("source corruption accepted: "+name)
  refusals.append(dict(name=name,sha256=sha(damaged),production_refusals=rejected))
 assert len(refusals)==40 and all(r["production_refusals"]==2 for r in refusals)
 assert all(sha((owned/name).read_bytes())==row["sha256"] for name,row in inputs.items())
 proof=json.loads((out/"sealed-v1/aggregate.source-proof.json").read_bytes())
 assert proof["whole_actual_to_original800_source_chain_verified"]
 report=dict(status="PASS_COMPLETE_SOURCE_SEAL_AND40_OWN_MUTANTS_ONLY",source_sha256=sha(candidate),
  functions=p.FUNCTIONS,project_sha256=sha((owned/"project.py").read_bytes()),
  source_contract_sha256=sha((owned/"source-contract.json").read_bytes()),
  source_proof_sha256=sha((out/"sealed-v1/aggregate.source-proof.json").read_bytes()),
  own_corrupted_candidates=40,own_production_refusals=80,controls=refusals,processes=processes,
  original800_inverse_verified=True,inherited111_controls_executed_in_this_job=False,
  cold_builds_executed=False,native_runtime_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(out/"report.json",report);print(json.dumps({k:report[k] for k in ["status","source_sha256","functions","project_sha256","source_contract_sha256"]}),flush=True)
except BaseException:
 save(out/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,native_runtime_executed=False))
 raise
