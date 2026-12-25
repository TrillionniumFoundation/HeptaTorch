import hashlib,re
ALIASES={"opt_in_rounding_f32_backward":"opt_in_round_f32_backward","opt_in_sign_f32_backward":"opt_in_round_f32_backward","rankn_rounding_f32_word":"opt_in_round_f32_word"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def alias_transform(definitions):
 required=set(ALIASES)|set(ALIASES.values());assert set(definitions)==required
 changed={};rows=[]
 for name,target in ALIASES.items():
  before=definitions[name];canonical=definitions[target]
  old_decl=("fn "+name+"(").encode();target_decl=("fn "+target+"(").encode()
  assert before.startswith(old_decl)and canonical.startswith(target_decl)
  assert before.replace(old_decl,target_decl,1)==canonical
  assert canonical.replace(target_decl,old_decl,1)==before
  header=before.split(b"\n",1)[0];m=re.fullmatch(rb"fn (\w+)\((.*?)\) -> \(u64\) effects\((.*?)\) entry\((\w+)\)",header);assert m is not None and m[1].decode()==name
  parameters=m[2].decode();args=",".join(v.split(":")[0]for v in parameters.split(","));entry=m[4].decode()
  assert all(('"function":"'+n+'"').encode()not in canonical for n in ALIASES)
  after=header+b"\n"+("block "+entry+"("+parameters+")\n  alias_result:u64 = call("+args+") {\"function\":\""+target+"\"}\n  ret(alias_result)\nend\n").encode()
  changed[name]=after
  rows.append({"name":name,"canonical":target,"complete_before":before.decode(),"complete_canonical":canonical.decode(),"complete_after":after.decode(),"before":pin(before),"canonical_body":pin(canonical),"after":pin(after),"only_declared_function_name_differs":True,"full_inverse":True,"call_arguments_identical_and_ordered":args.split(","),"all_original_branches_checked_operations_and_opaque_calls_identical_after_inlining":True})
 return changed,{},{"status":"PASS_THREE_COMPLETE_F32_NAME_ONLY_ALIASES","aliases":rows,"no_numeric_computation_or_native_execution":True,"all_u64_arguments_and_original_mutbuf_reads_preserved":True,"canonical_functions_unchanged":sorted(set(ALIASES.values())),"canonical_bodies_do_not_directly_call_any_replaced_alias":True,"behavior_qualified":False}
