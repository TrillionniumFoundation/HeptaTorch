from pathlib import Path
import hashlib,importlib.util,json,subprocess,sys,time
task=Path("/home/qq/heptatorch-work/20261209-4aeb")
root=task/"HeptaTorch";runtime=root/"tools/current_runtime"
old=Path("/home/qq/heptatorch-cbbf7222-20261208")
out=task/"leaky-layout/predecessor927-v1"
out.mkdir(parents=True,exist_ok=False);logs=out/"logs";logs.mkdir()
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def load(path,name):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
original=runtime/"parameterized_leaky_relu_f32/project.py"
raw=original.read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="19090b2caadd62cc00f9113231909bd9b7524b75"
fixed=old/"fixed858/candidate/aggregate.hepta"
compiler=old/"fixed858/inputs/stack-module-compiler"
linker=old/"fixed858/inputs/generator-session-linker"
for path,digest in (
 (fixed,"6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"),
 (compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
 (linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"),
 (runtime/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"),
 (runtime/"unified_cpu/qualify.py","4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b")):
 assert sha(path.read_bytes())==digest
p=load(original,"leaky_original_predecessor")
watched=p.verify_inputs(root)
for path in (original,fixed,compiler,linker,Path(__file__).resolve()):watched[path]=path.read_bytes()
processes=[]
def stage(name,args):
 start=time.monotonic();stdout=logs/(name+".stdout");stderr=logs/(name+".stderr")
 with stdout.open("xb") as a,stderr.open("xb") as b:
  result=subprocess.run([str(x) for x in args],cwd=root,stdin=subprocess.DEVNULL,stdout=a,stderr=b,timeout=1800)
 row=dict(name=name,argv=[str(x) for x in args],exit_code=result.returncode,seconds=time.monotonic()-start,
 stdout_sha256=sha(stdout.read_bytes()),stderr_sha256=sha(stderr.read_bytes()),
 stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,stdout_EOF=True,stderr_EOF=True)
 processes.append(row);save(logs/(name+".json"),row);assert result.returncode==0
 print(json.dumps(dict(stage=name,status="EXIT_ZERO")),flush=True)
core=[sys.executable,"-I","-S","-B"]
stage("original927-projection",core+[original,"--parent-source",fixed,"--predecessor","--output",out/"candidate"])
assert sha((out/"candidate/aggregate.hepta").read_bytes())=="e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b"
stage("original927-cold-build",core+[runtime/"build.py","--manifest",out/"candidate/source/manifest.json",
 "--source-root",out/"candidate/source","--compiler",compiler,"--linker",linker,"--output",out/"native"])
common=load(runtime/"unified_cpu/qualify.py","leaky_predecessor_original_admission")
built,physical=common.admit_build(root,out/"native")
assert built["functions"]==927 and built["source_sha256"]=="e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b"
assert built["objects_reused"] is False and all(path.read_bytes()==raw for path,raw in {**watched,**physical}.items())
report=dict(status="PASS_ORIGINAL927_COLD_BUILD_ONLY",source_sha256=built["source_sha256"],
 native_sha256=built["native_sha256"],functions=927,processes=processes,
 source_inputs={str(path):sha(raw) for path,raw in watched.items()},
 native_runtime_executed=False,numerical_qualification_transferred=False)
save(out/"report.json",report)
print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","functions")}),flush=True)
