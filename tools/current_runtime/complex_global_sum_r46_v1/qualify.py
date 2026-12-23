import argparse
from pathlib import Path
exec(compile((Path(__file__).absolute().parent/"common.py").read_bytes(),str(Path(__file__).absolute().parent/"common.py"),"exec"))

import concurrent.futures,copy
p=argparse.ArgumentParser(description="Run unchanged Complex56, scalar64, training8 and composition52 on the rebuilt image")
for name in ("source-proof","cold-report","baseline-native","torch-python","output","source-inputs-sha256"):p.add_argument("--"+name,required=True)
a=p.parse_args();C=inputs(a.source_inputs_sha256);P,sref=proof(Path(a.source_proof).absolute());B,bref=proof(Path(a.cold_report).absolute())
need(P["after"]==C["source61"]and P["client_after"]==C["client14"],"qualified source identity")
need(B["status"]=="PASS_COLD"and B["native_processes"]==44 and B["objects"]==C["objects43"],"actual cold identity")
tree(Path(P["candidate"]),C["source61"]);tree(Path(P["client14"]),C["client14"]);bind(B["native"]["path"],C["native"])
baseline=Path(a.baseline_native).absolute();bind(baseline,C["baseline_native"])
O=Path(a.output).absolute();need(not O.exists(),"fresh actual qualification");O.mkdir(parents=True)
oracle_code="import inspect,json,torch,torch.optim.sgd as s;print(json.dumps(dict(version=torch.__version__,git=torch.version.git_version,source=inspect.getsourcefile(s)),sort_keys=True))"
oracle_argv=[a.torch_python,"-I","-B","-c",oracle_code];t=time.monotonic();oracle=subprocess.run(oracle_argv,capture_output=True,timeout=60)
oref={"argv":oracle_argv,"exit_code":oracle.returncode,"seconds":time.monotonic()-t,"stdout":put(O/"oracle.stdout",oracle.stdout),"stderr":put(O/"oracle.stderr",oracle.stderr),"stdout_EOF":True,"stderr_EOF":True}
put(O/"oracle.PROCESS.json",enc(oref));need(oracle.returncode==0 and not oracle.stderr,"actual Torch discovery");T=json.loads(oracle.stdout)
need(T["version"]==C["torch_version"]and T["git"]==C["torch_git"],"fixed actual Torch build");bind(T["source"],C["torch_sgd_source"])
sumq=json.loads(bind(ROOT/"tests/sum56/REQUEST.json"));old=copy.deepcopy(sumq)
sumq.update(output=str(O/"sum56"),source=sref,client=P["client14"],torch_python=a.torch_python)
sumq["images"]={"candidate":B["native"],"baseline":{"path":str(baseline),**C["baseline_native"]}};sumq["plan"]["owner_path"]=str(ROOT/"helpers/owner_observer.py")
back=copy.deepcopy(sumq)
for k in("output","source","client","torch_python","images"):back[k]=old[k]
back["plan"]["owner_path"]=old["plan"]["owner_path"]
need(back==old and len(sumq["plan"]["cases"])==56,"whole fixed56 inverse")
need(sumq["controller"].encode()==bind(ROOT/"sum56_controller.py")and sumq["worker"].encode()==bind(ROOT/"tests/sum56/worker.py"),"unchanged complete sum worker/controller")
scalar=json.loads(bind(ROOT/"tests/scalar64/REQUEST.json"));prior=copy.deepcopy(scalar)
scalar["torch_python"]=a.torch_python;scalar["torch_source"]=T["source"];scalar["plan"]["owner_path"]=str(ROOT/"helpers/owner_observer.py")
back=copy.deepcopy(scalar);back["torch_python"]=prior["torch_python"];back["torch_source"]=prior["torch_source"];back["plan"]["owner_path"]=prior["plan"]["owner_path"]
need(back==prior and len(scalar["plan"]["cases"])==64,"whole fixed64 inverse")
scalarref=put(O/"bindings/scalar64.json",enc(scalar));contract=ROOT/"tests/parent-sgd-contract.json"
regq={"output":str(O/"regression"),"source":sref,"cold":bref,"contract":{"path":str(contract),**pin(bind(contract))},"scalar_seed":scalarref,"training_seed":str(ROOT/"tests"),"controller":bind(ROOT/"regression_controller.py").decode()}
put(O/"bindings/sum56.json",enc(sumq));put(O/"bindings/regression.json",enc(regq));put(O/"BINDINGS.json",enc({"sum56_whole_inverse":True,"scalar64_whole_inverse":True,"original_worker_controller_predicates":True,"source":sref,"cold":bref,"oracle":T}))
def task(item):
 name,script,q=item
 return name,run(name,ROOT/script,q,O,750)
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:
 procs=dict(ex.map(task,(("sum56","sum56_controller.py",sumq),("regression","regression_controller.py",regq))))
S,sreport=proof(O/"sum56/REPORT.json");R,rreport=proof(O/"regression/REPORT.json")
passed=all(x["exit_code"]==0 for x in procs.values())and S["status"]=="PASS_COMPLEX_SUM56"and S["passed"]==S["total"]==56 and R["status"]=="PASS_ORIGINAL64_8_52"
result={"status":"PASS_PUBLIC_COMPLEX56_SGD64_TRAINING8_COMPOSITION52"if passed else"FAIL_PRESERVED","source":sref,"cold":bref,"native":B["native"],"sum56":sreport,"regression64_8_52":rreport,"passed":passed,"processes":procs,"oracle":T,"source_rebinding_inverses":True,"full_pytorch_rewrite_complete":False}
finish(O,result);sys.exit(0 if passed else 1)
