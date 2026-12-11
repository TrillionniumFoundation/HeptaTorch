#!/usr/bin/env python3
"""Evaluate the common producer input DAG once per shared parent, rereading every reused byte."""
import ast,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent
SCHEMA="heptatorch.common1217.complete-shared-input-function-derivation.v1"
LAST_REPORT=None
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("common1217 shared inputs: "+message)
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(module,row,read):
 path=Path(module.__file__);expected=RUNTIME/row["directory"]/"project.py"
 need(path==expected and module.HERE==expected.parent,"one explicit unchanged original producer")
 raw=read(expected,row["project_sha256"]);contract=read(expected.with_name("source-contract.json"),row["contract_sha256"])
 need(module.verify_inputs.__code__.co_filename==str(expected),"actual original producer callback path")
 return raw,contract
def inventory(rows):
 need(type(rows) is dict and rows and all(type(p) is type(HERE) and type(b) is bytes for p,b in rows.items()),"complete actual path-to-bytes input map")
 return [{"path":str(p),"bytes":len(b),"sha256":sha(b)}for p,b in sorted(rows.items(),key=lambda x:str(x[0]))]
class Snapshot:
 def __init__(self,module,row,values,read):
  identity(module,row,read);self.row=dict(row);self.values=dict(values);self.seal=sha(encoded(inventory(self.values)));self.reuses=0;self.read=read
  self.check()
 def check(self):
  need(sha(encoded(inventory(self.values)))==self.seal,"complete immutable shared-map identity")
  for p,b in self.values.items():need(self.read(p,sha(b))==b,"reread every whole reused physical input")
 def reuse(self,module):
  identity(module,self.row,self.read);self.check();self.reuses+=1;return dict(self.values)
def validate_derivation(row,components):
 need(type(row) is dict and row.get("schema")==SCHEMA and len(row.get("producers",[]))==6,"complete six-node derivation")
 need(row["source_identity_unchanged"]=="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084","unchanged full HIA identity")
 need(row["baseline"]==dict(directory="integrated_activation1177_view_saved",project_sha256="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6",contract_sha256="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"),"one exact shared original baseline")
 need(row["unshared_preserve"]==dict(directory="expm1_f32_preserve",project_sha256="2c4994f783be7e3fce251e26814806b73e670e893b81f5b21cce56fdfe507214",contract_sha256="e63dcefb89d558aac18adbea29ee58d117e1a4590cb42d26b0a88aa9b4f2c43e"),"original additional preserve branch remains executed")
 for item,component in zip(row["producers"],components,strict=True):
  need({k:item[k] for k in ("name","directory","project_sha256","contract_sha256")}==component,"all unchanged six complete producer identities")
  expm=item["name"]=="expm1";soft_alias=item["name"]=="softmin-saved-result-alias"
  need(item["count"]==1 and type(item["count"]) is int and item["before"]==("p.verify_inputs().items()"if expm else"base().verify_inputs()") and item["after"]==("__common_source_input_parent(p).items()"if expm else"__common_source_input_parent(base())"),"only one declared parent-call substitution")
  need(item["shared_parent"]==("softmin"if soft_alias else"baseline") and item["allow_original_unshared_preserve"] is expm,"one acyclic explicit original-parent graph")
 return row
def derived(module,row,read,parent_callback):
 raw,_=identity(module,row,read);tree=ast.parse(raw,filename=str(module.__file__));nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=="verify_inputs"]
 need(len(nodes)==1,"one complete original input checker");node=nodes[0]
 need(not node.decorator_list and not node.args.posonlyargs and len(node.args.args)==1 and node.args.args[0].arg=="repository" and len(node.args.defaults)==1 and isinstance(node.args.defaults[0],ast.Name)and node.args.defaults[0].id=="ROOT" and node.args.vararg is None and node.args.kwarg is None and not node.args.kwonlyargs,"unchanged repository-only checker signature")
 lines=raw.splitlines(keepends=True);original=b"".join(lines[node.lineno-1:node.end_lineno]);before=row["before"].encode();after=row["after"].encode()
 need(original.count(before)==row["count"]==1 and before!=after,"one exact complete parent-call edit")
 changed=original.replace(before,after,1);need(changed.count(after)==1 and changed.replace(after,before,1)==original,"entire original checker recovered")
 whole=b"".join(lines[:node.lineno-1])+changed+b"".join(lines[node.end_lineno:])
 need(whole.count(changed)==1 and whole.replace(changed,original,1)==raw and sha(raw)==row["project_sha256"],"entire original module byte inverse")
 parsed=ast.parse(changed,filename=str(module.__file__));need(len(parsed.body)==1 and isinstance(parsed.body[0],ast.FunctionDef)and parsed.body[0].name=="verify_inputs","only original complete function is compiled")
 env=dict(module.__dict__);need("__common_source_input_parent" not in env,"new explicit callback namespace")
 env["__common_source_input_parent"]=parent_callback
 exec(compile(changed,str(module.__file__),"exec",dont_inherit=True,optimize=0),env)
 need(module.verify_inputs.__globals__ is module.__dict__ and module.__dict__ is not env,"original module and function globals unmodified")
 result=env["verify_inputs"]()
 need(read(Path(module.__file__),row["project_sha256"])==raw,"whole original module unchanged after local execution")
 return result,dict(name=row["name"],original_module_sha256=sha(raw),original_function_sha256=sha(original),derived_function_sha256=sha(changed),derived_whole_module_sha256=sha(whole),entire_original_function_and_module_recovered=True,all_original_local_predicates_executed=True,only_original_parent_call_shared=True)
def collect(base,producers,components,read):
 global LAST_REPORT
 need(sys.version_info[:2]==(3,12) and not sys.flags.optimize and __debug__,"fixed unoptimized source interpreter")
 spec_raw=read(HERE/"input-graph-derivation.json");spec=validate_derivation(json.loads(spec_raw),components)
 need(len(producers)==6,"all six actual producer objects");identity(base,spec["baseline"],read)
 initial=base.verify_inputs();snapshots={"baseline":Snapshot(base,spec["baseline"],initial,read)}
 result=dict(initial);rows=[];unshared_count=0
 def add(values):
  for p,b in values.items():need(p not in result or result[p]==b,"one full physical identity across all branches");result[p]=b
 for item,module in zip(spec["producers"],producers,strict=True):
  need(item["shared_parent"] in snapshots,"original shared parent already actually checked")
  parent_snapshot=snapshots[item["shared_parent"]]
  def parent_callback(parent,entry=item,snapshot=parent_snapshot):
   nonlocal unshared_count
   if Path(parent.__file__)==RUNTIME/snapshot.row["directory"]/"project.py":return snapshot.reuse(parent)
   need(entry["allow_original_unshared_preserve"] and unshared_count==0,"only original explicit unshared preserve branch")
   identity(parent,spec["unshared_preserve"],read);unshared_count+=1
   original=parent.verify_inputs();inventory(original)
   for p,b in original.items():need(read(p,sha(b))==b,"all original additional preserve inputs reread")
   return original
  values,proof=derived(module,item,read,parent_callback);inventory(values);add(values);rows.append(proof)
  if item["name"]=="softmin":snapshots["softmin"]=Snapshot(module,item,values,read)
 need(unshared_count==1 and snapshots["baseline"].reuses==5 and snapshots["softmin"].reuses==1,"all six original parent calls accounted; one original baseline and one preserve execution")
 for snapshot in snapshots.values():snapshot.check()
 for p,b in result.items():need(read(p,sha(b))==b,"entire final union physically reread")
 result[HERE/"input_graph.py"]=read(HERE/"input_graph.py");result[HERE/"input-graph-derivation.json"]=spec_raw
 LAST_REPORT=dict(status="PASS_ONE_INVOCATION_SHARED_INPUT_GRAPH_ONLY",baseline_actual_executions=1,preserve_actual_executions=1,baseline_full_byte_reread_reuses=5,softmin_full_byte_reread_reuses=1,complete_producer_functions_executed=6,producer_derivations=rows,source_files=len(result),complete_inventory_sha256=sha(encoded(inventory(result))),cross_process_cache_used=False,old_pass_receipts_reused=False,original_module_objects_modified=False,native_executed=False,numerical_qualification_transferred=False)
 return result
def verify_project_origin(project_path,origin_path,read,watched):
 raw=read(origin_path);record=json.loads(raw);need(record["schema"]=="heptatorch.common1217.complete-input-sharing-project-inverse.v1","whole project derivation")
 original_path=RUNTIME/"integrated_activation1217_common/project.py";original=read(original_path,"9826d22e29e3781afbf7c235df5359de7b196c5d62f70fd509f0205da8604e3a");actual=read(project_path,record["derived_project_sha256"])
 need(record["original_project_sha256"]==sha(original),"fixed actual failed original verifier preserved")
 restored=actual
 for edit in reversed(record["edits"]):
  before=edit["before"].encode();after=edit["after"].encode();need(edit["count"]==1 and restored.count(after)==1,"one entire exact project inverse edit")
  restored=restored.replace(after,before,1)
 need(restored==original,"every original common project byte recovered")
 old_contract_path=original_path.with_name("source-contract.json");old_raw=read(old_contract_path,"af2e7ec680d2c60e7c89665e484d422b41ce7943cb48b6b45f263f61e033bae4");old=json.loads(old_raw)
 watched[origin_path]=raw;watched[old_contract_path]=old_raw
 for name,pin in old["local_inputs"].items():
  path=original_path.parent/name;value=read(path,pin);need(path not in watched or watched[path]==value,"entire original common inputs preserved");watched[path]=value
 return record
