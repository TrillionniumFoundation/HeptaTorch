
"""Complete current non-F64 graph-selector postconditions, no concrete native substitution."""
import itertools,json,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("non-F64 original graph source: "+m)

def prove(a,h,G,C,L):
 old_geometry=L.f64_geometry_excludes_original_dtypes(a,G)
 need(old_geometry["status"]=="PASS_COMPLETE_NON_F64_READ_ONLY_GEOMETRY_POSTCONDITION","complete original non-F64 predicate")
 state=G.Symbol("original-state");node=G.Symbol("original-node",minimum=1,maximum=65535);pointer=G.Symbol("original-descriptor")
 def dptr(args):need(args==(state,node),"same complete original descriptor");return pointer
 def getw(args):
  need(args[0]==state,"same owner")
  if type(args[1])is int:
   if args[1]==8:return 65536
   return G.Symbol("arbitrary-header-"+str(args[1]))
  need(isinstance(args[1],G.Symbol)and args[1].name==pointer.name,"only current descriptor fields")
  if args[1].offset==576:return G.Symbol("entire-original-dtype-domain",maximum=3)
  return G.Symbol("arbitrary-original-field-"+str(args[1].offset))
 roots=["f64history_private_geometry_v1","f64component_constant_operand_v1"];proved={};rows=[]
 for root in roots:
  _,blocks=C.blocks(a[root]);need(blocks["start"]["lines"][-1].endswith(" fields(s,node) no()\n"),"entire range prefix has only the two declared successors")
  allowed={"const","call","compare.le","compare.gt","compare.lt","bool.and"}
  for line in blocks["start"]["lines"][:-1]:
   m=G.ASSIGN.fullmatch(line);need(m and m[3]in allowed,"entire pure range prefix")
   if m[3]=="call":need(json.loads(m[5])["function"]=="getw","only read-only range prefix lookup")
  part=[]
  for label,args in(("fields",(state,node)),("no",())):
   vm=G.GuardVM(a,inline={root},readers={"dptr":dptr,"getw":getw})
   need(vm.run(root,args,entry=label)==0,"both complete range-prefix continuations return zero on all original dtypes")
   part.append(dict(block=label,evidence=vm.evidence()))
  proved[root]=0;rows.append(dict(function=root,whole_body_sha256=sha(a[root]),zero_on_every_original_dtype=True,rows=part,range_guard_complete_successor_partition=True,other_descriptor_and_header_words_arbitrary=True))
 # Use only previously fully proven zero contracts, with identical state/node
 # arguments; all new actual instructions continue through the original VM.
 contracts={"f64ad_geometry":0,**proved}
 ordinary=["f64leafview_plain_state_v1","f64leafview_valid_v1","f64leafviewad_selected_v1","f64history_geometry_v1","f64permview_plain_v1","f64scalarview_local_v1","f64mmad2806_previous_f64ad_node_valid","f64elementary3112_local_node_valid","f64leafviewad_previous_leaf_valid_v1","f64leafviewad_requires_v1","f64inplacead_leaf_valid","f64history_view_valid_v1","f64permview_valid_v1","f64permview_operand_v1","f64dag_local_valid_v1"]
 for root in ordinary:
  def zero(args):need(args==(state,node),"same original non-F64 node in a previously proved callee");return 0
  vm=G.GuardVM(a,inline={root},readers={"dptr":dptr,"getw":getw},delegates={name:zero for name in contracts})
  try:got=vm.run(root,(state,node))
  except BaseException as e:raise ValueError(json.dumps(dict(root=root,error=str(e),path=vm.path[-12:]),sort_keys=True))from e
  need(got==0,"complete current wrapper returns zero")
  contracts[root]=0;rows.append(dict(function=root,whole_body_sha256=sha(a[root]),complete_evidence=vm.evidence()))

 for root,offset,partitions in(("f64binary_broadcast_operand_v1",32,(0,1,G.Symbol("all-other-requires-values",minimum=2))),("f64linear_graph_leaf_v1",40,(G.Symbol("all-kind-values-below44",maximum=43),44,G.Symbol("all-kind-values-above44",minimum=45)))):
  cases=[]
  for partition in partitions:
   def getw_partition(args):
    if args==(state,G.add(pointer,offset)):return partition
    return getw(args)
   def zero(args):need(args==(state,node),"all proven callees receive the identical original node");return 0
   vm=G.GuardVM(a,inline={root,"cumprodad3845_field"},readers={"dptr":dptr,"getw":getw_partition},delegates={name:zero for name in contracts})
   try:got=vm.run(root,(state,node))
   except BaseException as e:raise ValueError(json.dumps(dict(root=root,partition=repr(partition),error=str(e),path=vm.path[-12:]),sort_keys=True))from e
   need(got==0,"every complete unsigned field partition returns zero")
   cases.append(dict(field=offset,partition=repr(partition),evidence=vm.evidence()))
  contracts[root]=0;rows.append(dict(function=root,complete_actual_body_sha256=sha(a[root]),all_unsigned_field_partitions=True,rows=cases))
 for root in("f64binaryad_node_valid","f64leafviewad_previous_node_valid_v1","f64ad_node_valid"):
  def zero(args):need(args==(state,node),"no change to the proved original non-F64 node");return 0
  vm=G.GuardVM(a,inline=set(a)-set(contracts)-{"dptr","getw"},readers={"dptr":dptr,"getw":getw},delegates={name:zero for name in contracts})
  try:got=vm.run(root,(state,node))
  except BaseException as e:raise ValueError(json.dumps(dict(root=root,error=str(e),path=vm.path[-16:]),sort_keys=True))from e
  need(got==0,"complete actual graph validator returns zero before adding any node or writing any output")
  contracts[root]=0;rows.append(dict(function=root,complete_actual_body_sha256=sha(a[root]),complete_evidence=vm.evidence()))

 return dict(status="PASS_CURRENT_NON_F64_GRAPH_LEAF_POSTCONDITIONS",original_geometry=old_geometry,rows=rows,contracts=sorted(contracts),numerical_qualification=False)
