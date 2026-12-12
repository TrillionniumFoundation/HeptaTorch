"""Execute complete report constructors and inspect literal field accesses; no native or Torch."""
from pathlib import Path
import ast,copy,json,struct
SNAPSHOT={"shape","strides","numel","storage_offset","storage_byte_offset","storage_bytes","version","dtype","requires_grad","is_leaf","is_view","base_is_none","physical_hex","logical_hex","gradient_is_none"}
SPEC={"index","family","dtype","dtype_name","width","rank","shape","strides","offset","physical_hex","requires_grad"}
REFERENCE={"spec","before","status","observations","copies"}
QUERY={"rank","sizes","strides","numel","storage_offset","dtype","requires_grad","is_leaf","is_view","base_is_none","contiguous"}
COUNTERS={"cases","extended_fixtures","expected_legacy_refusals","positive_controls","Owner_audits","snapshots","stale_refusals","released_extended"}
def literal_path(node):
 if isinstance(node,ast.Name):return node.id,[]
 if isinstance(node,ast.Subscript)and isinstance(node.slice,ast.Constant)and type(node.slice.value)in(str,int):
  base=literal_path(node.value)
  if base:return base[0],base[1]+[node.slice.value]
 return None
def get(obj,path):
 for key in path:obj=obj[key]
 return obj
def check(s,c,gate,rows,w):
 sources={};inventory=[]
 for name in("support.py","gate.py","qualify.py","read_record.py","original_gate.py","physical_replay.py","source_controls.py","report_schema.py"):
  raw=s.read(Path(s.__file__).with_name(name),c["local_inputs"][name]);tree=ast.parse(raw);sources[name]=(raw,tree)
  for node in ast.walk(tree):
   if isinstance(node,ast.Subscript):
    key=node.slice.value if isinstance(node.slice,ast.Constant)and type(node.slice.value)in(str,int)else ast.unparse(node.slice)
    inventory.append(dict(module=name,line=node.lineno,base=ast.unparse(node.value),key=key,literal=isinstance(node.slice,ast.Constant)))
 actual_gate_tree=sources["gate.py"][1]
 accesses=set()
 roles={"ref":{"execute","fixture_result"},"row":{"execute","family_result"},"r":{"run"},"record":{"record_result"},"count":{"execute","audit","observe","final_check"}}
 for fn in ast.walk(actual_gate_tree):
  if not isinstance(fn,ast.FunctionDef):continue
  for node in ast.walk(fn):
   item=literal_path(node)
   if item and item[0]in roles and fn.name in roles[item[0]]and item[1]:accesses.add((item[0],tuple(item[1])))
 s.need(set(gate.counters())==COUNTERS,"all actual cumulative counters declared")
 fixtures=0;rendered=[];seen_ref=set();constructed_record_cases=0
 record_samples=[
  dict(opcode=13,value=4311744513,payload=bytes(128)),
  dict(opcode=58,value=0,payload=struct.pack("<4Q",0,5,1,0)),
  dict(opcode=141,value=4311744514,payload=struct.pack("<Q",4311744514)),
  dict(opcode=147,value=0,payload=b"")]
 for record in record_samples:
  rendered_record=gate.record_result(record)
  s.need(set(rendered_record)=={"opcode","value","payload_hex"}and bytes.fromhex(rendered_record["payload_hex"])==record["payload"],"actual record serializer covers metadata/partial/targeted/empty payload shapes")
  for base,path in accesses:
   if base in("r","record"):get(record,path)
  constructed_record_cases+=1
 for row in rows:
  s.need(set(row)=={"index","family","baselines","inline"}and type(row["index"])is int,"all full family input fields")
  for base,path in accesses:
   if base=="row":get(row,path)
   if base=="count":get(gate.counters(),path)
  results=[]
  for ref in row["baselines"]:
   s.need(set(ref)==REFERENCE and ref["status"]=="SUCCESS"and set(ref["spec"])==SPEC and set(ref["before"])==SNAPSHOT,"entire immutable independent reference record")
   spec=ref["spec"];before=ref["before"]
   s.need(type(spec["index"])is int and 0<=spec["index"]<1998 and spec["rank"]==len(spec["shape"])==len(spec["strides"]),"true original index and geometry fields")
   s.need(len(ref["observations"])==3 and len(ref["copies"])==2,"all frozen query/copy roles")
   for query in ref["observations"]:
    s.need(set(query)=={"repetition","query","after"}and set(query["query"])==QUERY and set(query["after"])==SNAPSHOT,"all frozen observation fields")
   for copied in ref["copies"]:
    s.need(set(copied)=={"repetition","output","relations","input_after_copy","released_python_tensor","input_after_release"}and set(copied["output"])==SNAPSHOT and set(copied["input_after_copy"])==set(copied["input_after_release"])==SNAPSHOT,"all fixed copy and release fields")
    s.need(set(copied["relations"])=={"same_tensor","same_storage","is_set_to"},"all original relation fields")
   for base,path in accesses:
    if base=="ref":get(ref,path)
   # These are schema-only constructor arguments, not fabricated native measurements.
   positive=[];negative=[];other=before if row["index"]==8 else None
   item=gate.fixture_result(ref,positive,negative,before,other)
   s.need(item==dict(reference_index=spec["index"],positive_controls=[],negative_controls=[],original_input=before,other_extended=other),"actual complete fixture result constructor")
   s.need(json.loads(json.dumps(item,sort_keys=True,allow_nan=False))==item,"exact JSON report round trip")
   results.append(item);fixtures+=1;seen_ref.add(spec["index"])
  summary=gate.family_result(row["index"],row,results,0,0,{})
  s.need(set(summary)=={"index","family","fixtures","first_frame","last_frame","terminal_counts"}and len(summary["fixtures"])==len(row["baselines"]),"actual family report constructor")
  rendered.append(summary)
 s.need(fixtures==40 and len(rows)==len(rendered)==17,"every reference fixture and report branch")
 # The producer's complete report key set must contain every literal pure-reader report access.
 producer_tree=sources["qualify.py"][1];report_calls=[]
 for node in ast.walk(producer_tree):
  if isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="report"for t in node.targets):
   s.need(isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Name)and node.value.func.id=="dict","literal complete producer report")
   report_calls.append(node.value)
 s.need(len(report_calls)==1,"one original complete producer report")
 produced={k.arg for k in report_calls[0].keywords};consumed=set()
 for node in ast.walk(sources["read_record.py"][1]):
  path=literal_path(node)
  if path and path[0]=="report"and path[1]and isinstance(path[1][0],str):consumed.add(path[1][0])
 s.need(consumed<=produced,"all full pure-reader report fields are emitted by the unchanged producer")
 declared=gate.counters();declared.update(cases=17,extended_fixtures=40,expected_legacy_refusals=gate.expected_refusals(rows,w),positive_controls=40,stale_refusals=41,released_extended=41)
 gate.final_check(rows,declared,w)
 refused=[]
 for key in("cases","extended_fixtures","expected_legacy_refusals","positive_controls","stale_refusals","released_extended"):
  bad=dict(declared);bad[key]=0
  try:gate.final_check(rows,bad,w)
  except(AssertionError,KeyError,ValueError):refused.append("counter-"+key)
  else:raise AssertionError("report counter accepted omission "+key)
 first=rows[0]["baselines"][0]
 badrefs=[]
 b=copy.deepcopy(first);del b["spec"]["index"];badrefs.append(("missing-spec-index",b))
 b=copy.deepcopy(first);b["index"]=b["spec"].pop("index");badrefs.append(("wrong-level-index",b))
 for value in(True,-1,1998,"0"):
  b=copy.deepcopy(first);b["spec"]["index"]=value;badrefs.append(("invalid-spec-index-"+repr(value),b))
 for label,b in badrefs:
  try:gate.fixture_result(b,[],[],b["before"],None)
  except(AssertionError,KeyError,ValueError,TypeError):refused.append(label)
  else:raise AssertionError("invalid original reference index accepted "+label)
 for label,record in(("missing-payload",dict(opcode=13,value=1)),("extra-status",dict(opcode=13,value=1,payload=b"",status=0)),("payload-text",dict(opcode=13,value=1,payload="")),("boolean-opcode",dict(opcode=True,value=1,payload=b""))):
  try:gate.record_result(record)
  except(AssertionError,KeyError,ValueError,TypeError):refused.append(label)
  else:raise AssertionError("invalid decoded report record accepted "+label)
 s.need(len(refused)==16,"six counter/six reference/four decoded-record refusals")
 return dict(status="PASS_COMPLETE_ACTUAL_REPORT_CONSTRUCTOR_SCHEMA_ONLY",whole_modules=len(sources),literal_field_accesses=inventory,
  complete40_fixture_schemas=fixtures,all17_family_report_constructors=len(rendered),record_constructor_cases=constructed_record_cases,
  actual_reference_index_path=["spec","index"],unique_selected_reference_indices=sorted(seen_ref),
  producer_report_fields=sorted(produced),pure_consumed_report_fields=sorted(consumed),counter_schema=sorted(COUNTERS),
  schema_refusals=refused,report_constructor_output_sha256=s.sha((json.dumps(rendered,sort_keys=True,allow_nan=False)+"\n").encode()),
  native_executed=False,Torch_executed=False,numerical_acceptance_simulated=False)
