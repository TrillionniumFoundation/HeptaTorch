import hashlib,importlib.util,json,pathlib,subprocess,sys
P=pathlib.Path
ROOT=P("/tmp/HeptaTorch-inplace2784-pure-source-v1/HeptaTorch")
OUT=P("/tmp/HeptaTorch-inplace2784-pressure-v2-source-check-v1")
HERE=ROOT/"tests/rankn_inplace_not_pressure_v2"
OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 raw=p.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
before={str(p.relative_to(ROOT)):pin(p) for p in ROOT.rglob("*") if p.is_file()}
adapter=load(HERE/"adapter.py","pressure_checked_adapter")
derivations={}
for label,fn,args in [("controls",adapter.controls,()),("native",adapter.derive_native,(False,)),("capture",adapter.derive_native,(True,)),("pure",adapter.derive_replay,(False,)),("capture_pure",adapter.derive_replay,(True,))]:
 module,proof=fn(*args);save(OUT/(label+"-inverse.json"),proof);derivations[label]=proof
resource=load(HERE/"resource.py","pressure_checked_resource")
module,derivations["resource"]=resource.derive();save(OUT/"resource-inverse.json",derivations["resource"])
profile=adapter.controls()[1]["profile"]
need(profile["preserved_attempt"]["actual_vm_size_bytes"]==21921792 and profile["pressure_bytes"]==29360128 and profile["valid_later_output_bytes"]==33554432,"actual explicit quantities")
need(profile["preserved_attempt"]["old_24MiB_limit_applied"] is False and profile["preserved_attempt"]["actual_OOM_status3_observed"] is False,"original failure is never qualification")
processes=[]
for name in ("run.py","capture.py","replay.py","capture_replay.py","resource.py"):
 argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
 (OUT/(name+".stdout")).write_bytes(p.stdout);(OUT/(name+".stderr")).write_bytes(p.stderr)
 need(p.returncode==0 and not p.stderr,(name,p.returncode,p.stderr))
 processes.append(dict(argv=argv,exit_code=p.returncode,stdout=pin(OUT/(name+".stdout")),stderr=pin(OUT/(name+".stderr"))))
plans=[]
for kind,entry,outname in (("native","capture.py","native"),("pure","capture_replay.py","report.json")):
 scope=P("/tmp/HeptaTorch-inplace2784-pressure-v2-"+kind+"-plan-v1")
 argv=[sys.executable,"-I","-S","-B",str(HERE/"resource.py"),"--kind",kind,"--scope",str(scope),"--plan","--",sys.executable,"-I","-S","-B",str(HERE/entry),"--output",str(scope/outname)]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
 (OUT/(kind+"-plan.stdout")).write_bytes(p.stdout);(OUT/(kind+"-plan.stderr")).write_bytes(p.stderr)
 need(p.returncode==0 and not p.stderr and not scope.exists(),("actual resource plan",kind,p.returncode,p.stderr))
 plan=json.loads(p.stdout);need(plan["literal_unqualified_capture"] is True and plan["numerical_qualification_granted_by_resource_wrapper"] is False,"explicit capture qualification boundary")
 limits=plan["profile"]
 need(limits["startup_disk_bytes"]==900000000 and limits["disk_reserve_bytes"]==512<<20 and limits["startup_memory_bytes"]==2<<30 and limits["memory_reserve_bytes"]==512<<20 and limits["group_output_cap_bytes"]==256<<20 and limits["stop_before_group_bytes"]==224<<20 and limits["timeout_seconds"]==3600,"all unchanged outer budgets")
 plans.append(plan);processes.append(dict(argv=argv,exit_code=p.returncode,stdout=pin(OUT/(kind+"-plan.stdout")),stderr=pin(OUT/(kind+"-plan.stderr"))))
need(before=={str(p.relative_to(ROOT)):pin(p) for p in ROOT.rglob("*") if p.is_file()},"every original and new source unchanged")
report=dict(status="PASS_COMPLETE_PRESSURE_V2_WHOLE_SOURCE_INVERSES_AND_REAL_CLI_PLANS",sources=before,derivations=derivations,processes=processes,plans=plans,native_executed=False,Torch_executed=False,complete_build_admission_executed=False,runtime_qualified=False,original_24MiB_failure_retained=True)
save(OUT/"report.json",report)
print(json.dumps(dict(status=report["status"],whole_source_derivations=len(derivations),actual_help_processes=5,actual_plan_processes=2,source_files=len(before),report=pin(OUT/"report.json")),sort_keys=True))
