"""Inline one exact original dptr call and preserve every other source byte."""
import hashlib,re
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(S,U,L):
 need(S["schema"]=="r47.query96.directory-reader-inline.v1","exact directory component")
 d=S["directory_function"];need(pin(d["whole_utf8"].encode())==ident(d),"whole original dptr")
 before=S["before"]["whole_utf8"];after=S["after"]["whole_utf8"];e=S["exact_edits"][0]
 need(pin(before.encode())==ident(S["before"])and pin(after.encode())==ident(S["after"]),"whole query endpoints")
 need(before.count(e["before_utf8"])==1 and before.replace(e["before_utf8"],e["after_utf8"],1)==after and after.replace(e["after_utf8"],e["before_utf8"],1)==before,"whole one-site inverse")
 body=d["whole_utf8"].splitlines(keepends=True)[2:-2]
 need(len(body)==11 and body[-1]=='  v12:u64 = int.add.wrap(v7,v11)\n',"all original dptr instructions")
 alpha=re.sub(r"\bv(?:1[0-2]|[0-9])\b",lambda m:S["renaming"][m[0]],"".join(body))
 alpha=alpha.replace('{"function":"getw"}','{"function":"'+S["reader_name"]+'"}',1)
 need(alpha==e["after_utf8"],"exact complete alpha-substitution and one proven reader call")
 need(S["renaming"]==dict(v0="life_owner_scan_l_s",v1="life_owner_scan_l_i",v12="life_owner_scan_x46",**{"v"+str(i):"query96_dptr_v"+str(i)for i in range(2,12)}),"no capture or changed argument")
 need(all(re.search(r"\b"+re.escape(v)+r"\b",before)is None for k,v in S["renaming"].items()if k not in("v0","v1","v12")),"all inline locals are fresh")
 need(U["function"]==S["reader_name"]and U["canonical"]["name"]=="getw","exact canonical/unrolled reader")
 for text in(before,after):need(text.startswith("fn "+S["function"]+"("),"same full function")
 need(before.splitlines()[0]==after.splitlines()[0]and before.count("\nblock ")==after.count("\nblock "),"signature effects entry and all blocks unchanged")
 need(L["before"]["whole_utf8"]==before and L["after"]["whole_utf8"]==S["direct_loop_before"]["whole_utf8"],"exact prior direct-loop component")
 combined=L["after"]["whole_utf8"].replace(e["before_utf8"],e["after_utf8"],1)
 need(combined==S["direct_loop_after"]["whole_utf8"]and pin(combined.encode())==ident(S["direct_loop_after"]),"complete direct-loop composition")
 direct=after
 for change in L["edits"]:
  old=change.get("before",change.get("before_utf8"));new=change.get("after",change.get("after_utf8"))
  if old not in direct:
   old=old.replace(e["before_utf8"],e["after_utf8"]);new=new.replace(e["before_utf8"],e["after_utf8"])
  need(direct.count(old)==1,"one composed direct-loop edit");direct=direct.replace(old,new,1)
 need(direct==combined,"both complete component orders")
 maximum=4096+8*(((1<<64)-1)>>8)
 need(maximum==(1<<59)+4088<(1<<63) and S["unsigned_address_contract"]["maximum_directory_address_decimal"]==str(maximum),"full u64 directory is ordinary memory")
 need(255*672<1<<64,"row displacement never overflows before final original wrapping sum")
 return dict(schema="r47.query96.dptr-complete-structural-relation.v1",whole_dptr_alpha_substitution=True,all_other_query_bytes_equal=True,original_signature_effects_and_all_blocks_equal=True,instruction_delta=10,new_functions=0,new_imports=0,both_direct_loop_composition_orders_equal=True,all_u64_indices_preserve_directory_expression=True,maximum_directory_address_decimal=str(maximum),directory_always_plain=True,full_reader_model_required=True,full_SOURCE_qualification=None,native_qualification=None)
def apply(raw,S,with_loop=False,reverse=False):
 a=S[("direct_loop_after"if reverse else"direct_loop_before")if with_loop else("after"if reverse else"before")]
 b=S[("direct_loop_before"if reverse else"direct_loop_after")if with_loop else("before"if reverse else"after")]
 old=a["whole_utf8"].encode();new=b["whole_utf8"].encode()
 need(pin(old)==ident(a)and pin(new)==ident(b)and raw.count(old)==1,"one whole original function")
 out=raw.replace(old,new,1);need(out.count(new)==1 and out.replace(new,old,1)==raw,"whole source inverse")
 return out,dict(before=pin(raw),after=pin(out),all_other_bytes_identical=True,whole_forward_inverse=True)
