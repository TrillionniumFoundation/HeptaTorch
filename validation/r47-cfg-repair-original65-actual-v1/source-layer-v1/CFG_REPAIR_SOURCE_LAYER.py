"""Read-only exact0ebe correction predicates and whole110 inverse to frozen11000d."""
import ast,contextlib,hashlib,io,json,pathlib,sys,threading,types,zlib
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
PARENT={"bytes":39233,"sha256":"11000d06719f6961d5d699b543d90e2094b69ce25b20a8eb4b3ac58c59302b0c"}
CURRENT={"bytes":37774,"sha256":"0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09"}
CONTROL={"bytes":23574,"sha256":"e29c443ae9b3233338053d3dc754c0d9cb00cdc85b4504e5657c2787f7aa2db4"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
CORE={"bytes":19106,"sha256":"8278cce81bbdf6d6be106b109805e5a22c1e71a38d979f0f5b5cdcd1fb1f12db"}
OPERATOR={"bytes":24097,"sha256":"bd6268b2ad5625eaf27f59a9174cca8cca9beeeebbcbb141e8c0328ad295d523"}
STATUS="PASS_COMPLEX_LEAF_UNREACHABLE_BLOCK_REPAIR_SOURCE_ONLY"
SCHEMA="r47.complex-leaf-unreachable-block-repair.static-source-index.v1"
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
 need(q["schema"]=="r47.latest7f-compiler-correction.source-correction-layer.v1"and q.get("ready")is True,"explicit ready latest7f source endpoint")
 P=parse(locked(read,q["parent_index"],PARENT));I=parse(locked(read,q["source_index"],CURRENT));H=parse(locked(read,q["handoff"]));R=parse(locked(read,q["report"]))
 need(I==current_index and P["schema"]=="r47.latest7f-public-bridge-complex-view-forward.static-source-index.v1"and I["schema"]==SCHEMA,"exact adjacent source identities")
 need(R["schema"]=="r47.complex-leaf-cfg-repair.source-report.v1"and H["schema"]=="r47.complex-leaf-cfg-repair.source-handoff.v1","exact whole source record schemas")
 need(I["status"]==H["status"]==R["status"]==STATUS and I["actual_source"]is True,"full actual source success")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==q["report"],"one exact source H/R/index")
 need(I["parent_index"]==R["parent_index"]==q["parent_index"]and H["assembly"]==R["assembly"]==q["assembly"],"fixed original parent path and source assembly")
 need(P["limits"]==I["limits"]==M.LIMITS and len(M.LIMITS)==14 and I["unit_count"]==P["unit_count"]==64,"all original64 and14 limits")
 for x in(I,H,R):need(x["actual_cold"]is None and x["actual_native"]is None,"no old native or cold qualification")
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[k]is False,"source-only scope "+k)
 need(H["full_SOURCE_admission"]is None and R["full_SOURCE_admission"]is None and R["parent_cold_failure_not_overwritten"]is True,"no inherited native qualification or overwritten parent failure")
 proof_names=("full_source_inverse","unit_proof","native_ssa_proof","declaration_uniqueness_proof","cfg_proof","equivalence_proof","model_proof")
 for k in proof_names:need(H[k]==R[k],"same complete source proof "+k)
 _,X=unpack(read,H["full_source_inverse"])
 need(X["schema"]=="r47.complex-leaf-cfg-repair.complete110-inverse.v1"and X["whole_forward_inverse"]is True and X["before_index"]==P and X["after_index"]==I,"exact complete adjacent110 inverse")
 need(set(X["groups"])==set(current_groups)==set(GROUPS),"all three exact roles")
 need(X["repair_spec"]==H["repair_spec"]==R["repair_spec"],"one exact full dead-block repair spec")
 restored={};changed=[]
 for group,count in GROUPS.items():
  rows=X["groups"][group]
  need(len(rows)==len(P[group])==len(I[group])==len(current_groups[group])==count and rows.keys()==P[group].keys()==I[group].keys()==current_groups[group].keys(),"complete exact role population")
  restored[group]={}
  for name,row in rows.items():
   need(set(row)=={"before","after","before_utf8","after_utf8"}and row["before"]==ident(P[group][name])and row["after"]==ident(I[group][name]),"complete member identities")
   b,a=row["before_utf8"].encode(),row["after_utf8"].encode()
   need(pin(b)==row["before"]and pin(a)==row["after"]and a==current_groups[group][name],"whole physical forward and inverse")
   # The complete fixed SOURCE predicate below reexecutes every function/container/manifest forward and inverse.
   if group!="source82":need(a==b,"all28 complete client bytes unchanged")
   elif a!=b:changed.append(name)
   restored[group][name]=b
 need(sorted(changed)==sorted(R["changed_files"])==sorted(["tools/current_runtime/source/units/f64_normalization_low_r46_v1.hepta","tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json"]),"exact changed file set")
 need(pin(restored["source82"]["tools/current_runtime/build.py"])==pin(current_groups["source82"]["tools/current_runtime/build.py"])==BUILDER,"original complete builder")
 C=locked(read,q["control"],CONTROL);A=module(read,q["control"],"_exact_latest7f_source_control",CONTROL);U=module(read,q["common"],"_exact_latest7f_common",COMMON)
 need(A.PARENT==PARENT and A.COMMON==COMMON and A.BUILDER==BUILDER and A.STATUS==STATUS,"whole fixed source control identity")
 source=C.decode();start='  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)\n';stop='\n except BaseException as e:R.update(status="FAIL_COMPLEX_LEAF_UNREACHABLE_BLOCK_REPAIR_SOURCE_ONLY"'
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
 for key in("unit_proof","equivalence_proof"):
  e=H[key];outputs[e["path"]]=locked(read,e);output_pins[e["path"]]=e
 _,models=unpack(read,H["model_proof"])
 for key in("owner_effective_spec","adjoint_effective_spec"):
  e=models[key];outputs[e["path"]]=locked(read,e);output_pins[e["path"]]=e
 outputs[q["source_index"]["path"]]=locked(read,q["source_index"],CURRENT);output_pins[q["source_index"]["path"]]=q["source_index"]
 packed_rows={pathlib.Path(H[key]["file"]["path"]).name:H[key]for key in("full_source_inverse","cfg_proof","native_ssa_proof","declaration_uniqueness_proof","model_proof")}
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
 initial={"schema","started_time_ns","finished_time_ns","compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred","actual_cold","actual_native","full_SOURCE_admission"}
 need(set(R)==set(env["R"])|initial,"complete original source report field population")
 for key,value in env["R"].items():need(U.enc(R[key])==U.enc(value),"whole original source report field recomputed "+key)
 need({p:pin(b)for p,b in inputs.items()}==all_inputs,"all original source inputs fully read and preserved")
 for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","all4459_and4487_CFGs_reachable","complete82_forward_inverse","complete28_forward_inverse","all28_clients_unchanged","complete_original_models_replayed","complete_model_results_equal_except_explicit_source_identity","contextual_end_identifiers_unchanged","all_inputs_unchanged"):need(R[key]is True,"original full source predicate "+key)
 need(R["counts_before"]=={k:P[k]for k in("functions","blocks","instructions","external_calls","unit_count")}and R["counts_after"]=={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},"exact adjacent complete count records")
 need(R["counts_after"]==dict(functions=4459,blocks=44324,instructions=211195,external_calls=25193,unit_count=64),"fixed actual cumulative counts")
 need(env["ns"]["maximum_highest_slot"]<=2047 and env["declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all aggregate and unit SSA declarations")
 need(q["actual_source_authority"]==dict(receipt=q["receipt"],observer=q["observer"]),"one original actual source authority")
 OR=module(read,q["operator_verifier"],"_exact_latest7f_source_operator",OPERATOR);e=q["expected_source"]
 need(e["task_kind"]=="source"and e["controller"]==q["control"]and e["timeout_seconds"]==180 and e["memory_max_bytes"]==2147483648 and e["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and e["stdin"]is None and e["exit_code"]==0,"original actual source resources and complete child environment")
 need(e["supervisor_environment_mode"]=="exact-recorded-complex-leaf-cfg-repair-source-v2","only exact pinned source supervisor branch")
 need(e["command"]==["/usr/bin/python3","-I","-S","-B",q["control"]["path"],"--base-assembly",q["parent_assembly"],"--base-index",q["parent_index"]["path"],"--output",str(out)]and e["cwd"]==str(here),"complete exact original source invocation")
 actual=OR.verify(read,q["actual_source_authority"],e);ar=parse(locked(read,q["receipt"]));stdout=locked(read,ar["stdout"]);stderr=locked(read,ar["stderr"])
 lines=[parse(line)for line in stdout.decode().splitlines()];recomputed=[parse(line)for line in captured.getvalue().splitlines()]
 need(not stderr and len(lines)==1 and not recomputed,"entire original source stdout/stderr shape")
 need(lines[-1]==dict(status=STATUS,handoff=q["handoff"],report=q["report"]),"whole original source terminal line")
 for path,b in inputs.items():need(fixed_read(path)==b,"every original source input unchanged at end")
 for path,b in outputs.items():need(locked(read,output_pins[path])==b,"every original source product unchanged at end")
 return P,restored,dict(schema="r47.latest7f-compiler-correction.complete-source-record-check.v1",status="PASS_EXACT_COMPLEX_LEAF_CFG_REPAIR_SOURCE_RECORDS_ONLY",source_index=q["source_index"],parent_index=q["parent_index"],whole110_forward_inverse=True,whole110_inverse=H["full_source_inverse"],all28_clients_unchanged=True,changed_client_files=[],unchanged_client_files=28,all_function_declarations_unique=True,exact_fixed_source_predicates=CORE,full_source_predicates_replayed_readonly=True,source_clocks_recomputed=False,changed_functions=R["changed_functions"],unchanged_other_functions=R["unchanged_function_count"],counts_before=R["counts_before"],counts_after=R["counts_after"],proofs={k:H[k]for k in proof_names},all4459_and4487_CFGs_reachable=True,one_unreachable_block_removed=True,original_models_replayed=True,source_identity_projections=env["identity_projections"],serialization_key_projections=env["serialization_projections"],actual_source=actual,compiler_executed=False,native_executed=False,Torch_executed=False,parent_native_qualification_inherited=False,actual_cold=None,actual_native=None)
