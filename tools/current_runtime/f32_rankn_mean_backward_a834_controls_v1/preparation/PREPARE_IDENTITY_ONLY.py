import ast,hashlib,importlib.util,json,os,resource,signal,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
cpu=time.process_time();wall=time.monotonic()
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-ona834-r76-v1")
Q.mkdir(exist_ok=False);D=Q/"preparation";D.mkdir();controls=Q/"controls";controls.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),content=pin(b))
def need(v,m):
 if not v:raise AssertionError(m)
report=dict(schema="heptatorch.mean-backward12.a834.identity-preparation-readonly.v1",status="FAIL",native_executed=False,reference_executed=False,source_VM_executed=False,files=[],limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19))
try:
 raw=sys.stdin.buffer.read();need(pin(raw)=={"bytes":626442,"sha256":"2fa630787205da47fb13c7fb22fd4814a3d60c1dd80a1bad118b9a60a782e979","git_blob_sha":"6b185d05e2367e505f0f42e9a393c18daba999e2"},"frozen full preparation input")
 payload=json.loads(raw);before=json.loads(payload["old_request_raw"]);q=json.loads(payload["new_request_raw"])
 need(pin(payload["old_request_raw"].encode())=={"bytes":7948,"sha256":"34c6ac544e3c62720b2e38953781217654d2b05338ea53d259c179734385b2e3","git_blob_sha":"611ca5a410aa54be473b4c4187c7f9c355029d34"},"frozen original request")
 need(pin(payload["new_request_raw"].encode())=={"bytes":7984,"sha256":"97d93c9acf92b1d0e7227440ea33b4977dd3c29381ac55365c01db084359d457","git_blob_sha":"86ec0e5bf0da7294af55851b43c275a599661b54"},"frozen new request")
 rel=json.loads(payload["identity_relation_raw"]);need(pin(payload["identity_relation_raw"].encode())=={"bytes":100557,"sha256":"31b11fef7fd1819afdb4bf4459c6a3cd23310acc13b00a9b965f18203e19e396","git_blob_sha":"0fd483b1ff116421bb10243793308b5d2c589806"},"frozen full identity inverse")
 old_worker=Path(before["worker"]["path"]).read_bytes();need(pin(old_worker)==before["worker"]["content"],"whole original worker")
 worker=payload["new_worker_raw"].encode();need(pin(worker)==q["worker"]["content"],"whole new worker")
 old_text=old_worker.decode();text=old_text
 for e in rel["worker"]["edits"]:
  need(text.count(e["before"])==e["occurrences"]==1,"unique identity edit")
  text=text.replace(e["before"],e["after"])
 need(text.encode()==worker,"complete forward worker")
 for e in reversed(rel["worker"]["edits"]):
  need(text.count(e["after"])==1,"unique inverse identity edit");text=text.replace(e["after"],e["before"])
 need(text==old_text,"complete inverse worker")
 old_ast=ast.parse(old_text);new_ast=ast.parse(worker.decode())
 oldf={n.name:ast.get_source_segment(old_text,n)for n in old_ast.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 newf={n.name:ast.get_source_segment(worker.decode(),n)for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 need(oldf.keys()==newf.keys(),"all original worker functions")
 need(all(oldf[n]==newf[n]for n in oldf if n!="main"),"all non-main functions byte identical")
 need(oldf["main"].replace(rel["worker"]["edits"][-1]["before"],rel["worker"]["edits"][-1]["after"])==newf["main"],"main only client schema identity")
 for row in payload["copies"]:
  b=Path(row["before"]).read_bytes();need(pin(b)==row["content"],"whole original fixed control")
  report["files"].append(write(Path(row["after"]),b))
 report["files"].append(write(Path(q["worker"]["path"]),worker))
 report["files"].append(write(Q/"REQUEST.json",payload["new_request_raw"].encode()))
 report["files"].append(write(D/"COMPLETE_IDENTITY_RELATION.json",payload["identity_relation_raw"].encode()))
 report["files"].append(write(D/"COMPLETE_CLIENT_RELATION.json",payload["client_relation_raw"].encode()))
 def imp(name,path):
  sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
 hp=controls/"PROC_EXIT_NATIVE_HELPERS.v2.py";P=imp("fixed_readonly_binding_helpers",hp)
 bound_before=[]
 for row in q["control_inputs"]:
  got=P.binding(Path(row["path"]));need(got["content"]==row["content"],"complete control input");bound_before.append(got)
 br=json.loads(Path(q["image_binding"]["path"]).read_bytes());machine=json.loads(Path(q["machine"]["path"]).read_bytes())
 need(br["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING"and br["schema"]==q["image_binding_schema"]=="heptatorch.exacta8345543.native65-image-binding.v1","exact actual binding")
 need(br["runtime"]["content"]["sha256"]=="a8345543ca97ba779bb4bd0491c7f556b665f2f2691d749af9f45e06b3a70217"and br["profile"]["content"]["sha256"]=="22b74f8d548d7651bc669824413e88229593ffa3b3e0afef806f85af6630028a","exact source/profile")
 need(br["source_counts"]==dict(blocks=46102,functions=4756,instructions=219530,units_planned=64)and P.strict_equal(br["original14_limits"],P.ORIGINAL14),"complete counts and unchanged14")
 need(br["source_units"]==64 and br["completed_native_processes"]==65 and br["objects_reused"]is False and br["native_application_execution_inherited"]is False,"actual65")
 need({k:br["image"]["content"][k]for k in("bytes","sha256")}==q["expected_image"]==dict(bytes=16560128,sha256="520c2cffb9c7c1872567754536fa6ce07e7e6a22375da36f523fbd71bc8a516b"),"exact actual image")
 need(len(br["checked_inputs"])==q["checked_inputs_count"]==316 and len({r["path"]for r in br["checked_inputs"]})==316,"all316")
 for row in br["checked_inputs"]:
  got=P.binding(Path(row["path"]));need(got["content"]==row["content"]and list(got["physical"])==row["physical"],"actual complete content and exact physical integers")
  bound_before.append(got)
 need(machine["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and machine["native"]["sha256"]==q["expected_image"]["sha256"]and machine["imported_call_occurrences"]==28348 and machine["all64_machine_frames_decoded"]is True,"same-image actual MACHINE")
 pp=Path(br["profile"]["path"]);profile=json.loads(pp.read_bytes())
 all113={str(pp.parent/n)for n in profile["files"]}|{str(pp),str(pp.parent/profile["builder"]["path"]),str(pp.parent/profile["stack_inspector"]["path"])}
 need(len(all113)==113 and all113<={r["path"]for r in br["checked_inputs"]},"all113 explicitly bound")
 manifest=json.loads(Path(q["client_manifest"]["path"]).read_bytes());client=Path(q["client"]);cm=json.loads(payload["client_relation_raw"])
 need(manifest["schema"]=="heptatorch.client16.rankn-mean-scalar-f64-seed.v1"and len(manifest["files"])==16,"complete new client16")
 need(set(manifest["files"])=={p.relative_to(client).as_posix()for p in(client/"heptatorch").rglob("*.py")},"complete client population")
 for name,content in manifest["files"].items():
  p=client/name;got=P.binding(p);need(got["content"]==content,"whole current client");bound_before.append(got);ast.parse(p.read_bytes())
 tensor=(client/"heptatorch/_tensor.py").read_text();need(tensor==cm["tensor_after"]["complete_text"],"whole final Tensor")
 bt=cm["tensor_before"]["complete_text"];delta=cm["only_changed_method"];need(bt.replace(delta["before"],delta["after"])==tensor and tensor.replace(delta["after"],delta["before"])==bt,"only complete clone body differs")
 for f in cm["preserved_methods"]:need(f["complete_body"]in bt and f["complete_body"]in tensor,"full mean/grad method preserved")
 old_manifest=json.loads(Path(before["client_manifest"]["path"]).read_bytes())
 need(all(old_manifest["files"][n]==content for n,content in manifest["files"].items()if n!="heptatorch/_tensor.py"),"other15 full modules unchanged")
 need(q["limits"]==before["limits"]and q["cohort"]==before["cohort"]and q["plan"]["content"]==before["plan"]["content"]and q["reference"]["content"]==before["reference"]["content"],"all original contracts/reference")
 bound_after=[P.binding(Path(r["path"]))for r in bound_before];need(bound_after==bound_before,"all complete inputs and physical integers stable")
 report.update(status="PASS_IDENTITY_ONLY_MEAN_BACKWARD12_CONTROLS_AND_ALL_INPUTS",whole_worker_non_main_functions=sorted(n for n in oldf if n!="main"),worker_identity_edits=7,request_identity_value_edits=len(rel["request"]["value_path_edits"]),all_original_case_and_bit_algorithms_unchanged=True,control_roles=len(q["control_inputs"]),source_native_inputs=316,source_package_inputs=113,client_files=16,input_bindings_before=bound_before,input_bindings_after=bound_after,request=pin(payload["new_request_raw"].encode()),outer_byte_identical=True)
except BaseException as e:
 report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-wall
 if report["CPU_seconds"]>10 or report["wall_seconds"]>15:report["status"]="FAIL_ORIGINAL_PREPARATION_RESOURCE_BOUND"
 rp=write(D/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],REPORT=rp,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
