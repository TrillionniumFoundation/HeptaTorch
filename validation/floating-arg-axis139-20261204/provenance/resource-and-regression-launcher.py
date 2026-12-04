import hashlib,json,os,resource,subprocess,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[-2:]))
root=Path("/home/qian-qi/heptatorch-work-20261204");repo=root/"heptatorch-float-arg-axis";build=root/"float-arg-native-v1"
payload=json.loads(sys.argv[1])
for relative,item in payload.items():
    path=repo/relative;raw=item["content"].encode();assert hashlib.sha256(raw).hexdigest()==item["sha256"];compile(raw,str(path),"exec")
    with path.open("xb") as stream: stream.write(raw)
out=root/"float-arg-regressions-v1";out.mkdir(exist_ok=False)
tmp=out/"tmp";tmp.mkdir()
os.environ.update(TMPDIR=str(tmp),OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
python=str(root/"toolchain/torch-env/bin/python")
common=["--repository",str(repo),"--candidate",str(build/"native/heptatorch"),"--runtime-source",str(build/"aggregate.hepta"),"--build-report",str(build/"native/build.json"),"--install-report",str(root/"toolchain/pytorch-install.json")]
newcommon=common+["--parent-source",str(root/"unified848-preserve-rog-v1/aggregate.hepta")]
folder=repo/"tools/current_runtime/opt_in_floating_arg_axis"
jobs=[("resources",folder/"resources.py",newcommon),
      ("arg",folder/"regressions.py",newcommon+["--suite","arg"]),
      ("scan",folder/"regressions.py",newcommon+["--suite","scan"]),
      ("count",folder/"regressions.py",newcommon+["--suite","count"]),
      ("logical",folder/"regressions.py",newcommon+["--suite","logical"]),
      ("dispatch",folder/"dispatch.py",newcommon+["--parent-candidate",str(root/"unified848-preserve-rog-v1/native/heptatorch")]),
      ("product",repo/"tools/current_runtime/opt_in_integral_prod_axis/qualify.py",common),
      ("extrema",repo/"tools/current_runtime/opt_in_integral_extrema_axis/qualify.py",common)]
results=[]
for label,path,arguments in jobs:
    command=[python,"-I","-B",str(path),*arguments,"--output",str(out/label)]
    print(json.dumps({"phase":label,"state":"RUNNING"}),flush=True)
    result=subprocess.run(command,capture_output=True)
    (out/(label+".stdout")).write_bytes(result.stdout);(out/(label+".stderr")).write_bytes(result.stderr)
    item={"phase":label,"exit_code":result.returncode,"stdout_tail":result.stdout.decode(errors="replace")[-1200:],"stderr_tail":result.stderr.decode(errors="replace")[-6000:]}
    results.append(item)
    (out/"runner.json").write_text(json.dumps({"state":"RUNNING","results":results},indent=2)+"\n")
    print(json.dumps(item),flush=True)
code=int(any(row["exit_code"]!=0 for row in results))
(out/"runner.json").write_text(json.dumps({"state":"DONE","exit_code":code,"results":results},indent=2)+"\n")
sys.exit(code)
