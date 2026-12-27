"""Restore one exact typed-half AccumulateGrad census correction to frozen51eb.
Verify complete source records and actual source receipts; execute no native tools.
"""
import ast,copy,hashlib,json,pathlib,sys,types,zlib
RT="tools/current_runtime/source/runtime.hepta"
MF="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"
BP="tools/current_runtime/build.py"
FUNCTION="typedclone2711_leaf_census"
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
COUNTS=("functions","blocks","instructions","external_calls","unit_count")
PARENT={"bytes":37694,"sha256":"51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d"}
SPEC={"bytes":64281,"sha256":"0e026945511eff66a20b8a5096672d4155de9e25db3e36d22b4f04258e20ec24"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
STATUS="PASS_TYPED_HALF_LEAF_ACCUMULATEGRAD_CENSUS_SOURCE_ONLY"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"unique complete JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def locked(read,e,p=None):
 b=read(e);need(pin(b)==ident(e),"whole fixed input "+e["path"])
 if p is not None:need(pin(b)==ident(p),"complete locked original input "+e["path"])
 return b
def module(read,e,name,expected=None):
 b=locked(read,e,expected);ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def unpack(read,row):
 need(set(row)=={"file","decoded","codec"}and row["codec"]=="zlib","one explicit complete zlib inverse")
 dc=zlib.decompressobj();raw=dc.decompress(locked(read,row["file"]))+dc.flush()
 need(dc.eof and not dc.unused_data and not dc.unconsumed_tail and pin(raw)==row["decoded"],"complete single-stream inverse identity")
 return parse(raw)
def gate(M,I,groups):
 need(set(groups)==set(GROUPS),"all complete source and client roles")
 for g,count in GROUPS.items():
  need(len(groups[g])==len(I[g])==count and groups[g].keys()==I[g].keys(),"complete "+g)
  need(all(pin(b)==ident(I[g][n])for n,b in groups[g].items()),"all physical/reconstructed complete bytes "+g)
 source=groups["source82"];by_path={e["path"]:source[n]for n,e in I["source82"].items()}
 need(len(by_path)==82,"unique source paths")
 def read_source(path,digest=None):
  key=str(pathlib.Path(path));need(key in by_path,"original source gate reads only complete82")
  raw=by_path[key]
  if digest is not None:need(hashlib.sha256(raw).hexdigest()==digest,"original manifest complete member identity")
  return raw
 manifest=parse(source[MF]);runtime,units,summary=M.check_sources(manifest,pathlib.Path(I["source82"][MF]["path"]).parent,read_source)
 need(runtime==source[RT]and len(units)==I["unit_count"]==64 and M.LIMITS==I["limits"]and len(M.LIMITS)==14,"original full64 and fourteen unchanged limits")
 parsed=M.parse_source(runtime)
 for k in("functions","blocks","instructions"):need(parsed[k]==I[k],"original aggregate "+k)
 calls=sum(1 for e,r,u in units for t in M.CALL.findall(r)if t.decode("ascii")in u["imports"])
 need(calls==I["external_calls"],"complete original external call count")
 return manifest,runtime,units,summary,parsed
def restore(read,q,current_index,current_groups,M):
 need(q["schema"]=="r47.status9.exact-census-source-correction-layer.v1"and q.get("ready")is True,"fixed ready census correction")
 parent_raw=locked(read,q["parent_index"],PARENT);P=parse(parent_raw)
 I=parse(locked(read,q["source_index"]));H=parse(locked(read,q["handoff"]));R=parse(locked(read,q["report"]))
 need(P["schema"]=="r47.leaf.capacity.static-source-index.v1"and I==current_index,"exact parent and current complete index")
 need(I["schema"]=="r47.typed-half-leaf-accumulategrad-census-source.v1"and H["schema"]=="r47.typed-half-leaf-accumulategrad-census.source-handoff.v1"and R["schema"]=="r47.half-leaf-accumulategrad-census.source-report.v1","explicit correction record schemas")
 need(I["status"]==H["status"]==R["status"]==STATUS,"actual complete source gate status")
 need(H["source_index"]==R["source_index"]==R["index"]==q["source_index"]and H["report"]==q["report"],"exact index and source report")
 need(I["parent_index"]==R["parent_index"]==q["parent_index"]and H["assembly"]==R["assembly"]==q["assembly"],"exact parent/assembly")
 for x in(I,H,R):
  need(x["actual_cold"]is None and x["actual_native"]is None,"no inherited cold or native")
 need(I["actual_source"]is True and H["full_SOURCE_admission"]is None and R["full_SOURCE_admission"]is None,"only actual finite source scope")
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[k]is False,"recorded source-only "+k)
 need(P["limits"]==I["limits"]==R["limits"]==M.LIMITS and len(M.LIMITS)==14,"original unchanged all14 limits")
 need(H["spec"]==R["spec"]==q["spec"],"original exact full function spec pointer")
 S=parse(locked(read,q["spec"],SPEC));need(S["function"]==FUNCTION and S["owner"]==OWNER and S["parent"]["index"]==q["parent_index"],"one frozen correction function")
 old=S["before"]["whole_utf8"].encode();new=S["after"]["whole_utf8"].encode()
 need(pin(old)==ident(S["before"])and pin(new)==ident(S["after"])and len(S["edits"])==2,"complete two-edit function endpoints")
 body=old.decode()
 for e in S["edits"]:
  need(set(e)=={"before","after"}and body.count(e["before"])==1,"exact single forward edit")
  body=body.replace(e["before"],e["after"],1)
 need(body.encode()==new,"complete function forward")
 for e in reversed(S["edits"]):
  need(body.count(e["after"])==1,"exact single inverse edit")
  body=body.replace(e["after"],e["before"],1)
 need(body.encode()==old,"complete function inverse")
 need(H["full_source_inverse"]==R["full_source_inverse"]==R["inverse"]and H["proof"]==R["proof"]and H["unit_proof"]==R["unit_proof"],"complete original proof pointers")
 X=unpack(read,H["full_source_inverse"])
 need(X["schema"]=="r47.half-leaf-census.complete-source82-client28-inverse.v1"and X["whole_forward_inverse"]is True,"explicit full110 inverse")
 need(X["before_index"]==P and X["after_index"]==I and set(X["groups"])==set(GROUPS),"whole actual before/after indexes")
 restored={}
 for g,count in GROUPS.items():
  need(len(current_groups[g])==len(I[g])==len(P[g])==len(X["groups"][g])==count and current_groups[g].keys()==I[g].keys()==P[g].keys()==X["groups"][g].keys(),"complete inverse population "+g)
  restored[g]={}
  for name,row in X["groups"][g].items():
   need(set(row)=={"before","after","before_utf8","after_utf8"}and row["before"]==ident(P[g][name])and row["after"]==ident(I[g][name]),"complete endpoint row "+g+"/"+name)
   before,after=row["before_utf8"].encode(),row["after_utf8"].encode()
   need(pin(before)==row["before"]and pin(after)==row["after"]and after==current_groups[g][name],"whole member forward/reverse identity")
   if g!="source82":need(before==after,"complete28 clients unchanged")
   restored[g][name]=before
 old_manifest,old_runtime,old_units,old_summary,old_parsed=gate(M,P,restored)
 new_manifest,new_runtime,new_units,new_summary,new_parsed=gate(M,I,current_groups)
 need(pin(restored["source82"][BP])==pin(current_groups["source82"][BP])==BUILDER,"unchanged complete original builder")
 need(old_parsed["definitions"][FUNCTION]==old and new_parsed["definitions"][FUNCTION]==new,"full runtime function endpoints")
 need(old_parsed["signatures"]==new_parsed["signatures"]and set(old_parsed["definitions"])==set(new_parsed["definitions"]),"all runtime ABI/effects/function set unchanged")
 for name,b in old_parsed["definitions"].items():
  need(new_parsed["definitions"][name]==(new if name==FUNCTION else b),"all other4452 complete functions unchanged")
 reproduced=dict(restored["source82"])
 for name in(RT,OWNER):
  need(reproduced[name].count(old)==1,"one exact whole body in runtime/owner")
  reproduced[name]=reproduced[name].replace(old,new,1)
  need(reproduced[name].count(new)==1 and reproduced[name].replace(new,old,1)==restored["source82"][name],"whole runtime/owner inverse")
 manifest=copy.deepcopy(old_manifest);manifest["name"]="current96_half_leaf_accumulategrad_census_r47_v1"
 manifest["runtime"].update(sha256=pin(reproduced[RT])["sha256"],**{k:new_parsed[k]for k in("functions","blocks","instructions")})
 manifest.pop("expected_native_sha256",None);changed_entries=[]
 for e in manifest["units"]:
  if "tools/current_runtime/source/"+e["path"]==OWNER:
   e["sha256"]=pin(reproduced[OWNER])["sha256"];e.pop("expected_object_sha256",None);changed_entries.append(e["name"])
 need(changed_entries==["alpha_f64_partition_r39_v1"],"one exact owner manifest change")
 reproduced[MF]=encode(manifest)
 need(reproduced==current_groups["source82"]and manifest==new_manifest,"all82 exact transformation and manifest bytes")
 changed=sorted(n for n in restored["source82"]if restored["source82"][n]!=current_groups["source82"][n])
 need(changed==sorted((RT,MF,OWNER))==R["changed_files"]and R["changed_functions"]==[FUNCTION],"exact three files and one function")
 need(new_summary["module_dependencies"]==old_summary["module_dependencies"]and new_summary["global_exports"]==old_summary["global_exports"],"all original64 DAG and global exports")
 unit_proof=[]
 for (be,bb,bu),(ae,ab,au)in zip(old_units,new_units):
  need(be["name"]==ae["name"]and be["path"]==ae["path"],"whole64 original order")
  need(bu["signatures"]==au["signatures"]and bu["imports"]==au["imports"]and bu["exports"]==au["exports"],"complete unchanged import/export/ABI/effects")
  if be["name"]!="alpha_f64_partition_r39_v1":need(bb==ab,"all other63 unit bytes unchanged")
  unit_proof.append(dict(name=ae["name"],before=pin(bb),after=pin(ab),functions=au["functions"],signatures=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports_exports_ABIs_identical=True))
 need(parse(locked(read,H["unit_proof"]))==dict(units=unit_proof,limits=M.LIMITS,before=old_summary,after=new_summary),"complete original64 ABI/DAG proof")
 need(I["functions"]==P["functions"]==4453 and I["blocks"]==P["blocks"]+22 and I["instructions"]==P["instructions"]+244 and I["unit_count"]==P["unit_count"]==64,"exact complete source delta")
 expected_index=dict(schema="r47.typed-half-leaf-accumulategrad-census-source.v1",status=STATUS,functions=new_parsed["functions"],blocks=new_parsed["blocks"],instructions=new_parsed["instructions"],external_calls=I["external_calls"],unit_count=64,limits=M.LIMITS,parent_index=q["parent_index"],actual_source=True,actual_cold=None,actual_native=None,**{g:I[g]for g in GROUPS})
 need(I==expected_index and R["counts_before"]=={k:P[k]for k in COUNTS}and R["counts_after"]=={k:I[k]for k in COUNTS},"whole actual index and counts")
 A=module(read,q["control"],"_actual_census_apply",q["control"])
 need(A.PARENT==PARENT and A.BUILDER==BUILDER and A.SPEC==SPEC and A.MODEL==ident(q["model"])and A.CENSUS==ident(q["census"]),"fixed complete controller dependencies")
 V=module(read,q["model"],"_actual_census_model",A.MODEL)
 census=locked(read,q["census"],A.CENSUS)
 independent=V.verify(old_runtime.decode(),S,census)
 need(parse(locked(read,H["proof"]))==independent,"whole independent read-only source model recomputed")
 need(R["all64_original14_passed"]is True and R["complete82_forward_inverse"]is True and R["complete28_unchanged"]is True and R["all_inputs_unchanged"]is True,"complete original source-report assertions")
 for path,e in R["all_inputs"].items():locked(read,dict(path=path,**e))
 for row in(q["control"],q["spec"],q["model"],q["census"],q["parent_index"]):
  need(R["all_inputs"][row["path"]]==ident(row),"actual source report complete input")
 need(q["actual_source_authority"]==dict(receipt=q["receipt"],observer=q["observer"]),"exact new actual source authority")
 OR=module(read,q["operator_verifier"],"_actual_census_operator_records",q["operator_verifier"])
 e=q["expected_source"]
 need(e["task_kind"]=="source"and e["controller"]==q["control"]and e["timeout_seconds"]==180 and e["memory_max_bytes"]==2147483648 and e["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and e["stdin"]is None and e["exit_code"]==0,"original source command budget/environment")
 need(e["supervisor_environment_mode"]=="exact-recorded-census-source-v1","one exact new source environment variant")
 actual=OR.verify(read,q["actual_source_authority"],e)
 receipt=parse(locked(read,q["receipt"]));stdout=locked(read,receipt["stdout"]);stderr=locked(read,receipt["stderr"])
 need(not stderr and len(stdout.splitlines())==1,"complete source stdout/stderr")
 need(parse(stdout)==dict(status=STATUS,handoff=q["handoff"],report=q["report"]),"whole actual source stdout binds final handoff/report")
 need(e["command"]==["/usr/bin/python3","-I","-S","-B",q["control"]["path"],"--base-assembly",q["parent_assembly"],"--base-index",q["parent_index"]["path"],"--output",str(pathlib.Path(q["handoff"]["path"]).parent)]and e["cwd"]==str(pathlib.Path(q["control"]["path"]).parent),"exact new source execution argv/cwd")
 return P,restored,dict(schema="r47.status9.census-correction-source-record-check.v1",status="PASS_EXACT_CENSUS_CORRECTION_SOURCE_RECORDS_ONLY",source_index=q["source_index"],parent_index=q["parent_index"],spec=q["spec"],whole110_inverse=H["full_source_inverse"],whole_function_forward_inverse=True,all82_exact_forward_reverse=True,all28_clients_unchanged=True,all_original64_and14=True,changed_files=changed,changed_functions=[FUNCTION],counts_before={k:P[k]for k in COUNTS},counts_after={k:I[k]for k in COUNTS},source_model=H["proof"],unit_proof=H["unit_proof"],actual_source=actual,compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None)
