#!/usr/bin/env python3
"""Read the full original and new Core source; never import or call either model entry."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-current4483-full-Core-integration-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 t=time.monotonic();cpu=time.process_time()
 raw=(ROOT/"CORE_GROUPS_CURRENT4483.v1.py").read_bytes()
 need(pin(raw)==dict(bytes=218154,sha256="9733eb5728b169f4eaecde480a6c10ee23571380288b193e6a6e5a60164e73f8"),"whole fixed new controller")
 old=raw[:137873]
 need(hashlib.sha1(b"blob "+str(len(old)).encode()+b"\0"+old).hexdigest()=="0d77fe1e54e4d4ea78d97569a21dab1dee7190b8","entire original Core module prefix")
 tree=ast.parse(raw);ot=ast.parse(old);compile(raw,"FULL_CURRENT_CORE","exec")
 nodes={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 originals={n.name:n for n in ot.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(len(nodes)==len([n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]),"unique all top-level callable names")
 lines=raw.decode().splitlines(keepends=True)
 def whole(name):
  n=nodes[name];return "".join(lines[n.lineno-1:n.end_lineno]).encode()
 for name,node in originals.items():
  need(ast.dump(node,include_attributes=False)==ast.dump(nodes[name],include_attributes=False),"all original callable AST unchanged "+name)
 added=set(nodes)-set(originals)
 need(added=={"current4483_full_toplevel","current4483_read_assets","bind_current4483",
  "GraphTaskCurrent4483","ThreeGroupTaskCurrent4483","three_original_groups_current4483",
  "_verify_current4483","verify_current4483"},"complete new callable inventory")
 main=nodes["_verify_current4483"]
 grants=[n for n in ast.walk(main)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="before_models"]
 need(len(grants)==1,"one actual parent callback in new main")
 need(any(isinstance(n,ast.Expr)and n.value is grants[0]for n in main.body),"grant is unconditional top-level sequence point")
 def calls(node,name):
  return [n for n in ast.walk(node)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id==name]
 gs=calls(main,"GraphTaskCurrent4483");ts=calls(main,"ThreeGroupTaskCurrent4483")
 need(len(gs)==len(ts)==1 and grants[0].lineno<gs[0].lineno<ts[0].lineno,"all new graph/three child starts after one grant in original order")
 owner=[n for n in ast.walk(main)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)
        and isinstance(n.func.value,ast.Name)and n.func.value.id=="OM"and n.func.attr=="verify"]
 need(len(owner)==1 and ts[0].lineno<owner[0].lineno,"unchanged original Owner call remains after child starts")
 fullcalls=[ast.unparse(n)for n in ast.walk(main)if isinstance(n,ast.Call)]
 oc=[x for x in fullcalls if "['Owner4483Relation'].verify_current4483("in x]
 need(len(oc)==1,"one new Owner whole result bridge")
 for expected in ("binding['current_owner_reference']['union']",
                  "binding['reference147_current']['definitions']","binding['owner_bridge']","binding['owner4483_bridge']"):
  need(expected in oc[0],"actual new Owner call preserves explicit original reference role "+expected)
 need("binding['union_raw']"not in oc[0]and "binding['current']['definitions']"not in oc[0],
      "new4483 definitions/union never impersonate original147 in its chain")
 original_three=whole("three_original_groups");new_three=whole("three_original_groups_current4483")
 need(pin(original_three)==dict(bytes=13770,sha256="cdd4f0eebae7eb9fa0595af26ea94ccb9c8103043c2945d8ecaf1deedc7f1e53"),"complete actual original three callable")
 need(pin(new_three)==dict(bytes=13995,sha256="7f112a67f37f486a954196a307675bc841662d92f800852f5c530fe9062e2d23"),"complete actual new three callable")
 marker=b' mark("full_original_integer_getter4640_and3_executed")'
 need(original_three[original_three.index(marker):]==new_three[new_three.index(marker):],"all original Client code remains byte-identical")
 original_am=[ast.dump(n,include_attributes=False)for n in ast.walk(nodes["three_original_groups"])if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id in("AM","Get","Client")]
 new_am=[ast.dump(n,include_attributes=False)for n in ast.walk(nodes["three_original_groups_current4483"])if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id in("AM","Get","Client")]
 need(original_am==new_am and len(new_am)==3,"all three original model invocation ASTs exactly retained")
 newtext=new_three.decode()
 for expected in ('Adj.prepare_current4483(read,binding["adjoint_request"],binding["adjoint4483_bridge"])',
                  'Adj.normalize_current4483(am,prepared)','Adj.negative_controls_current4483(prepared,am)',
                  'binding["GetterRelation"].verify_current4483(binding["getter_binding"]'):
  need(expected in newtext,"required actual source/result call "+expected)
 need("prepare_current4483("not in whole("bind_current4483").decode(),"original8 Adjoint preparation is not moved before the grant")
 cleanup=nodes["verify_current4483"]
 oldcleanup=ast.dump(originals["verify"],include_attributes=False)
 newcleanup=ast.dump(cleanup,include_attributes=False).replace("verify_current4483","verify").replace("_verify_current4483","_verify")
 need(oldcleanup==newcleanup,"whole original finally cleanup/exception semantics retained")
 for oldname,newname in(("GraphTask","GraphTaskCurrent4483"),("ThreeGroupTask","ThreeGroupTaskCurrent4483")):
  oldmethods={n.name:n for n in originals[oldname].body if isinstance(n,ast.FunctionDef)}
  newmethods={n.name:n for n in nodes[newname].body if isinstance(n,ast.FunctionDef)}
  need(set(oldmethods)==set(newmethods),"complete owned child method set")
  for method in("wait","complete","cleanup"):
   need(ast.dump(oldmethods[method],include_attributes=False)==ast.dump(newmethods[method],include_attributes=False),
        "every original child wait/reap/EOF/complete/cleanup predicate unchanged "+newname+"."+method)
 manifest_raw=(ROOT/"CURRENT4483_CORE_ASSETS.v1.json").read_bytes()
 need(pin(manifest_raw)==dict(bytes=5058,sha256="7332e3b6a659bfca39d0c9f0b2cedd65ddacc75b14ad653fcf855f327c024fa4"),"whole fixed new16 role manifest")
 manifest=json.loads(manifest_raw)
 need(len(manifest["inputs"])==16 and manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
      and manifest["full_SOURCE_admission"]is None and manifest["Core_gate_grant_issued"]is False,"all source inputs and unchanged budgets without permission")
 need(manifest["physical_expected"]==dict(functions=4483,blocks=44388,instructions=210013,external_calls=26550,unit_count=64,unit_function_instances=4513),"exact complete candidate population")
 report=dict(schema="heptatorch.current4483.Core-full-callsite-static-check.v1",
  status="PASS_WHOLE_ORIGINAL_PREFIX_AND_NEW_FIVE_GROUP_CALL_GRAPH",
  complete_original=pin(old),complete_current=pin(raw),manifest=pin(manifest_raw),
  top_level=[dict(name=name,kind=type(node).__name__,**pin(whole(name)))for name,node in nodes.items()],
  all_original_callables_unchanged=True,all_three_original_model_calls_AST_equal=True,
  one_parent_callback_and_original_child_Owner_order=True,all_original_wait_reap_EOF_cleanup_methods_unchanged=True,
  original_reference147_owner_arguments_preserved=True,all_Client_tail_bytes_unchanged=True,
  original_Adjoint8_input_prepare_remains_in_postgrant_child=True,
  new_manifest_input_roles=16,new_source_main_integration_pending=True,
  original_recorded_three_descriptor=dict(bytes=13759,sha256="219451fa5a7d9789ce820e7b533880e4a58f596b3b54d63d5285ff1511c344b9"),
  observed_complete_original_three_function=pin(original_three),
  historical_descriptor_not_asserted_to_equal_current_whole_function=True,
  actual_new_three_source_is_independently_checked_before_fork=True,
  HIA_compiler_executed=False,model_executed=False,native_executed=False,Core_grant=False,full_SOURCE_admission=None,
  elapsed_seconds=time.monotonic()-t,CPU_seconds=time.process_time()-cpu)
 data=enc(report)
 with(ROOT/"STATIC_REPORT.json").open("xb")as f:f.write(data)
 print(json.dumps(dict(status=report["status"],report=pin(data),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()
