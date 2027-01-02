import gzip,hashlib,importlib.util,json,os,re,resource,signal,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1")
O=Q/"held-gradient-zero-clear-source-vm-v1";O.mkdir(exist_ok=False)
P=Path("/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/package")
VMP=Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/ORIGINAL_SOURCE_VM.py")
start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(n,b):
 p=O/n
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),content=pin(b))
def gz(n,obj):
 b=enc(obj);z=gzip.compress(b,compresslevel=6,mtime=0);assert gzip.decompress(z)==b
 p=emit(n,z);p["decoded"]=pin(b);return p
def physical(p):
 s=p.lstat();return [str(getattr(s,k))for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def bind(p,size,sha):
 a=physical(p);b=p.read_bytes();assert not p.is_symlink()and len(b)==size and pin(b)["sha256"]==sha and physical(p)==a
 return b,dict(path=str(p),physical_decimal_strings=a,content=pin(b))
report=dict(schema="heptatorch.mean-case04.held-gradient.zero-clear-lawful-Owner-SOURCE-VM.v1",status="FAIL",native_executed=False,original_native_application_retried=False,original_reference_retried=False,host_callee_cuts=False,Owner_mutation_fixtures=False,limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,VM_steps=20000000),files=[],checks=[])
try:
 patch_raw=__import__("sys").stdin.buffer.read();assert pin(patch_raw)["sha256"]=="6a74e2344cb0abbf4cc42445612520b6d0424a69c58ee0ebe84e68ca18fca65c"
 patch=json.loads(patch_raw);report["patch"]=pin(patch_raw);report["files"].append(emit("PATCH.json",patch_raw))
 rt,rp=bind(P/"source82/tools/current_runtime/source/runtime.hepta",16563035,"12b5cf78d7eff6f6d8263946cf9d57afc8032d1b3750e0b8040b6ae7b6ba0555")
 vb,vp=bind(VMP,7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
 ob,op=bind(Q/"actual-v1/result/native-before-failed-step.owner.gz",3363,"2817fe2a1a4d4a1553ab5c8bfa4e721c3691f0cbaa620f2c705cdfc3c0b3a15e")
 original=gzip.decompress(ob);assert len(original)==436880 and pin(original)["sha256"]=="98531a0d21472c9c91027e5ac69fbd82b913fbcc09e91914518321009537806e"
 report["inputs_before"]=[rp,vp,op];text=rt.decode()
 funcs={m[1]:m[0]for m in re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",text,re.S)};assert len(funcs)==4755
 old=dict(funcs)
 for c in patch["changed_original"]:
  assert funcs[c["name"]]==c["before"]
  funcs[c["name"]]=c["after"]
 for a in patch["added_functions"]:
  assert a["name"]not in funcs;funcs[a["name"]]=a["body"]
 assert len(funcs)==4756 and all(funcs[n]==b for n,b in old.items()if n!="tracked_gradient_value_r54_v1")
 sp=importlib.util.spec_from_file_location("unchanged_integer_byte_Source_VM",VMP);V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V)
 vm=V.VM(funcs,maximum_steps=20000000);s=bytearray(original)
 def call(n,args,expect=None):
  before=vm.steps;v=vm.run(n,args);row=dict(function=n,args=[str(x)for x in args[1:]],result=v,steps=vm.steps-before,status=vm.run("getw",[s,0]));report["checks"].append(row)
  if expect is not None:assert v==expect,(n,v,expect)
  assert row["status"]==0,("status",n,row)
  return v
 def field(n,o):
  p=vm.run("dptr",[s,n]);return vm.run("getw",[s,(p+o)&V.MASK])
 call("rankn_f32_held_gradient_v1",[s,11],1)
 for name in ["tracked_gradient_value_r54_v1","gradient_query_state_r53_v1"]:call(name,[s,11],1)
 call("scanad3845_gradient",[s,11,0],1);call("ranknmmad3128_gradient",[s,11,0],1)
 call("gradient_leaf_state_r53_v1",[s,3],1)
 call("scanad3845_binding",[s,3],1)
 call("scanad3845_gradient_incoming",[s,11],1)
 call("scanad3845_private_gradient",[s,11,11],vm.run("dptr",[s,11]))
 assert bytes(s)==original,"all provider checks read-only"
 call("so_audit",[s],0)
 assert bytes(s)==original,"full original public53 auditor leaves all Owner bytes unchanged"
 report["audit_before_clear_Owner"]=pin(bytes(s))
 # New diagnostic stage uses the unchanged original HIA zero_grad implementation.
 # No host writes to the recorded Owner or its data bytes.
 version_before=vm.run("tversion",[s,11])
 held_before={o:field(11,o)for o in [208,400,600]}
 call("zero_grad",[s,3],1)
 version_after=vm.run("tversion",[s,11]);assert version_after==version_before+1
 assert {o:field(11,o)for o in [208,400,600]}==held_before=={208:3,400:1,600:2}
 words=[]
 for index in range(24):
  address=vm.run("u1524_rankn_fill_address",[s,11,index]);assert address!=0
  words.append(vm.run("get4",[s,address]))
 assert words==[0]*24 and vm.run("getw",[s,0])==0
 zero_snapshot=bytes(s);call("so_audit",[s],0);assert bytes(s)==zero_snapshot
 report["zero_grad_false"]=dict(before_version=version_before,after_version=version_after,counts=held_before,logical_F32_words=words,complete_Owner=pin(zero_snapshot))
 report["files"].append(emit("AFTER_ORIGINAL_ZERO.owner.gz",gzip.compress(zero_snapshot,compresslevel=1,mtime=0)))
 # The unchanged public gradient assignment provider performs original UID/binding checks,
 # release and full collection. No host writes to the recorded Owner.
 call("gradient_assign",[s,3,0],1)
 expected={3:{360:0,384:0,392:0},11:{208:2,400:0,600:2,304:1},12:{640:11,648:11,664:1,304:1},13:{640:11,648:11,664:1,304:1}}
 got={str(n):{str(o):field(n,o)for o in row}for n,row in expected.items()}
 assert got=={str(n):{str(o):v for o,v in row.items()}for n,row in expected.items()}
 report["after_original_clear_fields"]=got
 call("so_audit",[s],0)
 report["files"].append(emit("AFTER_ORIGINAL_CLEAR.owner.gz",gzip.compress(bytes(s),compresslevel=1,mtime=0)))
 report["after_original_clear_Owner"]=pin(bytes(s));report["whole_owner_changed_bytes_by_original_HIA"]=sum(a!=b for a,b in zip(original,s))
 report["files"].append(gz("COMPLETE_SOURCE_VM_TRACE.json.gz",dict(calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=c)for(n,b),c in vm.blocks.items()],returns=vm.returns,stores=vm.stores,steps=vm.steps)))
 report["files"].append(gz("ALL_EXECUTED_COMPLETE_FUNCTIONS.json.gz",{n:dict(content=pin(funcs[n].encode()),complete_body=funcs[n])for n in sorted(vm.calls)}))
 report["steps"]=vm.steps
 for x in report["inputs_before"]:
  b,y=bind(Path(x["path"]),x["content"]["bytes"],x["content"]["sha256"]);assert y==x
 report["status"]="PASS_FULL_ORIGINAL_ZERO_GRAD_FALSE_CLEAR_AND_THREE_AUDITS_WITH_HELD_VIEWS"
except BaseException as e:
 report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
 if "vm"in locals():
  report["steps"]=vm.steps
  report["files"].append(gz("FAILED_COMPLETE_SOURCE_VM_TRACE.json.gz",dict(calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=c)for(n,b),c in vm.blocks.items()],returns=vm.returns,stores=vm.stores,steps=vm.steps)))
  report["files"].append(emit("FAILED_AFTER.owner.gz",gzip.compress(bytes(s),compresslevel=1,mtime=0)))
finally:
 report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-start
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 p=emit("REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],REPORT=p,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"),checks=report["checks"])),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
