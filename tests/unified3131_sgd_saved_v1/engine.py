"""Whole original engine specialized only by the explicit complete text inverse."""
import hashlib,json
from pathlib import Path
import lifetime
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_inplace_ad_saved_v1/engine.py"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!="8b6cd9292b82ffc9f819fb9e60c66ecad381ff5369838d7a8c4f6d4984ad4390":raise ValueError("whole original engine")
edits=json.loads("[[\"controls=[];tokens={};held={};by_actual={};records=[];constant_released=False\",\"controls=[];tokens={};held={};by_actual={};records=[];constant_released=False\\n identity_plan=_REFERENCE_LIVE_GENERATIONS(sample,actual)\",1],[\"   if identity in by_actual:\",\"   if _EXISTING_REFERENCE_GENERATION(identity_plan,by_actual,identity,expected,state,event,index,owner,constant_released):\",1],[\"  elif action==\\\"clear\\\":\",\"  elif action==\\\"sgd\\\":\\n   prefix([(9,leaf,sample[\\\"lr_word\\\"])],\\\"SGD with the complete graph and gradients still live\\\")\\n   record=n.one(9,leaf,sample[\\\"lr_word\\\"]);n.check(\\\"complete SGD accepted\\\",record[\\\"value\\\"],1)\\n   state.update(\\\"leaf\\\",reader.clean(event[\\\"after\\\"][\\\"leaf\\\"]))\\n   old.public(n,leaf,state.known[\\\"leaf\\\"][\\\"expected\\\"],\\\"actual SGD parameter and Version\\\")\\n   check(\\\"SGD updates only the actual parameter bytes and Version; every Saved captured Version stays fixed\\\")\\n  elif action==\\\"zero-none\\\":\\n   prefix([(92,leaf,0)],\\\"zero_grad None binding-clear prefix\\\")\\n   n.check(\\\"actual zero_grad None accepted\\\",n.one(92,leaf,0)[\\\"value\\\"],1)\\n   state.bind(\\\"leaf\\\",None);n.check(\\\"cleared leaf gradient\\\",n.one(91,leaf)[\\\"value\\\"],0)\\n   check(\\\"all previously published gradients remain alive after optimizer binding clear\\\")\\n  elif action==\\\"zero-inplace\\\":\\n   prefix([(8,leaf)],\\\"original public in-place gradient-zero prefix\\\")\\n   n.check(\\\"actual zero_grad False accepted\\\",n.one(8,leaf)[\\\"value\\\"],1)\\n   name=state.bindings.get(\\\"leaf\\\")\\n   expected=event[\\\"after\\\"][\\\"leaf_gradient\\\"]\\n   if name is None:n.check(\\\"no gradient created by zero_grad False\\\",expected,None)\\n   else:\\n    binding.need(expected is not None,\\\"in-place zero preserves the bound gradient\\\")\\n    state.update(name,reader.clean(expected))\\n    binding.need(name in held,\\\"the original published gradient stays live during in-place zero\\\")\\n    old.public(n,held[name],state.known[name][\\\"expected\\\"],\\\"same held zeroed gradient and Version\\\")\\n   check(\\\"all84 words and8 tables after in-place zero; no replacement gradient\\\")\\n  elif action==\\\"clear\\\":\",1],[\"  complete_owner_contract=final,checks=n.checks,expected_numerical_values_or_layouts_calculated_by_host=False)\",\"  complete_owner_contract=final,checks=n.checks,expected_numerical_values_or_layouts_calculated_by_host=False,\\n  actual_reference_generations=_FINISH_REFERENCE_GENERATIONS(identity_plan),\\n  actual_sgd_calls=actual[\\\"actual_sgd_calls\\\"],actual_zero_none_calls=actual[\\\"actual_zero_none_calls\\\"],\\n  actual_zero_inplace_calls=actual[\\\"actual_zero_inplace_calls\\\"],graph_alive_across_all_SGD_steps=True)\",1],[\"PASS_F64_SAVED_RETAIN_LIFETIME_CASE\",\"PASS_F64_SGD_SAVED_INTERACTION_CASE\",1]]")
source=raw.decode()
for before,after,count in edits:
 if source.count(before)!=count or after in source:raise ValueError("engine forward cardinality")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(edits):
 if inverse.count(after)!=count:raise ValueError("engine inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("entire original engine inverse")
DERIVATION=dict(original_sha256=hashlib.sha256(raw).hexdigest(),effective_sha256=hashlib.sha256(source.encode()).hexdigest(),whole_original_source_inverse=True)
scope=dict(__name__="unified3131_engine",__file__=str(Path(__file__).resolve()))
scope.update(_REFERENCE_LIVE_GENERATIONS=lifetime.plan,_EXISTING_REFERENCE_GENERATION=lifetime.existing_reference_generation,_FINISH_REFERENCE_GENERATIONS=lifetime.finish)
exec(compile(source,str(HERE/"effective-engine.py"),"exec",dont_inherit=True,optimize=0),scope)
execute=scope["execute"]
