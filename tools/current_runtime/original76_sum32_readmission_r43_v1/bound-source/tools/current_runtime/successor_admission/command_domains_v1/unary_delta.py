"""Entire new unary57 dispatch exclusion on the original non-F64 domain."""
import itertools,json,re,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("current unary57 original source: "+m)
def prove(a,h,G,C,L):
 lookup=L.readonly_closure(a,"unary57_public_plain_v1",G)
 geometry=L.f64_geometry_excludes_original_dtypes(a,G)
 request,output,state=(G.Symbol(x)for x in("request","output","state"))
 node=G.Symbol("any-old-node",minimum=1,maximum=65535)
 def zero(args):need(args==(state,node),"same node for complete non-F64 geometry");return 0
 vm=G.GuardVM(a,inline={"f64axis_local_v1"},delegates={"f64ad_geometry":zero})
 need(vm.run("f64axis_local_v1",(state,node))==0,"entire actual axis-local predicate excludes the original dtypes")
 axis=vm.evidence();rows=[]
 for error,present,kind in itertools.product((0,G.Symbol("all-existing-errors",minimum=1)),itertools.product((False,True),repeat=2),(G.Symbol("all-kinds-below18",maximum=17),18,19,G.Symbol("all-kinds-above19",minimum=20))):
  words=[G.Symbol("all-original-request-word40"),G.Symbol("all-original-request-word48")]
  def getr(args):need(args[0]==request and args[1]in(40,48),"only both original record handle words");return words[(args[1]-40)//8]
  def plain(args):
   need(args[0]==state and args[1]in words,"same owner and original handle")
   i=words.index(args[1]);return 1001+i if present[i]else 0
  def dptr(args):need(args[0]==state and args[1]in(1001,1002),"descriptor of either full original returned node");return G.Symbol("descriptor-"+str(args[1]))
  def getw(args):
   need(args[0]==state,"same original owner")
   if args[1]==0:return error
   where=args[1];need(isinstance(where,G.Symbol)and where.name in("descriptor-1001","descriptor-1002"),"only the two returned original descriptors")
   if where.offset==576:return G.Symbol("independent-nonF64-dtype-"+where.name,maximum=3)
   if where.offset==0:return G.Symbol("original-rank-"+where.name,maximum=4)
   if where.offset==40:return kind
   return G.Symbol("arbitrary-"+where.name+"-field"+str(where.offset))
  def axis_zero(args):need(args[0]==state and args[1]in(1001,1002),"same actual non-F64 node");return 0
  for root in("unary57_error_eligible_v1","f64component_error_eligible_v1","f64axis_error_eligible_v1"):
   vm=G.GuardVM(a,inline={root},readers={"getr":getr,"dptr":dptr,"getw":getw},delegates={"unary57_public_plain_v1":plain,"f64axis_local_v1":axis_zero})
   try:got=vm.run(root,(request,state))
   except BaseException as e:raise ValueError(json.dumps(dict(root=root,error=str(e),path=vm.path[-12:])))from e
   need(got==0,"every actual eligible selector is zero without errors, writes, allocations or tensor work")
   rows.append(dict(function=root,error=repr(error),availability=list(present),operation_kind=repr(kind),evidence=vm.evidence()))
 # The whole request predicate has a read-only finite CFG. Its only two returns
 # are exact zero or select(bool,1,0); no predicate outcome is assumed.
 single=a["unary57_error_single_request_v1"];_,blocks=C.blocks(single)
 need(set(blocks)=={"start","fields","no"},"entire single-request CFG")
 need(blocks["start"]["lines"]==['  v1:usize = buffer.len(r)\n','  v2:usize = const() {"value":96}\n','  v3:bool = compare.eq(v1,v2)\n','  branch v3 fields(r) no()\n'],"all field reads guarded by exact complete frame extent")
 allowed={"const","call","compare.eq","compare.le","bool.and","select"}
 for line in blocks["fields"]["lines"][:-1]:
  m=G.ASSIGN.fullmatch(line);need(m and m[3]in allowed,"all single-request predicate instructions pure")
  if m[3]=="call":need(json.loads(m[5])=={"function":"getr"},"only request word reads")
 need(blocks["fields"]["lines"][-4:]==['  v53:u64 = const() {"value":1}\n','  v54:u64 = const() {"value":0}\n','  v55:u64 = select(v52,v53,v54)\n','  ret(v55)\n']and blocks["no"]["lines"]==['  v56:u64 = const() {"value":0}\n','  ret(v56)\n'],"complete Boolean return range zero or one")
 reads=re.findall(r'call\(fields_r,(v[0-9]+)\) \{"function":"getr"\}',single.decode())
 for variable in reads:
  pattern=r'  '+variable+r':u64 = const\(\) \{"value":([0-9]+)\}\n'
  matches=re.findall(pattern,single.decode());need(len(matches)==1 and int(matches[0])+8<=96,"every complete request read inside exact frame")
 wrapper=[]
 for ca,ra,predicate in itertools.product((G.Symbol("all-ca-below32",maximum=31),32,G.Symbol("all-ca-above32",minimum=33)),(G.Symbol("all-ra-below32",maximum=31),32,G.Symbol("all-ra-above32",minimum=33)),(0,1)):
  def single_result(args):need(args==(request,),"identical request with proved complete zero/one result");return predicate
  def eligible(args):need(args==(request,state),"identical original request and owner");return 0
  delegates={"unary57_error_single_request_v1":single_result,**{root:eligible for root in("unary57_error_eligible_v1","f64component_error_eligible_v1","f64axis_error_eligible_v1")}}
  vm=G.GuardVM(a,inline={"unary57_try_command_v1"},delegates=delegates)
  need(vm.run("unary57_try_command_v1",(request,output,state,ca,ra))==0,"entire added wrapper preserves old command route on all address and request predicate partitions")
  wrapper.append(dict(command_offset=repr(ca),reply_offset=repr(ra),single_request_predicate=predicate,evidence=vm.evidence()))
 return dict(status="PASS_COMPLETE_CURRENT_UNARY57_ORIGINAL_NONF64_PREFIX",complete_readonly_lookup=lookup,non_f64_geometry=geometry,actual_axis_local=axis,all_original_errors_availability_kinds=rows,single_request_sha256=sha(single),complete_single_request_return_range=[0,1],complete_wrapper_partitions=wrapper,original_dtype_domain=[0,3],original_rank_domain=[0,4],original_whole_owner_and_numeric_observations_required=True,numerical_qualification=False)
