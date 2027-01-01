#!/usr/bin/env python3
"""Make one native20 request after exact source-control and actual native65 readback admissions."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXPECTED=json.loads(r'''{"native-controls-v1/CHECK_NATIVE_ADAM_F64_RANK64_20.v1.py":{"bytes":24371,"sha256":"dd61a8e73ba72c293aba14bab430c17672a6178bc23ee354c7249b4d6c8f7db7","git_blob_sha":"20642d0f600136eb8c3bc1409fdd9029bd938156"},"native-controls-v1/RUN_NATIVE_ADAM_F64_RANK64_20_ONCE.v1.py":{"bytes":4530,"sha256":"0460865599c986d9286179acfd0c03bec456c3422bf8ac1e8b719d715dbe3e4e","git_blob_sha":"75de3add4a97e563dab055d6dd10eda7ab5b18cc"},"native-controls-v1/READ_COMPLETE_F64_RANK64_NATIVE_BINDING.v1.py":{"bytes":12152,"sha256":"17976ea910efe85aa019fef4e1118ce76324087f659afb7e02060c2638dfd7f3","git_blob_sha":"dfd757730ff4729bc8183474a54dbda619bc79c7"},"native-controls-v1/COMPLETE_NATIVE20_CONTROL_INVERSES.json":{"bytes":96362,"sha256":"faafec71cb0c66d493598b02ca9469c900d5d553286995ed0055c65c97a7cff7","git_blob_sha":"84bab8371682c78b4383636db1b2d08fca4dfb85"},"native-controls-v1/ROOT_FIXED_NATIVE65_CONFIG.json":{"bytes":1266,"sha256":"002a5f4cdc735080b476666fe71c10243a4b74a56078d4d4a330371f90e2d713","git_blob_sha":"96a178cbf415d0e5cb6870ff2cbbd2b441f6e0d3"},"native-controls-v1/PROC_EXIT_NATIVE_HELPERS.v2.py":{"bytes":43508,"sha256":"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13","git_blob_sha":"3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73"},"native-controls-v1/PROC_EXIT_PIPE_SUPERVISOR.v2.py":{"bytes":15402,"sha256":"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739","git_blob_sha":"dcbb9f2de2d228f84c61bae4fe348a97aee0ad07"},"client-source-v1/CLIENT14_MANIFEST.json":{"bytes":2683,"sha256":"301bc3429637d2f37d610bc9de4faa8da1feaac4b27affcd6d9c6dae49330ca4","git_blob_sha":"cdbb4b07e5edcd98d6858f0fcb8b9ae09761ba95"},"fixed-inputs-v1/PREDECLARED_F64_RANK64_20.json":{"bytes":46377,"sha256":"4f001b10387c0de22473d329ffdf5764aa964e09e17ce8681db14de2c7c867b4","git_blob_sha":"5c4f1b18702bfec7f4bd67f88894e45d13b6319d"},"fixed-inputs-v1/FIXED_REFERENCE20_REPORT.json":{"bytes":2230675,"sha256":"b189905c0ce527d502467b84e0b3b8536ed56a60453f7ef687c11e0cce2648c0","git_blob_sha":"2938b12901d87de962ccc3f25516ac71279159c0"},"image-binding-v1/NATIVE_IMAGE_BINDING.json":{"bytes":276477,"sha256":"56c20bebfdb9e6239061773ca6f739fcf036ce584f4deb318f2f33e0fa7191f5","git_blob_sha":"b38db3f0eef9cc23987948ce759eeebce423b4c6"},"image-binding-v1/REPORT.json":{"bytes":164915,"sha256":"42208498c768cd65e3ea571d1f76c8ee528fb85be41eef21c17658eab69d6bbb","git_blob_sha":"de5cbb99adc21681ff5dfaca843651e7c479984b"},"actual-image-binding-v1/TERMINAL.json":{"bytes":1600,"sha256":"eeb2419b65e31d816396c212004f04dbb89ea65d65f19fb9d0995d1c1103b215","git_blob_sha":"74fb900e20e937228926167e149ffa2cd1cf2118"}}''')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input");s=p.stat();return tuple(getattr(s,"st_"+k)for k in("dev","ino","mode","size","mtime_ns","ctime_ns"))
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.monotonic();cpu=time.process_time()
 need(not(ROOT/"actual-native20-v1").exists(),"new application identity only")
 bodies={};watch=[]
 for rel,w in EXPECTED.items():
  p=ROOT/rel;s=physical(p);b=p.read_bytes();need(pin(b)==w and physical(p)==s,"complete exact preparation input "+rel)
  bodies[rel]=b;watch.append(dict(path=str(p),physical=s,content=w))
 inv=json.loads(bodies["native-controls-v1/COMPLETE_NATIVE20_CONTROL_INVERSES.json"]);need(len(inv["relations"])==3,"all three complete original control relations");same_functions=[]
 for r in inv["relations"]:
  original=r["before_utf8"];new=r["after_utf8"];need(pin(original.encode())==r["before"] and pin(new.encode())==r["after"],"whole full original/new source pins")
  need(bodies["native-controls-v1/"+r["path"]]==new.encode(),"exact actual control source")
  value=original
  for h in r["edits"]:need(value.count(h["before"])==h["count"],"forward complete hunk");value=value.replace(h["before"],h["after"])
  need(value==new,"complete forward")
  for h in reversed(r["edits"]):need(value.count(h["after"])==h["count"],"inverse complete hunk");value=value.replace(h["after"],h["before"])
  need(value==original,"complete inverse")
  oa,na=ast.parse(original),ast.parse(new);compile(new,r["path"],"exec",dont_inherit=True,optimize=0)
  def fs(tree,text):return{n.name:ast.get_source_segment(text,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!="main"}
  of,nf=fs(oa,original),fs(na,new);need(of==nf,"all complete numerical/session/trace helpers unchanged")
  same_functions.append(dict(control=r["path"],functions=[dict(name=n,content=pin(t.encode()))for n,t in sorted(of.items())]))
 binding=json.loads(bodies["image-binding-v1/NATIVE_IMAGE_BINDING.json"]);br=json.loads(bodies["image-binding-v1/REPORT.json"]);bt=json.loads(bodies["actual-image-binding-v1/TERMINAL.json"])
 need(br["status"]=="PASS_READONLY_COMPLETE113_NATIVE65_BINDING" and br["image_binding"]==pin(bodies["image-binding-v1/NATIVE_IMAGE_BINDING.json"]),"real complete source113/native65 binding")
 need(bt["original_resource_gate_pass"]is True and bt["exit_code"]==0 and bt["stdout_EOF"] and bt["stderr_EOF"] and bt["reaped"] and bt["retry_count"]==0 and not bt["outer_timeout"] and bt["child_total_CPU_seconds"]<=10 and bt["elapsed_seconds"]<=20,"actual bounded reader terminal")
 need(binding["schema"]=="heptatorch.adam-f64-rank64.native65-image-binding.v1" and binding["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING" and binding["completed_native_processes"]==65 and binding["source_units"]==64 and binding["objects_reused"]is False and binding["native_application_execution_inherited"]is False,"new source identity and no inherited applications")
 cfg=json.loads(bodies["native-controls-v1/ROOT_FIXED_NATIVE65_CONFIG.json"])
 for role in("runtime","profile","image"):need(all(binding[role]["content"][k]==v for k,v in cfg[role].items()),"fixed root-v2 "+role)
 need(binding["source_counts"]==cfg["counts"] and binding["image"]["path"]==str(Path(cfg["cold"])/"heptatorch"),"fixed image path and counts")
 cm=json.loads(bodies["client-source-v1/CLIENT14_MANIFEST.json"]);need(len(cm)==14,"exact14 candidate modules")
 for name,w in cm.items():
  p=ROOT/"client-source-v1/client/heptatorch"/name;s=physical(p);b=p.read_bytes();need(pin(b)==w and physical(p)==s,"complete candidate client body")
  watch.append(dict(path=str(p),physical=s,content=w))
 plan=json.loads(bodies["fixed-inputs-v1/PREDECLARED_F64_RANK64_20.json"]);reference=json.loads(bodies["fixed-inputs-v1/FIXED_REFERENCE20_REPORT.json"])
 need(len(plan["cases"])==len(reference["cases"])==20 and reference["completed_stages"]==180 and reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL20_ADAM_F64_RANK64_LIFECYCLES_ONLY","complete20/180 fixed reference")
 need(all(x==y["spec"] and x["case"]==i and x["dtype"]==4 and x["rank"]in(5,17,64) for i,(x,y)in enumerate(zip(plan["cases"],reference["cases"]))),"exact ordinary high-rank case source")
 control_inputs=[]
 for rel in EXPECTED:
  if rel!="native-controls-v1/CHECK_NATIVE_ADAM_F64_RANK64_20.v1.py":control_inputs.append(dict(path=str(ROOT/rel),content=EXPECTED[rel]))
 limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
 wp=ROOT/"native-controls-v1/CHECK_NATIVE_ADAM_F64_RANK64_20.v1.py";binding_path=ROOT/"image-binding-v1/NATIVE_IMAGE_BINDING.json"
 request=dict(schema="heptatorch.adam-f64-rank64.native20-request.v1",cohort=dict(cases=20,stages=180),kind="candidate-native",worker=dict(path=str(wp),content=EXPECTED["native-controls-v1/CHECK_NATIVE_ADAM_F64_RANK64_20.v1.py"]),control_inputs=control_inputs,limits=limits,expected_worker_status="PASS_ACTUAL_NATIVE_ADAM_F64_RANK64_20_ALL180_FIXED_TORCH_STAGES",worker_report_path=str(ROOT/"actual-native20-v1/result/REPORT.json"),arguments=["--client",str(ROOT/"client-source-v1/client"),"--client-manifest",str(ROOT/"client-source-v1/CLIENT14_MANIFEST.json"),"--image",binding["image"]["path"],"--binding",str(binding_path),"--binding-sha256",EXPECTED["image-binding-v1/NATIVE_IMAGE_BINDING.json"]["sha256"],"--plan",str(ROOT/"fixed-inputs-v1/PREDECLARED_F64_RANK64_20.json"),"--reference",str(ROOT/"fixed-inputs-v1/FIXED_REFERENCE20_REPORT.json"),"--output",str(ROOT/"actual-native20-v1/result")])
 for w in watch:
  p=Path(w["path"]);need(physical(p)==w["physical"] and pin(p.read_bytes())==w["content"] and physical(p)==w["physical"],"all control/client/reference identities unchanged")
 raw=enc(request);put(ROOT/"NATIVE20_REQUEST.v1.json",raw)
 report=dict(schema="heptatorch.adam-f64-rank64.native20.request-preflight.v1",status="PASS_COMPLETE_CONTROL_INVERSES_ALL_NUMERICAL_BODIES_AND_ACTUAL_NATIVE65_INPUTS",native_executed=False,Torch_executed=False,source_VM_executed=False,reference_bytes_not_reserialized=True,complete_unchanged_functions=same_functions,whole_inputs=watch,request=pin(raw),root_v2_runtime=cfg["runtime"],image=cfg["image"],source_counts=cfg["counts"],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=256<<20,nice=19))
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original preparation limits");put(ROOT/"NATIVE20_REQUEST_REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","request","CPU_seconds","wall_seconds")}),flush=True);signal.alarm(0)
if __name__=="__main__":main()
