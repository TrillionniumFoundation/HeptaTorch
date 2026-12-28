"""Read-only exact7f855 three-order source predicates and complete110 inverse to0aac."""
import ast,contextlib,hashlib,io,json,pathlib,sys,types,zlib
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
PARENT={"bytes":36965,"sha256":"0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b"}
CURRENT={"bytes":37315,"sha256":"7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"}
CONTROL={"bytes":21021,"sha256":"b60c362253348c31eb7476579cd9a5e38e430d2283824b078ba6bd6cd854dd89"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
CORE={"bytes":16164,"sha256":"423866f50c5dcc95a1b4a858f4f563c2f2aeaa5863762b1fffb33e8c99e2758c"}
COMPLEX_MODEL={"bytes":8680,"sha256":"54b149b3dc39db70de0518bca497484740c68ec9da17af9306e70324724be1a8"}
MODEL_CORE_ONE={"bytes":4240,"sha256":"852b60b910f1ac5c5138fab6d9c7fa461b7d3872e7ce1da6d751ef1b4401efd8"}
MODEL_CORE_TWO={"bytes":1402,"sha256":"b4302b9e7a49d02e84933efe3e3605881962ee5f23230fcf455b003a89286336"}
OPERATOR={"bytes":22038,"sha256":"7bd8e818bed5579924e2dc639145a08a77d46fcd8b209e1aeced76d91134d218"}
STATUS="PASS_REAL224_HIGH120_COMPLEX_0AAC_THREE_ORDER_SOURCE_ONLY"
SCHEMA="r47.real344.low-high-complex.static-source-index.v1"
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
def project_composition_enumeration(actual_raw,recorded_raw,spec_raw,V):
 need(pin(spec_raw)=={"bytes":155207,"sha256":"2d5e93f524a67ced09a807e37edfb650a2c6bd02f78b3b45de29904c3ad275f4"},"fixed complete high120 spec")
 actual,recorded=parse(actual_raw),parse(recorded_raw)
 need(enc(actual)==actual_raw and enc(recorded)==recorded_raw,"original complete proof JSON boundaries")
 S=parse(spec_raw);name="rankn_to_copy_tensor";row=S["functions"][name]
 A=V.blocks(row["before"]["text"]);B=V.blocks(row["after"]["text"])
 blocks={}
 for block in("cast_record_gate","cast_options"):
  oldlines=set(A[block].splitlines())
  blocks[block]=[line for line in B[block].splitlines()[1:]if line not in oldlines]
  need(len(blocks[block])==8 and len(set(blocks[block]))==8,"whole eight-line block enumeration")
 gate,options=blocks["cast_record_gate"],blocks["cast_options"]
 need(len(set(gate+options))==16,"all sixteen original pure lines distinct")
 af=actual["high120_structural"]["functions"];rf=recorded["high120_structural"]["functions"]
 need(len(af)==len(rf)==3 and af[0]["function"]==rf[0]["function"]==name,"one exact structural function")
 observed=af[0]["added_or_replaced_pure_lines"];wanted=rf[0]["added_or_replaced_pure_lines"]
 need(wanted==gate+options and observed in(gate+options,options+gate),"only two complete original set-enumeration orders")
 original_order=["cast_record_gate","cast_options"]if observed==gate+options else["cast_options","cast_record_gate"]
 af[0]["added_or_replaced_pure_lines"]=list(wanted)
 projected=enc(actual);need(projected==recorded_raw,"all other complete proof fields and bytes unchanged")
 return projected,dict(schema="r47.real344.fixed-two-block-proof-enumeration.v1",field="high120_structural.functions[0].added_or_replaced_pure_lines",function=name,original_order=original_order,recorded_order=["cast_record_gate","cast_options"],complete_original_blocks=blocks,original=pin(actual_raw),projected=pin(projected),whole_original_utf8=actual_raw.decode(),whole_projected_utf8=projected.decode(),all_other_fields_byte_identical=True,original_verifier_modified=False)
def restore(read,q,current_index,current_groups,M):
 need(q["schema"]=="r47.real344-complex.source-correction-layer.v1"and q.get("ready")is True,"explicit ready real344 complex source endpoint")
 P=parse(locked(read,q["parent_index"],PARENT));I=parse(locked(read,q["source_index"],CURRENT));H=parse(locked(read,q["handoff"]));R=parse(locked(read,q["report"]))
 need(I==current_index and P["schema"]=="r47.high-half-view-release.static-source-index.v1"and I["schema"]==SCHEMA,"exact adjacent source identities")
 need(R["schema"]=="r47.real344.complex.three-order-source-report.v4","fixed original source report schema")
 need(I["status"]==H["status"]==R["status"]==STATUS and I["actual_source"]is True,"full actual source success")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==q["report"],"one source H/R/index")
 need(I["parent_index"]==q["parent_index"]and H["assembly"]==R["assembly"]==q["assembly"],"fixed parent and original source assembly")
 need(P["limits"]==I["limits"]==M.LIMITS and len(M.LIMITS)==14 and I["unit_count"]==P["unit_count"]==64,"all original64 and14 limits")
 for x in(I,H,R):need(x["actual_cold"]is None and x["actual_native"]is None,"no old native or cold qualification")
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[k]is False,"original source-only scope "+k)
 need(R["source_only"]is True and R["low224_numerical_qualification"]is None and R["whole344_numerical_qualification"]is None,"no population qualification inherited")
 proof_names=("full_source_inverse","bounded_models","complex_model","all64_abi_dag","all_ssa_declarations","composition_proof")
 for k in proof_names:need(H[k]==R[k],"same full proof "+k)
 _,X=unpack(read,H["full_source_inverse"])
 need(X["schema"]=="r47.real344.three-order-complete110-inverse.v1"and X["all110_three_orders_equal"]is True and X["all110_three_inverses_equal"]is True and X["before_index"]==P and X["after_index"]==I,"whole110 three-order adjacent inverse")
 need(set(X["groups"])==set(current_groups)==set(GROUPS),"all three exact roles")
 orders=[["low224","high120","complex"],["low224","complex","high120"],["high120","low224","complex"]]
 need([x["order"]for x in X["orders"]]==[x["order"]for x in X["final_inverses"]]==orders and all(x["all110_inverse"]is True for x in X["orders"])and all(x["whole110_inverse"]is True for x in X["final_inverses"]),"all three complete ordered inverses")
 restored={};changed_source=[]
 for g,count in GROUPS.items():
  rows=X["groups"][g];need(len(rows)==len(P[g])==len(I[g])==len(current_groups[g])==count and rows.keys()==P[g].keys()==I[g].keys()==current_groups[g].keys(),"complete role population")
  restored[g]={}
  for name,row in rows.items():
   need(set(row)=={"before","after","before_utf8","after_utf8"}and row["before"]==ident(P[g][name])and row["after"]==ident(I[g][name]),"complete member identities")
   b,a=row["before_utf8"].encode(),row["after_utf8"].encode()
   need(pin(b)==row["before"]and pin(a)==row["after"]and a==current_groups[g][name],"whole physical forward and inverse")
   if g!="source82":need(a==b,"all28 clients unchanged")
   elif a!=b:changed_source.append(name)
   restored[g][name]=b
 need(len(R["changed_units"])==5 and sorted(changed_source)==sorted(R["changed_units"]+["tools/current_runtime/source/manifest.json","tools/current_runtime/source/runtime.hepta"]),"only five owners and runtime/manifest")
 need(pin(restored["source82"]["tools/current_runtime/build.py"])==pin(current_groups["source82"]["tools/current_runtime/build.py"])==BUILDER,"whole original builder")
 C=locked(read,q["control"],CONTROL);A=module(read,q["control"],"_exact_real344_complex_source",CONTROL);U=module(read,q["common"],"_exact_real344_complex_common",COMMON)
 need(A.PARENT==PARENT and A.BUILDER==BUILDER and A.COMMON==COMMON and A.STATUS==STATUS,"complete fixed source controller")
 text=C.decode();start='  phase("start")\n';stop="\n except BaseException as e:"
 need(text.count(start)==text.count(stop)==1,"complete original source predicate boundaries")
 segment=start+text.split(start)[1].split(stop)[0];core="\n".join(line[2:]if line.startswith("  ")else line for line in segment.split("\n"))+"\n"
 need(pin(core.encode())==CORE,"entire original source predicate core");ast.parse(core)
 here=pathlib.Path(q["control"]["path"]).parent;out=pathlib.Path(q["handoff"]["path"]).parent;base=pathlib.Path(q["parent_assembly"]);ip=pathlib.Path(q["parent_index"]["path"])
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"same original ordinary base")
 need(q["common"]["path"]==str(here/"COMMON_SOURCE.original.py"),"fixed common controller path")
 all_inputs=R["all_inputs"];need(all_inputs[q["control"]["path"]]==CONTROL and all_inputs[q["common"]["path"]]==COMMON,"whole recorded control inputs")
 outputs={}
 for g in GROUPS:
  for name,e in I[g].items():outputs[e["path"]]=current_groups[g][name]
 for k in("all64_abi_dag","complex_model","composition_proof"):outputs[H[k]["path"]]=locked(read,H[k])
 outputs[q["source_index"]["path"]]=locked(read,q["source_index"],CURRENT)
 cp=parse(outputs[H["complex_model"]["path"]]);cm=cp["model"];model_out=out/"complex-model"
 model_report=dict(path=str(model_out/"REPORT.json"),**pin(enc(cm)))
 need(model_report==q["complex_model_report"],"exact original complex model report")
 outputs[model_report["path"]]=locked(read,model_report);need(outputs[model_report["path"]]==enc(cm),"whole original model report encoding")
 for k in("dispatch_complete","audit_complete"):
  e=cm[k];need(pathlib.Path(e["path"]).parent==model_out,"original model output path");b=locked(read,e);outputs[e["path"]]=b
  z=zlib.decompressobj();raw=z.decompress(b)+z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==ident(e["decoded"]),"whole original model archive")
 packed_rows={pathlib.Path(H[k]["file"]["path"]).name:H[k]for k in("full_source_inverse","bounded_models","all_ssa_declarations")}
 inputs={};replayed={};phases=[];model_events=[];enumeration_events=[]
 def fixed_read(path):
  path=str(path)
  if path in outputs:return outputs[path]
  need(path in all_inputs,"only original whole input or output "+path)
  return locked(read,dict(path=path,**all_inputs[path]))
 def bind(path,expected=None):
  path=str(path);b=fixed_read(path)
  if expected is not None:need(pin(b)==ident(expected),"exact original predicate input")
  need(path not in inputs or inputs[path]==b,"stable original input");inputs[path]=b;return b
 def write(path,value):
  path=str(path);b=value if isinstance(value,bytes)else enc(value)
  need(path in outputs,"only existing original output "+path)
  if path==H["composition_proof"]["path"]:
   b,event=project_composition_enumeration(b,outputs[path],env["fixed"]["HIGH120_SPEC.json"],env["V"]);enumeration_events.append(event)
  need(outputs[path]==b,"whole source output recomputed "+path)
  need(path not in replayed or replayed[path]==pin(b),"one recomputed output");replayed[path]=pin(b);return dict(path=path,**pin(b))
 def packed(name,value):
  need(name in packed_rows,"only original full compressed proof")
  row=packed_rows[name];raw,parsed=unpack(read,row);need(raw==enc(value)and parsed==parse(enc(value)),"whole proof recomputation "+name);return row
 def phase(name):
  need(type(name)is str,"original phase name");phases.append(name)
 def load_module(name,path,expected=None):
  raw=bind(path,expected);ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(raw,m.__file__,"exec"),m.__dict__)
  if str(path)==str(here/"complex_original"/"MODEL.py"):
   need(pin(raw)==COMPLEX_MODEL,"complete exact complex model")
   model_text=raw.decode();s1=" manifest=json.loads(";e1="\n out.mkdir(parents=True)";s2=" dr=enc(dispatch);";e2="\n return 0\n"
   need(all(model_text.count(x)==1 for x in(s1,e1,s2))and model_text[model_text.index(s2):].count(e2)==1,"complete model predicate boundaries")
   p1=model_text.index(s1);p2=model_text.index(e1,p1);p3=model_text.index(s2,p2);p4=model_text.index(e2,p3)
   model_one="\n".join(line[1:]if line.startswith(" ")else line for line in model_text[p1:p2].split("\n"))+"\n"
   model_two="\n".join(line[1:]if line.startswith(" ")else line for line in model_text[p3:p4].split("\n"))+"\n"
   need(pin(model_one.encode())==MODEL_CORE_ONE and pin(model_two.encode())==MODEL_CORE_TWO,"both complete original model predicate segments")
   ast.parse(model_one);ast.parse(model_two)
   def readonly_model():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated model flags")
    need(sys.argv==[m.__file__,"--output",str(model_out)],"exact original model invocation")
    def put(name,value):
     need(name in("REPORT.json","DISPATCH_MODEL.json.zlib","AUDIT_MODEL.json.zlib"),"three complete original model outputs")
     return write(model_out/name,value)
    menv=dict(m.__dict__);menv.update(out=model_out,put=put)
    captured=io.StringIO()
    with contextlib.redirect_stdout(captured):
     exec(compile(model_one,m.__file__+"::readonly-complete-predicates","exec"),menv)
     exec(compile(model_two,m.__file__+"::readonly-complete-report","exec"),menv)
    output=captured.getvalue();need(len(output.splitlines())==1 and parse(enc(menv["summary"]))==cm,"complete original complex model recomputed")
    model_events.append(parse(output));return 0
   m.main=readonly_model
  return m
 env=dict(A.__dict__);env.update(U=U,need=U.need,pin=U.pin,ident=U.ident,enc=U.enc,parse=U.parse,relative=U.relative,read=fixed_read,write=write,here=here,base=base,ip=ip,out=out,a=types.SimpleNamespace(input_map=None),R={},inputs=inputs,bind=bind,module=load_module,packed=packed,phase=phase)
 exec(compile(core,q["control"]["path"]+"::readonly-complete-original-predicates","exec"),env)
 need(len(enumeration_events)==1,"one explicitly recorded proof enumeration projection")
 need(env["I"]==P and env["before"]==restored and env["after"]==current_groups and env["index"]==I,"original whole110 recomputed")
 initial={"schema","started_time_ns","finished_time_ns","source_only","compiler_executed","native_executed","Torch_executed","actual_cold","actual_native","source_phase_timings"}
 need(set(R)==set(env["R"])|initial,"full original report field population")
 for key,value in env["R"].items():need(R[key]==value,"whole original source report recomputed "+key)
 need({path:pin(b)for path,b in inputs.items()}==all_inputs,"every original source input fully read")
 need(phases==[x["phase"]for x in R["source_phase_timings"]]and len(phases)==9,"same nine original source phase boundaries; no clock substitution")
 need(R["changed_clients"]==[]and len(R["changed_functions"])==5 and R["root_release_unchanged"]=={"bytes":2826,"sha256":"5cfa653a8de276d7c677e2e90faf778a938f8ef8ee47386ab428c2d582d795ad"},"five changes and root release preserved")
 need(R["counts_before"]=={k:P[k]for k in("functions","blocks","instructions","external_calls","unit_count")}and R["counts_after"]=={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},"exact count endpoints")
 need(R["counts_after"]==dict(functions=4456,blocks=44290,instructions=211298,external_calls=25068,unit_count=64),"fixed actual cumulative counts")
 for k in("all_original64_14_passed","all_original_DAG_ABI_unchanged","all110_three_orders_equal","all110_three_inverses_equal","all28_clients_unchanged"):need(R[k]is True,"complete source predicate "+k)
 need(env["declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and env["ss"]["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and env["ss"]["maximum_highest_slot"]<=2047,"all function declarations and native SSA slots")
 need(q["actual_source_authority"]==dict(receipt=q["receipt"],observer=q["observer"]),"one original actual source authority")
 OR=module(read,q["operator_verifier"],"_exact_real344_complex_operator_records",OPERATOR);e=q["expected_source"]
 need(e["task_kind"]=="source"and e["controller"]==q["control"]and e["timeout_seconds"]==180 and e["memory_max_bytes"]==2147483648 and e["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and e["stdin"]is None and e["exit_code"]==0,"original actual source resources and complete child environment")
 need(e["supervisor_environment_mode"]=="exact-recorded-real344-complex-source-v4","only exact pinned source supervisor branch")
 need(e["command"]==["/usr/bin/python3","-I","-S","-B",q["control"]["path"],"--base-assembly",q["parent_assembly"],"--base-index",q["parent_index"]["path"],"--output",str(out)]and e["cwd"]==str(here),"complete original source command and cwd")
 actual=OR.verify(read,q["actual_source_authority"],e);ar=parse(locked(read,q["receipt"]));stdout=locked(read,ar["stdout"]);stderr=locked(read,ar["stderr"])
 lines=stdout.decode().splitlines();phase_rows=[];plain=[]
 for line in lines:
  if line.startswith("SOURCE_PHASE="):phase_rows.append(parse(line[len("SOURCE_PHASE="):]))
  else:plain.append(parse(line))
 need(not stderr and len(lines)==11 and phase_rows==R["source_phase_timings"]and len(model_events)==1 and plain==model_events+[dict(status=STATUS,handoff=q["handoff"],error=None)],"entire original source stdout and stderr, phases and original model event")
 for path,b in inputs.items():need(fixed_read(path)==b,"all original inputs unchanged at end")
 return P,restored,dict(schema="r47.real344-complex.complete-source-record-check.v1",status="PASS_EXACT_REAL344_COMPLEX_SOURCE_RECORDS_ONLY",source_index=q["source_index"],parent_index=q["parent_index"],whole110_forward_inverse=True,whole110_inverse=H["full_source_inverse"],three_complete_orders=orders,all28_clients_unchanged=True,changed_client_files=[],unchanged_client_files=28,all_function_declarations_unique=True,exact_fixed_source_predicates=CORE,exact_complex_model=COMPLEX_MODEL,complex_model_predicate_segments=[MODEL_CORE_ONE,MODEL_CORE_TWO],full_source_predicates_replayed_readonly=True,fixed_two_block_proof_enumeration=enumeration_events,source_phase_sequence=phases,source_clocks_recomputed=False,changed_functions=R["changed_functions"],unchanged_other_functions=4451,new_functions=[],counts_before=R["counts_before"],counts_after=R["counts_after"],proofs={k:H[k]for k in proof_names},complex_model_summary=cm,actual_source=actual,compiler_executed=False,native_executed=False,Torch_executed=False,parent_native_qualification_inherited=False,actual_cold=None,actual_native=None)
