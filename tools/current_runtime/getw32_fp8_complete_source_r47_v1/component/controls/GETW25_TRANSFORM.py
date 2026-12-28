"""Exact HIA forwarding component and explicit equivalent model projection."""
import hashlib,json,re
SPEC={"bytes":53831,"sha256":"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"}
CANONICAL={"bytes":795,"sha256":"2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def unique(items):
 d={}
 for k,v in items:
  need(k not in d,"duplicate JSON key "+k);d[k]=v
 return d
def wrapper(name):
 need(re.fullmatch(r"r43_local_getw_[A-Za-z_0-9]+",name),"fixed alias name")
 return ("fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"
 "block b0(v0:mutbuf,v1:u64)\n"
 "  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n"
 "  ret(v2)\nend\n").encode()
def validate_spec(raw):
 need(pin(raw)==SPEC,"complete frozen component specification")
 s=json.loads(raw,object_pairs_hook=unique)
 need(s["schema"]=="r47.exact-getw-forwarders.capacity.v1","component schema")
 need(len(s["functions"])==len(s["owners"])==25 and len(s["kept_aliases"])==7,"exact25/7 population")
 can=s["canonical"]["whole_utf8"].encode()
 need(pin(can)==CANONICAL and s["canonical"]["provider"]=="scan3920v1_00","exact canonical endpoint")
 owners=set()
 for name,e in s["functions"].items():
  before=e["before_utf8"].encode();after=e["after_utf8"].encode()
  need(pin(before)==e["before"]and pin(after)==e["after"],"whole function pins "+name)
  need(before.replace(("fn "+name+"(").encode(),b"fn getw(",1)==can,"whole original alpha identity "+name)
  need(after==wrapper(name),"only exact typed forwarding "+name)
  need(e["canonical_provider"]=="scan3920v1_00"and e["old_instructions"]==14 and e["new_instructions"]==1 and e["old_blocks"]==4 and e["new_blocks"]==1,"exact forwarding counts")
  u=s["owners"][e["owner"]];need(e["owner"]not in owners,"one selected alias per owner");owners.add(e["owner"])
  need(u["append_getw_import"]is(not u["already_declares_getw"]),"exact import delta")
  need(u["conservative_signatures_after"]==u["signatures_before"]+int(u["append_getw_import"])<=256,"original signature bound")
 need(owners==set(s["owners"])and sum(u["append_getw_import"]for u in s["owners"].values())==16,"exact owner/import populations")
 need(not(set(s["functions"])&{x["name"]for x in s["kept_aliases"]})and all(x["conservative_signatures_after"]==257 for x in s["kept_aliases"]),"all seven refused owners preserved")
 return s
def functions_for_owner(s,owner=None):
 if owner is None:return list(s["functions"])
 need(owner in s["owners"],"selected owner")
 return [n for n,e in s["functions"].items()if e["owner"]==owner]
def apply_bodies(raw,s,owner=None,reverse=False):
 names=functions_for_owner(s,owner);wanted=set(names);counts={n:0 for n in names};edits=[];spans=[]
 for m in re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M):
  name=m[1].decode()
  if name in wanted:counts[name]+=1
 for name in names:
  e=s["functions"][name];a=e["after_utf8"if reverse else"before_utf8"].encode();z=e["before_utf8"if reverse else"after_utf8"].encode()
  need(raw.count(a)==1,"exact complete function preimage "+name)
  need(counts[name]==1,"unique definition "+name)
  at=raw.find(a);spans.append((at,at+len(a),a,z,name));edits.append({"name":name,"before":pin(a),"after":pin(z)})
 spans.sort();parts=[];cursor=0;reverse_spans=[];new_cursor=0
 for lo,hi,a,z,name in spans:
  need(cursor<=lo and raw[lo:hi]==a,"disjoint complete function spans "+name)
  prefix=raw[cursor:lo];parts.extend((prefix,z));new_cursor+=len(prefix)
  reverse_spans.append((new_cursor,new_cursor+len(z),z,a,name));new_cursor+=len(z);cursor=hi
 parts.append(raw[cursor:]);value=b"".join(parts);parts=[];cursor=0
 for lo,hi,z,a,name in reverse_spans:
  need(value.count(z)==1,"exact complete inverse preimage "+name)
  need(cursor<=lo and value[lo:hi]==z,"exact inverse span "+name)
  parts.extend((value[cursor:lo],a));cursor=hi
 parts.append(value[cursor:]);restored=b"".join(parts)
 need(restored==raw,"whole container inverse")
 return value,{"before":pin(raw),"after":pin(value),"functions":edits,"whole_inverse":True,"imports_handled_separately":True}
def project_model_runtime(actual,s):
 canonical=s["canonical"]["whole_utf8"].encode();need(actual.count(canonical)==1,"exact actual shared getter")
 projected,inverse=apply_bodies(actual,s,reverse=True)
 proof={"schema":"r47.exact-getw-forwarders.model-inline-projection.v1","actual_runtime":pin(actual),"projected_model_runtime":pin(projected),"canonical_getw":pin(canonical),"aliases":inverse["functions"],"all25_full_wrappers_expanded":True,"all_other_bytes_unchanged":True,"product_source_modified":False,"compiler_input_must_remain_actual_runtime":True,"native_executed":False,"model_executed":False,"stack_resource_admission_pending":True}
 return projected,proof
def structural_proof(s,actual_runtime,parent_runtime):
 projected,proof=project_model_runtime(actual_runtime,s);need(projected==parent_runtime,"capacity-only model projection equals complete parent runtime")
 rows=[]
 for name,e in s["functions"].items():
  old=e["before_utf8"].encode();new=e["after_utf8"].encode();can=s["canonical"]["whole_utf8"].encode()
  need(old.replace(("fn "+name+"(").encode(),b"fn getw(",1)==can and new==wrapper(name),"complete refinement")
  rows.append({"name":name,"owner":e["owner"],"original":pin(old),"forwarder":pin(new),"same_parameters":["mutbuf","u64"],"same_results":["u64"],"same_effects":["read","write","trap"],"callee":"getw","provider":"scan3920v1_00","same_argument_order":True,"single_call":True,"unmodified_return":True,"before_whole_utf8":old.decode(),"after_whole_utf8":new.decode()})
 return {"schema":"r47.exact-getw-forwarders.complete-call-refinement.v1","status":"PASS_EXACT_TYPED_FORWARDING_REFINEMENT","canonical":s["canonical"],"rows":rows,"model_inline_projection":proof,"functions_delta":0,"instructions_delta":-325,"blocks_delta":-75,"actual_source_gate":False,"actual_cold":None,"actual_native":None,"resource_condition":"The original native stack/image and all14 limits must be rechecked on the actual forwarding program."}
