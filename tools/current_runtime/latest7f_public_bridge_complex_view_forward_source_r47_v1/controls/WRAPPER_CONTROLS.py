"""Positive alpha-renaming and independently changed semantic negative controls."""
import copy,re
def need(v,m):
 if not v:raise ValueError(m)
def run(spec,B,V,T):
 rows=[];positive=[];pairs=spec["pairs"]
 def reject(label,call):
  try:call()
  except (ValueError,AssertionError,KeyError)as e:rows.append(dict(name=label,rejected=True,error_type=type(e).__name__,error=str(e)))
  else:raise ValueError("negative control accepted: "+label)
 a,b=pairs
 canonical=a["canonical"]["whole_utf8"].encode();old=a["before"]["whole_utf8"].encode()
 V.verify_spec(spec,B)
 positive.append(dict(name="two_frozen_complete_pairs",accepted=True))
 for label,pattern,replacement in(("renamed_result",rb"\bv1\b",b"renamed_one"),("renamed_block",rb"\bg7\b",b"renamed_block")):
  value=re.sub(pattern,replacement,old);need(value!=old,"actual alpha mutation")
  V.relation(canonical,value,B);positive.append(dict(name=label,source=V.pin(value),accepted=True))
 mutations=[
  ("integer_literal_beyond_2pow53",b'{"value":5931051888428469041}',b'{"value":5931051888428469042}'),
  ("operation",b"compare.gt(node,v1)",b"compare.ge(node,v1)"),
  ("operand_order",b"compare.gt(node,v1)",b"compare.gt(v1,node)"),
  ("callee_identity",b'{"function":"getw"}',b'{"function":"so_uget"}'),
  ("call_attribute_text",b'{"function":"getw"}',b'{"function":"getw","changed":true}'),
  ("branch_condition",b"branch v6 g7",b"branch v5 g7"),
  ("branch_target",b"bad()",b"g444()"),
  ("edge_argument_order",b"g19(s_g7,node_g7,v8)",b"g19(s_g7,v8,node_g7)"),
  ("result_type",b"v2:bool =",b"v2:u64 ="),
  ("effect_set",b"effects(read,write,trap)",b"effects(read,trap)"),
  ("ordered_independent_actions",b'  v32:u64 = const() {"value":64}\n  v33:u64 = const() {"value":16}',b'  v33:u64 = const() {"value":16}\n  v32:u64 = const() {"value":64}')]
 for label,before,after in mutations:
  need(before in old and before!=after,"existing mutation span "+label);mutant=old.replace(before,after,1)
  reject(label,lambda x=mutant:V.relation(canonical,x,B))
 cb=b["canonical"]["whole_utf8"].encode();db=b["before"]["whole_utf8"].encode()
 need(b"ret(av274)"in db,"actual return mutation")
 reject("return_binding",lambda:V.relation(cb,db.replace(b"ret(av274)",b"ret(av259)",1),B))
 for label,change in (
  ("wrapper_self_call",lambda r:r["after"]["whole_utf8"].replace('"function":"'+r["canonical"]["name"]+'"','"function":"'+r["name"]+'"')),
  ("wrapper_argument_order",lambda r:r["after"]["whole_utf8"].replace("call(s,node)","call(node,s)")),
  ("wrapper_extra_action",lambda r:r["after"]["whole_utf8"].replace("  ret(forwarded)",'  discarded:u64 = const() {"value":0}\n  ret(forwarded)'))):
  mutant=copy.deepcopy(a);text=change(mutant);need(text!=mutant["after"]["whole_utf8"],"actual wrapper mutation")
  mutant["after"]=dict(V.pin(text.encode()),whole_utf8=text)
  reject(label,lambda r=mutant:V.verify_pair(r,B))
 return dict(schema="r47.same-unit-forward-controls.v1",status="PASS_EXACT_ALPHA_AND_FORWARDING_CONTROLS",
  positive_count=len(positive),negative_count=len(rows),positive=positive,negative=rows,compiler_executed=False,native_executed=False)
