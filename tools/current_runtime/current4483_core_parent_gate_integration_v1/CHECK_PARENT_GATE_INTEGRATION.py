"""Read the full fixed task derivation and exercise only pure metadata/gate functions."""
import ast,copy,hashlib,json,sys,time,types
from pathlib import Path

def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def full(path,p):
 b=Path(path).read_bytes();need(pin(b)==p,"whole fixed checker input "+str(path));return b
def index(tree):
 return {n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def same(a,b):return ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
def reject(fn,label):
 try:fn()
 except (AssertionError,KeyError,TypeError,ValueError) as e:return {"name":label,"rejected":True,"exception":type(e).__name__,"message":str(e)}
 raise AssertionError("accepted pure refusal "+label)

def main():
 start=time.monotonic_ns();root=Path(sys.argv[1]);out=Path(sys.argv[2])
 raw=full(root/"CORE_GROUP_TASK_CURRENT4483.v1.py",{"bytes":75376,"sha256":"cb8b4fe4e627fc267fbddef94244fef0c809f5e02e4ce14c2c708ffc974f7aaa"})
 rel=full(root/"COMPLETE_TASK_DERIVATION.json",{"bytes":151892,"sha256":"6dba2ea300b464f660d630c2e297014d5cf5fa8c74c5d77a428a81ded97beeea"})
 R=json.loads(rel);old=R["original_module"]["whole_utf8"].encode()
 need(pin(old)=={"bytes":40188,"sha256":"8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031"},"whole original40K")
 need(old+R["appended_utf8"].encode()==raw and raw[:len(old)]==old,"whole preserved prefix and complete appended source")
 before=R["complete_original_class"]["whole_utf8"];after=R["complete_new_class"]["whole_utf8"];v=before
 for e in R["edits"]:
  need(v.count(e["before"])==e["count"],"complete forward edit count");v=v.replace(e["before"],e["after"])
 need(v==after,"entire new class forward")
 for e in reversed(R["edits"]):
  need(v.count(e["after"])==e["count"],"complete reverse edit count");v=v.replace(e["after"],e["before"])
 need(v==before,"entire original class inverse")
 original=index(ast.parse(old));current=index(ast.parse(raw))
 need(set(original)<=set(current) and all(same(n,current[k])for k,n in original.items()),"all original complete ASTs unchanged")
 compile(raw,"CORE_GROUP_TASK_CURRENT4483.v1.py","exec")
 a=index(original["CoreGroupTask"]);b=index(current["CoreGroupTaskCurrent4483"])
 need(set(a)==set(b),"all original task methods retained")
 unchanged=["close_writer","group_members","wait","collection_plan","complete","cleanup"]
 # collection_plan differs only by the explicit complete result field-set name.
 for name in unchanged:
  if name=="collection_plan":
   x=ast.parse(ast.unparse(a[name]).replace("RESULT_KEYS","CURRENT4483_RESULT_KEYS")).body[0]
   need(same(x,b[name]),"whole original77 collection plan with new return schema")
  else:need(same(a[name],b[name]),"whole unchanged task method "+name)
 need(R["complete_new_gate"]["whole_utf8"]==R["complete_original_gate"]["whole_utf8"].replace("def gate_values(","def gate_values_current4483(").replace("==4470","==4483").replace("==4498","==4513"),
      "all original physical predicates retained except exact new population")
 child=b["child"];auth=b["authorize"]
 nested=[n for n in child.body if isinstance(n,ast.FunctionDef)and n.name=="barrier"]
 need(len(nested)==1,"one original owned child barrier definition")
 barrier=ast.unparse(nested[0])
 for value in ("barrier_count == 0","barrier_count += 1","read_pipe(self.reader)","g['parent_gate_returned'] is True","g['all_seven_context_outputs_retained_in_parent'] is True","g['parent_pid'] == self.parent_pid == os.getppid()","g['child_pid'] == os.getpid()","proof['original_SSA']['aggregate_functions'] == 4483","proof['original_SSA']['unit_function_instances'] == 4513"):
  need(value in barrier,"complete actual gate predicate "+value)
 need(sum(isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="write_pipe" for n in ast.walk(auth))==1,"one descriptor grant write")
 # Compile the actual complete module, then call only its two pure metadata functions.
 ns={"__name__":"_read_only_task_metadata","__file__":str(root/"CORE_GROUP_TASK_CURRENT4483.v1.py")}
 exec(compile(raw,ns["__file__"],"exec"),ns)
 oldmanifest=full(root/"CURRENT_ASSETS_REFERENCE147.json",{"bytes":21085,"sha256":"ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207"})
 newmanifest=full(root/"CURRENT4483_CORE_ASSETS.v1.json",{"bytes":5058,"sha256":"7332e3b6a659bfca39d0c9f0b2cedd65ddacc75b14ad653fcf855f327c024fa4"})
 manifest=json.loads(newmanifest)
 reference={"schema":"r47.current47.core-control-binding.v1","source_unit":ns["UNIT"],
  "manifest":dict(path="/synthetic/reference/CURRENT_ASSETS.json",**pin(oldmanifest)),
  "source":dict(path="/synthetic/reference/SOURCE_CURRENT.py",**ns["CURRENT4483_REFERENCE_SOURCE"]),
  "core":dict(path="/synthetic/reference/FULL_SEMANTIC_CORE_CURRENT.py",**ns["CURRENT4483_REFERENCE_CORE"])}
 controls={"schema":"heptatorch.current4483.full-source.core-control-binding.v1","source_unit":ns["CURRENT4483_TASK_UNIT"],
  "manifest":dict(path="/synthetic/current/CURRENT4483_CORE_ASSETS.v1.json",**pin(newmanifest)),
  "source":dict(path="/synthetic/current/SOURCE_CURRENT4483.py",bytes=0,sha256="0"*64),
  "core":dict(path="/synthetic/current/CORE_GROUPS_CURRENT4483.v1.py",**ns["CURRENT4483_TASK_CORE"])}
 def read(path,row):
  need(path==reference["manifest"]["path"]and {k:row[k]for k in("bytes","sha256")}==pin(oldmanifest),"actual helper only reads complete frozen original manifest")
  return oldmanifest
 def assets(ref=reference,control=controls,m=manifest):
  return ns["current4483_task_assets"]({"current_reference_controls":ref},control,m,read)
 positive=assets();need(len(positive[3])==71 and positive[2]==oldmanifest,"all71 exact asset identities")
 negatives=[]
 for key in ("schema","source_unit"):
  bad=copy.deepcopy(reference);bad[key]+="-wrong";negatives.append(reject(lambda bad=bad:assets(ref=bad),"reference."+key))
 for key in ("manifest","source","core"):
  for field in ("bytes","sha256"):
   bad=copy.deepcopy(reference);bad[key][field]=bad[key][field]+1 if field=="bytes" else "0"*64
   negatives.append(reject(lambda bad=bad:assets(ref=bad),"reference."+key+"."+field))
 bad=copy.deepcopy(controls);bad["core"]["sha256"]="0"*64
 negatives.append(reject(lambda:assets(control=bad),"current.completeCore"))
 for key,value in (("schema","wrong"),("preparation_state","PASS"),("full_SOURCE_admission","PASS"),("Core_gate_grant_issued",True),("native_qualification","PASS"),("full_pytorch_rewrite_complete",True)):
  bad=copy.deepcopy(manifest);bad[key]=value
  negatives.append(reject(lambda bad=bad:assets(m=bad),"manifest."+key))
 bad=copy.deepcopy(manifest);bad["reference_manifest"]["bytes"]+=1
 negatives.append(reject(lambda:assets(m=bad),"manifest.reference"))
 bad=copy.deepcopy(manifest);bad["inputs"].pop("certificate")
 negatives.append(reject(lambda:assets(m=bad),"manifest.missingCompleteInput"))
 bad=copy.deepcopy(controls);bad["manifest"]["path"]=manifest["inputs"]["certificate"]["path"]
 negatives.append(reject(lambda:assets(control=bad),"manifest.pathAliasesInput"))
 bad=copy.deepcopy(controls);bad["manifest"]["path"]=reference["manifest"]["path"]
 negatives.append(reject(lambda:assets(control=bad),"manifest.pathAliasesReference"))
 counts={"functions":4483,"blocks":44388,"instructions":210013,"external_calls":26550,"unit_count":64}
 limits={"synthetic_placeholder":True}
 comparisons=[{"unit":i}for i in range(64)]
 shape={"counts":counts,"original_limits":limits,"all64_original14":True,"original_native_ssa_limit":2047,"all_declared_names_unique":True,
        "all_CFGs_reachable":True,"physical_source_not_projected":True,"summary":{"synthetic":True},"unit_comparisons":comparisons}
 context={"counts":counts,"summary":shape["summary"],"unit_comparisons":comparisons,"units":[{"unit":i}for i in range(64)],
          "ssa":{"status":"PASS_ORIGINAL_NATIVE_SSA_CAPACITY","maximum_highest_slot":2047,"aggregate_functions":4483,"unit_function_instances":4513},
          "declarations":{"status":"PASS_COMPLETE_DECLARATION_UNIQUENESS"},
          "cfg":{"status":"PASS_ALL_NATIVE_CFG_REACHABILITY","aggregate_functions":4483,"unit_function_instances":4513}}
 value=ns["gate_values_current4483"](shape,context,counts,limits)
 need(set(value)=={"physical","original_SSA","full_declarations","full_CFG"},"whole original proof field set")
 gate_negatives=[]
 for key in ns["GATE_FIELDS"]:
  bad=copy.deepcopy(context);del bad[key]
  gate_negatives.append(reject(lambda bad=bad:ns["gate_values_current4483"](shape,bad,counts,limits),"gate.missing."+key))
 for key in ("all64_original14","all_declared_names_unique","all_CFGs_reachable","physical_source_not_projected"):
  bad=copy.deepcopy(shape);bad[key]=False
  gate_negatives.append(reject(lambda bad=bad:ns["gate_values_current4483"](bad,context,counts,limits),"gate."+key))
 for area,key,value in (("ssa","maximum_highest_slot",2048),("ssa","aggregate_functions",4470),("ssa","unit_function_instances",4498),("ssa","status","FAIL"),("cfg","aggregate_functions",4470),("cfg","unit_function_instances",4498),("cfg","status","FAIL"),("declarations","status","FAIL")):
  bad=copy.deepcopy(context);bad[area][key]=value
  gate_negatives.append(reject(lambda bad=bad:ns["gate_values_current4483"](shape,bad,counts,limits),"gate."+area+"."+key))
 need(len(negatives)==19 and len(gate_negatives)==19,"entire selected metadata and physical gate refusal sets")
 result={"schema":"heptatorch.current4483.core-task-static-and-pure-metadata-review.v1",
  "status":"PASS_COMPLETE_DERIVATION_ORIGINAL_METHODS_AND_PURE_REFUSALS",
  "controller":pin(raw),"complete_derivation":pin(rel),"original_module":pin(old),
  "all_original_AST_definitions_unchanged":len(original),"all_original_class_methods_retained":len(a),
  "whole_unchanged_lifetime_methods":unchanged,"complete_original77_collection_plan_retained":True,
  "actual_runtime_fixture_kind":"synthetic metadata only; no physical file or cgroup qualification",
  "metadata_positive_assets":71,"metadata_negative_controls":negatives,
  "gate_positive":True,"gate_negative_controls":gate_negatives,"elapsed_ns":time.monotonic_ns()-start,
  "Core_constructor_called":False,"Core_models_started":False,"SOURCE_executed":False,
  "process_forked":False,"cgroup_observed":False,"physical_source_guard_executed":False,"full_SOURCE_admission":None}
 out.write_bytes(enc(result))
 print(json.dumps({"status":result["status"],"report":pin(enc(result)),"elapsed_ns":result["elapsed_ns"]},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
