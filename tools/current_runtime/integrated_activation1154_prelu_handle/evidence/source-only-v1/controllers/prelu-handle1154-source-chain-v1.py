from pathlib import Path
import hashlib,importlib.util,json,re,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
HERE=ROOT/"tools/current_runtime/integrated_activation1154_prelu_handle"
OUT=B/"integrated-prelu-public-handle1154/source-only-v1"
MAT=B/"continuation-inputs/prelu-handle1154-source-material-v1.json"
PARENT=B/"integrated-activation1154/source-only-v1/sealed/aggregate.hepta"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,raw):
 with path.open("xb") as f:f.write(raw)
assert sha(MAT.read_bytes())=="262768b8bbfc3d35e9f574cebc3564a6150736bc0c95618639476eed99808ed7"
parent=PARENT.read_bytes();assert sha(parent)=="51aca4680290a7ca08c352b1d141bc2d239de06b8f15dccd09c395ee1ad6e7e5"
ms=list(re.finditer(rb"(?m)^fn (\w+)\(",parent))
rows={m[1].decode():parent[m.start():ms[i+1].start() if i+1<len(ms) else len(parent)] for i,m in enumerate(ms)}
name="nan_to_num_previous_parameterized_unary";old=rows[name]
assert sha(old)=="24d3724210ff864266207645e7a274043c4fcf7ceeb08b5070d44a9634468c4e"
before=b'  weight:u64 = call(sd,raw_weight) {"function":"resolve_handle"}\n'
after=b'  weight:u64 = call(sd,raw_weight) {"function":"public_node"}\n'
assert old.count(before)==1;new=old.replace(before,after,1);candidate=parent.replace(old,new,1)
assert candidate.replace(new,old,1)==parent
record=dict(schema="heptatorch.integrated1154-prelu-handle.complete-function-splices.v1",
 parent_source_sha256=sha(parent),parent_functions=1154,candidate_functions=1154,candidate_source_sha256=sha(candidate),
 added_functions=[],changed_functions=[name],forward_file_sha256=sha(new),
 splices=[dict(function=name,parent_sha256=sha(old),derived_sha256=sha(new),
 edits=[dict(count=1,before=before.decode(),after=after.decode())])])
changes=data(record);material=json.loads(MAT.read_bytes())["files"]
files={n:raw.encode() for n,raw in material.items() if n!="project.template.py"}
files.update({"forward.hepta":new,"changes.json":changes})
project=material["project.template.py"].replace("@CHANGES@",sha(changes)).replace("@FORWARD@",sha(new))
files["project.py"]=project.encode()
for n,raw in files.items():
 if n.endswith(".py"):compile(raw,str(HERE/n),"exec")
HERE.mkdir(parents=True,exist_ok=False);OUT.mkdir(parents=True,exist_ok=False)
for n,raw in files.items():save(HERE/n,raw)
save(OUT/"source-material.json",MAT.read_bytes());save(OUT/"preflight-aggregate.hepta",candidate)
processes=[]
try:
 path=HERE/"project.py";spec=importlib.util.spec_from_file_location("prelu_handle_preseal_actual",path)
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;exec(compile(files["project.py"],str(path),"exec"),p.__dict__)
 assert p.construct(parent)==candidate and p.recover_parent(candidate)==parent
 p.verify_framework({})
 parsed=p.generic_parse(candidate)
 path=HERE/"source_controls.py";spec=importlib.util.spec_from_file_location("prelu_handle_preseal_controls",path)
 cu=importlib.util.module_from_spec(spec);sys.modules[spec.name]=cu;exec(compile(files["source_controls.py"],str(path),"exec"),cu.__dict__)
 variants=cu.local_variants(p,parent,candidate);assert len(variants)==19
 preflight=dict(status="PASS_ACTUAL1154_GLOBAL_SSA_AND_FIXED_BUILDER_ABI",functions=parsed["functions"],blocks=parsed["blocks"],
  source_sha256=sha(candidate),changed_functions=[name],unchanged_complete_bodies=1153,
  whole_parent_inverse=True,local_mutants_constructed=len(variants),native_execution_performed=False)
 save(OUT/"preflight.json",data(preflight));print(json.dumps(preflight,sort_keys=True),flush=True)
 for label,argv in [
  ("complete-source-seal",[sys.executable,"-I","-S","-B",str(HERE/"seal.py"),"--parent-source",str(PARENT),"--output",str(OUT/"sealed")]),
  ("local-source-controls",[sys.executable,"-I","-S","-B",str(HERE/"source_controls.py"),"--parent-source",str(PARENT),"--fixed858-source","/home/qq/heptatorch-cbbf7222-20261208/fixed858/candidate/aggregate.hepta","--local-only","--output",str(OUT/"source-controls.json")]),
  ("all23-fixed-compiler-preflight",[sys.executable,"-I","-S","-B",str(HERE/"preflight.py"),"--source",str(OUT/"preflight-aggregate.hepta"),"--expected-source-sha256",sha(candidate),"--output",str(OUT/"compiler-preflight")])]:
  started=time.monotonic()
  with (OUT/(label+".stdout")).open("xb") as out,(OUT/(label+".stderr")).open("xb") as err:
   child=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=1800)
  row=dict(name=label,argv=argv,exit_code=child.returncode,seconds=time.monotonic()-started,timeout_seconds=1800,
   timed_out=False,stdout_EOF=True,stderr_EOF=True,stdout_sha256=sha((OUT/(label+".stdout")).read_bytes()),
   stderr_sha256=sha((OUT/(label+".stderr")).read_bytes()))
  processes.append(row);save(OUT/(label+".process.json"),data(row));assert child.returncode==0,label
  print(json.dumps(row,sort_keys=True),flush=True)
 for n,raw in files.items():assert (HERE/n).read_bytes()==raw
 result=dict(status="PASS_PRELU_HANDLE_SOURCE_ONLY",source_sha256=sha(candidate),functions=1154,
  project_sha256=sha(files["project.py"]),contract_sha256=sha((HERE/"source-contract.json").read_bytes()),
  changed_functions=[name],source_files={n:dict(bytes=len(raw),sha256=sha(raw)) for n,raw in files.items()},
  processes=processes,no_new_cold_build=True,native_execution_performed=False,numerical_qualification_transferred=False)
 save(OUT/"report.json",data(result));print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",data(dict(status="FAIL_SOURCE_ONLY",traceback=traceback.format_exc(),processes=processes,native_execution_performed=False)));raise
