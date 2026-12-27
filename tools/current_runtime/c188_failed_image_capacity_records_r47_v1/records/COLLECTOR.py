import hashlib,json,os,stat,struct,sys,traceback,types
from pathlib import Path
K=Path("/home/qq/HeptaTorch-work/r47-c188-cumulative-original64-cold-cast-v1")
O=K/"final-failed-cold-readback-v1"
P=Path("/home/qq/HeptaTorch-work/r47-half-complex-original318-controls-numeric-v1/operator-publication-v2/repository/tools/current_runtime/half_complex_original318_operator_r47_v1")
READS={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def simple(e):return{k:e[k]for k in("path","bytes","sha256")}
def observed(path):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"nonsymlink file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular file");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full file")
 e=dict(path=str(p),**pin(b));READS[str(p)]=e;return b,e
def read(e):
 b,p=observed(e["path"]);need(pin(b)=={k:e[k]for k in("bytes","sha256")},"exact bytes "+e["path"]);return b
def obj(n,x):
 b=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode();p=O/n
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"output reread");return dict(path=str(p),**pin(b))
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.","os.exec","os.spawn")):raise AssertionError("record-only readback")
sys.addaudithook(audit)
R=dict(schema="r47.c188.failed-cold-complete-readback.v1",status="STARTED",compiler_executed_by_collector=False,linker_executed_by_collector=False,native_executed=False,new_native_qualification=None,original318_started=False);rc=1
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated collector")
 HP=dict(path=str(K/"controls-v1/ORIGINAL_CAST_HANDOFF.json"),bytes=8383,sha256="7cf3409b48af681d65ec546b5efabc3191cd6c620f29b0d77017b7a6a11c73b1")
 hr=read(HP);H=json.loads(hr);ctrl={n:read(e)for n,e in H["files"].items()};Q=json.loads(ctrl["REQUEST.json"]);L=json.loads(ctrl["LAUNCH.json"])
 need(L["args"]==["-I","-S","-B","-c",ctrl["COLD.py"].decode()]and L["stdin"].encode()==ctrl["REQUEST.json"],"whole original CQL")
 need((L["timeout_seconds"],L["memory_max_bytes"],L["cwd"],L["env"])==(600,4294967296,"/home/qq",{}),"original resources")
 op=K/"operator-cold-v1";product=K/"original-cold-v1";cold=product/"cold"
 AP=dict(path=str(op/"ALL_ARTIFACTS.json"),bytes=3904,sha256="6018169e60a2a00705c8a48f5e2616ee453f923eb582a1593972a07af662170a")
 ar=read(AP);A=json.loads(ar);actual={n:read(e)for n,e in A["files"].items()};rr=json.loads(actual["RECEIPT.json"]);rq=json.loads(actual["REQUEST.json"])
 need(rr["exit_code"]==1 and not rr["supervisor_timeout"]and rr["output_complete"]and actual["stdin.bin"]==ctrl["REQUEST.json"],"actual complete failure")
 VP=dict(path=str(P/"OPERATOR_RECORDS.py"),bytes=11863,sha256="16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0")
 m=types.ModuleType("failed_cold_operator_verifier");m.__file__=VP["path"];exec(compile(read(VP),m.__file__,"exec"),m.__dict__)
 observer=dict(path=str(P/"LOCAL_TASK_STAGE_ENTRY.py"),bytes=7160,sha256="b1d513a7ed74894776c28d4f483fd93f58822ba5e118f3461c95f7ac40a8445f")
 expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,command=[L["executable"],*L["args"]],cwd="/home/qq",env={},controller=simple(H["files"]["COLD.py"]),stdin=rr["stdin"],exit_code=1,unit=rq["unit"],execution_mode="code",interpreter=rq["interpreter"],original_launch=simple(H["files"]["LAUNCH.json"]))
 fact=m.verify(read,dict(receipt=A["files"]["RECEIPT.json"],observer=observer),expected)
 need(fact==json.loads(actual["RECORD_VERIFICATION.json"]),"whole original operator verification")
 PH=dict(path=str(product/"HANDOFF.json"),bytes=1932,sha256="806065c260801153b8ab2c12aa278df6fbf5a940cba2cba5899041977883c3d8")
 phr=read(PH);ph=json.loads(phr);prr=read(ph["report"]);pr=json.loads(prr)
 need(pr["status"]==ph["status"]=="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD"and ph["native"]is None,"original failed scope")
 need(read(ph["controller"])==ctrl["COLD.py"]and read(ph["request"])==ctrl["REQUEST.json"],"original C/Q copies")
 BP=dict(path=str(cold/"build.json"),bytes=85984,sha256="4f14b345dd6e75039c9265bd6246b1036b0d3a70b8e8aca86038789b137f9da7")
 br=read(BP);B=json.loads(br);I=json.loads(read(Q["source_index"]))
 need(B["status"]=="FAIL"and B["error"]=="native tool refused: link"and B["objects_reused"]is False,"original link failure")
 need(B["limits"]==I["limits"]==pr["all14limits"]and len(B["limits"])==14,"original14")
 need(len(B["processes"])==len(pr["children"])==65 and len(B["units"])==B["units_planned"]==64,"all original64+1")
 need(B["complete_core_bodies_matched"]==I["functions"]==4453 and B["blocks"]==I["blocks"]==45604 and B["instructions"]==I["instructions"]==214957,"counts")
 for group,n in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(I[group])==n,"full input groups")
  for e in I[group].values():read(e)
 for e in pr["watched_inputs"].values():read(e)
 units=[];objects=[]
 for row,proc,child in zip(B["units"],B["processes"][:64],pr["children"][:64]):
  name=row["name"];need(proc["name"]==name and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and not proc.get("timed_out",False),"compiler terminal")
  tool=str(cold/"toolchain/stack-module-compiler");need(child==dict(executable=tool,argv=[tool],cwd=str(cold),env={"PATH":""}),"singleargv compiler")
  src=read(I["source82"]["tools/current_runtime/source/units/"+name+".hepta"])
  sp=dict(path=str(cold/(name+".hepta")),bytes=proc["input_bytes"],sha256=proc["input_sha256"])
  need(read(sp)==src and row["source_sha256"]==pin(src)["sha256"],"complete compiler input")
  obp=dict(path=str(cold/(name+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]);ob=read(obp)
  need(pin(ob)==dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"])and len(ob)<=B["limits"]["object_bytes"],"complete object")
  ep=dict(path=str(cold/(name+".stderr")),bytes=proc["stderr_bytes"],sha256=proc["stderr_sha256"]);need(read(ep)==b"","compiler stderr")
  need(ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62,"relocatable ELF")
  objects.append(ob);units.append(dict(name=name,source=sp,object=obp,stderr=ep,original_process=proc,original_child=child))
 last=B["processes"][-1];child=pr["children"][-1];lt=str(cold/"toolchain/stack-linker-session")
 need(child==dict(executable=lt,argv=[lt],cwd=str(cold),env={"PATH":""}),"singleargv linker")
 need(last["name"]=="link"and last["started"]and last["exit_code"]==2 and last["stdout_EOF"]and last["stderr_EOF"]and not last.get("timed_out",False),"actual link exit")
 lp=dict(path=str(cold/"link.request.bin"),bytes=last["input_bytes"],sha256=last["input_sha256"]);link=read(lp)
 need(link==b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)and len(link)<=B["limits"]["link_bytes"],"complete ordered64 object payload")
 sop=dict(path=str(cold/"link.stdout"),bytes=last["stdout_bytes"],sha256=last["stdout_sha256"]);sep=dict(path=str(cold/"link.stderr"),bytes=last["stderr_bytes"],sha256=last["stderr_sha256"])
 need(read(sop)==read(sep)==b""and not(cold/"heptatorch").exists(),"empty linker streams and no native executable")
 for field,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
  raw=read(Q[field]);need(read(dict(path=str(cold/"toolchain"/name),**pin(raw)))==raw,"unchanged copied tool")
 need(B["stack"]["maximum_path_bytes"]<=B["limits"]["stack_path_bytes"]and B["stack"]["required_stack_bytes"]<=B["limits"]["stack_bytes"],"original stack gate")
 tree={}
 for p in sorted(cold.rglob("*")):
  need(not p.is_symlink(),"no product symlink")
  if p.is_file():
   _,e=observed(p);tree[str(p.relative_to(cold))]=e
 tr,trp=observed(O/"TRANSPORT_OBSERVATIONS.json");need(json.loads(tr)["later_read"]["next_offset"]==224543,"retained terminal bytes")
 for e in list(READS.values()):read(e)
 index=obj("COMPLETE_READBACK_INDEX.json",dict(schema="r47.c188.failed-cold-readback-index.v1",files=READS,original_cold_tree=tree,all_inputs_unchanged=True))
 authority=obj("COMPLETE_ACTUAL_RECORDS.json",dict(schema="r47.c188.failed-cold-complete-raw-records.v1",cast_handoff=dict(pin=HP,whole_utf8=hr.decode()),controls={n:dict(pin=simple(H["files"][n]),whole_utf8=b.decode())for n,b in ctrl.items()},operator_index=dict(pin=AP,whole_utf8=ar.decode()),operator_files={n:dict(pin=A["files"][n],whole_utf8=b.decode())for n,b in actual.items()},product_handoff=dict(pin=PH,whole_utf8=phr.decode()),product_report=dict(pin=ph["report"],whole_utf8=prr.decode()),original_build=dict(pin=BP,whole_utf8=br.decode()),transport=trp))
 products=obj("ORIGINAL64_OBJECTS_AND_LINK_READBACK.json",dict(schema="r47.c188.original64-objects-failed-link-readback.v1",units=units,link_input=lp,link_stdout=sop,link_stderr=sep,link_process=last,link_child=child,complete_original_processes=B["processes"],complete_original_children=pr["children"],object_bytes=sum(len(x)for x in objects),link_payload_exact=True,original_stack=B["stack"],all14_limits=B["limits"],runtime_qualified=False))
 R.update(status="PASS_FAILED_COLD_COMPLETE_READBACK_ONLY",original_task_status=ph["status"],actual_original_exit=rr["exit_code"],actual_operator_verification=fact,original_build=BP,original_report=ph["report"],original_cold_handoff=PH,whole_actual_records=authority,products=products,readback_index=index,readback_file_count=len(READS),all_inputs_unchanged=True,compiler_children_passed=64,link_child_failed=last,link_payload=lp,link_stdout=sop,link_stderr=sep,source_index=Q["source_index"],counts=Q["source_counts"],elapsed_seconds=rr["elapsed_seconds"],native=None,original65_succeeded=False,all65_actual_records_preserved=True,all64_objects_fully_reread=True,operator_stderr=rr["stderr"],operator_stdout=rr["stdout"],transport_observations=trp);rc=0
except BaseException as e:R.update(status="FAIL_FAILED_COLD_READBACK",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
rp=obj("REPORT.json",R);hp=obj("HANDOFF.json",dict(schema="r47.c188.failed-cold-readback-handoff.v1",status=R["status"],report=rp,original_build=R.get("original_build"),whole_actual_records=R.get("whole_actual_records"),products=R.get("products"),readback_index=R.get("readback_index"),original_task_passed=False,new_native_qualification=None,original318_started=False))
print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,error=R.get("error")),sort_keys=True))
raise SystemExit(rc)
