#!/usr/bin/env python3
"""Exercise actual source inverses, wire roles and frozen-policy admission guards."""
import ast,copy,json
def run(verify,gate,cases):
 report=verify.verify();raw=verify.read(verify.HERE/"gate.py",verify.GATE_SHA)
 proof=json.loads(verify.read(verify.HERE/"gate-derivation.json"))
 rows=cases.raw_cases();controls=[]
 def control(name,fn,accepted):
  try:fn()
  except (AssertionError,ValueError,KeyError,TypeError) as exc:
   if accepted:raise
   controls.append(dict(name=name,accepted=False,error_type=type(exc).__name__));return
  verify.need(accepted,"invalid control accepted: "+name);controls.append(dict(name=name,accepted=True))
 control("complete_gate_and_reference_observer_inverses",verify.verify,True)
 for change in proof["changes"]:
  altered=raw.replace(change["after"].encode(),change["before"].encode(),1)
  control("remove_derived_function_"+change["function"],lambda b=altered:verify.inverse(b,proof),False)
 functions=verify.functions(raw.decode())
 for name in sorted(verify.ADDED):
  altered=raw.replace(functions[name].encode(),b"",1)
  control("remove_added_helper_"+name,lambda b=altered:verify.inverse(b,proof),False)
 bad=copy.deepcopy(proof);bad["original_utf8"]+="\n"
 control("changed_original_complete_source",lambda:verify.inverse(raw,bad),False)
 bad2=copy.deepcopy(proof);bad2["changes"].pop()
 control("missing_whole_function_inverse",lambda:verify.inverse(raw,bad2),False)
 bad3=copy.deepcopy(proof);bad3["changes"][0]["count"]=2
 control("ambiguous_inverse_count",lambda:verify.inverse(raw,bad3),False)
 for name,row in cases.OPS.items():
  handles=[4097,4098] if name=="prelu" else [4097]
  packet=gate.native_command(cases.OPS,name,handles)
  verify.need(len(packet)<=8 and all(type(v) is int and 0<=v<(1<<64) for v in packet),
   "complete valid unsigned wire record for "+name)
  if name=="prelu":expected=(3,65556,4097,4098)
  elif name=="glu_last":expected=(3,65554,4097,(1<<64)-1)
  elif name=="glu_channel":expected=(3,65554,4097,1)
  elif name.startswith("nan_to_num"):expected=(3,65557,4097,*row["arguments"])
  else:expected=(3,row["wire"],4097,*row["arguments"])
  control("actual_wire_roles_"+name,lambda got=packet,want=expected:verify.need(got==want,"actual ABI tuple"),True)
 for row in rows:
  names=gate.labels(row);verify.need(len(names)==len(set(names)),"all exact logical tensor role names")
  drops=gate._release_labels(row)
  verify.need(len(drops)==len(set(drops)) and set(drops)<=set(names)
   and row["graph"]["output"] not in drops,"unique declared live release plan retains target")
  if row["family"]=="mutation":
   verify.need(gate._mutation_label(row,row["mutation_target"]) in names,"every mutation targets a real declared tensor")
  if row.get("weight",{}).get("alias_input_root",False):
   verify.need(("root" in drops)==("weight_root" in drops),"same public handle is released consistently in both labels")
 mutations=[r for r in rows if r["family"]=="mutation"]
 policy=dict(schema="heptatorch.cross1119-mixed.actual-saved-policy.v1",
  raw_cases_sha256=cases.sha(cases.data(rows)),mutation_cases=len(mutations),
  decisions=[dict(index=r["index"],mutation_target=r["mutation_target"],expected_backward_refusal=False) for r in mutations],
  reference_report_sha256="0"*64,reference_source_contract_sha256="0"*64)
 tree=ast.parse(verify.read(verify.HERE/"cases.py").decode())
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="cases")
 def check_policy(value):
  env=dict(cases.__dict__);env["read"]=lambda *args,**kwargs:cases.data(value)
  exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),
   "actual-frozen-policy-admission-AST","exec",dont_inherit=True,optimize=0),env)
  return env["cases"]()
 control("synthetic_policy_structure_only",lambda:check_policy(policy),True)
 mutations=[
  ("unknown_field",lambda p:p.update(extra=True)),("missing_field",lambda p:p.pop("schema")),
  ("wrong_schema",lambda p:p.update(schema="other")),("wrong_case_source",lambda p:p.update(raw_cases_sha256="0"*64)),
  ("wrong_denominator",lambda p:p.update(mutation_cases=p["mutation_cases"]-1)),
  ("missing_decision",lambda p:p["decisions"].pop()),("extra_decision",lambda p:p["decisions"].append(p["decisions"][0])),
  ("wrong_index",lambda p:p["decisions"][0].update(index=-1)),
  ("wrong_target",lambda p:p["decisions"][0].update(mutation_target="unknown")),
  ("boolean_replaced_by_integer",lambda p:p["decisions"][0].update(expected_backward_refusal=0)),
  ("unknown_decision_field",lambda p:p["decisions"][0].update(extra=True)),
  ("missing_decision_field",lambda p:p["decisions"][0].pop("expected_backward_refusal")),
  ("reordered_decisions",lambda p:p["decisions"].reverse()),
 ]
 for name,mutate in mutations:
  changed=copy.deepcopy(policy);mutate(changed)
  control("policy_"+name,lambda value=changed:check_policy(value),False)
 return dict(status="PASS_CROSS4014_SOURCE_INVERSES_WIRE_ROLES_AND_POLICY_GUARDS_ONLY",controls=controls,
  controls_count=len(controls),raw_cases=len(rows),families=cases.FAMILIES,
  whole_reference_policy_still_pending=True,synthetic_policy_is_not_reference_evidence=True,
  native_executed=False,Torch_executed=False,qualification_transferred=False,
  complete_source_inverse=report)
