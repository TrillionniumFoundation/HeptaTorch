"""Read-only exact high-half-release predicates and complete110 inverse to frozen22c."""
import ast,hashlib,json,pathlib,sys,types,zlib
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
PARENT={"bytes":37656,"sha256":"22c589de7e408a5e3ba8a7ecae91a0d354e0eef40ff7c4e9a953725305474ac5"}
CURRENT={"bytes":36965,"sha256":"0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b"}
CONTROL={"bytes":15493,"sha256":"4a5085e9b804d5613b3bd736c6d81dde158f3cd8c29a9b877628443e0cd63806"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
CORE={"bytes":10890,"sha256":"a990e9723e471576306120826815c5bfec49d22a0a5e391a0011ef34d671c236"}
OPERATOR={"bytes":21229,"sha256":"2623cd09496d3bbcbeb22ab4295356d828568ee215d830a0975836ff1492ee5a"}
STATUS="PASS_HIGH_HALF_VIEW_RELEASE_SOURCE_ONLY"
SCHEMA="r47.high-half-view-release.static-source-index.v1"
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
 need(q["schema"]=="r47.high-half-release.source-correction-layer.v1"and q.get("ready")is True,"explicit ready high-half-release endpoint")
 P=parse(locked(read,q["parent_index"],PARENT));I=parse(locked(read,q["source_index"],CURRENT));H=parse(locked(read,q["handoff"]));R=parse(locked(read,q["report"]))
 need(I==current_index and P["schema"]=="r47.retained93-high196-selected267.static-source-index.v1"and I["schema"]==SCHEMA,"exact adjacent source identities")
 need(H["schema"]=="r47.high-half-view-release.source-handoff.v1"and R["schema"]=="r47.high-half-view-release.source-report.v1","original release record schemas")
 need(I["status"]==H["status"]==R["status"]==STATUS and I["actual_source"]is True,"full actual source success")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==q["report"],"one source H/R/index")
 need(I["parent_index"]==R["parent_index"]==q["parent_index"]and H["assembly"]==R["assembly"]==q["assembly"],"fixed source parent and actual assembly")
 need(P["limits"]==I["limits"]==M.LIMITS and len(M.LIMITS)==14 and I["unit_count"]==P["unit_count"]==64,"all original64 and14 limits")
 for x in(I,H,R):need(x["actual_cold"]is None and x["actual_native"]is None,"no old native or cold qualification")
 for x in(H,R):need(x["full_SOURCE_admission"]is None,"source-only record scope")
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred","original196_population_changed","original318_population_changed","original3043_population_changed"):need(R[k]is False,"original source-only scope "+k)
 need(R["original196_native_qualification"]is None and R["original318_native_qualification"]is None,"no population qualification inherited")
 proof_names=("full_source_inverse","unit_proof","declaration_uniqueness_proof","native_ssa_proof","bounded_model","model_source_bindings")
 for k in proof_names:need(H[k]==R[k],"same full proof "+k)
 _,X=unpack(read,H["full_source_inverse"])
 need(X["schema"]=="r47.high-half-view-release.complete110-inverse.v1"and X["whole_forward_inverse"]is True and X["before_index"]==P and X["after_index"]==I,"whole110 adjacent forward/inverse")
 need(set(X["groups"])==set(current_groups)==set(GROUPS),"all three exact roles")
 restored={};changed_source=[]
 for g,count in GROUPS.items():
  rows=X["groups"][g];need(len(rows)==len(P[g])==len(I[g])==len(current_groups[g])==count and rows.keys()==P[g].keys()==I[g].keys()==current_groups[g].keys(),"complete role population")
  restored[g]={}
  for name,row in rows.items():
   need(set(row)=={"before","after","before_utf8","after_utf8"}and row["before"]==ident(P[g][name])and row["after"]==ident(I[g][name]),"full original member identities")
   b,a=row["before_utf8"].encode(),row["after_utf8"].encode()
   need(pin(b)==row["before"]and pin(a)==row["after"]and a==current_groups[g][name],"whole physical forward and reverse")
   if g!="source82":need(a==b,"all28 clients unchanged")
   elif a!=b:changed_source.append(name)
   restored[g][name]=b
 expected_changed=["tools/current_runtime/source/manifest.json","tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/units/scan3920v1_04.hepta"]
 need(sorted(changed_source)==R["changed_files"]==expected_changed and R["changed_units"]==[expected_changed[-1]],"exact one owner and runtime/manifest changes")
 need(pin(restored["source82"]["tools/current_runtime/build.py"])==pin(current_groups["source82"]["tools/current_runtime/build.py"])==BUILDER,"complete original builder")
 C=locked(read,q["control"],CONTROL);A=module(read,q["control"],"_exact_high_half_release_source",CONTROL);U=module(read,q["common"],"_exact_high_half_release_common",COMMON)
 need(A.PARENT==PARENT and A.BUILDER==BUILDER and A.COMMON==COMMON and A.STATUS==STATUS and A.NAMES==("unifiedhalf2876_previous_tensor_row_release",),"complete fixed source control")
 start='  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)\n';stop="\n except BaseException as e:R.update("
 text=C.decode();need(text.count(start)==text.count(stop)==1,"complete original predicate boundaries")
 segment=start+text.split(start)[1].split(stop)[0];core="\n".join(line[2:]if line.startswith("  ")else line for line in segment.split("\n"))+"\n"
 need(pin(core.encode())==CORE,"complete original source predicates");ast.parse(core)
 here=pathlib.Path(q["control"]["path"]).parent;out=pathlib.Path(q["handoff"]["path"]).parent;base=pathlib.Path(q["parent_assembly"]);ip=pathlib.Path(q["parent_index"]["path"])
 need(q["common"]["path"]==str(here/"COMMON_SOURCE.original.py"),"fixed common controller path")
 all_inputs=R["all_inputs"];need(all_inputs[q["control"]["path"]]==CONTROL and all_inputs[q["common"]["path"]]==COMMON,"complete original input control identity")
 outputs={}
 for g in GROUPS:
  for name,e in I[g].items():outputs[e["path"]]=current_groups[g][name]
 for k in("unit_proof","model_source_bindings"):outputs[H[k]["path"]]=locked(read,H[k])
 outputs[q["source_index"]["path"]]=locked(read,q["source_index"],CURRENT)
 packed_rows={pathlib.Path(H[k]["file"]["path"]).name:H[k]for k in proof_names if k not in("unit_proof","model_source_bindings")}
 inputs={};replayed={}
 def fixed_read(path):
  path=str(path)
  if path in outputs:return outputs[path]
  need(path in all_inputs,"only full originally recorded input or output "+path)
  return locked(read,dict(path=path,**all_inputs[path]))
 def bind(path,expected=None):
  path=str(path);b=fixed_read(path)
  if expected is not None:need(pin(b)==ident(expected),"exact original predicate input")
  need(path not in inputs or inputs[path]==b,"stable original input");inputs[path]=b;return b
 def write(path,value):
  path=str(path);b=value if isinstance(value,bytes)else enc(value)
  recorded=outputs[path]if path in outputs else locked(read,dict(path=path,**pin(b)))
  need(recorded==b,"complete source output recomputed "+path);need(path not in replayed or replayed[path]==pin(b),"one recomputed output")
  outputs[path]=b;replayed[path]=pin(b);return dict(path=path,**pin(b))
 def packed(name,value):
  need(name in packed_rows,"only original full compressed proof")
  row=packed_rows[name];raw,parsed=unpack(read,row);need(raw==enc(value)and parsed==parse(enc(value)),"whole proof recomputation "+name);return row
 def load_module(name,path,expected=None):
  raw=bind(path,expected);ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 env=dict(A.__dict__);env.update(U=U,need=U.need,pin=U.pin,ident=U.ident,enc=U.enc,parse=U.parse,relative=U.relative,read=fixed_read,write=write,here=here,base=base,ip=ip,out=out,R={},inputs=inputs,bind=bind,module=load_module,zwrite=packed)
 exec(compile(core,q["control"]["path"]+"::readonly-original-predicates","exec"),env)
 need(env["I"]==P and env["before"]==restored and env["after"]==current_groups and env["index"]==I,"original complete110 recomputed")
 initial={"schema","started_time_ns","finished_time_ns","compiler_executed","native_executed","Torch_executed","actual_cold","actual_native","full_SOURCE_admission","old_native_qualification_transferred"}
 need(set(R)==set(env["R"])|initial,"full source report field population")
 for key,value in env["R"].items():need(R[key]==value,"whole original source report recomputed "+key)
 need({path:pin(b)for path,b in inputs.items()}==all_inputs,"every original source input fully read")
 need(R["changed_functions"]==list(A.NAMES)and not R["new_functions"]and R["unchanged_function_count"]==4455,"complete one changed body and all4455 unchanged")
 need(R["counts_before"]=={k:P[k]for k in("functions","blocks","instructions","external_calls","unit_count")}and R["counts_after"]=={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},"exact full source count endpoints")
 need(R["counts_after"]==dict(functions=4456,blocks=44288,instructions=211235,external_calls=25064,unit_count=64),"fixed actual release counts")
 for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all_inputs_unchanged","all28_clients_unchanged","complete_bounded_model_passed"):need(R[key]is True,"whole source predicate "+key)
 need(R["native_ssa_counts"]==dict(parent_functions=4456,candidate_functions=4456,parent_unit_instances=4484,candidate_unit_instances=4484,parent_max=2047,candidate_max=2047),"original complete native SSA limit")
 need(q["actual_source_authority"]==dict(receipt=q["receipt"],observer=q["observer"]),"same exact source authority")
 OR=module(read,q["operator_verifier"],"_exact_high_half_release_operator_records",OPERATOR);e=q["expected_source"]
 need(e["task_kind"]=="source"and e["controller"]==q["control"]and e["timeout_seconds"]==180 and e["memory_max_bytes"]==2147483648 and e["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and e["stdin"]is None and e["exit_code"]==0,"actual original source resources and child environment")
 need(e["supervisor_environment_mode"]=="exact-recorded-high-half-release-source-v1","only exact recorded supervisor branch")
 need(e["command"]==["/usr/bin/python3","-I","-S","-B",q["control"]["path"],"--base-assembly",q["parent_assembly"],"--base-index",q["parent_index"]["path"],"--output",str(out)]and e["cwd"]==str(here),"complete actual source command and cwd")
 actual=OR.verify(read,q["actual_source_authority"],e);ar=parse(locked(read,q["receipt"]));so=locked(read,ar["stdout"]);se=locked(read,ar["stderr"])
 need(not se and len(so.splitlines())==1 and parse(so)==dict(status=STATUS,handoff=q["handoff"],report=q["report"]),"entire actual source output")
 for path,b in inputs.items():need(fixed_read(path)==b,"all original inputs unchanged at end")
 return P,restored,dict(schema="r47.high-half-release.complete-source-record-check.v1",status="PASS_EXACT_HIGH_HALF_RELEASE_SOURCE_RECORDS_ONLY",source_index=q["source_index"],parent_index=q["parent_index"],whole110_forward_inverse=True,whole110_inverse=H["full_source_inverse"],all28_clients_unchanged=True,changed_client_files=[],unchanged_client_files=28,all_function_declarations_unique=True,exact_fixed_source_predicates=CORE,full_source_predicates_replayed_readonly=True,unchanged_other_functions=4455,changed_functions=R["changed_functions"],new_functions=[],counts_before=R["counts_before"],counts_after=R["counts_after"],native_ssa_counts=R["native_ssa_counts"],proofs={k:H[k]for k in proof_names},model_summary=R["model_summary"],actual_source=actual,compiler_executed=False,native_executed=False,Torch_executed=False,parent_native_qualification_inherited=False,actual_cold=None,actual_native=None)
