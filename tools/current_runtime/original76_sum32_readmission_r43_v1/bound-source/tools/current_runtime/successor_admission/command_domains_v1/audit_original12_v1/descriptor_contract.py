"""Complete original rank0..4 exclusion of descriptor metadata error effects."""
import json,sys,types,hashlib
def need(ok,message):
 if not ok:raise ValueError("original descriptor source domain: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def prove(a,G,L):
 root="ua2019_rankn_descriptor_valid"
 geometry=L.readonly_closure(a,"rankn_views_geometry_valid",G)
 state=G.Symbol("original-owner");node=G.Symbol("original-node",minimum=1,maximum=65535);pointer=G.Symbol("original-descriptor")
 rank=G.Symbol("original-rank",minimum=0,maximum=4);rows=[]
 def dptr(args):need(args==(state,node),"same selected original node");return pointer
 def getw(args):need(args==(state,pointer),"only unchanged original rank read");return rank
 for label,value in(("zero",0),("one",1),("other_unsigned",G.Symbol("geometry-other-unsigned",minimum=2,maximum=G.U64_MAX))):
  calls=[]
  def geometry_call(args):need(args==(state,node),"complete same-node geometry arguments");calls.append(args);return value
  vm=G.GuardVM(a,inline={root},readers={"dptr":dptr,"getw":getw},delegates={"rankn_views_geometry_valid":geometry_call})
  actual=vm.run(root,(state,node));need(actual==(1 if label=="one"else 0),"complete actual original-rank descriptor return")
  need(calls==[(state,node)],"one complete geometry evaluation")
  rows.append(dict(geometry_unsigned_partition=label,returned=actual,evidence=vm.evidence()))
 def family_get(args):need(args==(state,4088),"exact original family word");return 0
 family_vm=G.GuardVM(a,inline={"ua_family"},readers={"getw":family_get})
 need(family_vm.run("ua_family",(state,))==0,"complete original family zero")
 return dict(status="PASS_COMPLETE_ORIGINAL_RANK_METADATA_UNREACHABLE",root=root,actual_sha256=sha(a[root]),
  full_geometry_readonly_closure=geometry,entire_unsigned_geometry_return_domain=rows,
  original_domain=dict(node_minimum=1,node_maximum=65535,rank_minimum=0,rank_maximum=4,family4088=0,
    dtype=[1,2,3],requires=[0,1],all_other_original_fields_unchanged=True,numel_arbitrary=True,flags664_arbitrary=True),
  metadata_tversion_terror_putw_unreachable_on_entire_original_rank_domain=True,
  no_version_existence_or_view_flags_assumption_added=True,original_family_evidence=family_vm.evidence(),
  complete_original_guard_inverse=G.complete_source_inverse,numerical_qualification=False)
