"""Read-only exact11000d source predicates and whole110 inverse to frozen7f."""
import ast,contextlib,hashlib,io,json,pathlib,sys,threading,types,zlib
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
PARENT={"bytes":37315,"sha256":"7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"}
CURRENT={"bytes":39233,"sha256":"11000d06719f6961d5d699b543d90e2094b69ce25b20a8eb4b3ac58c59302b0c"}
CONTROL={"bytes":39531,"sha256":"c25d61cdf6313ae734c6d45356d69f6d791889d0eb668b81146ab70404056b17"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
CORE={"bytes":34496,"sha256":"8c661ac85889bec2d8ce08cd7bb9d80ce26cebf77112c03cb7564c9efa78dc3c"}
OPERATOR={"bytes":23062,"sha256":"c0dfd6a6821445551193fde205bed806937277e71c3587383c4b9d0e8ccba662"}
STATUS="PASS_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_AND_FORWARD_SOURCE_ONLY"
SCHEMA="r47.latest7f-public-bridge-complex-view-forward.static-source-index.v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique complete JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def locked(read,e,expected=None):
 b=read(e);need(pin(b)==ident(e),"whole fixed input "+e["path"])
 if expected is not None:need(pin(b)==ident(expected),"fixed exact input "+e["path"])
 return b
def module(read,e,name,expected):
 b=locked(read,e,expected);ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def unpack(read,row):
 need(set(row)=={"codec","file","decoded"}and row["codec"]=="zlib","one exact complete zlib stream")
 z=zlib.decompressobj();raw=z.decompress(locked(read,row["file"]))+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==ident(row["decoded"]),"complete compressed and decoded identity")
 return raw,parse(raw)
def restore(read,q,current_index,current_groups,M):
 need(q["schema"]=="r47.latest7f-public-bridge.source-correction-layer.v1"and q.get("ready")is True,"explicit ready latest7f source endpoint")
 P=parse(locked(read,q["parent_index"],PARENT));I=parse(locked(read,q["source_index"],CURRENT));H=parse(locked(read,q["handoff"]));R=parse(locked(read,q["report"]))
 need(I==current_index and P["schema"]=="r47.real344.low-high-complex.static-source-index.v1"and I["schema"]==SCHEMA,"exact adjacent source identities")
 need(R["schema"]=="r47.latest7f-public-bridge-complex-view-forward.source-report.v1"and H["schema"]=="r47.latest7f-public-bridge-complex-view-forward.source-handoff.v1","exact whole source record schemas")
 need(I["status"]==H["status"]==R["status"]==STATUS and I["actual_source"]is True,"full actual source success")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==q["report"],"one exact source H/R/index")
 need(I["parent_index"]==R["parent_index"]==q["parent_index"]and H["assembly"]==R["assembly"]==q["assembly"],"fixed original parent path and source assembly")
 need(P["limits"]==I["limits"]==M.LIMITS and len(M.LIMITS)==14 and I["unit_count"]==P["unit_count"]==64,"all original64 and14 limits")
 for x in(I,H,R):need(x["actual_cold"]is None and x["actual_native"]is None,"no old native or cold qualification")
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[k]is False,"source-only scope "+k)
 need(R["all_new_native_scores"]is None and R["original100_native_qualification"]is None and R["original100_execution_not_performed"]is True,"no inherited population qualification")
 proof_names=("full_source_inverse","unit_proof","native_ssa_proof","declaration_uniqueness_proof","component_proof","model_proof","public_bridge_proof","forwarding_proof","domain_proof","domain_records")
 for k in proof_names:need(H[k]==R[k],"same complete source proof "+k)
 _,X=unpack(read,H["full_source_inverse"])
 need(X["schema"]=="r47.latest7f-public-bridge-complex-view-forward.complete110-inverse.v1"and X["whole_forward_inverse"]is True and X["before_index"]==P and X["after_index"]==I,"exact complete adjacent110 inverse")
 need(set(X["groups"])==set(current_groups)==set(GROUPS),"all three exact roles")
 ops=X["file_edits"];need(type(ops)is dict and set(ops)<=set(P["source82"]),"explicit source-only file edits")
 restored={};changed=[]
 for group,count in GROUPS.items():
  rows=X["groups"][group]
  need(len(rows)==len(P[group])==len(I[group])==len(current_groups[group])==count and rows.keys()==P[group].keys()==I[group].keys()==current_groups[group].keys(),"complete exact role population")
  restored[group]={}
  for name,row in rows.items():
   need(set(row)=={"before","after","before_utf8","after_utf8"}and row["before"]==ident(P[group][name])and row["after"]==ident(I[group][name]),"complete member identities")
   b,a=row["before_utf8"].encode(),row["after_utf8"].encode()
   need(pin(b)==row["before"]and pin(a)==row["after"]and a==current_groups[group][name],"whole physical forward and inverse")
   text=b
   edits=ops.get(name,[])if group=="source82"else[]
   for edit in edits:
    need(set(edit)=={"before","after"}and edit["before"]and edit["after"],"complete nonempty file edit")
    old,new=edit["before"].encode(),edit["after"].encode();need(text.count(old)==1,"unique whole file forward span");text=text.replace(old,new,1)
   need(text==a,"entire source/client forward result")
   for edit in reversed(edits):
    old,new=edit["before"].encode(),edit["after"].encode();need(text.count(new)==1,"unique whole file inverse span");text=text.replace(new,old,1)
   need(text==b,"entire source/client inverse result")
   if group!="source82":need(a==b,"all28 complete client bytes unchanged")
   elif a!=b:changed.append(name)
   restored[group][name]=b
 need(sorted(changed)==sorted(R["changed_files"])==sorted(R["changed_owners"]+["tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json"]),"exact changed file set")
 need(pin(restored["source82"]["tools/current_runtime/build.py"])==pin(current_groups["source82"]["tools/current_runtime/build.py"])==BUILDER,"original complete builder")
 C=locked(read,q["control"],CONTROL);A=module(read,q["control"],"_exact_latest7f_source_control",CONTROL);U=module(read,q["common"],"_exact_latest7f_common",COMMON)
 need(A.PARENT==PARENT and A.COMMON==COMMON and A.BUILDER==BUILDER and A.STATUS==STATUS,"whole fixed source control identity")
 source=C.decode();start='  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)\n';stop='\n except BaseException as e:R.update(status="FAIL_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_AND_FORWARD_SOURCE_ONLY"'
 need(source.count(start)==source.count(stop)==1,"entire original source predicate boundaries")
 segment=start+source.split(start)[1].split(stop)[0];core="\n".join(line[2:]if line.startswith("  ")else line for line in segment.split("\n"))+"\n"
 need(pin(core.encode())==CORE,"entire original source predicate core");ast.parse(core)
 here=pathlib.Path(q["control"]["path"]).parent;out=pathlib.Path(q["handoff"]["path"]).parent;base=pathlib.Path(q["parent_assembly"]);ip=pathlib.Path(q["parent_index"]["path"])
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"same complete original parent assembly")
 need(q["common"]["path"]==str(here/"COMMON_SOURCE.original.py"),"same fixed common controller path")
 all_inputs=R["all_inputs"];need(all_inputs[q["control"]["path"]]==CONTROL and all_inputs[q["common"]["path"]]==COMMON,"complete recorded source controls")
 outputs={};output_pins={}
 for group in GROUPS:
  for name,e in I[group].items():outputs[e["path"]]=current_groups[group][name];output_pins[e["path"]]=e
 for key in("unit_proof","component_proof","domain_proof"):
  e=H[key];outputs[e["path"]]=locked(read,e);output_pins[e["path"]]=e
 component=parse(outputs[H["component_proof"]["path"]])
 for key in("owner_effective_spec","adjoint_effective_spec"):
  e=component["model_projections"][key];outputs[e["path"]]=locked(read,e);output_pins[e["path"]]=e
 outputs[q["source_index"]["path"]]=locked(read,q["source_index"],CURRENT);output_pins[q["source_index"]["path"]]=q["source_index"]
 packed_rows={pathlib.Path(H[key]["file"]["path"]).name:H[key]for key in("full_source_inverse","native_ssa_proof","declaration_uniqueness_proof","model_proof","public_bridge_proof","forwarding_proof","domain_records")}
 inputs={};replayed={};packed_replayed={};lock=threading.RLock()
 def fixed_read(path):
  path=str(path)
  if path in outputs:return outputs[path]
  need(path in all_inputs,"only original whole input/output "+path)
  return locked(read,dict(path=path,**all_inputs[path]))
 def bind(path,expected=None):
  path=str(path);b=fixed_read(path)
  if expected is not None:need(pin(b)==ident(expected),"exact complete predicate input")
  need(path not in inputs or inputs[path]==b,"stable original predicate input");inputs[path]=b;return b
 def write(path,value):
  path=str(path);b=value if isinstance(value,bytes)else U.enc(value)
  need(path in outputs and outputs[path]==b,"whole existing source output recomputed "+path)
  with lock:
   need(path not in replayed or replayed[path]==pin(b),"one complete recomputed source output");replayed[path]=pin(b)
  return dict(path=path,**pin(b))
 def zwrite(name,value):
  need(name in packed_rows,"only original complete compressed proof")
  row=packed_rows[name];raw,parsed=unpack(read,row);computed=value if isinstance(value,bytes)else U.enc(value)
  need(raw==computed,"whole compressed proof value recomputed "+name)
  need(name not in packed_replayed,"one complete original proof");packed_replayed[name]=ident(row["decoded"]);return row
 def load_module(name,path,expected=None):
  raw=bind(path,expected);ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 env=dict(A.__dict__);env.update(U=U,need=U.need,pin=U.pin,ident=U.ident,enc=U.enc,parse=U.parse,relative=U.relative,read=fixed_read,write=write,here=here,base=base,ip=ip,out=out,inputs=inputs,bind=bind,module=load_module,zwrite=zwrite,R={})
 captured=io.StringIO()
 with contextlib.redirect_stdout(captured):exec(compile(core,q["control"]["path"]+"::readonly-complete-original-predicates","exec"),env)
 need(env["I"]==P and env["before"]==restored and env["after"]==current_groups and env["index"]==I,"entire original110 source product recomputed")
 need(set(packed_replayed)==set(packed_rows)and set(replayed)==set(outputs),"every complete original source proof and product recomputed")
 initial={"schema","started_time_ns","finished_time_ns","compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred","actual_cold","actual_native","full_SOURCE_admission","original100_native_qualification"}
 need(set(R)==set(env["R"])|initial,"complete original source report field population")
 for key,value in env["R"].items():need(U.enc(R[key])==U.enc(value),"whole original source report field recomputed "+key)
 need({p:pin(b)for p,b in inputs.items()}==all_inputs,"all original source inputs fully read and preserved")
 for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all28_clients_unchanged","complete_models_passed","all_inputs_unchanged","public60018_bridge_applied"):need(R[key]is True,"original full source predicate "+key)
 need(R["counts_before"]=={k:P[k]for k in("functions","blocks","instructions","external_calls","unit_count")}and R["counts_after"]=={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},"exact adjacent complete count records")
 need(R["counts_after"]==dict(functions=4459,blocks=44325,instructions=211196,external_calls=25193,unit_count=64),"fixed actual cumulative counts")
 need(env["ns"]["maximum_highest_slot"]<=2047 and env["declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all aggregate and unit SSA declarations")
 need(q["actual_source_authority"]==dict(receipt=q["receipt"],observer=q["observer"]),"one original actual source authority")
 OR=module(read,q["operator_verifier"],"_exact_latest7f_source_operator",OPERATOR);e=q["expected_source"]
 need(e["task_kind"]=="source"and e["controller"]==q["control"]and e["timeout_seconds"]==180 and e["memory_max_bytes"]==2147483648 and e["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and e["stdin"]is None and e["exit_code"]==0,"original actual source resources and complete child environment")
 need(e["supervisor_environment_mode"]=="exact-recorded-latest7f-public-bridge-source-v1","only exact pinned source supervisor branch")
 need(e["command"]==["/usr/bin/python3","-I","-S","-B",q["control"]["path"],"--base-assembly",q["parent_assembly"],"--base-index",q["parent_index"]["path"],"--output",str(out)]and e["cwd"]==str(here),"complete exact original source invocation")
 actual=OR.verify(read,q["actual_source_authority"],e);ar=parse(locked(read,q["receipt"]));stdout=locked(read,ar["stdout"]);stderr=locked(read,ar["stderr"])
 lines=[parse(line)for line in stdout.decode().splitlines()];recomputed=[parse(line)for line in captured.getvalue().splitlines()]
 phases=["candidate110_durable_write_begin","candidate110_durable_write_and_readback"]
 need(not stderr and len(lines)==3 and len(recomputed)==2,"entire source stdout/stderr shape")
 for i,name in enumerate(phases):
  need(set(lines[i])==set(recomputed[i])=={"source_phase","time_ns"}and lines[i]["source_phase"]==recomputed[i]["source_phase"]==name,"same original source phase without new timestamp qualification")
  need(type(lines[i]["time_ns"])is int and R["started_time_ns"]<=lines[i]["time_ns"]<=R["finished_time_ns"],"original complete source timestamps")
 need(lines[0]["time_ns"]<=lines[1]["time_ns"],"original phase order")
 need(lines[-1]==dict(status=STATUS,handoff=q["handoff"],report=q["report"]),"whole original source terminal line")
 for path,b in inputs.items():need(fixed_read(path)==b,"every original source input unchanged at end")
 for path,b in outputs.items():need(locked(read,output_pins[path])==b,"every original source product unchanged at end")
 return P,restored,dict(schema="r47.latest7f-public-bridge.complete-source-record-check.v1",status="PASS_EXACT_LATEST7F_PUBLIC_BRIDGE_SOURCE_RECORDS_ONLY",source_index=q["source_index"],parent_index=q["parent_index"],whole110_forward_inverse=True,whole110_inverse=H["full_source_inverse"],all28_clients_unchanged=True,changed_client_files=[],unchanged_client_files=28,all_function_declarations_unique=True,exact_fixed_source_predicates=CORE,full_source_predicates_replayed_readonly=True,source_clocks_recomputed=False,changed_functions=R["changed_functions"],new_functions=R["new_functions"],relocated_functions=R["relocated_functions"],unchanged_other_functions=R["unchanged_function_count"],counts_before=R["counts_before"],counts_after=R["counts_after"],proofs={k:H[k]for k in proof_names},model_summary=R["model_summary"],actual_source=actual,compiler_executed=False,native_executed=False,Torch_executed=False,parent_native_qualification_inherited=False,actual_cold=None,actual_native=None)
