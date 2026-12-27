"""Read-only binding for one F64 root-predicate source delta and its real parent cold."""
import ast,hashlib,itertools,json,os,pathlib,re,struct,sys,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def mod(read,e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def actual(read,A,expected_code,expected_input,timeout,memory,file_launch=None):
 keys={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 assert set(A["six"])==keys and set(A["whole_six_utf8"])==keys
 b={k:read(e)for k,e in A["six"].items()}
 assert all(b[k]==A["whole_six_utf8"][k].encode()for k in keys)
 req=json.loads(b["request.json"]);e=json.loads(b["exit.json"]);w=json.loads(b["exit.witness.json"]);s=A["api_status"];sr=A["api_streams"]
 assert req["job_id"]==e["job_id"]==w["job_id"]==s["job_id"]==sr["job_id"]==A["job_id"]
 assert req["launch_nonce"]==e["launch_nonce"]==w["launch_nonce"]==s["launch_nonce"]==A["nonce"]
 assert w["exit_sha256"]==pin(b["exit.json"])["sha256"]
 for x in(e,s):
  assert x["exit_code"]==0 and not x["cancelled"]and not x["timed_out"]and x["output_complete"]and x["output_durable"]
  assert not any(x["log_truncated"].values())and all(x["log_synced"].values())and all(v is None for v in x["log_errors"].values())
  for stream in("stdout","stderr"):assert x["log_bytes"][stream]==dict(seen=len(b[stream+".log"]),stored=len(b[stream+".log"]))
 assert s["state"]=="succeeded"and s["terminal_publication_confirmed"]
 assert req["executable"]=="/usr/bin/python3"and req["timeout_seconds"]==timeout and req["memory_max_bytes"]==memory and req["env"]=={}and req["cwd"]is None
 assert req["cpu_quota_percent"]is None and req["nice"]==0
 if file_launch is None:assert req["args"]==["-I","-S","-B","-c",expected_code.decode()]
 else:assert req["args"]==["-I","-S","-B",file_launch]and read(A["controller"])==expected_code
 assert b["stdin.bin"]==expected_input and b["stderr.log"]==b""
 for stream in("stdout","stderr"):
  r=sr[stream];assert r["offset"]==0 and r["eof"]and r["size"]==r["next_offset"]==len(b[stream+".log"])
  assert bytes.fromhex(r["bytes_hex"])==r["text"].encode()==b[stream+".log"]
 lines=b["stdout.log"].decode().rstrip("\n").splitlines();terminal=json.loads(lines[-1])
 return terminal,dict(job_id=A["job_id"],nonce=A["nonce"],six=A["six"],exit_code=0,complete_durable_full_streams=True)
def verify(read,q):
 SH=json.loads(read(q["static_handoff"]));SR=json.loads(read(SH["report"]));I=json.loads(read(q["source_index"]))
 SQraw=read(SH["request"]);SQ=json.loads(SQraw);SC=read(SH["controller"]);A=json.loads(read(q["static_authority"]))
 terminal,static_actual=actual(read,A,SC,SQraw,300,2147483648)
 assert terminal["source_index"]==SH["source_index"]==q["source_index"]and terminal["handoff"]==q["static_handoff"]and terminal["report"]==SH["report"]
 assert terminal["status"]==SH["status"]==SR["status"]=="PASS_SIX_ORDER_SOURCE_COMPOSITION_ONLY"
 assert not SH["compiler_executed"]and not SH["native_executed"]and SH["full_SOURCE_admission"]is None
 assert I["parent_index"]==SQ["parent_index"]==q["parent_source_index"]and I["components"]==SQ["candidate_indices"]
 assert len(SH["orders"])==6 and all(r["all82_identical"]and r["each_component_inverse"]for r in SH["orders"])
 text=SC.decode();start='indices={"parent":json.loads(read(q["parent_index"]))}';end='after={"source82":combined'
 assert text.count(start)==text.count(end)==1
 pure=text[text.index(start):text.index(end)]
 def need(v,m):
  if not v:raise AssertionError(m)
 def module(e,n):return mod(read,e,n)
 scope=dict(ast=ast,hashlib=hashlib,itertools=itertools,json=json,os=os,pathlib=pathlib,re=re,stat=__import__("stat"),sys=sys,types=types,
  need=need,pin=pin,enc=enc,read=read,mod=module,q=SQ)
 exec(compile(pure,"complete_original_combination_body","exec"),scope)
 M=scope["M"];combined=scope["combined"];oldgroups=scope["groups"]["parent"];parent=scope["indices"]["parent"]
 groups={g:{n:read(e)for n,e in I[g].items()}for g in("source82","client14","canonical_client14")}
 assert groups["source82"]==combined and all(groups[g]==oldgroups[g]for g in("client14","canonical_client14"))
 RT="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json"
 root=Path(I["source82"][MR]["path"]).parent
 def bind(path,sha):
  n="tools/current_runtime/source/"+path.relative_to(root).as_posix();b=groups["source82"][n];assert pin(b)["sha256"]==sha;return b
 _,units,summary=M.check_sources(json.loads(groups["source82"][MR]),root,bind)
 ext=sum(sum(x.decode()not in p["definitions"]for x in M.CALL.findall(body))for e,b,p in units for body in p["definitions"].values())
 assert {k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==SH["counts"]==dict(functions=4444,blocks=45435,instructions=214980,external_calls=25001,unit_count=64)
 assert len(units)==64 and ext==25001 and M.LIMITS==I["limits"]==q["limits"]and all(summary[k]==I[k]for k in("functions","blocks","instructions"))
 assert scope["orders"]==SH["orders"]and sorted(scope["changes"])==SH["changed_functions"]and sorted(scope["owners"])==SH["changed_owners"]
 parent_R=json.loads(read(q["parent_report"]));PB=json.loads(read(q["parent_build"]));PA=json.loads(read(q["parent_authority"]))
 pc=read(q["parent_controller"]);pq=read(q["parent_request"]);pt,parent_actual=actual(read,PA,pc,pq,600,4294967296)
 assert pt["report"]==q["parent_report"]and pt["native"]==q["parent_native"]and pt["status"]==parent_R["status"]=="PASS_SAVED_AXES_ORIGINAL64_COLD_BUILD_ONLY"
 assert parent_R["source_index"]==q["parent_source_index"]and parent_R["original65"]==q["parent_build"]and parent_R["native"]==q["parent_native"]
 assert PB["status"]=="PASS_NATIVE_BUILD_ONLY"and PB["all_inputs_unchanged"]and PB["objects_reused"]is False and PB["limits"]==M.LIMITS
 assert len(PB["processes"])==len(parent_R["children"])==65 and len(PB["units"])==PB["units_planned"]==64 and PB["complete_core_bodies_matched"]==4443 and PB["link_exit"]==0
 assert PB["source_sha256"]==pin(oldgroups["source82"][RT])["sha256"]and PB["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and not p.get("timed_out",False)for p in PB["processes"])
 parent_cold=Path(q["parent_build"]["path"]).parent;objects=[];products=[]
 for row,pr in zip(PB["units"],PB["processes"][:64]):
  n=row["name"];assert pr["name"]==n
  s=oldgroups["source82"]["tools/current_runtime/source/units/"+n+".hepta"]
  assert pin(s)==dict(bytes=pr["input_bytes"],sha256=pr["input_sha256"])and row["source_sha256"]==pin(s)["sha256"]
  assert read(dict(path=str(parent_cold/(n+".hepta")),**pin(s)))==s
  ob=read(dict(path=str(parent_cold/(n+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  assert pin(ob)==dict(bytes=pr["stdout_bytes"],sha256=pr["stdout_sha256"])and ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1
  assert read(dict(path=str(parent_cold/(n+".stderr")),bytes=pr["stderr_bytes"],sha256=pr["stderr_sha256"]))==b""
  objects.append(ob);products.append(dict(name=n,source=pin(s),object=pin(ob)))
 link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 lp=PB["processes"][-1];assert pin(link)==dict(bytes=lp["input_bytes"],sha256=lp["input_sha256"])
 assert read(dict(path=str(parent_cold/"link.request.bin"),**pin(link)))==link
 assert read(dict(path=str(parent_cold/"link.stderr"),bytes=lp["stderr_bytes"],sha256=lp["stderr_sha256"]))==b""
 nb=read(q["parent_native"]);assert pin(nb)==dict(bytes=PB["native_bytes"],sha256=PB["native_sha256"])==dict(bytes=lp["stdout_bytes"],sha256=lp["stdout_sha256"])and len(nb)<=M.LIMITS["image_bytes"]
 for i,child in enumerate(parent_R["children"]):
  path=str(parent_cold/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  assert child["executable"]==path and child["argv"]==[path]and child["cwd"]==str(parent_cold)and child["env"]=={"PATH":""}
 for path,e in PB["inputs"].items():read(dict(path=path,**e))
 for k in("compiler","linker"):read(q[k])
 assert q["compiler"]["sha256"]==M.COMPILER and q["linker"]["sha256"]==M.LINKER
 fact=dict(status="PASS_READONLY_SIX_ORDER_VIEW_F64_SOURCE_AND_A341_COLD_BINDING",static_actual=static_actual,parent_actual=parent_actual,
  source_index=q["source_index"],parent_source_index=q["parent_source_index"],parent_build=q["parent_build"],parent_native=q["parent_native"],
  all_six_source82_orders_equal=True,all_component_inverses=True,all28_clients_unchanged=True,original64_DAG_and14_limits_preserved=True,
  changed_functions=SH["changed_functions"],new_helpers=SH["new_helpers"],changed_owners=SH["changed_owners"],parent65_products=products,compiler_executed=False,native_executed=False)
 return dict(index=I,groups=groups,builder=M,parent_build=PB,handoff={**SH,"index":q["source_index"]},fact=fact)
