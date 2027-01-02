import ast,hashlib,json,os,resource,signal,struct,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);assert os.nice(0)==19
t=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def identity(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def bind(p,w):
 s=identity(p);b=p.read_bytes();assert not p.is_symlink()and identity(p)==s and pin(b)==w,(str(p),pin(b),w)
 return dict(path=str(p),content=w,physical_decimal_strings=s)
a=json.loads(sys.stdin.buffer.read());root=Path(a["root"]);root.mkdir(parents=True,exist_ok=False)
installed=[]
for f in a["files"]:
 b=f["text"].encode();assert pin(b)==f["content"]and Path(f["name"]).name==f["name"];p=root/f["name"];put(p,b);installed.append(bind(p,f["content"]))
r=json.loads((root/"REQUEST.json").read_bytes());w=(root/"CAPTURE_DD860_GRAPH124.v2.py").read_bytes();assert pin(w)==r["worker"]["content"]
v1=json.loads((root/"FULL_CONTROL_RELATION_V1.json").read_bytes());v2=json.loads((root/"FULL_CONTROL_RELATION_V2.json").read_bytes())
def invert(rel,old,new):
 s=old
 for e in rel["edits"]:assert s.count(e["before"])==e["occurrences"];s=s.replace(e["before"],e["after"])
 assert s==new
 for e in reversed(rel["edits"]):assert s.count(e["after"])==e["occurrences"];s=s.replace(e["after"],e["before"])
 assert s==old
invert(v1,v1["parent"]["text"],v1["candidate"]["text"]);invert(v2,v2["before"]["text"],v2["after"]["text"])
assert v1["candidate"]["text"]==v2["before"]["text"]and v2["after"]["text"].encode()==w
old=ast.parse(v1["parent"]["text"]);new=ast.parse(w)
of={f.name:ast.get_source_segment(v1["parent"]["text"],f)for f in old.body if isinstance(f,ast.FunctionDef)}
nf={f.name:ast.get_source_segment(w.decode(),f)for f in new.body if isinstance(f,ast.FunctionDef)}
assert set(of)==set(nf)and len(of)==14
unchanged=[n for n in of if of[n]==nf[n]];assert len(unchanged)==13 and set(of)-set(unchanged)=={"case_run"}
for n in unchanged:assert ast.dump(ast.parse(of[n]),include_attributes=False)==ast.dump(ast.parse(nf[n]),include_attributes=False)
watched=[bind(Path(r["original_report"]["path"]),r["original_report"]["content"])]
j=json.loads(Path(r["original_report"]["path"]).read_bytes());bb=j["image_binding"];assert bb["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING"and len(bb["checked_inputs"])==316
assert bb["source_counts"]==dict(functions=4729,blocks=45835,instructions=217867,units_planned=64)
paths={
"binding":("/home/qq/HeptaTorch-work/root-dd860ee8-native-r70-v1/native-binding-v2/NATIVE_IMAGE_BINDING.json",264510,"c3f38db197c71689571e0ebe6298bd32f3d9410b6c3cc7bed663854a24a60cc1","9470e0b8d79dcd87d07973a7dad73258e74896be"),
"machine":("/home/qq/HeptaTorch-work/root-dd860ee8-native-r70-v1/machine-controls-v1/result/REPORT.json",152133,"df12b0d762bab3ab9787fb3b78a6cfa9085ffb0cb008f9f172213bf658617bd9","6b2d5230773b59ca72c6266a89169d68d0dc48e8"),
"admission":("/home/qq/HeptaTorch-work/source-adagrad-f64-dd860-native17-r71-v1/machine-admission-v1/NATIVE_MACHINE_IMAGE_BINDING.json",278758,"2dada5e35a64dd84f6092586a5586399c45ac68956457b7467b71eff8fb7de9a","66ca5fb754667399d5c49330d7a984b403d8c1b1")}
parsed={}
for name,(path,size,sha,git)in paths.items():
 p=Path(path);watched.append(bind(p,dict(bytes=size,sha256=sha,git_blob_sha=git)));parsed[name]=json.loads(p.read_bytes())
assert parsed["binding"]==bb
mm=parsed["machine"];aa=parsed["admission"]
assert mm["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and mm["units_decoded"]==64 and mm["imported_call_occurrences"]==28009
assert aa["complete_machine64_actual_admission"]is True and aa["machine64_source_and_image_bound"]is True and aa["machine64_imported_calls"]==28009
ac={x["path"]:x["content"]for x in aa["checked_inputs"]};assert len(ac)==len(aa["checked_inputs"])==340 and all(ac[x["path"]]==x["content"]for x in bb["checked_inputs"])
assert aa["image"]==bb["image"]and aa["runtime"]==bb["runtime"]
for x in aa["checked_inputs"]:watched.append(bind(Path(x["path"]),x["content"]))
client=Path("/home/qq/HeptaTorch-work/source-adagrad-f64-step-and-lease-r71-v3/complete113-v1/client/heptatorch")
refs=[x for x in j["input_bindings_before"]if x["path"].startswith(str(client)+"/")and x["path"].endswith(".py")]
assert len(refs)==16 and set(x["path"]for x in refs)=={str(p)for p in client.rglob("*.py")}
for x in refs:watched.append(bind(Path(x["path"]),x["content"]))
basis=Path(r["original_report"]["path"]).parent;case=json.loads(Path(r["original_case_report"]).read_bytes());assert case==next(x for x in j["cases"]if x["case"]==10)
watched.append(bind(Path(r["original_case_report"]),pin(Path(r["original_case_report"]).read_bytes())))
for n,p in case["complete_saved_files"].items():watched.append(bind(basis/"case-010"/n,p))
def frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  m,n=struct.unpack_from("<8sQ",raw,at);assert m==magic and 32<=n<=1048576 and at+16+n<=len(raw);out.append(raw[at+16:at+16+n]);at+=16+n
 assert at==len(raw);return out
qs=frames((basis/"case-010/requests.frames.bin").read_bytes(),b"HTOWNR01");rs=frames((basis/"case-010/responses.frames.bin").read_bytes(),b"HTOWNS01");assert len(qs)==len(rs)==124
wire=[]
for i,(q,s)in enumerate(zip(qs,rs),1):
 magic,version,count,status=struct.unpack_from("<8s3Q",s);assert magic==b"HTORSP03"and version==3 and status==(9 if i==124 else 0)
 n=struct.unpack_from("<Q",q,8)[0];ops=[struct.unpack_from("<Q",q,32+64*z)[0]for z in range(n)];assert not any(x in(57,58)for x in ops)
 wire.append(dict(frame=i,request=pin(q),response=pin(s),opcodes=ops,status=status))
assert struct.unpack_from("<8Q",qs[-1],32)==(53,0,0,0,0,0,0,0)
for x in watched:assert bind(Path(x["path"]),x["content"])==x
assert [bind(Path(x["path"]),x["content"])for x in installed]==installed
(root/"actual-v1").mkdir()
cs=time.process_time()-cpu;ws=time.monotonic()-t;assert cs<=10 and ws<=15
report=dict(schema="heptatorch.dd860.graph124.capture-source-only-preflight.v2",status="PASS_SOURCE_ONLY_CAPTURE_PREPARATION",CPU_seconds=cs,wall_seconds=ws,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),controls=installed,inputs=watched,unchanged_complete_helpers=unchanged,complete_control_inverse=True,original_wire=wire,source_VM_executed=False,native_executed=False,reference_executed=False,new_image_created=False,scope="Exact original 123 successful request/response prefix plus original final53/status9. Root alone may dispatch prepared capture.")
put(root/"PREFLIGHT_REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],CPU_seconds=cs,wall_seconds=ws,report=pin(enc(report)),inputs=len(watched),worker=pin(w),frames=len(wire)),sort_keys=True))
