import pathlib,json,hashlib,sys,stat,subprocess,traceback
W=pathlib.Path("/home/qq/HeptaTorch-work");P=W/"r46-f64-normalization-saved24-publication-v1";R=P/"candidate-41d3-v1";T=W/"r46-f64-normalization-native-numeric-v1/source-v5"
SHA="41d3ce9eeab2d438134a138813349cb1465422b776cfb2f5a6de735b4ede314b";STAT=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def bind(p,e=None):
 p=pathlib.Path(p);s=p.stat();b=p.read_bytes();z=p.stat();assert all(getattr(s,k)==getattr(z,k) for k in STAT)
 row=dict(path=str(p),fields={k:str(getattr(z,k)) for k in STAT},**pin(b))
 if e:assert pin(b)=={k:e[k] for k in("bytes","sha256")}
 if str(p) in watch:assert row==watch[str(p)]
 watch[str(p)]=row;return b
def put(name,x):
 b=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode();p=R/name
 with p.open("xb") as f:f.write(b)
 return dict(path=str(p),**pin(b))
report=dict(status="RUNNING",schema="heptatorch.f64-normalization.saved24.candidate-41d3.r46.v1",cases=24,image=dict(bytes=16007168,sha256=SHA))
try:
 sp=json.loads(bind(T/"SOURCE_PROOF.json",dict(bytes=317728,sha256="3106a682bf2c72de9b36c72bd09f37146563bd7c6ffadd29f3e1b7e22263646b")))
 assert len(sp["after"])==67 and len(sp["client_after"])==14
 for n,row in sp["after"].items():bind(T/"candidate"/n,row)
 for n,row in sp["client_after"].items():bind(T/"client14"/n,row)
 bind(T/"cold-v1/heptatorch",dict(bytes=16007168,sha256=SHA))
 controls={"PLAN.json":dict(bytes=10372,sha256="e1ed1bf957a30bb4073f53e0433afe2616a97be2a42fb85d5e1b56e68b59e024"),"worker.py":dict(bytes=9185,sha256="fe48872e6798b9b7d8c27295d6110f1da240007ef6627337f57cb53f752854e7"),"compare.py":dict(bytes=2498,sha256="733d6728c76427ce56aa67a0ea34974ab027c50a0452cea54a1379116d3a0c35")}
 for n,row in controls.items():bind(P/"inputs"/n,row)
 plan=bind(P/"inputs/PLAN.json");j=json.loads(plan);assert len(j["cases"])==24
 bind(j["owner_path"],dict(bytes=14175,sha256="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"))
 reference=P/"reference-v1/actual/REPORT.json";bind(reference,dict(bytes=273930,sha256="6ff229e77dc63c568cf5e058ea75b2f6a186ebb7ca4a67199f06f5cca4fa7a08"))
 cmd=["/usr/bin/python3","-I","-B","-S",str(P/"inputs/worker.py"),"--backend","native","--output",str(R/"actual"),"--image",str(T/"cold-v1/heptatorch"),"--client",str(T/"client14"),"--expected",SHA]
 with(R/"stdout.log").open("xb")as out,(R/"stderr.log").open("xb")as err:p=subprocess.run(cmd,input=plan,stdout=out,stderr=err,timeout=600)
 report["process"]=dict(command=cmd,exit_code=p.returncode)
 n=json.loads(bind(R/"actual/REPORT.json"));assert p.returncode==0 and n["observed"]==n["native_sessions"]==len(n["cases"])==24 and not n["native_imported_oracle_modules"]
 for row in n["cases"]:assert row["audit"]is True and row["ownership"]["only_descriptor_pages_remain"]is True and row["replay"]["all_wire_bytes_equal"]is True
 cmd=["/usr/bin/python3","-I","-B","-S",str(P/"inputs/compare.py"),"--reference",str(reference),"--native",str(R/"actual/REPORT.json"),"--plan",str(P/"inputs/PLAN.json"),"--output",str(R/"COMPARISON.json")]
 with(R/"compare.stdout.log").open("xb")as out,(R/"compare.stderr.log").open("xb")as err:p=subprocess.run(cmd,stdout=out,stderr=err,timeout=60)
 comp=json.loads(bind(R/"COMPARISON.json"));assert comp["cases"]==24 and p.returncode==(0 if comp["passed"]==24 else 1)
 report.update(status="PASS_FIXED24"if comp["passed"]==24 else"FAIL_FIXED24_COMPARISON",passed=comp["passed"],comparison=dict(path=str(R/"COMPARISON.json"),**pin((R/"COMPARISON.json").read_bytes())),actual=dict(path=str(R/"actual/REPORT.json"),**pin((R/"actual/REPORT.json").read_bytes())),compare_process=dict(command=cmd,exit_code=p.returncode),original_controls_unchanged=True,all24_owner_and_full_replay=True,Torch_reference_reexecuted=False,source67_client14_bound=True)
except BaseException as exc:
 report.update(status="FAIL_CLOSED",error=str(exc),traceback=traceback.format_exc())
finally:
 for p in list(watch):bind(p)
 report["all_inputs"]=put("ALL_INPUTS.json",dict(files=len(watch),members=watch,all_full_bytes_and_nine_fields_unchanged=True))
 info=put("REPORT.json",report);print(json.dumps(dict(status=report["status"],passed=report.get("passed"),error=report.get("error"),report=info)),flush=True)
if report["status"]!="PASS_FIXED24":raise SystemExit(1)
