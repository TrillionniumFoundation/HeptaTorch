"""Create-only exact paired128 controls and validate complete inverses; no native execution."""
import argparse,ast,copy,hashlib,io,json,os,stat,sys,time,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)==e,str(p)
 return b.decode()
def put(p,raw):
 b=raw.encode()if isinstance(raw,str)else enc(raw);p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert read(p,pin(b)).encode()==b;return dict(path=str(p),**pin(b),created=False)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p,pin(b)).encode()==b
 return dict(path=str(p),**pin(b),created=True)
def changed(raw,edits):
 old=raw
 for e in edits:
  assert e["count"]==1 and raw.count(e["before"])==1
  raw=raw.replace(e["before"],e["after"],1)
 new=raw
 for e in reversed(edits):
  assert raw.count(e["after"])==1
  raw=raw.replace(e["after"],e["before"],1)
 assert raw==old
 return new
def relation(before,after,edits):
 assert changed(before,edits)==after
 return dict(before=pin(before.encode()),after=pin(after.encode()),whole_before_utf8=before,whole_after_utf8=after,edits=edits)
def json_inverse(before,after,schema):
 b=json.loads(before);a=json.loads(after);assert set(b)==set(a)
 return dict(schema=schema,before=pin(before.encode()),after=pin(after.encode()),whole_before_utf8=before,whole_after_utf8=after,changes=[dict(key=k,before=v,after=a[k])for k,v in b.items()if v!=a[k]],all_other_fields_exact=True)
a=argparse.ArgumentParser();a.add_argument("--bundle",required=True);a.add_argument("--bundle-sha256",required=True);args=a.parse_args()
raw=Path(args.bundle).read_bytes();assert pin(raw)["sha256"]==args.bundle_sha256;s=json.loads(raw)
out=Path(s["output"]);assert not out.exists();out.mkdir(parents=True)
started=time.monotonic();R=dict(schema="r47.query96.unroll.paired128.metadata-preparation.v1",status="CHECKING",native_executed=False,compiler_executed=False,SOURCE_executed=False,model_executed=False)
def guard(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("metadata preparation forbids process/network/native")
sys.addaudithook(guard)
try:
 old={n:read(Path(s["old_root"])/n,e)for n,e in s["old_files"].items()}
 f=dict(old);C=Path(s["new_root"]);N=C.parent
 def fp(n):return dict(path=str(C/n),**pin(f[n].encode()))
 def setjson(n,v):f[n]=enc(v).decode()
 f["NATIVE_DIAGNOSTIC128.py"]=changed(old["NATIVE_DIAGNOSTIC128.py"],s["worker_edits"])
 f["baseline/NATIVE_DIAGNOSTIC128.original.py"]=old["NATIVE_DIAGNOSTIC128.py"];f["baseline/REQUEST.original.json"]=old["REQUEST.json"]
 f["baseline/SOURCE_INDEX.original.json"]=s["baseline_source_index_utf8"]
 setjson("RECORDED_SOURCE_COLD_ENDPOINT.json",s["recorded_endpoint"])
 f["SOURCE_COLD_CLIENT_BINDING.py"]=changed(s["adapter_before"],s["adapter_edits"]);setjson("ENDPOINT.json",s["new_endpoint"])
 setjson("COMPLETE_BINDING_FORWARD_INVERSE.json",dict(schema="r47.query96.unroll.original128.binding-inverse.v1",**relation(s["adapter_before"],f["SOURCE_COLD_CLIENT_BINDING.py"],s["adapter_edits"]),original65_verify_and_whole64_stack_core_unchanged=True))
 wr=dict(s["worker_relation_extra"],**relation(old["NATIVE_DIAGNOSTIC128.py"],f["NATIVE_DIAGNOSTIC128.py"],s["worker_edits"]))
 cp=json.loads(old["COMPLETE_CONTROLLER_FORWARD_INVERSE.json"])
 cp["whole_after_utf8"]=f["NATIVE_DIAGNOSTIC128.py"];cp["after"]=fp("NATIVE_DIAGNOSTIC128.py")
 cp["edits"]+=s["worker_edits"];cp["actual_544_to_current_edits"]+=s["worker_edits"]
 cp["diagnostic_from_original3043"]["edits"]+=s["worker_edits"];cp["diagnostic_from_original3043"]["after"]=pin(f["NATIVE_DIAGNOSTIC128.py"].encode());cp["diagnostic_from_original3043"]["whole_after_utf8"]=f["NATIVE_DIAGNOSTIC128.py"]
 cp["paired_from_original128"]=wr
 setjson("COMPLETE_CONTROLLER_FORWARD_INVERSE.json",cp);setjson("COMPLETE_PARENT_TO_DIAGNOSTIC_CONTROLLER_INVERSE.json",cp["diagnostic_from_original3043"]);setjson("COMPLETE_BASELINE128_TO_PAIRED_CONTROLLER_INVERSE.json",wr)
 oldq=json.loads(old["REQUEST.json"]);q=copy.deepcopy(oldq);endpoint=s["recorded_endpoint"]
 q.update(binding=fp("SOURCE_COLD_CLIENT_BINDING.py"),binding_request=fp("ENDPOINT.json"),source_index=endpoint["source_index"],native=endpoint["native"],cold_authority=endpoint["cold_authority"],cold_report=endpoint["cold_report"],worker=fp("NATIVE_DIAGNOSTIC128.py"),client_root="/home/qq/HeptaTorch-work/r47-query96-unroll-source-numeric-v1/proposal-v2/candidate/canonical-client14",output=str(N/"native-v1"),current_control_projection=fp("COMPLETE_CONTROLLER_FORWARD_INVERSE.json"),current_source_contract=s["new_source_contract"])
 q.pop("current_request_projection")
 rp=json.loads(old["COMPLETE_REQUEST_FORWARD_INVERSE.json"]);orig=json.loads(rp["whole_before_utf8"]);aq=json.loads(f["parent/ACTUAL544_REQUEST.json"])
 rp.update(after_without_projection_pin=copy.deepcopy(q),whole_after_without_projection_pin_utf8=enc(q).decode(),field_changes=[dict(key=k,before=v,after=q[k])for k,v in orig.items()if v!=q[k]],added_fields={k:v for k,v in q.items()if k not in orig},actual_544_field_changes=[dict(key=k,before=aq[k],after=v)for k,v in q.items()if aq[k]!=v])
 rp["paired_from_original128"]=dict(schema="r47.query96.unroll.original128.complete-request-inverse.v1",before=pin(old["REQUEST.json"].encode()),whole_before_utf8=old["REQUEST.json"],after_without_projection_pin=copy.deepcopy(q),changes=[dict(key=k,before=oldq[k],after=v)for k,v in q.items()if oldq[k]!=v],all_other_fields_exact=True)
 setjson("COMPLETE_REQUEST_FORWARD_INVERSE.json",rp);q["current_request_projection"]=fp("COMPLETE_REQUEST_FORWARD_INVERSE.json");setjson("REQUEST.json",q)
 setjson("COMPLETE_PARENT_TO_DIAGNOSTIC_REQUEST_INVERSE.json",json_inverse(f["parent/REQUEST.json"],f["REQUEST.json"],"r47.original128.complete-parent-request-inverse.v1"))
 setjson("COMPLETE_BASELINE128_TO_PAIRED_REQUEST_INVERSE.json",json_inverse(old["REQUEST.json"],f["REQUEST.json"],"r47.query96.unroll.original128.complete-paired-request-inverse.v1"))
 op=json.loads(old["COMPLETE_OPERATOR_AND_PREFIX_INVERSES.json"]);op["paired_revisions"]={}
 for n,edits in s["code_edits"].items():
  f[n]=changed(old[n],edits);op["paired_revisions"][n]=relation(old[n],f[n],edits)
  if n in op["revisions"]:
   op["revisions"][n]["edits"]+=edits;op["revisions"][n]["after"]=pin(f[n].encode());op["revisions"][n]["whole_after_utf8"]=f[n]
 setjson("COMPLETE_OPERATOR_AND_PREFIX_INVERSES.json",op)
 L=json.loads(old["LAUNCH.json"]);L["args"]=["-I","-S","-B",q["worker"]["path"]];L["stdin"]=f["REQUEST.json"];setjson("LAUNCH.json",L)
 li=json.loads(old["COMPLETE_PARENT_TO_DIAGNOSTIC_LAUNCH_INVERSE.json"]);oldL=json.loads(li["whole_before_utf8"]);li.update(after=pin(f["LAUNCH.json"].encode()),whole_after_utf8=f["LAUNCH.json"],changed_fields=[k for k,v in oldL.items()if v!=L[k]]);setjson("COMPLETE_PARENT_TO_DIAGNOSTIC_LAUNCH_INVERSE.json",li)
 olddiagL=json.loads(old["LAUNCH.json"]);setjson("COMPLETE_BASELINE128_TO_PAIRED_LAUNCH_INVERSE.json",dict(schema="r47.query96.unroll.original128.complete-launch-inverse.v1",before=pin(old["LAUNCH.json"].encode()),after=pin(f["LAUNCH.json"].encode()),whole_before_utf8=old["LAUNCH.json"],whole_after_utf8=f["LAUNCH.json"],changed_fields=[k for k,v in L.items()if v!=olddiagL[k]]))
 PL=json.loads(old["PREFIX_LAUNCH.json"]);PL.update(controller=fp("CHECK_COMPLETE_PREFIX.py"),request=fp("REQUEST.json"),output=str(N/"prefix-actual-v1"),prefix_output=str(N/"prefix-proof-v1"));setjson("PREFIX_LAUNCH.json",PL)
 de=json.loads(old["DECLARED_EXECUTION.json"]);unit="heptatorch-r47-query96-unroll-original128-paired-v1.service"
 de.update(schema="r47.query96.unroll.original128.paired-declared-execution.v1",source_index=q["source_index"],native_image=q["native"],unit=unit,status="FROZEN_PAIRED_CONTROLS_PENDING_AST_COMPLETE_PREFIX_AND_REVIEW",controls_check=["/usr/bin/python3","-I","-S","-B",str(C/"VERIFY_CONTROLS.py")],prefix_command=["/usr/bin/python3","-I","-S","-B",str(C/"RUN_PREFIX.py"),str(C/"PREFIX_LAUNCH.json"),pin(f["PREFIX_LAUNCH.json"].encode())["sha256"]])
 common=["/usr/bin/python3","-I","-S","-B",str(C/"operator/RUN_LOCAL_TASK.py"),"--launch",str(C/"LAUNCH.json"),"--launch-sha256",pin(f["LAUNCH.json"].encode())["sha256"],"--controller",str(C/"NATIVE_DIAGNOSTIC128.py"),"--controller-sha256",pin(f["NATIVE_DIAGNOSTIC128.py"].encode())["sha256"],"--task-kind","diagnostic128","--unit",unit]
 de.update(prepare_command=common+["--output",str(N/"operator-prepare-v1")],native_command=common+["--output",str(N/"operator-v1"),"--execute"],baseline=dict(same_host="ai395",source_index=oldq["source_index"],native=oldq["native"],original128_elapsed_seconds=250.8448177849932,original_cpu_observer=pin(f["CPU_OBSERVER.py"].encode()),baseline_native_qualification_transferred=False))
 setjson("DECLARED_EXECUTION.json",de)
 metadata={}
 for n in("REQUEST.json","LAUNCH.json","PREFIX_LAUNCH.json","DECLARED_EXECUTION.json"):
  before=old[n];after=f[n];b=json.loads(before);a=json.loads(after)
  metadata[n]=dict(before=pin(before.encode()),after=pin(after.encode()),whole_before_utf8=before,whole_after_utf8=after,changes=[dict(key=k,before=v,after=a[k])for k,v in b.items()if k in a and v!=a[k]],added_fields={k:v for k,v in a.items()if k not in b},removed_fields={k:v for k,v in b.items()if k not in a})
 metadata["ENDPOINT.json"]=dict(before=pin(s["baseline_endpoint_utf8"].encode()),after=pin(f["ENDPOINT.json"].encode()),whole_before_utf8=s["baseline_endpoint_utf8"],whole_after_utf8=f["ENDPOINT.json"],meaning="complete endpoint rebind; independent new source/cold/client identity")
 setjson("COMPLETE_PAIRED_METADATA_FORWARD_INVERSES.json",dict(schema="r47.query96.unroll.original128.complete-metadata-inverses.v1",revisions=metadata,source_native_qualification_inherited=False))
 setjson("PAIRED_STATIC_PREPARATION_FAILURE.json",s["static_failure"]);f["README.md"]=s["readme"]
 del f["CONTROL_MANIFEST.json"];del f["MANIFEST_LOCK.json"]
 setjson("CONTROL_MANIFEST.json",dict(schema="r47.original128.diagnostic-control-manifest.v1",source_or_native_execution=False,files={n:pin(b.encode())for n,b in f.items()}))
 setjson("MANIFEST_LOCK.json",dict(schema="r47.original128.diagnostic-control-lock.v1",manifest=pin(f["CONTROL_MANIFEST.json"].encode())))
 assert set(f)==set(s["expected_files"])
 for n,b in f.items():
  assert pin(b.encode())==s["expected_files"][n],dict(file=n,expected=s["expected_files"][n],actual=pin(b.encode()))
  if n.endswith(".py"):ast.parse(b);compile(b,str(C/n),"exec")
 assert len({str(C/n)for n in f})==len(f)
 with ThreadPoolExecutor(max_workers=4)as ex:published=list(ex.map(lambda row:put(C/row[0],row[1]),list(f.items())))
 capture=io.StringIO();prior=sys.stdout
 try:
  sys.stdout=capture;exec(compile(f["VERIFY_CONTROLS.py"],str(C/"VERIFY_CONTROLS.py"),"exec"),dict(__name__="__main__",__file__=str(C/"VERIFY_CONTROLS.py")))
 finally:sys.stdout=prior
 control_check=json.loads(capture.getvalue());assert control_check["status"]=="PASS_DIAGNOSTIC_CONTROLS_AST_AND_COMPLETE_INVERSES_ONLY"
 for n,e in s["old_files"].items():assert read(Path(s["old_root"])/n,e)==old[n]
 for n,e in s["expected_files"].items():assert read(C/n,e)==f[n]
 R.update(status="PASS_EXACT_PAIRED128_CONTROLS_AST_COMPLETE_INVERSES_ONLY",files=published,control_check=control_check,all_old_and_new_inputs_reread=True,old_files=s["old_files"],frozen_inputs=dict(path=args.bundle,**pin(raw)))
except BaseException as e:R.update(status="FAIL_EXACT_PAIRED128_CONTROLS_AST_COMPLETE_INVERSES_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-started
rp=put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,native_executed=False),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
