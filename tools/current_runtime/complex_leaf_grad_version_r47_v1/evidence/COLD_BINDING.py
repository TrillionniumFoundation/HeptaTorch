"""Read-only binding for one direct complex-leaf copy-version delta and actual 67fbc parent cold."""
import hashlib,json,struct,sys,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def mod(read,e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def actual(read,A,expected_code,expected_input,timeout,memory,file_launch=None,expected_cwd=None):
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
 assert req["executable"]=="/usr/bin/python3"and req["timeout_seconds"]==timeout and req["memory_max_bytes"]==memory and req["env"]=={}and req["cwd"]==expected_cwd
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
 H=json.loads(read(q["static_handoff"]));R=json.loads(read(H["report"]));I=json.loads(read(q["source_index"]))
 SQ=json.loads(read(H["request"]));C=read(H["controller"]);raw=read(H["request"]);L=json.loads(read(q["static_launch"]))
 A=json.loads(read(q["static_authority"]))
 assert A["declared_launch"]==q["static_launch"]and A["whole_declared_launch"]==L
 assert L["stdin"].encode()==raw and L["args"]==["-I","-S","-B","-c",C.decode()] and L["cwd"]=="/home/qq/HeptaTorch-work"
 terminal,static_actual=actual(read,A,C,raw,300,2147483648,expected_cwd=L["cwd"])
 assert terminal["handoff"]==q["static_handoff"]and terminal["report"]==H["report"]and terminal["index"]==q["source_index"]
 assert terminal["status"]==H["status"]==R["status"]=="PASS_STATIC_SOURCE_ONLY"
 assert not H["compiler_executed"]and not H["native_executed"]and not R["compiler_executed"]and not R["native_executed"]
 assert I["actual_cold"]is None and I["actual_native"]is None and I["actual_source"]is None
 parent=json.loads(read(q["parent_source_index"]));assert I["parent_index"]==H["parent_index"]==R["parent_index"]==SQ["parent_index"]==q["parent_source_index"]
 groups={g:{n:read(e)for n,e in I[g].items()}for g in("source82","canonical_client14","client14")}
 oldgroups={g:{n:read(e)for n,e in parent[g].items()}for g in groups}
 assert [len(groups[g])for g in groups]==[82,14,14]
 assert all(groups[g]==oldgroups[g]for g in("canonical_client14","client14"))
 BLD="tools/current_runtime/build.py";MR="tools/current_runtime/source/manifest.json";RT="tools/current_runtime/source/runtime.hepta";OWNER="tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta"
 M=mod(read,I["source82"][BLD],"fixed_complex_leaf_builder");assert pin(groups["source82"][BLD])==q["builder"]and M.LIMITS==I["limits"]==parent["limits"]==q["limits"]and len(M.LIMITS)==14
 T=mod(read,H["transform"],"complex_leaf_exact_transform");V=mod(read,H["verifier"],"complex_leaf_independent_verifier")
 bp=M.parse_source(oldgroups["source82"][RT]);ap=M.parse_source(groups["source82"][RT]);name=T.NAME;before=bp["definitions"][name];after=ap["definitions"][name]
 assert T.apply(before)==after and T.inverse(after)==before
 vp=V.verify(before,after,bp["signatures"]);P=json.loads(read(H["proof"]))
 assert all(P[k]==v for k,v in vp.items())and len(P["negative_controls"])==4 and all(x["rejected"]for x in P["negative_controls"].values())
 assert set(bp["definitions"])==set(ap["definitions"])and[n for n in bp["definitions"]if bp["definitions"][n]!=ap["definitions"][n]]==[name]
 assert bp["signatures"]==ap["signatures"]and len(M.CALL.findall(after))==len(M.CALL.findall(before))+4
 for fn,e in SQ["contracts"].items():assert bp["definitions"][fn]==read(e)
 for e in R["all_input_files_reread"]:read(e)
 d=zlib.decompressobj();iv=d.decompress(read(H["whole_inverse"]["file"]))+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(iv)==H["whole_inverse"]["decoded"];inv=json.loads(iv)
 assert inv["parent_index"]==q["parent_source_index"]and inv["clients_unchanged"]
 changed={RT,MR,OWNER};assert set(inv["changed"])==changed=={n for n,b in oldgroups["source82"].items()if groups["source82"][n]!=b}
 for n,b in oldgroups["source82"].items():
  a=groups["source82"][n];assert inv["before82"][n]==pin(b)and inv["after82"][n]==pin(a)
  if n in changed:
   row=inv["changed"][n];assert row["before"].encode()==b and row["after"].encode()==a and row["before_pin"]==pin(b)and row["after_pin"]==pin(a)
  else:assert b==a
 assert set(inv["unchanged_source_files"])==set(oldgroups["source82"])-changed
 for g,key in(("canonical_client14","canonical14"),("client14","matching14")):assert inv[key]=={n:pin(b)for n,b in groups[g].items()}
 summaries=[]
 for owner_group,idx in((oldgroups,parent),(groups,I)):
  root=Path(idx["source82"][MR]["path"]).parent
  def bind(path,expected):
   rel="tools/current_runtime/source/"+path.relative_to(root).as_posix();b=owner_group["source82"][rel];assert pin(b)["sha256"]==expected;return b
  _,units,summary=M.check_sources(json.loads(owner_group["source82"][MR]),root,bind)
  assert len(units)==idx["unit_count"]==64
  ext=sum(sum(t.decode()not in parsed["definitions"]for t in M.CALL.findall(body))for ent,ub,parsed in units for body in parsed["definitions"].values())
  assert ext==idx["external_calls"]==(24990 if idx is parent else 24994)
  assert all(summary[k]==idx[k]for k in("functions","blocks","instructions"))
  summaries.append(summary)
 assert summaries==[R["complete64_builder_before"],R["complete64_builder_after"]]
 assert I["functions"]==parent["functions"]==4443 and I["blocks"]==parent["blocks"]+2==45429 and I["instructions"]==parent["instructions"]+12==214836
 assert groups["source82"][RT].replace(after,before,1)==oldgroups["source82"][RT]and groups["source82"][OWNER].replace(after,before,1)==oldgroups["source82"][OWNER]
 parent_R=json.loads(read(q["parent_report"]));PB=json.loads(read(q["parent_build"]));PA=json.loads(read(q["parent_authority"]))
 pc=read(q["parent_controller"]);pq=read(q["parent_request"]);pt,parent_actual=actual(read,PA,pc,pq,600,4294967296)
 assert pt["report"]==q["parent_report"]and pt["native"]==q["parent_native"]and pt["status"]==parent_R["status"]=="PASS_F64_SELF_ROOT_ORIGINAL64_COLD_BUILD_ONLY"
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
 fact=dict(status="PASS_READONLY_COMPLEX_LEAF_VERSION_STATIC_AND_67FBC_COLD_BINDING",static_actual=static_actual,parent_actual=parent_actual,
  source_index=q["source_index"],parent_source_index=q["parent_source_index"],parent_build=q["parent_build"],parent_native=q["parent_native"],
  complete_function_inverse=True,complete82_inverse=True,all28_clients_unchanged=True,original64_DAG_and14_limits_preserved=True,
  changed_function=name,added_instructions=12,added_blocks=2,added_external_calls=4,parent65_products=products,compiler_executed=False,native_executed=False)
 return dict(index=I,groups=groups,builder=M,parent_build=PB,handoff=H,fact=fact)
