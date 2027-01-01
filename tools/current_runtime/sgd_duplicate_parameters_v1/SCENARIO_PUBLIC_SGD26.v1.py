#!/usr/bin/env python3
"""Shared input-order orchestration only; each backend performs all tensor arithmetic."""
import warnings
def need(v,m):
 if not v:raise AssertionError(m)
def run(spec,A,row):
 params={};initial_grads={};current_grads={};observed_warnings=[];prior_buffers=None
 row.update(stages=[],calls=[],checkpoint=None,phase="construct_tensors")
 for tensor in spec["parameters"]:
  name=tensor["name"];params[name]=A.construct(tensor,"parameter",False);g=A.construct(tensor,"gradient",False);initial_grads[name]=g
  if tensor["gradient_defined"]:params[name].grad=g;current_grads[name]=g
  else:current_grads[name]=None
 reverse={id(p):n for n,p in params.items()}
 def group(g):
  occurrences=[params[n]for n in g["occurrences"]]
  if g["named"]:occurrences=[(n+"."+str(i),p)for i,(n,p)in enumerate(zip(g["occurrences"],occurrences))]
  return dict(g["config"],params=occurrences)
 def invoke(label,op,optimizer=None):
  A.guard();row["phase"]=label;call=dict(label=label,warnings=[]);row["calls"].append(call)
  A.action_begin(call,optimizer,current_grads,reverse)
  try:
   with warnings.catch_warnings(record=True)as seen:
    warnings.simplefilter("always")
    try:result=op()
    finally:
     call["warnings"]=[dict(category=type(w.message).__name__,message=str(w.message))for w in seen]
     observed_warnings.extend(dict(stage=label,**w)for w in call["warnings"])
   call["exception"]=None;return result
  except BaseException as e:call["exception"]=dict(type=type(e).__name__,message=str(e));raise
  finally:A.action_end(call)
 opt=invoke("construct_optimizer",lambda:A.optimizer([group(g)for g in spec["groups"]]))
 def observe(label,optimizer):
  A.guard();row["phase"]=label+"/snapshot"
  state={n:optimizer.state.get(p,{})for n,p in params.items()}
  need(all(set(v)<=set(("momentum_buffer",))for v in state.values()),"only ordinary SGD momentum state")
  flat=[p for g in optimizer.param_groups for p in g["params"]]
  checkpoint=optimizer.state_dict()
  id_to_param={}
  for saved,g in zip(checkpoint["param_groups"],optimizer.param_groups):
   for identity,p in zip(saved["params"],g["params"]):id_to_param[identity]=p
  value=dict(label=label,parameters={n:A.snapshot(p)for n,p in params.items()},gradients={n:A.snapshot(p.grad)for n,p in params.items()},original_gradients={n:A.snapshot(g)for n,g in initial_grads.items()},state={n:{key:A.snapshot(t)for key,t in v.items()}for n,v in state.items()},state_entry_present={n:p in optimizer.state for n,p in params.items()},optimizer_state_count=len(optimizer.state),groups=[dict(options={k:v for k,v in g.items()if k!="params"},occurrences=[reverse[id(p)]for p in g["params"]])for g in optimizer.param_groups],occurrence_object_aliases=[[p is q for q in flat]for p in flat],gradient_is_current={n:p.grad is current_grads[n]for n,p in params.items()},gradient_is_original={n:p.grad is initial_grads[n]for n,p in params.items()},saved_param_groups=checkpoint["param_groups"],saved_state_keys=sorted(checkpoint["state"]),saved_momentum_alias_live={str(identity):values.get("momentum_buffer")is optimizer.state[id_to_param[identity]].get("momentum_buffer")for identity,values in checkpoint["state"].items()},warnings_so_far=list(observed_warnings),returned_none=all(c.get("returned_none",True)for c in row["calls"]))
  if prior_buffers is not None:value["loaded_momentum_is_previous"]={n:state[n].get("momentum_buffer")is prior_buffers[n]for n in params}
  row["stages"].append(value);A.observe(value);A.audit(label)
 observe("initial",opt)
 if spec["add_group"]is not None:
  need(invoke("add_param_group",lambda:opt.add_param_group(group(spec["add_group"])),opt)is None,"add group returns None");row["calls"][-1]["returned_none"]=True;observe("after_add_group",opt)
 for label in("step1","step2"):
  need(invoke(label,opt.step,opt)is None,"SGD step returns None");row["calls"][-1]["returned_none"]=True;observe(label,opt)
 saved=opt.state_dict();prior_buffers={n:opt.state.get(p,{}).get("momentum_buffer")for n,p in params.items()}
 row["checkpoint"]=dict(param_groups=saved["param_groups"],state={str(identity):{key:A.snapshot(t)for key,t in values.items()}for identity,values in saved["state"].items()},live_aliases={str(identity):{key:t is opt.state[id_to_parameter][key]for key,t in values.items()}for identity,values in saved["state"].items()for id_to_parameter in[next(p for sg,g in zip(saved["param_groups"],opt.param_groups)for i,p in zip(sg["params"],g["params"])if i==identity)]})
 restore_groups=[group(g)for g in spec["groups"]]
 if spec["add_group"]is not None:restore_groups.append(group(spec["add_group"]))
 restored=invoke("construct_restored_optimizer",lambda:A.optimizer(restore_groups))
 need(invoke("loaded_checkpoint",lambda:restored.load_state_dict(saved),restored)is None,"load state returns None");row["calls"][-1]["returned_none"]=True;observe("loaded_checkpoint",restored)
 need(invoke("step3_after_load",restored.step,restored)is None,"restored step returns None");row["calls"][-1]["returned_none"]=True;observe("step3_after_load",restored)
 need(invoke("zero_false",lambda:restored.zero_grad(set_to_none=False),restored)is None,"zero false returns None");row["calls"][-1]["returned_none"]=True;observe("zero_false",restored)
 need(invoke("zero_true",lambda:restored.zero_grad(set_to_none=True),restored)is None,"zero true returns None");row["calls"][-1]["returned_none"]=True
 current_grads={n:None for n in params};observe("zero_true",restored)
 need(invoke("no_gradient_step",restored.step,restored)is None,"no-gradient step returns None");row["calls"][-1]["returned_none"]=True;observe("no_gradient_step",restored)
 def assign_new():
  for tensor in spec["parameters"]:
   name=tensor["name"];g=A.construct(tensor,"gradient",True);params[name].grad=g;current_grads[name]=g
 need(invoke("new_gradient",assign_new,restored)is None,"assignment returns None");row["calls"][-1]["returned_none"]=True;observe("new_gradient",restored)
 need(invoke("step4",restored.step,restored)is None,"fourth step returns None");row["calls"][-1]["returned_none"]=True;observe("step4",restored)
 need([v["label"]for v in row["stages"]]==spec["stage_order"],"complete predeclared stage order")
 row["warnings"]=observed_warnings;row["phase"]="scenario_complete"
 return dict(parameters=params,initial_gradients=initial_grads,current_gradients=current_grads,optimizers=[opt,restored])

