"""Explicit compiler correction over frozen11000d source; fresh original64 cold only."""
import ast,hashlib,json,struct,sys,types,zlib
from pathlib import Path
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
BASE_INDEX={"bytes":39368,"sha256":"d047e02bc6ac52d20f2fb6a17aea3f2e6a9d5b6be7e98bedca4f1e68ac6886cc"}
HELPER={"bytes":28272,"sha256":"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"}
OPERATOR={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
ROLES=("combined-source","unified-half-clients","bfloat16-fill","half-channels-last","half-complex","generic-fill")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate record key "+k);out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def module(read,e,name,expected=None):
 b=read(e)
 if expected is not None:need(pin(b)==ident(expected),"complete fixed module "+name)
 ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,e["path"],"exec"),m.__dict__);return m
def source(read,q):
 need(q["schema"]=="r47.latest7f-compiler-correction.original64-binding.v1","explicit status9 correction binding")
 need(q.get("ready")is True,"new corrected source endpoint is pending")
 SC=parse(read(q["source_contract"]))
 need(SC["schema"]=="r47.latest7f-compiler-correction.cold-contract.v1"and SC["ready"]is True,"fixed corrected source contract")
 need(q["parent_binding"]==SC["parent_binding"]and q["parent_binding_request"]==SC["parent_binding_request"],"exact preserved parent source contract")
 PB=module(read,q["parent_binding"],"_latest7f_frozen11000d_parent_source_binding",{"bytes":10288,"sha256":"2df698c93e6df025e7aa473d834a00b8a71885516ca0f90ba39d53002dbaf04b"})
 parent_q=parse(read(q["parent_binding_request"]))
 need(pin(read(q["parent_binding_request"]))=={"bytes":24285,"sha256":"48650e11102906d00109dc00798637e16e13c086686e87a9566c58e080510c8f"},"complete original11000d source request; no parent cold admitted")
 parent=PB.source(read,parent_q)
 need(ident(parent_q["source_index"])=={"bytes":39233,"sha256":"11000d06719f6961d5d699b543d90e2094b69ce25b20a8eb4b3ac58c59302b0c"},"fixed complete11000d parent source and same28 clients")
 H=parse(read(q["static_handoff"]));I=parse(read(q["source_index"]))
 need(q["source_index"]==SC["source_index"]==H["source_index"]and q["static_handoff"]==SC["handoff"],"exact new source handoff/index")
 need(I["schema"]==SC["source_schema"]==q["source_schema"],"new source schema is explicit")
 need(q["limits"]==SC["limits"]==I["limits"]==parent["index"]["limits"]and len(I["limits"])==14,"original14 limits")
 root=Path(H["assembly"]);need(root.is_absolute(),"new actual source root")
 groups={}
 for group,folder,count in GROUPS:
  rows=I[group];need(len(rows)==count and set(rows)==set(parent["index"][group]),"unchanged complete role population")
  need({p.relative_to(root/folder).as_posix()for p in(root/folder).rglob("*")if p.is_file()}==set(rows),"complete actual physical role")
  groups[group]={}
  for name,e in rows.items():
   need(e["path"]==str(root/folder/name),"new actual member path")
   data=read(e);need(pin(data)==ident(e),"new actual full member identity")
   if group!="source82":ast.parse(data,filename=e["path"])
   groups[group][name]=data
 M=module(read,I["source82"]["tools/current_runtime/build.py"],"_case397400_current_original_builder",BUILDER)
 need(M.LIMITS==parent["builder"].LIMITS and q["builder"]==BUILDER,"original complete builder and limits")
 need(q["correction_layer"]==SC["correction_layer"]and q["correction_binding"]==SC["correction_binding"],"fixed explicit correction validator")
 L=module(read,q["correction_layer"],"_case397400_complete_source_correction",SC["correction_layer"])
 cq=parse(read(q["correction_binding"]))
 need(cq["source_index"]==q["source_index"]and ident(cq["parent_index"])==ident(parent_q["source_index"])and read(cq["parent_index"])==read(parent_q["source_index"]),"explicit whole-byte-identical parent-index path relocation")
 restored_index,restored_groups,correction=L.restore(read,cq,I,groups,M)
 need(restored_index==parent["index"]and restored_groups==parent["groups"],"all82 plus both14 restore exact frozen parent bytes")
 changes=[dict(group=g,path=n)for g in("canonical_client14","client14")for n in sorted(groups[g])if groups[g][n]!=parent["groups"][g][n]]
 need(changes==correction["changed_client_files"]==SC["changed_client_files"]and len(changes)==0 and correction["unchanged_client_files"]==28,"all28 whole clients unchanged")
 need(correction["all28_clients_unchanged"]is True and correction["all_function_declarations_unique"]is True,"complete explicit client inverse and native declaration uniqueness")
 need({k:I[k]for k in COUNT_KEYS}==q["source_counts"]==SC["source_counts"],"fixed full new source counts")
 for name in("compiler","linker"):
  need(q[name]==parent_q[name]and pin(read(q[name]))==ident(parent_q[name]),"same original complete native tool")
 need(q["baseline_index"]==parent_q["baseline_index"]and q["baseline_assembly"]==parent_q["baseline_assembly"],"fixed original baseline")
 baseline=parse(read(q["baseline_index"]));baseline_root=Path(q["baseline_assembly"])/"source82";changed=[]
 need(set(baseline["source82"])==set(groups["source82"]),"complete original baseline82 population")
 for name,e in baseline["source82"].items():
  raw=read(dict(path=str(baseline_root/name),**ident(e)))
  if "/source/units/"in name and raw!=groups["source82"][name]:changed.append(Path(name).stem)
 changed.sort()
 need(changed==q["changed_source_owners"]==SC["changed_source_owners"],"exact cumulative changed owner set from original822e bytes")
 need(q["static_authority"]==cq["actual_source_authority"],"new actual source authority")
 fact=dict(status="PASS_RECORDED_LATEST7F_COMPILER_CORRECTION_SOURCE_ONLY",source_index=q["source_index"],counts=q["source_counts"],changed_source_owners=sorted(changed),parent_source=parent["fact"],correction=correction,all110_current_members_read=True,complete82_and_both14_inverse=True,changed_client_files_from_parent=changes,all_clients_unchanged_from_parent=True,all_previous_source_stages_reexecuted_by_binding=False,old_H_jobs_replayed=False,compiler_executed=False,native_executed=False,parent_native_qualification_inherited=False)
 return dict(index=I,groups=groups,builder=M,handoff=H,fact=fact)
def verify(read,q):
 v=source(read,q);M,I=v["builder"],v["index"];source82=v["groups"]["source82"]
 OR=module(read,q["operator_records"],"_current_cold_operator_records",OPERATOR)
 need(q["cold_expected"]["task_kind"]=="cold"and q["cold_expected"]["timeout_seconds"]==600 and q["cold_expected"]["memory_max_bytes"]==4294967296 and q["cold_expected"]["exit_code"]==0,"original600s/4GiB actual cold")
 r=OR.verify(read,q["cold_authority"],q["cold_expected"])
 H=json.loads(read(q["cold_handoff"]));R=json.loads(read(q["cold_report"]));J=json.loads(read(H["original65"]))
 assert H["report"]==q["cold_report"]and H["native"]==R["native"]==q["native"]
 assert R["status"]==H["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"
 assert R["source_index"]==q["source_index"]and R["original65"]==H["original65"]and len(R["children"])==65
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(J["units"])+1==65 and J["units_planned"]==64 and J["limits"]==M.LIMITS
 assert J["complete_core_bodies_matched"]==I["functions"]==q["source_counts"]["functions"] and J["link_exit"]==0 and J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 root=Path(H["original65"]["path"]).parent;objects=[]
 for row,p in zip(J["units"],J["processes"][:64]):
  n=row["name"];assert p["name"]==n and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
  b=source82["tools/current_runtime/source/units/"+n+".hepta"]
  assert pin(b)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and row["source_sha256"]==pin(b)["sha256"]
  assert read(dict(path=str(root/(n+".hepta")),**pin(b)))==b
  ob=read(dict(path=str(root/(n+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  assert pin(ob)==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])and len(ob)<=M.LIMITS["object_bytes"]
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",ob,16)==(1,62)
  assert read(dict(path=str(root/(n+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b"";objects.append(ob)
 payload=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 p=J["processes"][-1];assert p["name"]=="link"and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
 assert read(dict(path=str(root/"link.request.bin"),bytes=p["input_bytes"],sha256=p["input_sha256"]))==payload and len(payload)<=M.LIMITS["link_bytes"]
 nb=read(q["native"]);assert pin(nb)==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])
 assert len(nb)<=M.LIMITS["image_bytes"]and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",nb,16)==(2,62)
 assert read(dict(path=str(root/"link.stderr"),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b""
 for i,c in enumerate(R["children"]):
  tool=str(root/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  assert c==dict(executable=tool,argv=[tool],cwd=str(root),env={"PATH":""})
 for n,e in J["inputs"].items():read(dict(path=n,**e))
 for e in R["watched_inputs"].values():read(e)
 return M,I,dict(status="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY",source=v["fact"],native=q["native"],source_index=q["source_index"],cold_authority=q["cold_authority"],actual_operator_cold=r,new_local_execution=True,new_CI_execution=False,original_ai395_jobs_recovered=False)
