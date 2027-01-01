#!/usr/bin/env python3
"""Read-only independent audit of the complete original strict CI v2 artifact.

The original native22 auditor, public tensor reader, wire parser, lifetime
algorithms, source checker and object/stack inspector run without modifications.
Only the read-only historical-path I/O boundary maps to newly acquired files.
No historical inode is substituted and no HIA/native process or model is run.
"""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
HEAD="d6eae11730caa5ac55408b122e021260395886a0"
RUN=53130452329
OLD=Path("/home/runner/work/_temp/heptatorch-af72-original65-native22-v2-53130452329-1")
PREFIX="tools/current_runtime/currentaf72_native22_once_v1"
ZIP_PIN={"bytes":122500140,"sha256":"cbdd42908ad5382e1c92115a8d93dbcf515ce3fd4c4bb9c667b865b2a549f1f4"}
CENSUS_PIN={"bytes":609643,"sha256":"8a8aee83d302c22491c84eb6bc640594a7ea1af6e9310a7afcfc9ff4f4a73440","git_blob_sha":"76370da5637a84df8342b720ba4dd7eea221b451"}
FROZEN={
 "AF72_CI_COMMON.py":(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"),
 "AUDIT_NATIVE22_OUTPUT.v2.py":(11440,"2fe234827918119c46c2d9863bfafefe5644454c64d07954bd7daba24bce21d0"),
 "RUN_NATIVE22.template.py":(28726,"cc7863996ef088abb7a693efe08f5f3a89c045335e8c40cf0f99fd5c9fac566b"),
}
FIXED={
 "candidate-preparation/formal/CI.py":(67141,"d7682e166cf71ef9b8fb5679b3dbca392302b9df74c8ee94323272a0d7aca0f4"),
 "candidate-preparation/formal/MACHINE64.py":(42183,"89a9d4d2c1d2514dd213e0087d6349300c25bd353fba2eea724deaceafedb402"),
 "candidate-preparation/formal/ENTRY.py":(11421,"bd9531f84dee38a805cfb17eca2bbdaf421f6cb56b9481c3fa01560d70bd4887"),
 "candidate-preparation/formal/SUPERVISED65.py":(21943,"e9e5dd4ed93e05df5fed737426d0e77c6f00a018bf8d48864e575d50122f3a8b"),
 "native22-preparation/inputs/ALL75_ASSETS.json":(2635411,"add5ef9642a69bb57cdccc16b1fc33910bab40fe21aae0ac801a5854c17b6e70"),
 "native22-preparation/inputs/FIXED_CASES.json":(27581,"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"),
 "native22-preparation/inputs/TORCH_ORACLE.json":(142371,"2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca"),
 "native22-preparation/controls/RUN_NATIVE22.py":(28730,"834c243f2b14195c8a44fec7ab1e352625cfcd1def27e15247e6f20592676f13"),
 "native22-preparation/controls/DERIVED_RANKN_OWNER_READER.py":(15387,"4d1e1bd193b5e3e46e8833b339a543f7f18bcd26817f056ad5ea1f7f9a3996a6"),
 "native22-preparation/controls/NATIVE_IO_CAPTURE.py":(7836,"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"),
}
def need(v,m):
 if not v: raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(x):return {k:x[k]for k in("bytes","sha256")}
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def physical(p,expected=None):
 p=Path(os.path.abspath(p));need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary complete physical path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one physical regular link")
  parts=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   parts.append(b)
  raw=b"".join(parts);b=os.fstat(fd)
  need(fields(a)==fields(b)==fields(p.lstat())and len(raw)==a.st_size,"whole physical stable EOF")
  row={"path":str(p),**pin(raw),"git_blob_sha":git(raw),"physical_fields":fields(a)}
  if expected is not None:
   need(pin(raw)==ident(expected),"whole fixed input "+str(p))
   if "git_blob_sha"in expected:need(row["git_blob_sha"]==expected["git_blob_sha"],"whole Git identity "+str(p))
  return raw,row
 finally:os.close(fd)
def load_module(name,raw,path):
 ast.parse(raw,filename=str(path));m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def select_functions(name,raw,names,namespace):
 tree=ast.parse(raw);selected=[]
 for name0 in names:
  matches=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==name0]
  need(len(matches)==1,"exact one complete original function "+name0);selected+=matches
 m=types.ModuleType(name);m.__dict__.update(namespace)
 exec(compile(ast.Module(body=selected,type_ignores=[]),name,"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def no_execution(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
  raise AssertionError("read-only artifact audit prohibits child, model and network execution: "+event)
def elapsed_timeout(s,f):raise TimeoutError("independent evidence audit 90-second bound")
def frozen_read(folder,name):
 raw,row=physical(folder/name,dict(zip(("bytes","sha256"),FROZEN[name])))
 return raw,row
def records(raw):
 return {k:int(v)for k,v in(line.split()for line in raw.splitlines())}
def properties(lim,suffix,stage,wall,nice):
 need(lim["service"]=="heptatorch-current110-"+stage+"-"+suffix and lim["runtime_max_seconds"]==wall and lim["aggregate_memory_max_bytes"]==4294967296 and lim["nice"]==nice and lim["service_CPU_quota"]is None,"exact original recorded stage policy")
 p=lim["properties"];seen={}
 for line in lim["systemctl_stdout"].splitlines():
  k,v=line.split("=",1);need(k not in seen,"unique actual property");seen[k]=v
 need(seen==p and lim["systemctl_stderr"]=="","entire actual property response")
 need(p["MemoryMax"]=="4294967296"and p["Nice"]==str(nice)and p["RuntimeMaxUSec"]==("30min"if wall==1800 else"10min")and p["KillMode"]=="control-group"and p["CPUQuotaPerSecUSec"]=="infinity"and p["User"]=="runner","same original actual cgroup budget")
 need(p["ControlGroup"]==lim["cgroup"]=="/system.slice/"+lim["service"]+".service"and lim["cgroup_membership"]=="0::"+lim["cgroup"]+"\n"and p["ExecMainPID"].isdecimal(),"same actual service and main PID")
 names=list(p)
 need(lim["systemctl_argv"][:3]==["/usr/bin/systemctl","show",lim["service"]]and set(lim["systemctl_argv"][3:])=={"--property="+x for x in names},"actual complete requested property names")
 cpu=lim["ancestor_CPU_limits"];need(cpu and cpu[0]["cgroup"]=="/sys/fs/cgroup"+lim["cgroup"]and cpu[0]["quota"]=="max","actual no service CPU quota")
 for x in cpu:
  a,b=x["cpu_max"].split();need(a==x["quota"]and int(b)==x["period"]and x["period"]>0,"exact ancestor cpu.max observation")
 return int(p["ExecMainPID"])
def resource_row(r,lim,main_pid):
 need(r["cgroup"]==lim["cgroup"]and r["proc_cgroup"]==lim["cgroup_membership"]and r["cgroup_path"]=="/sys/fs/cgroup"+lim["cgroup"],"actual inner same service membership")
 need(r["memory.max"].strip()=="4294967296"and r["cpu.max"].split()[0]=="max"and r["nice"]==19 and r["RLIMIT_CPU"]==[-1,-1]and r["child_cgroups"]==[],"actual inner same original limits")
 need(records(r["memory.events"])==records(lim["memory_events_before"]),"whole memory event counters unchanged")
 need(int(r["memory.current"])<=4294967296 and int(r["memory.peak"])<=4294967296,"actual recorded memory observation")
 members={int(x)for x in r["cgroup.procs"].split()}
 need(main_pid in members and r["pid"]in members,"actual recorded parent and observer membership")
 return members
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("artifact","census","archive","frozen","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated exact interpreter")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60))
 signal.signal(signal.SIGALRM,elapsed_timeout);signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time()
 need(not a.output.exists(),"new independent audit identity");a.output.mkdir(parents=True)
 R={"schema":"heptatorch.strict-CI53130452329.independent-complete-native22-machine-owner-readback.v1","status":"FAIL","head":HEAD,"run_id":RUN,"no_new_native_or_model_executed":True,"new_local_cgroup_qualification":False,"universal_Owner":False,"Core":False,"full_SOURCE":None,"full_PyTorch":False,"new_candidate_qualification_inherited":False}
 watch={};bridges={};original_functions=[]
 def save(name,x):
  b=x if isinstance(x,bytes)else enc(x);p=a.output/name
  with p.open("xb")as f:need(f.write(b)==len(b),"whole audit output");f.flush();os.fsync(f.fileno())
  need(physical(p)[0]==b,"whole durable audit output");return {"path":str(p),**pin(b),"git_blob_sha":git(b)}
 try:
  common,cr=frozen_read(a.frozen,"AF72_CI_COMMON.py");C=load_module("_independent_original_common",common,a.frozen/"AF72_CI_COMMON.py")
  auditraw,ar=frozen_read(a.frozen,"AUDIT_NATIVE22_OUTPUT.v2.py");A=load_module("_independent_original_native22_audit",auditraw,a.frozen/"AUDIT_NATIVE22_OUTPUT.v2.py")
  template,tr=frozen_read(a.frozen,"RUN_NATIVE22.template.py");R["fixed_original_controls"]=[cr,ar,tr]
  census_raw,census_row=physical(a.census,CENSUS_PIN);census=C.parse(census_raw)
  need(census["run_id"]==RUN and census["actual_head"]==HEAD and census["file_count"]==1606 and census["decoded_bytes"]==405405907 and census["every_member_CRC_EOF_SHA1_SHA256_checked"]is True,"fixed complete original artifact census")
  zipraw,ziprow=physical(a.archive,ZIP_PIN);del zipraw
  R["archive"]=ziprow;R["root_original_census"]=census_row
  population={x["path"]:x for x in census["files"]}
  need(len(population)==1606 and len(census["files"])==1606,"complete unique original artifact names")
  actual={p.relative_to(a.artifact).as_posix()for p in a.artifact.rglob("*")if p.is_file()}
  need(actual==set(population),"all and only original1606 physical member bodies")
  for name,x in sorted(population.items()):
   p=Path(name);need(not p.is_absolute()and".."not in p.parts,"canonical contained artifact member")
   raw,row=physical(a.artifact/p,x);watch[row["path"]]=row
  R["all1606_original_bodies_whole_reread"]=True;R["artifact_decoded_bytes"]=sum(x["bytes"]for x in population.values())
  def bridge(path,expected=None):
   path=Path(path)
   if path.is_relative_to(OLD):
    local=a.artifact/path.relative_to(OLD)
   elif path.is_relative_to(a.artifact):local=path
   else:raise ValueError("unmapped outside artifact path: "+str(path))
   rel=local.relative_to(a.artifact).as_posix();need(rel in population,"only fixed original artifact member")
   b,row=physical(local,population[rel]);need(watch[str(local)]==row,"same new local physical input")
   if expected is not None:
    need(pin(b)==ident(expected),"whole historical input bytes and SHA")
    if"git_blob_sha"in expected:need(git(b)==expected["git_blob_sha"],"whole historical Git body")
   if path.is_relative_to(OLD):bridges[str(path)]={"original_path":str(path),"artifact_member":rel,"new_local":row,"historical_physical_identity_inherited":False}
   return b,row
  C.read=bridge;A.C.read=bridge
  def get(rel,expected=None):return bridge(OLD/rel,expected)[0]
  def obj(rel):return C.parse(get(rel))
  for name,x in FIXED.items():get(name,dict(zip(("bytes","sha256"),x)))
  original_functions.append({"source":ar,"functions":["audit","continuous_owner"],"whole_module_unchanged":True,"I_O_boundary_only":"read-only old-path to complete artifact mapping, new physical identity"})
  ci=get("candidate-preparation/formal/CI.py")
  RR=select_functions("_original_complete_machine_result",ci,("need","identity","parse","complete_machine_result"),{"json":json,"hashlib":hashlib,"zlib":zlib})
  watched={}
  adm=C.admit_ci(types.SimpleNamespace(ci_root=OLD,head=HEAD,suffix=str(RUN)+"-1"),RR,watched)
  R["original_complete_CI_admission"]=adm["proof_summary"]
  original_functions.append({"source":pin(ci),"functions":["need","identity","parse","complete_machine_result"],"whole_AST_nodes_unchanged":True})
  native=adm["native"];machine=adm["machine"]
  packed=get("machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",machine["complete_machine_proof"]["compressed"])
  d=zlib.decompressobj();proofraw=d.decompress(packed,machine["complete_machine_proof"]["decoded"]["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(proofraw)==machine["complete_machine_proof"]["decoded"],"entire original machine proof CRC EOF")
  proof=C.parse(proofraw);need(enc(proof)==proofraw,"all original machine proof JSON exact");del packed
  entryraw=get("candidate-preparation/formal/ENTRY.py")
  E=load_module("_original_actual_final_entry",entryraw,a.artifact/"candidate-preparation/formal/ENTRY.py")
  package=a.artifact/"candidate-preparation/construct_af72/constructed/package";ctx=E.load(package)
  need(ctx["profile"]["source_origin_index"]is None and ctx["profile"]["original14_limits"]==C.CAPS and ctx["profile"]["source_counts"]=={"functions":4524,"blocks":44594,"instructions":210300,"units_planned":64},"same actual candidate no historical origin and all14 caps")
  sr="source82/tools/current_runtime/source/"
  builderraw=ctx["data"]["source82/tools/current_runtime/build.py"]
  need(pin(builderraw)=={"bytes":18797,"sha256":"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"},"fixed original builder")
  M=load_module("_original_source_checker",builderraw,package/"source82/tools/current_runtime/build.py")
  insraw=ctx["data"]["source82/tools/stack_budget/inspect_stack.py"]
  need(pin(insraw)=={"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"fixed original stack inspector")
  inspector=load_module("_original_machine_inspector",insraw,package/"source82/tools/stack_budget/inspect_stack.py")
  def source_bind(p,expected=None):
   name=Path(p).relative_to(package).as_posix();b=ctx["data"][name]
   need(expected is None or pin(b)["sha256"]==expected,"whole source manifest bind");return b
  manifest=C.parse(ctx["data"][sr+"manifest.json"])
  runtime,units,summary=M.check_sources(manifest,package/sr,source_bind)
  build=obj("native/result/cold/build.json")
  need(all(build[k]==v for k,v in summary.items())and C.pin(runtime)==C.SOURCE and len(units)==64,"original all64 full source check independently recomputed")
  views=[];objects=[];machine_rows=[];calls=0
  for i,((entry,src,parsed),u,pr)in enumerate(zip(units,build["units"],proof["units"])):
   name=entry["name"];need(u["name"]==pr["name"]==name,"same whole64 order")
   need(get("native/result/cold/"+name+".hepta")==src,"whole source snapshot")
   raw=get("native/result/cold/"+name+".o",{"bytes":u["object_bytes"],"sha256":u["object_sha256"]})
   need(raw[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",raw,16)==(1,62)and len(raw)<=C.CAPS["object_bytes"],"whole actual bounded x86 object")
   decoded=inspector.inspect(src,raw)
   need(enc(decoded)==enc(pr["decoded"]),"every actual decoded function frame and call matrix equals complete original proof")
   imported=sum(target.decode()in set(parsed["imports"])for target in M.CALL.findall(src))
   need(imported==pr["imported_call_occurrences"]and pr["counts"]=={k:parsed[k]for k in("functions","blocks","instructions")},"whole source imported-call census")
   need(get("native/result/cold/"+name+".stderr")==b"","all compiler stderr empty")
   views.append(decoded);objects.append(raw);calls+=imported
   machine_rows.append({"index":i,"name":name,"source":pin(src),"object":pin(raw),"decoded":pin(enc(decoded)),"source_functions":parsed["functions"],"machine_records":len(decoded["records"]),"imported_calls":imported})
  budget=inspector.longest(views)
  need(enc(budget)==enc(proof["complete_stack"])and len(budget["per_function_path_bytes"])==8464 and calls==26682,"all8464 machine paths and26682 actual source imported calls recomputed")
  need(budget["required_stack_bytes"]==472512 and budget["required_stack_bytes"]<=C.CAPS["stack_bytes"]and budget["maximum_path_bytes"]<=C.CAPS["stack_path_bytes"],"whole original stack bounds")
  link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
  need(get("native/result/cold/link.request.bin")==link and pin(link)==proof["complete_link_payload"]and len(link)<=C.CAPS["link_bytes"],"entire actual64-object linker request reconstructed")
  image=get("native/result/cold/heptatorch",C.NATIVE);need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",image,16)==(2,62),"whole same ELF image")
  startup=proof["complete_current_startup"]
  need(startup==obj("native/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json")==obj("machine/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json"),"whole actual emitted startup records equal")
  header=bytes.fromhex(startup["complete_header_hex"])
  need(len(header)==4096 and image[:4096]==header and pin(header)==startup["complete_header"]and startup["current_native"]==pin(image),"all4096 actual emitted startup bytes joined")
  need(struct.unpack_from("<Q",image,372)[0]==budget["required_stack_bytes"],"embedded actual proved stack")
  for x in startup["current_immediates"]:need(struct.unpack_from("<I",image,x["offset"])[0]==x["value"],"all original actual stack immediates")
  for x in startup["current_callsite_relocations"]:
   off=x["offset"];delta=struct.unpack_from("<i",image,off)[0];at=off+4+delta
   need(image[off-1]==0xe8 and delta==x["signed_rel32"]and at==x["target_file_offset"]and image[at:at+4].hex()==x["target_prologue_hex"],"actual direct entry/close relocations")
  E.recheck(ctx)
  R["complete_machine_independent_recompute"]=save("COMPLETE_MACHINE_RECOMPUTE.json",{"units":machine_rows,"complete_stack":budget,"link_payload":pin(link),"native":pin(image),"source_summary":summary,"startup_complete4096_bytes_equal":True,"header_HIA_model_rerun":False,"all64_inspector_and_longest_algorithms_original":True})
  del objects,link,image,runtime,views,ctx
  prep=obj("native22-preparation/PREPARATION_REPORT.json");protocol=obj("native22-preparation/PROTOCOL_REPORT.json")
  need(prep["status"]=="PASS_ALL_ORIGINAL39_HARNESS_FILES_AND_COMPLETE_SAME_PROFILE_NATIVE_BINDINGS"and prep["head"]==HEAD and prep["original_closure_files"]==39 and prep["original14_caps"]==C.CAPS and prep["model_or_native_executed"]is False,"fixed original39 preparation")
  need(protocol["status"]=="PASS_NEW_AF72_ORIGINAL39_PREPARATION_ONLY"and protocol["head"]==HEAD and protocol["CPU_seconds"]<=120 and protocol["elapsed_seconds"]<=180,"original preparation terminal and budgets")
  C.same_preparation(protocol["resource_before"],protocol["resource_after"])
  for x in prep["files"]:bridge(Path(x["path"]),x)
  for k in("native","source","machine","machine_proof","native_build"):bridge(Path(prep[k]["path"]),prep[k])
  assets=obj("native22-preparation/inputs/ALL75_ASSETS.json");need(len(assets["files"])==75,"all original75 fixed source bodies")
  all75=[]
  for x in assets["files"]:
   b=x["utf8"].encode();need(pin(b)==ident(x),"each original75 source exact")
   all75.append({"path":x["path"],**pin(b),"git_blob_sha":git(b)})
  need(enc(all75)==enc(prep["complete_original75"]),"whole original75 census rederived")
  closure=[]
  for label,prefix,count in(("owner-root",assets["root"]+"/repository/tests/f64_rankn_fill_cross40_v4/",25),("original-observer",assets["root"]+"/observer-r53-v1/",14)):
   selected={x["path"][len(prefix):]:x["utf8"].encode()for x in assets["files"]if x["path"].startswith(prefix)}
   idx=C.parse(selected["source-index.json"])
   need(len(selected)==count and set(selected)==set(idx["files"])|{"source-index.json"},"all and only original39 closure members")
   local=a.artifact/"native22-preparation"/label
   need({p.relative_to(local).as_posix()for p in local.rglob("*")if p.is_file()}==set(selected),"actual exact39 membership")
   for name,b in selected.items():
    need(get("native22-preparation/"+label+"/"+name)==b,"whole original closure body")
    if name!="source-index.json":need(pin(b)==idx["files"][name],"original closure index")
    closure.append({"role":label,"name":name,**pin(b),"git_blob_sha":git(b)})
  plans=obj("native22-preparation/inputs/FIXED_CASES.json");oracle=obj("native22-preparation/inputs/TORCH_ORACLE.json")
  need(len(plans["cases"])==len(oracle["cases"])==22 and [x["index"]for x in plans["cases"]]==list(range(22))and type(plans["cases"][8]["left"]["strides"][0])is int and plans["cases"][8]["left"]["strides"][0]==9223372036854775807,"all fixed22 and exact signed64 boundary")
  need(oracle["status"]=="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS"and sum(x["status"]=="RETURNED"for x in oracle["cases"])==20,"original20 returned and2 raised Torch observations")
  for x,y in zip(plans["cases"],oracle["cases"]):
   need(x["name"]==y["name"]and x["index"]==y["index"]and x["public_opcode"]==200 and x["Python_scalar_operands"]is False,"fixed public tensor-operand case population")
  oldreader=get("native22-preparation/owner-root/observer-basis/probe.py")
  derived=get("native22-preparation/controls/DERIVED_RANKN_OWNER_READER.py")
  before=b"width={0:4,4:8,5:2,6:2}[dtype]";after=b"width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]"
  need(oldreader.count(before)==derived.count(after)==1 and oldreader.replace(before,after)==derived and derived.replace(after,before)==oldreader,"complete one-observer-width substitution inverse")
  rel=obj("native22-preparation/controls/OWNER_READER_SOURCE_RELATION.json")
  need(rel["before_utf8"].encode()==oldreader and rel["after_utf8"].encode()==derived and rel["before"]==pin(oldreader)and rel["after"]==pin(derived)and rel["whole_forward_inverse"]is True,"whole original reader relation")
  workerraw=get("native22-preparation/controls/RUN_NATIVE22.py")
  prepraw=get("native22-preparation/PREPARATION_REPORT.json")
  placeholder=b'PREPARATION={"bytes":0,"sha256":"'+b"0"*64+b'"}'
  replacement=("PREPARATION="+json.dumps(pin(prepraw),separators=(",",":"))).encode()
  need(template.count(placeholder)==workerraw.count(replacement)==1 and template.replace(placeholder,replacement)==workerraw and workerraw.replace(replacement,placeholder)==template,"entire original native22 worker inverse")
  P=load_module("_original_rankn_reader_without_execution",derived,a.artifact/"native22-preparation/owner-root/observer-basis/probe.py")
  wire=P.G.module("protocol");memory=P.G.module("memory");lifetime=P.G.module("lifetime")
  N=select_functions("_original_pure_tensor_fields",workerraw,("need","inspect","compare_torch"),{"DTYPES":{0:"torch.float32",1:"torch.bool",2:"torch.int64",4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"}})
  worker=obj("native22/worker/REPORT.json")
  fresh=A.audit(worker,OLD/"native22/worker",OLD/"native22-preparation",N,P,wire,memory,lifetime,plans,oracle)
  historical=obj("native22/INDEPENDENT_COMPLETE_WIRE_AND_OWNER_REVIEW.json")
  need(set(fresh)==set(historical),"entire original independent review fields")
  need(enc({k:v for k,v in fresh.items()if k!="complete_inputs"})==enc({k:v for k,v in historical.items()if k!="complete_inputs"}),"all original native22 semantic/Owner results exactly independently replayed")
  need(set(fresh["complete_inputs"])==set(historical["complete_inputs"]),"every original native22 audited input included")
  for path,row in historical["complete_inputs"].items():
   need(pin(bridge(Path(path),row)[0])==ident(row)and ident(fresh["complete_inputs"][path])==ident(row),"all historical audited bodies bound with separate new physical identity")
  R["native22_complete_original_reader_replay"]=save("COMPLETE_NATIVE22_REPLAY.json",fresh)
  R["whole_original39_closure"]=save("COMPLETE_ORIGINAL39_BINDINGS.json",closure)
  top=obj("native22/REPORT.json");proc=obj("native22/WORKER_PROCESS.json");limits=obj("native22/OBSERVED_LIMITS.json")
  need(top["status"]=="PASS_NEW_CI_ALL22_NATIVE_WHERE_AND_COMPLETE_ORIGINAL_OWNER"and top["head"]==HEAD and top["actual_worker"]==worker and top["worker_process"]==proc and top["error"]is None and top["formal_original_resource_gate_verified"]is True and top["native_executed"]is True and top["elapsed_seconds"]<=1800,"entire final same-run actual formal stage join")
  need(top["limits"]==top["limits_after"]==limits and top["native"]==C.NATIVE and top["source"]==C.SOURCE,"same original resource properties and source/image")
  mainpid=properties(limits,str(RUN)+"-1","native22",1800,19)
  need(proc["exit_code"]==0 and proc["process_started"]is True and proc["constructor_entered"]is True and proc["error"]is None and proc["cleanup_error"]is None and proc["cleanup_actions"]==[]and proc["original_subreaper_restored"]is True and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True and proc["elapsed_seconds"]<=1800,"complete original worker terminal")
  need(proc["argv"]==["/usr/bin/python3","-I","-S","-B",str(OLD/"native22-preparation/controls/RUN_NATIVE22.py"),"--output",str(OLD/"native22/worker")]and proc["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"},"whole actual worker launch roles")
  for role in("stdout","stderr"):
   x=proc["streams"][role];b=bridge(Path(x["path"]),x["physical"])[0]
   need(x["EOF"]is True and len(b)==x["bytes"]and(role!="stderr"or b==b""),"complete actual worker terminal streams")
  baseline=[x["pid"]for x in worker["baseline_processes"]];need(len(baseline)==2 and set(baseline)=={mainpid,proc["pid"]},"exact original controller and worker baseline")
  for x in worker["baseline_processes"]:
   p=x["proc_stat"].split(") ",1)[1].split()
   need(int(x["proc_stat"].split(" ",1)[0])==x["pid"] and int(p[2])==x["pgid"] and int(p[19])==x["start_ticks"] and x["nice"]==19 and x["proc_cgroup"]==limits["cgroup_membership"],"whole original baseline PID start PGID and cgroup")
  snapshots=[*proc["resource_samples"],worker["resource_before"],worker["resource_after"],top["resource_after"]]
  cg_identity=None
  for x in snapshots:
   resource_row(x,limits,mainpid);key=tuple(x[k]for k in("cgroup_dev","cgroup_inode","cgroup_path"))
   if cg_identity is None:cg_identity=key
   need(key==cg_identity,"all actual same cgroup device/inode/path")
  need({int(x)for x in top["resource_after"]["cgroup.procs"].split()}=={mainpid},"actual all native descendants gone")
  need({int(x)for x in worker["resource_after"]["cgroup.procs"].split()}==set(baseline),"worker actual all native descendants gone")
  need(records(worker["resource_after"]["cpu.stat"])["usage_usec"]-records(worker["resource_before"]["cpu.stat"])["usage_usec"]==round(worker["observed_aggregate_CPU_seconds"]*1000000),"actual aggregate CPU delta rejoined")
  case_resources=[];native_pids=set()
  for i,row in enumerate(worker["cases"]):
   case="native22/worker/case-%02d/"%i;pid=row["native_pid"];need(pid not in native_pids,"independent actual native PID");native_pids.add(pid)
   started=obj(case+"NATIVE_PROCESS_STARTED.json")
   need(started=={"executable":str(OLD/"native/result/cold/heptatorch"),"index":i,"native":C.NATIVE,"pid":pid,"startup_completed":False},"exact pre-start actual native identity record")
   identity=row["native_identity"];parts=identity["proc_stat"].split(") ",1)[1].split()
   need(identity["pid"]==pid and int(identity["proc_stat"].split(" ",1)[0])==pid and int(parts[1])==proc["pid"]and int(parts[2])==identity["pgid"]==proc["pid"]and int(parts[19])==identity["start_ticks"]and identity["nice"]==19 and identity["proc_cgroup"]==limits["cgroup_membership"],"actual native PID/start/parent/PGID/cgroup/nice")
   need(resource_row(row["resource_after"],limits,mainpid)==set(baseline),"each complete native case has no remaining child")
   capture=obj(case+"NATIVE_PIPE_CAPTURE.json");sums={k:0 for k in("stdin","stdout","stderr")};closed=set();eofs=set();waits=0
   for e in capture["events"]:
    op=e["operation"]
    if op in("read","write"):
     role=e["role"];need(role not in closed,"no actual I/O after close")
     if op=="write":need(role=="stdin"and e["bytes"]>0,"positive actual stdin write")
     else:
      need(role in("stdout","stderr")and role not in eofs and e["EOF"]is(e["bytes"]==0),"exact actual read zero denotes EOF")
      if e["EOF"]:eofs.add(role)
     sums[role]+=e["bytes"]
    elif op=="close":
     role=e["role"];need(role not in closed and e["EOF_already_observed"]is(role in eofs),"exact actual close/EOF ordering");closed.add(role)
    elif op=="waitpid":
     need(e["pid"]==pid and e["exit_code"]==0 and e["wait_status"]==0 and"stdin"in closed,"actual waited exit after stdin close");waits+=1
    else:raise ValueError("unknown actual pipe event "+op)
   need(closed==set(sums)and eofs=={"stdout","stderr"}and waits==1,"all actual streams closed and one wait/dualEOF")
   for role,n in sums.items():need(n==capture["streams"][role]["observed_bytes"]==capture["streams"][role]["stored_bytes"],"complete observed read/write byte accounting")
   terminal=row["original_transport_terminal"]
   need(terminal["responses_before_stdin_eof"]is True and len(terminal["rows"])==row["frames"]and all(x["frame"]==j+1 and x["pid"]==pid and x["stdin_open"]is True for j,x in enumerate(terminal["rows"])),"every actual response before stdin EOF")
   case_resources.append({"index":i,"pid":pid,"frame_count":row["frames"],"captured_io_bytes":sums,"waits":waits,"actual_dual_EOF":True,"all_original_resource_records_same":True})
  before_inputs=obj("native22/BEFORE_INPUTS.json");after_inputs=obj("native22/FINAL_INPUTS.json")
  need(len(before_inputs)==149 and len(after_inputs)==150 and all(after_inputs[k]==v for k,v in before_inputs.items())and set(after_inputs)-set(before_inputs)=={str(OLD/"native22/worker/REPORT.json")},"entire original before/final input versions unchanged")
  for path,row in after_inputs.items():bridge(Path(path),row)
  for stage in("source","toolchain","native","machine"):
   outer=adm["outer"][stage];lim=outer["limits"];pid=properties(lim,str(RUN)+"-1",stage,600,0 if stage in("source","native")else 19)
   child=obj(stage+"/CHILD.json");need(child==outer["process"]and child["cgroup_members_after_child_exit"].split()==[str(pid)]and child["child_cgroups"]==[],"each actual formal stage complete termination")
   need(obj(stage+"/OBSERVED_LIMITS.json")==lim,"each actual formal recorded properties exact")
  R["actual_resource_and_terminal_rejoin"]=save("COMPLETE_RESOURCE_AND_TERMINAL_REJOIN.json",{"cases":case_resources,"native22_worker":proc,"native22_limits":limits,"native22_final":top["resource_after"],"original_scope":"recorded original CI enforcement and complete raw terminals; not a newly observed local cgroup","original_before_after_identity_count":[149,150]})
  R["original_algorithms"]=original_functions
  R["status"]="PASS_COMPLETE_ORIGINAL_CI_V2_NATIVE22_OWNER_AND_MACHINE_EVIDENCE"
  R["frames"]=642;R["Owner_endpoints"]=1284;R["adjacent_Owner_joins"]=620;R["native_cases"]=22
  R["source"]=C.SOURCE;R["native"]=C.NATIVE
  for row in list(watch.values()):need(physical(Path(row["path"]),row)[1]==row,"every complete new local body and identity unchanged after audit")
  R["complete_input_bindings"]=save("COMPLETE_INPUT_BINDINGS.json",{"new_local_files":list(watch.values()),"historical_to_new_file_map":bridges,"historical_identity_inherited":False})
  R["all1606_new_physical_identities_unchanged"]=True
 except BaseException:
  R["error"]=traceback.format_exc()
 finally:
  signal.alarm(0);R["audit_elapsed_seconds"]=time.monotonic()-start;R["audit_CPU_seconds"]=time.process_time()-cpu
  R["audit_local_limits"]={"CPU_seconds":60,"wall_seconds":90,"RLIMIT_AS":2147483648,"formal_native_caps_changed":False}
  row=save("REPORT.json",R);print(json.dumps({"status":R["status"],"report":row,"error":R.get("error"),"wall":R["audit_elapsed_seconds"],"CPU":R["audit_CPU_seconds"]},sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":
 sys.addaudithook(no_execution)
 raise SystemExit(main())
