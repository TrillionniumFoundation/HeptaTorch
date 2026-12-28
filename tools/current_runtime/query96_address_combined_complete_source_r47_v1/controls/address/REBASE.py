"""Replace one already-unrolled reader; retain the complete combined query body."""
import hashlib,re
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def exact(raw,before,after):
 need(before!=after and raw.count(before)==1 and after not in raw,"one exact changed whole body")
 out=raw.replace(before,after,1)
 need(out.count(after)==1 and out.replace(after,before,1)==raw,"whole body forward and inverse")
 return out
def verify(S,U,A,D,Inline):
 n=S["function"];need(n==U["function"]==A["function"],"one original reader name")
 need(S["before"]==U["functions"][n]["after"] and S["after"]==A["functions"][n]["after"],"exact original component endpoints")
 need(S["common_original_reader"]==U["functions"][n]["before"]==A["functions"][n]["before"],"same complete original forwarder")
 need(S["unchanged_query"]==D["direct_loop_after"] and S["common_original_query"]==D["before"],"exact already combined query and original query")
 need(U["canonical"]==A["canonical"] and U["dependencies"]==A["dependencies"],"complete unchanged original call dependencies")
 relation=Inline.verify_spec(A)
 for e in(S["before"],S["after"],S["unchanged_query"],S["common_original_reader"],S["common_original_query"]):need(pin(e["whole_utf8"].encode())==ident(e),"whole component identity")
 need(S["before"]["whole_utf8"].splitlines()[0]==S["after"]["whole_utf8"].splitlines()[0],"exact ABI and effects")
 return relation
def apply(runtime,unit,S,U,A,D,Inline):
 structural=verify(S,U,A,D,Inline)
 need(pin(runtime)==S["parent_runtime"] and pin(unit)==S["parent_unit"],"exact combined runtime and owner")
 old=S["before"]["whole_utf8"].encode();new=S["after"]["whole_utf8"].encode()
 oq=S["common_original_query"]["whole_utf8"].encode();cq=S["unchanged_query"]["whole_utf8"].encode()
 original=S["common_original_reader"]["whole_utf8"].encode()
 for name,e in {"getw":A["canonical"],**A["dependencies"]}.items():need(runtime.count(e["whole_utf8"].encode())==1,"complete original dependency "+name)
 result=[];proof={}
 for name,raw in(("runtime",runtime),("unit",unit)):
  need(raw.count(cq)==1,"complete combined query retained")
  final=exact(raw,old,new)
  unroll_only=exact(raw,cq,oq)
  parent=exact(unroll_only,old,original)
  address_only=exact(parent,original,new)
  alternative=exact(address_only,oq,cq)
  need(final==alternative and final.count(cq)==1,"both complete source composition orders")
  need(exact(exact(final,cq,oq),new,original)==parent,"complete inverse to common original")
  proof[name]=dict(before=pin(raw),after=pin(final),common_original=pin(parent),address_only=pin(address_only),unroll_only=pin(unroll_only),both_component_orders_equal=True,whole_parent_inverse=True,whole_common_original_inverse=True)
  result.append(final)
 return result[0],result[1],dict(schema="r47.query96.address-combined-whole-source-relation.v1",sources=proof,structural=structural,only_one_existing_reader_changed=True,combined_query_body_unchanged=True,new_imports=0,new_functions=0,full_SOURCE_qualification=None,native_qualification=None)
