"""Actual2019 source routes for the complete original mixed-public-F642541 corpus.

The separately restored800/775/773 bodies are historical proof inputs. They
are never executed or presented as the current build. Every native numeric,
Owner, transaction and real allocation predicate must execute independently.
"""
import hashlib,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BASELINE="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SUM="650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35"
ROUTER="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
OPCODES=(2,12,13,41,53,60,63,66,96,97,98,107,108,111,114,65535)
CHANGED={"history_route_new_edges","private_tensor","record_body",
 "retained_row_release_original","scalar_binary","so_saved_live","so_tensor_live",
 "to_view_base_node","to_view_base_release","valid","view_previous_record"}
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,pin,name,bind):
 raw=bind(path,pin);spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 need(bind(path,pin)==raw,"complete loaded source unchanged")
 return m
def closure(f,root,m):
 seen,pending,external=set(),[root],set()
 while pending:
  name=pending.pop()
  if name in seen:continue
  if name not in f:external.add(name);continue
  seen.add(name);pending.extend(m.calls(f[name]))
 return seen,external
def actual_original_command_guard(actual,canonical,h):
 import re
 _,new=h.blocks(actual);_,old=h.blocks(canonical)
 extras={"b135","b132","b142","b143","b140","b141","b137","b138","b139"}
 need(set(new)==set(old)|extras,"complete current registered command block set")
 opening='  v6:u64 = call(v0,v3) {"function":"getr"}\n'
 need(new["b0"]["lines"][0]==old["b0"]["lines"][0]==opening,"original whole64bit opcode read")
 need(new["b0"]["lines"][-1]=="  branch new_bias b132(v0,v1,v2,v3,v4,v6) b135(v0,v1,v2,v3,v4,v5,v6)\n","unchanged original arguments after new opcode exclusion")
 guard=h.partition_guard(new["b0"]["lines"][1:-1],"v6","new_bias",lambda op:op in(125,127,128,133))
 prior=re.sub(r"\bv([0-6])b\b",lambda m:"v"+m[1],"".join(new["b135"]["lines"]))
 need(prior=="".join(old["b0"]["lines"][1:]),"complete original command guard after new-op exclusion")
 after=b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_elu_unary"}\n'
 before=b'  v494:u64 = call(v469,v474,v475) {"function":"unary"}\n'
 need(new["b27"]["raw"].count(after)==1 and 3 not in OPCODES,"one explicit current unary3 change outside this complete corpus")
 for label in old:
  if label=="b0":continue
  raw=new[label]["raw"]
  if label=="b27":raw=raw.replace(after,before,1)
  need(raw==old[label]["raw"],"whole retained original command block "+label)
 return dict(actual_retained_command_sha256=sha(actual),canonical_command_sha256=sha(canonical),
  new_opcode_guard=guard,new_registered_opcodes=[125,127,128,133],
  complete_original_command_blocks_unchanged_except_explicit_unary3=True,
  current_unary_callee="native_parameterized_elu_unary",original_unary_callee="unary",
  original_corpus_excludes_opcode3=True,unknown65535_delegation_checked_separately=True)

def command_routes(actual,original,m,h):
 args=tuple(("argument",i) for i in range(6));routes={}
 for opcode in OPCODES:
  name="command";seen=[]
  def reader(target,operands):
   if target!="getr":return False,None
   need(operands==(args[0],args[3]),"prefix reads only original64bit opcode")
   return True,opcode
  while name!="softmin_protocol_previous_command":
   need(name in actual and name not in [r["function"] for r in seen] and len(seen)<64,"finite whole current delegation chain")
   target,operands,path=h.trace(actual[name],args,reader)
   need(operands==args,"all six original request/state/reply/extent arguments unchanged")
   seen.append(dict(function=name,sha256=sha(actual[name]),target=target,path=path));name=target
  need(len(seen)==47,"all47 real current command wrappers")
  routes[str(opcode)]=seen
 retained=m.rename(actual["softmin_protocol_previous_command"],"softmin_protocol_previous_command","command")
 final=actual_original_command_guard(retained,original["command"],h)
 entry=actual["entry"];old=original["entry"]
 start=b'  v140:u64 = const() {"value":108}\n';stop=b"  branch predicate_entry_admitted "
 def region(body):
  need(body.count(start)==body.count(stop)==1,"single complete original predicate guard")
  a=body.index(start);b=body.index(stop,a);return body[a:b]
 newguard,oldguard=region(entry),region(old)
 need(entry.replace(newguard,oldguard,1)==old,"all entry bytes outside declared opcode guard remain original800")
 facts=[]
 for opcode in OPCODES:
  observed=h.pure(newguard.decode().splitlines(True),{"v139":opcode})[0]["predicate_entry_admitted"]
  prior=h.pure(oldguard.decode().splitlines(True),{"v139":opcode})[0]["predicate_entry_admitted"]
  need(observed==prior,"every original literal opcode takes its original entry path")
  facts.append(dict(opcode=opcode,predicate_route=observed))
 return dict(actual_command_sha256=sha(actual["command"]),prefixes=routes,
  all47_prefixes_read_only_and_all6_arguments_exact=True,
  retained_original_command_guard=final,entry_whole_guard_inverse_exact=True,
  entry_sha256=sha(entry),original_opcode_entry_facts=facts,
  opcode125_is_currently_registered=True,unknown_control_successor_opcode=65535)

def restore(source,bind):
 bind(Path(__file__).resolve())
 m=load(ROOT/"tests/common2019_sum_f32_v1/source_binding.py",SUM,"public2541_whole2019_inverse",bind)
 h=load(ROOT/"tests/common2019_public_f64_arithmetic2541_v1/command_routes.py",ROUTER,"public2541_readonly_route_parser",bind)
 baseline,whole=m.restore_canonical(source,bind)
 _,actual=m.functions(source,2019);_,original=m.functions(baseline,800)
 old,old_external=closure(original,"public_f64_binary",m)
 current,new_external=closure(actual,"public_f64_binary",m)
 changed={n for n in current&set(original) if actual[n]!=original[n]}
 need(len(old)==175 and len(current)==204 and changed==CHANGED,"complete original/current arithmetic dependency census")
 need(old_external==new_external=={"round_bf16","round_f16"},"exact two imported conversion helpers; full actual build separately binds their units")
 unchanged={n:sha(actual[n]) for n in sorted(current&set(original)) if actual[n]==original[n]}
 need(len(unchanged)==166,"all166 retained whole arithmetic and ownership functions")
 for name in ("public_f64_binary","half_mul_priority","half_mul_cast","half_addsub_tensor",
  "half_div_tensor","half_mul_tensor","half_mul_result_dtype","half_mul_promote",
  "half_mul_element","half_addsub_element","half_div_element","half_mul_f64",
  "half_addsub_f64","half_div_f64","f64_binary","half_mul_previous_binary",
  "integer_pointwise_axis_order","integer_pointwise_compare_axes","dist_probability_stride"):
  need(name in unchanged,"complete actual original numerical/admission function "+name)
 priority,external=closure(actual,"half_mul_priority",m)
 need(len(priority)==14 and not external and all(actual[n]==original[n] for n in priority),"all14 actual singleton/axis-order priority bodies are unchanged")
 scalar=actual["scalar_binary"]
 after=b'"function":"scalar_add_preserving_bits"';before=b'"function":"addf"'
 need(scalar.count(after)==1 and scalar.replace(after,before,1)==original["scalar_binary"],"complete explicit F32 scalar-add selector inverse")
 _,ab=h.blocks(actual["binary"]);_,ob=h.blocks(original["binary"])
 extras={"unified_copysign","unified_copysign_dtype","unified_copysign_mixed","unified_copysign_same","unified_copysign32","unified_copysign64"}
 need(set(ab)==set(ob)|extras,"all and only new copysign blocks")
 for label in ob:
  value=ab[label]["raw"]
  if label=="validate_right":
   need(value.count(b"failure() unified_copysign(s2,o2,l2,r2)")==1,"one complete new guarded route")
   value=value.replace(b"failure() unified_copysign(s2,o2,l2,r2)",b"failure() route(s2,o2,l2,r2)",1)
  need(value==ob[label]["raw"],"entire retained binary block "+label)
 guard=ab["unified_copysign"]["lines"]
 need(guard[-1]=="  branch uc_iscopy unified_copysign_dtype(uc_sc,uc_lc,uc_rc) route(uc_sc,uc_oc,uc_lc,uc_rc)\n","all original binary arguments preserved")
 copysign=h.partition_guard(guard[:-1],"uc_oc","uc_iscopy",lambda op:op==16)
 numeric_routes=[]
 cases=load(ROOT/"tests/public_f64_arithmetic/cases.py",
  "68aba41765e05a925bf29dc53f28503bc180a211d094ccaf8c923596aee04d87",
  "public2541_exact_literal_cases",bind)
 need(cases.CASE_COUNT==len(cases.CASES)==2541 and
  cases.CASE_SHA256=="03f58c4d5ae32ccec0eb3772c6bfcf3f06e868b2bab3fc7ca1d3a196210df239",
  "entire original2541 literal case population")
 pairs=sorted({(cases.dtype(row["left"]),cases.dtype(row["right"]))for row in cases.CASES})
 need(pairs==[(0,4),(1,4),(2,4),(4,0),(4,1),(4,2),(4,4)],
  "all seven original mixed/F64 operand dtype pairs")
 need(actual["public_f64_binary"]==original["public_f64_binary"],
  "entire original public arithmetic dispatcher body")
 for pair in pairs:
  for operation in (1,2,3,4):
   args=(("state",),operation,("left",),("right",))
   def reader(target,operands):
    if target!="tensor_dtype":return False,None
    need(operands in ((args[0],args[2]),(args[0],args[3])),
     "only actual operands' dtype read")
    return True,pair[0]if operands[1]==args[2]else pair[1]
   target,operands,path=h.trace(actual["public_f64_binary"],args,reader)
   need((target,operands,path)==h.trace(original["public_f64_binary"],args,reader),
    "complete actual and original route trace for every literal pair and operation")
   need(target=={1:"half_addsub_tensor",2:"half_addsub_tensor",3:"half_mul_tensor",4:"half_div_tensor"}[operation]
    and operands==args,"original numerical kernel and all argument positions")
   numeric_routes.append(dict(dtype_pair=list(pair),operation=operation,target=target,
    arguments=json.loads(json.dumps(operands,allow_nan=False)),path=path))
 need(len(numeric_routes)==28,"all28 literal pair and operation routes")
 # The only to_command change admits Half/BF16 as_strided. Dtype0/3/4 never
 # satisfies its two-word dtype5/6 predicate; the full original body is restored.
 after=(b"  rejected_half:bool = bool.and(v84,other_f64_command)\n"
        b"  v85:bool = bool.or(rejected_f64,rejected_half)\n")
 before=b"  v85:bool = bool.or(rejected_f64,v84)\n"
 need(actual["to_command"].count(after)==1 and actual["to_command"].replace(after,before,1)==original["to_command"],"complete original F64/F32/private to_command inverse")
 _,to=h.blocks(actual["to_command"]);lines=to["b2"]["lines"]
 need(lines[0]=='  v43:u64 = call(v15,v20) {"function":"tensor_dtype"}\n',"complete original resolved dtype read")
 for dtype in (0,1,2,3,4):
  for opcode in OPCODES:
   values=h.pure(lines[1:-1],{"v43":dtype,"v19":opcode})[0]
   need(values["v84"] is False and values["v85"]==values["rejected_f64"],"new Half allowance cannot affect any original observed dtype")
 commands=command_routes(actual,original,m,h)
 predicates=h.predicate_routes(actual)
 logical=h.logical_previous_route(actual,original)
 return baseline,dict(schema="heptatorch.public-f642541.actual2019.source-relation.v1",
  source_sha256=SOURCE,historical_source_sha256=BASELINE,current_functions=2019,
  complete_current_to800=whole,original_dependency_functions=175,current_dependency_functions=204,
  unchanged_dependency_bodies=unchanged,changed_dependencies=sorted(changed),
  current_added_dependency_bodies={n:sha(actual[n]) for n in sorted(current-set(original))},
  imported_conversion_helpers=sorted(new_external),imported_helpers_bound_by_actual_full117_build=True,
  original_singleton_priority_all14_functions_unchanged=True,
  current_copysign_guard=copysign,current_all28_literal_pair_numeric_routes=numeric_routes,
  scalar_f32_add_has_explicit_different_callee=True,
  scalar_f32_add_not_claimed_universally_equivalent=True,
  actual_all28_routes_enter_original_arithmetic_kernels=True,
  actual_command_routes=commands,actual_predicate_routes=predicates,
  original_logical_dispatch_inverse=logical,
  original_dtype0_through4_to_command_full_body_inverse_exact=True,
  whole_shared_owner_routes=whole["changed_current_sum_dependencies"],
  required_observed_dtype_domain=[0,1,2,3,4],required_observed_rank_domain=[0,4],
  required_observed_graph_operations=[0,3,44],required_observed_public_counts=[0,1],
  required_maximum_Tensor_and_Saved_byte_offset=1073741824,
  numerical_expectations_modified=False,original_Owner_and_resource_assertions_modified=False,
  source_relation_is_not_universal_behavior_equivalence=True,native_executed=False,
  historical_runtime_qualification_transferred=False)
def bind_source(built,inputs,historical):
 need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE and built["functions"]==2019,"actual fixed current2019 build")
 complete=built["common2019_complete_binding"]
 need(complete["complete_build_custody_rechecked"] and complete["all_external_build_inputs_rechecked"]
  and complete["complete_parent_and_original_source_inverses_rechecked"]
  and complete["complete_child_source_inverses_rechecked"]
  and len(complete["complete_native_artifacts"]["artifacts"])==117,"full actual117 build/source ancestry admission")
 context=json.loads(inputs.bind(ROOT/"tests/common2019_public_f64_arithmetic2541_v1/context.json"))
 source=inputs.bind(Path(context["build_directory"])/"runtime.hepta",SOURCE)
 baseline,current=restore(source,inputs.bind)
 need(baseline==inputs.bind(ROOT/"tools/current_runtime/source/runtime.hepta",BASELINE),"explicit full historical800 input")
 prior=historical({"source_sha256":BASELINE},inputs)
 return dict(schema="heptatorch.public-f642541.current2019-and-historical-source-admission.v1",
  actual_source_sha256=SOURCE,actual_native_sha256=IMAGE,actual_current_source_relation=current,
  historical800_to775_to773_original_source_inverse=prior,
  historical_descriptor_contains_source_identity_only=True,historical_source_executed=False,
  prior_sibling_numeric_qualification_transferred=False,
  original_native_or_oracle_PASS_reused=False,full_PyTorch_compatibility_claimed=False)
