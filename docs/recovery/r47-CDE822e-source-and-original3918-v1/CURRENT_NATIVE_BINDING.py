"""Bind exact CDE plus the four-instruction retained-row repair and its actual original64+1 image."""
import hashlib,json,struct,sys,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def mod(read,e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def verify(read,q):
 CQraw=read(q["candidate_cold_request"]);CQ=json.loads(CQraw);CC=read(q["candidate_cold_controller"])
 assert CQ["source_index"]==q["source_index"]and CQ["binding"]==q["source_binding"]
 SB=mod(read,q["source_binding"],"combined_view_f64_complete_source_binding")
 bound=SB.verify(read,CQ);M=bound["builder"];I=bound["index"];source=bound["groups"]["source82"];PB=bound["parent_build"]
 assert I==json.loads(read(q["source_index"]))
 AB=mod(read,q["authority_binding"],"none_offset_original_cold_authority_checker")
 A=q["cold_authority"];terminal,actual=AB.actual(read,A,CC,CQraw,600,4294967296)
 H=json.loads(read(q["cold_handoff"]));R=json.loads(read(q["cold_report"]));J=json.loads(read(H["original65"]))
 assert terminal["status"]==H["status"]==R["status"]=="PASS_NONE_DE_NORMALIZATION_RETENTION_ORIGINAL64_COLD_BUILD_ONLY"
 assert terminal["handoff"]==q["cold_handoff"]and terminal["report"]==H["report"]==q["cold_report"]
 assert terminal["native"]==H["native"]==R["native"]==q["native"]
 assert H["controller"]==q["candidate_cold_controller"]and H["request"]==q["candidate_cold_request"]
 assert H["source_index"]==R["source_index"]==q["source_index"]and H["original65"]==R["original65"]
 assert H["static_handoff"]==CQ["static_handoff"]and H["static_authority"]==CQ["static_authority"]
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert J["limits"]==M.LIMITS==I["limits"]and len(J["processes"])==len(R["children"])==65
 assert len(J["units"])==J["units_planned"]==I["unit_count"]==64 and J["complete_core_bodies_matched"]==I["functions"]==4444
 assert J["link_exit"]==0 and J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 assert J["source_sha256"]==pin(source["tools/current_runtime/source/runtime.hepta"])["sha256"]
 assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["stderr_bytes"]==0 for p in J["processes"])
 cold=Path(H["original65"]["path"]).parent;objects=[];products=[];changed=[]
 for old,row,p in zip(PB["units"],J["units"],J["processes"][:64]):
  n=row["name"];assert n==old["name"]==p["name"]
  b=source["tools/current_runtime/source/units/"+n+".hepta"]
  assert pin(b)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and row["source_sha256"]==pin(b)["sha256"]
  assert read(dict(path=str(cold/(n+".hepta")),**pin(b)))==b
  ob=read(dict(path=str(cold/(n+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  assert pin(ob)==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62
  err=read(dict(path=str(cold/(n+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]));assert err==b""
  objects.append(ob);products.append(dict(name=n,source=pin(b),object=pin(ob),stderr=pin(err)))
  if row["object_sha256"]!=old["object_sha256"]:changed.append(n)
 owner_prefix="tools/current_runtime/source/units/";owner_paths=[owner_prefix+"scan3920v1_04.hepta"]
 assert len(owner_paths)==1 and all(p.startswith(owner_prefix)and p.endswith(".hepta")and "/"not in p[len(owner_prefix):-6]for p in owner_paths)
 owner_names={p[len(owner_prefix):-6]for p in owner_paths}
 assert changed==R["changed_objects"]and set(changed)==owner_names and len(changed)==1 and R["unchanged_objects"]==63
 link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
 lp=J["processes"][-1]
 assert pin(link)==dict(bytes=lp["input_bytes"],sha256=lp["input_sha256"])
 assert read(dict(path=str(cold/"link.request.bin"),**pin(link)))==link
 assert read(dict(path=str(cold/"link.stderr"),bytes=lp["stderr_bytes"],sha256=lp["stderr_sha256"]))==b""
 nb=read(q["native"]);assert pin(nb)==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=lp["stdout_bytes"],sha256=lp["stdout_sha256"])
 assert len(nb)<=M.LIMITS["image_bytes"]and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",nb,16)[0]==2 and struct.unpack_from("<H",nb,18)[0]==62
 for i,c in enumerate(R["children"]):
  path=str(cold/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  assert c["executable"]==path and c["argv"]==[path]and c["cwd"]==str(cold)and c["env"]=={"PATH":""}
 for p,e in J["inputs"].items():read(dict(path=p,**e))
 for e in R["watched_inputs"].values():read(e)
 P=json.loads(read(R["product_readback"]))
 assert P["units"]==products and P["link_payload"]==pin(link)and P["native"]==q["native"]and P["all65_original_records"]==J["processes"]and P["children"]==R["children"]
 fact=dict(status="PASS_RECORDED_CDE_ROW_RETENTION_SOURCE_CLIENT_AND_ACTUAL65_ONLY",source=bound["fact"],cold_actual=actual,
  source_index=q["source_index"],native=q["native"],cold_report=q["cold_report"],all65_products=products,changed_objects=changed,
  unchanged_objects=63,complete28_clients=True,complete82_and_two14_forward_inverse=True,all14_limits_preserved=True,
  compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None)
 return M,I,fact
