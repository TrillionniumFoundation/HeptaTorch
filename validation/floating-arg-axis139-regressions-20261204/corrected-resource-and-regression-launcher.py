import hashlib,importlib.util,json,os,resource,subprocess,sys,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[-2:]))
root=Path("/home/qian-qi/heptatorch-work-20261204");repo=root/"heptatorch-float-arg-axis";build=root/"float-arg-native-v1"
assert subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()=="89aff51164fdd51eaaa593e6387b4a5675b39cb1"
item=json.loads(sys.argv[1]);raw=item["content"].encode();assert hashlib.sha256(raw).hexdigest()==item["sha256"]
folder=repo/"tools/current_runtime/opt_in_floating_arg_axis";path=folder/"regression_resources.py"
compile(raw,str(path),"exec")
with path.open("xb") as stream:stream.write(raw)
out=root/"float-arg-regressions-v2";out.mkdir(exist_ok=False)
tmp=out/"tmp";tmp.mkdir();os.environ.update(TMPDIR=str(tmp),OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
spec=importlib.util.spec_from_file_location("fixed139_parent_for_extra_runs",folder/"qualify.py");q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
a=types.SimpleNamespace(repository=repo,candidate=build/"native/heptatorch",runtime_source=build/"aggregate.hepta",parent_source=root/"unified848-preserve-rog-v1/aggregate.hepta",build_report=build/"native/build.json")
modules=q.dependencies(a);admission=q.source_admission(a,modules)
(out/"source-admission.json").write_text(json.dumps(admission,indent=2,sort_keys=True)+"\n")
python=str(root/"toolchain/torch-env/bin/python")
common=["--repository",str(repo),"--candidate",str(a.candidate),"--install-report",str(root/"toolchain/pytorch-install.json")]
extended=common+["--runtime-source",str(a.runtime_source),"--build-report",str(a.build_report),"--parent-source",str(a.parent_source)]
jobs=[
("product",repo/"tools/current_runtime/opt_in_integral_prod_axis/qualify.py",common),
("extrema",repo/"tools/current_runtime/opt_in_integral_extrema_axis/qualify.py",common),
("product-resources",repo/"tools/current_runtime/opt_in_integral_prod_axis/resources.py",common),
("count-resources",repo/"tools/current_runtime/opt_in_count_nonzero/resources.py",common),
("arg-resources",path,extended+["--kind","arg"]),
("scan-resources",path,extended+["--kind","scan"])]
results=[]
for label,program,arguments in jobs:
    command=[python,"-I","-B",str(program),*arguments,"--output",str(out/label)]
    print(json.dumps({"phase":label,"state":"RUNNING","program":str(program)}),flush=True)
    result=subprocess.run(command,capture_output=True)
    (out/(label+".stdout")).write_bytes(result.stdout);(out/(label+".stderr")).write_bytes(result.stderr)
    row={"phase":label,"exit_code":result.returncode,"stdout_tail":result.stdout.decode(errors="replace")[-1000:],"stderr_tail":result.stderr.decode(errors="replace")[-6000:]}
    results.append(row);(out/"runner.json").write_text(json.dumps({"state":"RUNNING","results":results},indent=2)+"\n")
    print(json.dumps(row),flush=True)
assert q.source_admission(a,modules)==admission
code=int(any(row["exit_code"]!=0 for row in results))
(out/"runner.json").write_text(json.dumps({"state":"DONE","exit_code":code,"results":results},indent=2)+"\n")
sys.exit(code)
