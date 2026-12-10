#!/usr/bin/env python3
"""Apply the two unchanged component mutation generators to complete actual1154 bodies."""
import copy,types
def component_proxy(p,kind,candidate):
 c=p.component(kind);actual=p.bodies(candidate);rows=dict(actual)
 if kind=="celu":
  for name,alias in p.component("gelu").RENAMED.items():rows[name]=actual[alias]
 hooks=p.integration_hooks(kind);following=p.integration_hooks("gelu");mapped=[]
 for index,(name,before,after,_,_) in enumerate(hooks):
  if kind=="celu":
   other,previous,next_value,_,_=following[index];p.need(other==name,"same exact shared hook order")
   combined=p.replace(after,previous,next_value)
   if index<3:
    prior={"record_body":b"nan_to_num_save_input","gradient_direct":b"nan_to_num_or_previous",
     "to_original_incoming_describe":b"selu_or_previous"}[name]
    removed=p.replace(next_value,b"bool.or(celu_or_previous,gelu_selected)",b"bool.or("+prior+b",gelu_selected)")
   elif index==3:
    removed=p.replace(next_value,b"bool.or(celu_or_selu_layout,gelu_layout_selected)",
     b"bool.or(selu_or_mish_layout,gelu_layout_selected)")
   else:
    removed=p.replace(next_value,b"celu_preserve_previous,celu_preserve_selected",
     b"selu_preserve_previous,selu_preserve_selected")
   before,after=removed,combined
  p.need(actual[name].count(after)==1,"one entire actual combined hook, with later component retained")
  mapped.append((name,before,after))
 additions={}
 out_hooks=[]
 for index,(name,_,operation,ending) in enumerate(c.HOOKS):
  mapped_name,before,after=mapped[index];p.need(mapped_name==name,"whole declared membership hook")
  additions[(operation,ending)]=after;out_hooks.append((name,before,operation,ending))
 proxy=types.SimpleNamespace(ADDED=c.ADDED,RENAMED=c.RENAMED,HOOKS=tuple(out_hooks),
  EXTRA_HOOKS=tuple(mapped[3:]),need=p.need,replace=p.replace)
 def exact_bodies(raw,aggregate=True):
  p.need(raw==candidate and aggregate,"component generator reads the complete admitted actual source")
  return rows
 proxy.bodies=exact_bodies;proxy.addition=lambda operation,ending:additions[(operation,ending)]
 return proxy
def original_variants(p,candidate):
 for kind,expected in (("celu",54),("gelu",80)):
  c=p.component(kind);controls=p.module(c.HERE/"source_controls.py",p.CONTROL_PINS[kind],"actual1154_unchanged_"+kind+"_mutants")
  items=controls.variants(component_proxy(p,kind,candidate),candidate)
  p.need(len(items)==expected,"all unchanged original component mutation statements")
  for name,damaged in items:
   p.need(damaged!=candidate,"actual entire final source damaged")
   yield kind+"/"+name,damaged,dict(original_generator_sha256=p.CONTROL_PINS[kind],
    original_label=name,whole_original_generator_executed=True,actual_executing_source_mutated=True)

def composition_variants(p,parent,candidate):
 rows=p.bodies(candidate);old=p.bodies(parent);gelu=p.component("gelu");celu=p.component("celu")
 for name in gelu.RENAMED:
  outer=rows[name];middle=rows[gelu.RENAMED[name]]
  for label,body,callee,bypass in (
   ("outer-"+name,outer,gelu.RENAMED[name],celu.RENAMED[name]),
   ("inner-"+name,middle,celu.RENAMED[name],gelu.RENAMED[name])):
   needle=('"function":"'+callee+'"').encode()
   for kind,target in (("missing","missing1154_dispatch_target"),("wrong-edge",bypass)):
    altered=p.replace(body,needle,('"function":"'+target+'"').encode())
    yield "composition/"+label+"/"+kind,p.replace(candidate,body,altered),dict(whole_dispatch_edge_mutated=True)
 for name in sorted(p.CHANGED):
  yield "composition/restore-parent-body/"+name,p.replace(candidate,rows[name],old[name]),dict(whole_parent_body_restored=True)
 common,ancestry=p.common1083(parent);historical=p.bodies(common)
 for name,alias in celu.RENAMED.items():
  stale=p.replace(historical[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
  yield "composition/restore-common1083-dispatch/"+alias,p.replace(candidate,rows[alias],stale),dict(
   complete_old_dispatch_restored=True,common1083_sha256=p.sha(common),parent_ancestry=ancestry)
 damaged=candidate
 for body,oldwire,newwire in ((rows["native_parameterized_elu_unary"],65559,65558),
 (rows[gelu.RENAMED["native_parameterized_elu_unary"]],65558,65559)):
  altered=p.replace(body,('{"value":'+str(oldwire)+'}').encode(),('{"value":'+str(newwire)+'}').encode())
  damaged=p.replace(damaged,body,altered)
 yield "composition/swap-two-public-selector-domains",damaged,dict(both_actual_dispatchers_mutated=True)
 names=list(rows);one,two=rows[names[0]],rows[names[1]]
 yield "composition/reorder-complete-original-functions",p.replace(candidate,one+two,two+one),dict(
  complete_functions_preserved_but_order_changed=True)
def normalization_controls(p,candidate):
 record=p.normalization_spec();p.need(not record["mappings"],"actual1154 requires no additional alpha edits")
 raw=p.restore_normalization(candidate,record);p.need(raw==candidate,"all original helper bytes remain unrenamed")
 variants=[]
 for field,value in (("functions",1153),("raw_source_sha256","0"*64),("candidate_source_sha256","0"*64),
 ("alpha_sha256","0"*64),("all_function_ssa_unique",False),("complete_raw_byte_inverse",False)):
  damaged=copy.deepcopy(record);damaged[field]=value;variants.append(("wrong-"+field,damaged))
 missing=copy.deepcopy(record);del missing["raw_source_sha256"];variants.append(("missing-field",missing))
 unknown=copy.deepcopy(record);unknown["unrecognized"]=True;variants.append(("unknown-field",unknown))
 mapped=copy.deepcopy(record);mapped["mappings"]["unknown1154_function"]={};variants.append(("nonexistent-mapping",mapped))
 results=[]
 for name,damaged in variants:
  try:p.restore_normalization(candidate,damaged)
  except (ValueError,KeyError,TypeError):results.append(dict(name=name,rejected=True))
  else:raise ValueError("invalid complete normalization inverse admitted: "+name)
 p.need(len(results)==9,"all9 explicit normalization-object refusals")
 return dict(status="PASS_NORMALIZATION_OBJECT_CONTROLS_ONLY",negative_controls=len(results),rows=results)
