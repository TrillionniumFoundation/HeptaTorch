"""Read-only current source/cold binding. Actual operator records remain distinct from historical H records."""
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
def read_groups(read,I,helper,root=None):
 result={}
 for group,directory,count in GROUPS:
  need(len(I[group])==count,"complete group population "+group)
  if root is not None:need(helper.members(root/directory)==set(I[group]),"complete physical membership "+group)
  rows={}
  for name,e in I[group].items():
   helper.relative(name);physical=e if root is None else dict(path=str(root/directory/name),**ident(e))
   rows[name]=read(physical)
   if group!="source82":ast.parse(rows[name],filename=group+"/"+name)
  result[group]=rows
 return result
def counts(I):
 if I.get("schema")=="r47.half-complex-draft-source-index.v2":
  c=I["counts"];need(all(k not in I or I[k]==c[k]for k in COUNT_KEYS),"conflicting nested count")
 else:c=I
 need(all(type(c[k])is int and c[k]>=0 for k in COUNT_KEYS),"complete integer counts")
 return {k:c[k]for k in COUNT_KEYS}
def source_records(read,q,SC,OR):
 rows=q["source_stages"]
 need([r["role"]for r in rows]==list(ROLES)==[r["name"]for r in SC["stages"]],"complete six current source stages")
 facts=[];reports=[]
 for row,fixed in zip(rows,SC["stages"]):
  expected=row["expected"];need(expected["task_kind"]=="source"and expected["exit_code"]==0,"actual successful source stage")
  need((expected["timeout_seconds"],expected["memory_max_bytes"])==(fixed["timeout_seconds"],fixed["memory_max_bytes"])==(180,2147483648),"original source stage resources")
  need(pin(read(expected["controller"]))==ident(fixed["controller"]),"whole frozen source controller "+row["role"])
  need(expected["env"]==fixed["env"]and expected["stdin"]is None,"exact recorded source environment/input")
  fact=OR.verify(read,row["authority"],expected);command=expected["command"]
  need(command.count("--output")==1,"one declared source output")
  output=Path(command[command.index("--output")+1])
  need(output.is_absolute()and row["report"]["path"]==str(output/fixed["report"]),"report in actual source output")
  report=parse(read(row["report"]));need(report["status"]==fixed["status"],"exact successful source report "+row["role"])
  facts.append(dict(role=row["role"],record=fact,report=row["report"]));reports.append(report)
 return facts,reports
def source(read,q):
 need(q["schema"]=="r47.post-generic-double-layer-original64-binding.v1","explicit generic then leaf then capacity binding")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated exact Python entry")
 SC=parse(read(q["source_contract"]))
 need(SC["schema"]=="r47.post-generic-double-layer-source-cold-contract.v1"and SC["layer_order"]==["generic935d43","complex_leaf_a7b010","capacity51ebf3"],"explicit frozen ordered source layers")
 need(SC["builder"]==BUILDER and SC["baseline_index"]==BASE_INDEX,"unchanged original source foundations")
 H=parse(read(q["static_handoff"]));I=parse(read(q["source_index"]))
 need(q["source_index"]==SC["source_index"]==H["source_index"]and q["static_handoff"]==SC["handoff"],"exact actual capacity source")
 need(ident(q["source_index"])=={"bytes":37694,"sha256":"51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d"},"fixed capacity full index")
 need(q["limits"]==SC["limits"]==I["limits"]and len(I["limits"])==14,"original14 limits")
 groups={};root=Path(H["assembly"]);need(root.is_absolute(),"fixed actual source root")
 for group,folder,count in GROUPS:
  rows=I[group];need(len(rows)==count,"complete current role")
  need({p.relative_to(root/folder).as_posix()for p in(root/folder).rglob("*")if p.is_file()}==set(rows),"complete physical role membership")
  groups[group]={}
  for name,e in rows.items():
   need(e["path"]==str(root/folder/name),"actual declared member path")
   data=read(e);need(pin(data)==ident(e),"complete current member identity")
   if group!="source82":ast.parse(data,filename=e["path"])
   groups[group][name]=data
 M=module(read,I["source82"]["tools/current_runtime/build.py"],"_post_generic_original_builder",BUILDER)
 need(SC["capacity_layer_identity"]=={"bytes":16892,"sha256":"8509317018cf6190baf2d60cd97ace66a3455b1893438d95234d15b95276e023"},"fixed capacity replay module")
 C=module(read,SC["capacity_layer"],"_post_generic_capacity_layer",SC["capacity_layer_identity"])
 L=module(read,SC["leaf_layer"],"_post_generic_leaf_layer",{"bytes":15309,"sha256":"76eacac38667e8e5115c7eb0f1783c2f8fa877b750e91dc4a8f2c0c78b731574"})
 G=module(read,SC["generic_predicates"],"_post_generic_original_generic_contract",{"bytes":4904,"sha256":"92585f11623417d080f2467c53d03c9be5cc8fa8a59f7d1c13e2a6f24591622f"})
 cq=parse(read(SC["capacity_binding"]));lq=parse(read(SC["leaf_binding"]));gq=parse(read(SC["generic_binding"]))
 need(cq["index"]==q["source_index"]and cq["handoff"]==q["static_handoff"]and q["static_authority"]==dict(receipt=cq["receipt"],observer=cq["observer"]),"exact final actual source authority")
 leaf_index,leaf_groups,capacity_fact=C.restore(read,cq,I,groups,M)
 generic_index,generic_groups,leaf_fact=L.restore(read,lq,leaf_index,leaf_groups,M)
 generic_fact=G.verify(read,gq,generic_index,generic_groups,M)
 need(cq["parent_index"]==lq["index"]and lq["parent_index"]==gq["original_generic_index"],"two complete source inverse endpoints")
 need(cq["index"]==SC["source_index"]and lq["index"]==SC["leaf_index"]and lq["parent_index"]==SC["generic_index"],"whole fixed source lineage")
 original=parse(read(gq["original_source_request"]))
 need(q["baseline_index"]==original["baseline_index"]and q["baseline_assembly"]==original["baseline_assembly"],"unchanged original cumulative baseline")
 baseline_raw=read(q["baseline_index"]);need(pin(baseline_raw)==BASE_INDEX,"whole original822e baseline")
 baseline=parse(baseline_raw);need(set(baseline["source82"])==set(I["source82"]),"complete baseline/current82 membership")
 baseline_root=Path(q["baseline_assembly"])/"source82";need(baseline_root.is_absolute(),"explicit physical baseline source root")
 need({p.relative_to(baseline_root).as_posix()for p in baseline_root.rglob("*")if p.is_file()}==set(baseline["source82"]),"complete recovered baseline82 physical membership")
 changed=[];baseline_rebindings=[]
 for name,e in baseline["source82"].items():
  physical=dict(path=str(baseline_root/name),**ident(e));before=read(physical)
  baseline_rebindings.append(dict(member=name,original=e,physical=physical,full_identity_equal=pin(before)==ident(e)))
  if "/source/units/"in name and before!=groups["source82"][name]:changed.append(Path(name).stem)
 changed.sort()
 need(changed==SC["changed_source_owners"]==q["changed_source_owners"],"complete cumulative changed owner set")
 need(counts(I)==SC["source_counts"]==q["source_counts"],"complete frozen current source counts")
 for name,digest in(("compiler",M.COMPILER),("linker",M.LINKER)):
  row=gq["original_tool_read_rebindings"][name]
  need(q[name]==row["to"]and ident(q[name])==ident(row["from"])and pin(read(q[name]))["sha256"]==digest,"same full original tool explicit physical location")
 need(q["builder"]==BUILDER==pin(groups["source82"]["tools/current_runtime/build.py"]),"complete unchanged original builder")
 fact=dict(status="PASS_RECORDED_GENERIC_LEAF_CAPACITY_SOURCE_AND_ORIGINAL64_GATE_ONLY",source_index=q["source_index"],counts=counts(I),changed_source_owners=changed,source_baseline=q["baseline_index"],baseline_source_read_rebindings=baseline_rebindings,all82_baseline_member_bytes_read=True,all110_current_members_read=True,capacity_layer=capacity_fact,leaf_layer=leaf_fact,restored_original_generic_contract=generic_fact,original14_limits=True,all_previous_source_stages_reexecuted_by_binding=False,old_H_jobs_replayed=False,compiler_executed=False,native_executed=False)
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
