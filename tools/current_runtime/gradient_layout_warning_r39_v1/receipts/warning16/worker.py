import argparse,importlib,importlib.util,json,os,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--mode",choices=("torch","native"),required=True);p.add_argument("--plan",type=Path,required=True);p.add_argument("--observer",type=Path,required=True);p.add_argument("--index",type=int,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--profile",type=Path);a=p.parse_args()
assert sys.flags.isolated and sys.flags.dont_write_bytecode
a.output.mkdir(parents=True,exist_ok=False);case=json.loads(a.plan.read_bytes())[a.index]
spec=importlib.util.spec_from_file_location("warning_observer",a.observer);observer=importlib.util.module_from_spec(spec);spec.loader.exec_module(observer)
process={"pid":str(os.getpid()),"argv":list(sys.orig_argv),"cwd":str(Path.cwd()),"executable":sys.executable,"mode":a.mode}
if a.mode=="torch":
 assert not sys.flags.no_site
 import torch as api
 api.set_num_threads(1);api.set_num_interop_threads(1);api.manual_seed(1729);api.backends.mkldnn.enabled=False;api.use_deterministic_algorithms(True)
 assert api.__version__=="2.15.0+cpu"and api.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 assert Path(api.__file__).resolve()==Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/lib/python3.12/site-packages/torch/__init__.py")
 assert api.backends.cpu.get_cpu_capability()=="AVX2"
 process.update(torch_version=api.__version__,torch_git=api.version.git_version,torch_module=str(Path(api.__file__).resolve()))
else:
 assert sys.flags.no_site
 profile=json.loads(a.profile.read_bytes());sys.path.insert(0,str(Path(profile["bindings"]).parent));api=importlib.import_module("heptatorch")
 spec=importlib.util.spec_from_file_location("fixed_runner",Path("/var/tmp/HeptaTorch-contiguous-r38-v1/frozen-v2/source/runner.py"));runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
 image=profile["products"]["image"]
rows=[];transports=[]
for index,group in enumerate(case["groups"]):
 if a.mode=="torch":row=observer.observe(api,None,group)
 else:
  trace=a.output/("trace-"+str(index))
  with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace)as session:row=observer.observe(api,session,group)
  transports.append(runner.protocol(trace))
 rows.append(row)
result={"semantic":{"case_id":case["id"],"groups":[x["semantic"]for x in rows]},"native_checks":[{"group":i,**c}for i,x in enumerate(rows)for c in x["native_checks"]],"transports":transports,"process":process}
raw=(json.dumps(result,sort_keys=True,allow_nan=False)+"\n").encode();(a.output/"observation.json").open("xb").write(raw);sys.stdout.buffer.write(raw)
