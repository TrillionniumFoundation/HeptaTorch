#!/usr/bin/env python3
"""Bind one new SGD48 execution after a retained pre-native image-size refusal."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/precision/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1")
C=json.loads("{\"old_worker\":{\"bytes\":9793,\"sha256\":\"ec1ca88eff43000fe6881cf9ca94dc92348055c0b244f7cd69a102d4e8cbff42\",\"git_blob_sha\":\"e5a6ab3f216aa906d7381f02244e947aa5940558\"},\"new_worker\":{\"bytes\":9793,\"sha256\":\"e3f79b74074b3376f918945113fe6dd8160c25ae0b6a46b12241c0830478b43a\",\"git_blob_sha\":\"82e199e82e272646e1db2dcf1322169d413be9ac\"},\"new_generator\":{\"bytes\":10430,\"sha256\":\"5f98a7bfc493dda46fa1d39fe2bc5e58fc9bbde2dc32bc3efe895d17dcfe25b6\",\"git_blob_sha\":\"4191154a415b6b166c698f0b464fd1272d149d00\"},\"relation\":{\"bytes\":43796,\"sha256\":\"ed0e0f1655869a98a047d74e572d22a5892c0dafec435abf369f0a3b4429a1fe\",\"git_blob_sha\":\"d39efd9c5fc720b87fa4ea7e31b2a6e8fd891cb4\"},\"old_request\":{\"bytes\":1371,\"sha256\":\"a642f5a106852ceb1db04e4d8f76650828924a199898a43cb68071f61a437acb\",\"git_blob_sha\":\"42dc6b50cda4361f22f80a37f571774dbd77f6f9\"},\"old_failure\":{\"bytes\":11412,\"sha256\":\"09a7db47ec5b5fdcd07316f29ed9aeb709b459b4c2fdf5381a1231f9f23329c7\",\"git_blob_sha\":\"9184e5252fb4ba58b635d6fc2655fa7b6b509839\"},\"old_terminal\":{\"bytes\":1640,\"sha256\":\"b16d082b4625b5c339eddc32479a49c2a666b884b04fefa1da32fbe713dd4309\",\"git_blob_sha\":\"bd9df663a5477e1c287640981f6829d9845535a0\"}}")
def need(x,m):
 if not x:raise AssertionError(m)
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time();watch={}
 def physical(p):
  need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path");s=p.lstat();return{k:getattr(s,"st_"+k)for k in("dev","ino","mode","size","mtime_ns","ctime_ns")}
 def read(n,w):
  p=R/n;s=physical(p);b=p.read_bytes();need(physical(p)==s and all(pin(b)[k]==v for k,v in w.items()),"complete fixed input "+n);watch[str(p)]=dict(physical=s,content=pin(b));return b
 def put(n,b):
  p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
  need(p.read_bytes()==b,"whole output readback");return dict(path=str(p),**pin(b))
 old=read("CHECK_NATIVE_API48.py",C["old_worker"]).decode();new=read("unique48-controls-v2/CHECK_NATIVE_API48.py",C["new_worker"]).decode();g=read("BIND_INSTALLED_REGRESSIONS.corrected.v2.py",C["new_generator"]).decode();rel=json.loads(read("unique48-controls-v2/COMPLETE_INLINE_BINDING_REPAIR.json",C["relation"]))
 need(rel["worker"]["before"]["source"]==old and rel["worker"]["after"]["source"]==new,"whole actual source relation")
 for item in("worker","generator"):
  q=rel[item];v=q["after"]["source"]
  for e in reversed(q["edits"]):need(v.count(e["after"])==1,"one exact inverse");v=v.replace(e["after"],e["before"])
  need(v==q["before"]["source"],"full inverse "+item)
 need(g==rel["generator"]["after"]["source"],"full corrected generator")
 call=[x.value for x in ast.walk(ast.parse(g))if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="unique"for t in x.targets)]
 need(len(call)==1 and isinstance(call[0],ast.Call)and isinstance(call[0].func,ast.Name)and call[0].func.id=="derive","actual generator unique48 binding")
 need(len(call[0].args)==4,"complete derive arguments")
 args=[ast.literal_eval(call[0].args[0]),ast.literal_eval(call[0].args[1]),None,ast.literal_eval(call[0].args[3])]
 node=call[0].args[2];need(isinstance(node,ast.Call)and isinstance(node.func,ast.Name)and node.func.id=="dict"and not node.args and [k.arg for k in node.keywords]==["bytes","sha256"],"exact fixed dict keyword pin expression")
 args[2]={k.arg:ast.literal_eval(k.value)for k in node.keywords};built=read(args[1],args[2]).decode()
 for a,b in args[3]:need(built.count(a)==1,"generator identity substitution");built=built.replace(a,b)
 need(built==new,"corrected generator produces exact actual v2 worker")
 oa=ast.parse(old);na=ast.parse(new);ast.parse(g)
 oldfn={x.name:ast.get_source_segment(old,x)for x in oa.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name!="main"}
 newfn={x.name:ast.get_source_segment(new,x)for x in na.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name!="main"}
 need(oldfn==newfn,"every original numeric/stream/helper function unchanged")
 f=json.loads(read("actual-unique48-v1/result/REPORT.json",C["old_failure"]));t=json.loads(read("actual-unique48-v1/TERMINAL.json",C["old_terminal"]))
 need(f["status"]=="FAIL"and f["native_executed"]is False and len(f["cases"])==0 and t["exit_code"]==1 and t["child_reaped"]is True and t["stdout_eof"]is True and t["stderr_eof"]is True,"original pre-native refusal retained")
 qraw=read("REQUEST_UNIQUE48.json",C["old_request"]);q=json.loads(qraw);before=json.loads(qraw)
 need(q["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"all original limits")
 q["worker"]=dict(path=str(R/"unique48-controls-v2/CHECK_NATIVE_API48.py"),**C["new_worker"])
 pos=q["arguments"].index("--output")+1;need(q["arguments"][pos]==str(R/"actual-unique48-v1/result"),"one original output")
 q["arguments"][pos]=str(R/"actual-unique48-v2/result")
 need(not(R/"actual-unique48-v2").exists(),"fresh process output")
 rev=json.loads(enc(q));rev["worker"]=before["worker"];rev["arguments"][pos]=before["arguments"][pos];need(enc(rev)==enc(before),"complete request inverse only worker/output")
 read("basis/CASES48.json",dict(bytes=24804,sha256="a143628f3aec2cee12f979dbe22ede574ecaacec2c4345aaf7097aa638fcc6e6"))
 manifest=json.loads(read("installed-v1/RELEASE.json",dict(bytes=60512,sha256="26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac")))
 need(len(manifest["files"])==130,"full130 installed")
 for item in manifest["files"]:read("installed-v1/"+item["path"],{k:item[k]for k in("bytes","sha256","git_blob_sha")})
 row=put("REQUEST_UNIQUE48.v2.json",enc(q))
 relation=dict(schema="heptatorch.current8b83-installed48.v2-request-inverse.v1",before_utf8=qraw.decode(),after_utf8=enc(q).decode(),before=pin(qraw),after=pin(enc(q)),whole_reverse_equal=True,only_worker_identity_and_fresh_output_changed=True);put("unique48-controls-v2/COMPLETE_REQUEST_INVERSE.json",enc(relation))
 for p,w in watch.items():need(physical(Path(p))==w["physical"] and pin(Path(p).read_bytes())==w["content"]and physical(Path(p))==w["physical"],"complete final input readback")
 report=dict(schema="heptatorch.current8b83-installed48.v2-preparation.v1",status="PASS_EXACT_IMAGE_SIZE_REPAIR_GENERATOR_AND_ALL130_INSTALLED_INPUTS",whole_inputs=watch,request=row,unchanged_numeric_function_count=len(oldfn),old_actual_pre_native_failure_preserved=True,new_native_execution=False,Torch_execution=False,limits=q["limits"],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,preparation_limits=dict(CPU=10,alarm=15,outer=20,AS=256<<20,nice=19))
 put("unique48-controls-v2/REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],request=row,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"]),sort_keys=True),flush=True);signal.alarm(0)
if __name__=="__main__":main()
