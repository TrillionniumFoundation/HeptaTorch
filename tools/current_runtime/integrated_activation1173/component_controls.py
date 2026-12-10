#!/usr/bin/env python3
"""Apply every frozen RReLU source mutation to the full repaired1154 combination."""
import copy,types
def component_proxy(p,candidate):
 c=p.component("rrelu");rows=p.bodies(candidate);mapped=p.integration_hooks("rrelu");additions={};hooks=[]
 for index,(name,_,operation,ending) in enumerate(c.HOOKS):
  function,before,after,_,_=mapped[index];p.need(function==name and rows[name].count(after)==1,"actual complete RReLU membership hook")
  additions[(operation,ending)]=after;hooks.append((name,before,operation,ending))
 extra=tuple((n,b,a) for n,b,a,_,_ in mapped[3:])
 for n,b,a in extra:p.need(rows[n].count(a)==1,"actual complete extra RReLU hook")
 proxy=types.SimpleNamespace(ADDED=c.ADDED,RENAMED=c.RENAMED,MATH_NAMES=c.MATH_NAMES,HOOKS=tuple(hooks),
  EXTRA_HOOKS=extra,need=p.need,replace=p.replace)
 def exact_bodies(raw,aggregate=True):
  p.need(raw==candidate and aggregate,"unchanged original generator reads whole actual candidate")
  return rows
 proxy.bodies=exact_bodies;proxy.addition=lambda operation,ending:additions[(operation,ending)]
 return proxy
def original_variants(p,candidate):
 c=p.component("rrelu");control=p.module(c.HERE/"source_controls.py",p.CONTROL_PINS["rrelu"],"actual1173_unchanged_rrelu_mutations")
 rows=control.variants(component_proxy(p,candidate),candidate);p.need(len(rows)==89,"all89 unchanged frozen RReLU mutation statements")
 for name,raw in rows:
  p.need(raw!=candidate,"whole actual executing source is damaged")
  yield "rrelu/"+name,raw,dict(original_generator_sha256=p.CONTROL_PINS["rrelu"],original_label=name,
   whole_original_generator_executed=True,actual_executing_source_mutated=True)
def composition_variants(p,parent,candidate):
 rows=p.bodies(candidate);old=p.bodies(parent);r=p.component("rrelu");g=p.component("gelu")
 for name,alias in r.RENAMED.items():
  needle=('"function":"'+alias+'"').encode()
  for label,target in (("missing","missing1173_dispatch_target"),("wrong-edge",g.RENAMED[name])):
   bad=p.replace(rows[name],needle,('"function":"'+target+'"').encode())
   yield "composition/"+name+"/"+label,p.replace(candidate,rows[name],bad),dict(whole_dispatch_edge_mutated=True)
 for name in sorted(p.CHANGED-{"gradient_direct","scalar_previous_incoming_mark_preserve_targets"}):
  yield "composition/restore-parent-body/"+name,p.replace(candidate,rows[name],old[name]),dict(whole_parent_body_restored=True)
 common,ancestry=p.common1083(parent);historical=p.bodies(common)
 for name,alias in r.RENAMED.items():
  stale=p.replace(historical[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
  yield "composition/stale1083-dispatch/"+alias,p.replace(candidate,rows[alias],stale),dict(
   common_source_sha256=p.sha(common),complete_old_dispatch_restored=True,parent_inverse_chain=ancestry)
 name="nan_to_num_previous_parameterized_unary"
 bad=p.replace(rows[name],b'{"function":"public_node"}',b'{"function":"resolve_handle"}')
 yield "composition/regress-public-PReLU-weight",p.replace(candidate,rows[name],bad),dict(original_physical_failure_restored=True)
 bad=p.replace(rows["record_body"],b"bool.or(prelu_save_weight,rrelu_selected)",b"bool.or(logsigmoid_selected,rrelu_selected)")
 yield "composition/drop-PReLU-Saved-weight",p.replace(candidate,rows["record_body"],bad),dict(original_saved_weight_union_removed=True)
 names=list(rows);a,b=rows[names[0]],rows[names[1]]
 yield "composition/reorder-complete-functions",p.replace(candidate,a+b,b+a),dict(complete_functions_preserved_but_order_changed=True)
 name="native_parameterized_elu_unary";bad=p.replace(rows[name],b'{"value":65560}',b'{"value":65559}')
 yield "composition/collide-GELU-wire",p.replace(candidate,rows[name],bad),dict(existing_wire_domain_collision=True)
 name="to_original_incoming_describe"
 bad=p.replace(rows[name],b"rrelu_layout(ps,py)",b"rrelu_layout(ps,pt)")
 yield "composition/wrong-mapped-RReLU-layout-node",p.replace(candidate,rows[name],bad),dict(actual_composed_incoming_argument_mutated=True)
 for name in ("record_body","gradient_direct","to_original_incoming_describe"):
  bad=p.replace(rows[name],b"bool.or(gelu_or_previous,rrelu_selected)",b"bool.or(selu_or_previous,rrelu_selected)")
  yield "composition/drop-CELU-GELU-union/"+name,p.replace(candidate,rows[name],bad),dict(earlier_full_activation_union_removed=True)
def normalization_controls(p,candidate):
 record=p.normalization_spec();p.need(not record["mappings"],"actual1173 requires no additional alpha edits")
 raw=p.restore_normalization(candidate,record);p.need(raw==candidate,"all original helper bytes remain unrenamed")
 variants=[]
 for field,value in (("functions",1172),("raw_source_sha256","0"*64),("candidate_source_sha256","0"*64),
 ("alpha_sha256","0"*64),("all_function_ssa_unique",False),("complete_raw_byte_inverse",False)):
  damaged=copy.deepcopy(record);damaged[field]=value;variants.append(("wrong-"+field,damaged))
 missing=copy.deepcopy(record);del missing["raw_source_sha256"];variants.append(("missing-field",missing))
 unknown=copy.deepcopy(record);unknown["unrecognized"]=True;variants.append(("unknown-field",unknown))
 mapped=copy.deepcopy(record);mapped["mappings"]["unknown1173_function"]={};variants.append(("nonexistent-mapping",mapped))
 results=[]
 for name,damaged in variants:
  try:p.restore_normalization(candidate,damaged)
  except (ValueError,KeyError,TypeError):results.append(dict(name=name,rejected=True))
  else:raise ValueError("invalid complete normalization inverse admitted: "+name)
 p.need(len(results)==9,"all9 explicit normalization-object refusals")
 return dict(status="PASS_NORMALIZATION_OBJECT_CONTROLS_ONLY",negative_controls=len(results),rows=results)
