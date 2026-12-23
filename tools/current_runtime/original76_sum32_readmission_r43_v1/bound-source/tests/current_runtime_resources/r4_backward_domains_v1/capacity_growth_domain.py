"""Whole-source capacity growth equivalence on the original R4/BWD budgets.

Source proofs retain the original guard evaluator limits. Actual allocation,
RLIMIT_AS, rollback, raw owner and recovery obligations remain original native
tests; this module does not execute tensor kernels or award native credit.
"""
import hashlib,json,re,struct
MAX_POOL=1<<30
OWNER_BASE=139264
PINS={"storage_capacity":{"bytes":3995,"sha256":"a44a2c04f7f8cf5817633b3a99e611ae3f22b331b8afa18e80f52e92e3914a44"},"storagegrowth3845_increment":{"bytes":4393,"sha256":"82c590d49be2ec0d9a799104a541df535806adb027e0d1ebecf2fa5d660c9834"},"so_align16":{"bytes":236,"sha256":"16a4888d892051855f36f77e97c27207daba76a817f76366f840f72f3dd48fd3"},"object_size":{"bytes":231,"sha256":"c8f644cc42ccab77c05f686ef10454e506cb68ccf93bceb56032a7e19c643ce9"},"so_state_size":{"bytes":968,"sha256":"48848091fbd7683051aba74a68cdff5a6a1a1b49f8c92cbd8a84c2e2243de835"},"so_data_base":{"bytes":227,"sha256":"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5"},"so_uget":{"bytes":827,"sha256":"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf"},"so_extent_room":{"bytes":1411,"sha256":"425f76f896dd04a38a02e6f3146a7750a35f2cf8aa95cffdf78af3fb807805c7"},"so_slot_available":{"bytes":1192,"sha256":"f378d402604dc8fa39a189cefa6583da4aad66841050c8b606b7b84bca9ceabd"},"getw":{"bytes":809,"sha256":"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"},"putw":{"bytes":796,"sha256":"ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19"},"so_extent_allocate":{"bytes":2090,"sha256":"7fe1791fc24ca6ca716832ee03a052ceabb55244710887dde72353dbd53c1fc2"}}
OLD_PIN={"bytes":3906,"sha256":"78cc8cc6b058ab735e518883dfdd51638966c849e9cb5fa4b171567bac494ac9"}
def need(x,m):
 if not x:raise ValueError("original resource capacity domain: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def align(n):return(n+15)&~15
def page(n):return(n+4095)&~4095
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(k,a):return tuple(k*x for x in a)
def sub(a,b):return add(a,scale(-1,b))
def literal(n):return(0,0,0,n)
P=(1,0,0,0)
D=(0,1,0,0)
R=(0,0,1,0)
ONE=literal(1)
ZERO=literal(0)
def integer_form(x):return isinstance(x,tuple)and len(x)==4 and all(type(y)is int for y in x)
def linear_block(body,G,label,arguments,handlers=None):
 _,_,blocks=G.parse(body);params,lines=blocks[label];need(len(params)==len(arguments),"complete affine block arity")
 values=dict(zip(params,arguments));trace=[];handlers=handlers or{}
 for pos,line in enumerate(lines):
  edge=G.EDGE.fullmatch(line)
  if edge:
   need(pos==len(lines)-1,"one affine terminator")
   def args(s):return tuple(values[x]for x in s.split(",")if x)
   return (("jump",edge[1],args(edge[2]))if edge[1]else("branch",values[edge[3]],edge[4],args(edge[5]),edge[6],args(edge[7]))),trace
  ret=re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n",line)
  if ret:need(pos==len(lines)-1,"one affine return");return("return",values[ret[1]]),trace
  m=G.ASSIGN.fullmatch(line);need(m is not None and m[1]not in values,"complete affine SSA")
  op=m[3];xs=tuple(values[x]for x in m[4].split(",")if x);extra=json.loads(m[5])if m[5]else{}
  if op=="const":need(set(extra)=={"value"}and not xs,"exact affine constant");v=literal(extra["value"])
  elif op=="call":
   need(set(extra)=={"function"}and extra["function"]in handlers,"explicit affine call")
   v=handlers[extra["function"]](xs)
  elif op in("int.add.wrap","int.sub.wrap"):
   need(len(xs)==2 and all(integer_form(x)for x in xs),"affine integer operands")
   v=add(*xs)if op=="int.add.wrap"else sub(*xs)
  elif op=="int.mul.wrap":
   need(len(xs)==2 and all(integer_form(x)for x in xs),"affine product operands")
   if xs[0][:3]==(0,0,0):v=scale(xs[0][3],xs[1])
   else:need(xs[1][:3]==(0,0,0),"only constant affine multiplication");v=scale(xs[1][3],xs[0])
  elif op.startswith("compare."):
   need(len(xs)==2 and all(integer_form(x)for x in xs),"affine comparison")
   v=(op,*xs)
  else:raise ValueError("unadmitted affine operation "+op)
  values[m[1]]=v;trace.append(dict(result=m[1],operation=op,value=v))
 raise ValueError("missing affine terminator")
def nonnegative(identity,terms,assumptions):
 combined=ZERO
 for name,coefficient in terms:
  need(name in assumptions and type(coefficient)is int and coefficient>=0,"nonnegative integer combination")
  combined=add(combined,scale(coefficient,assumptions[name]))
 need(identity==combined,"exact coefficient identity for all integer arguments")
 return dict(expression=identity,nonnegative_terms=terms)
def algebra(a,G):
 name="storage_capacity";body=a[name];assumptions={"positive_increment":sub(D,ONE),"increment_at_most_request":sub(R,D),"request_at_most_pool":sub(P,R),"pool_at_most_half_limit":sub(literal(MAX_POOL//2),P)}
 b12,t12=linear_block(body,G,"b12",("owner",R,"slots",P,"slots",P),
  {"so_align16":lambda xs:(need(xs==(R,),"original aligned request")or R),
   "storagegrowth3845_increment":lambda xs:(need(xs==("owner",R,P),"same full helper arguments")or D)})
 need(b12==("branch",("compare.gt",D,sub(literal(MAX_POOL),P)),"b14",("owner",),"b16",("owner",D,"slots",P,"slots",P)),"complete original capacity guard continuation")
 fits=nonnegative(sub(sub(literal(MAX_POOL),P),D),[("pool_at_most_half_limit",2),("request_at_most_pool",1),("increment_at_most_request",1)],assumptions)
 first,tf=linear_block(body,G,"b16",b12[5])
 need(first==("branch",("compare.lt",P,add(P,D)),"b17",("owner",D,"slots",P,"slots",P),"b19",("owner","slots",P,"slots",P)),"entire first doubling comparison")
 grows=nonnegative(sub(sub(add(P,D),P),ONE),[("positive_increment",1)],assumptions)
 doubled,td=linear_block(body,G,"b17",first[3])
 need(doubled==("jump","b16",("owner",D,"slots",P,"slots",scale(2,P))),"entire original doubling transition")
 second,ts=linear_block(body,G,"b16",doubled[2])
 need(second==("branch",("compare.lt",scale(2,P),add(P,D)),"b17",("owner",D,"slots",P,"slots",scale(2,P)),"b19",("owner","slots",P,"slots",scale(2,P))),"entire second doubling comparison")
 stops=nonnegative(sub(scale(2,P),add(P,D)),[("request_at_most_pool",1),("increment_at_most_request",1)],assumptions)
 within=nonnegative(sub(literal(MAX_POOL),scale(2,P)),[("pool_at_most_half_limit",2)],assumptions)
 return dict(status="PASS_UNIVERSAL_INTEGER_ONE_DOUBLING",variables=["pool","increment","request","constant"],
  premises={k:v for k,v in assumptions.items()},range_guard=fits,first_iteration_strict=grows,second_iteration_stops=stops,result_in_range=within,
  complete_block_traces=[t12,tf,td,ts],same_original_b19_arguments=second[5],
  no_wrap_reason="0<increment<=request<=pool<=2^29 bounds every add/sub/multiply in these complete original blocks below 2^30.")
def transfers(body,G):
 name,entry,blocks=G.parse(body);out={}
 allowed={"const","call","buffer.len","int.cast","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","bool.and","bool.or","select"}
 for label,(params,lines)in blocks.items():
  values={p:("arg",p)for p in params};instructions=[];finish=None
  def xs(s):return tuple(values[n]for n in s.split(",")if n)
  for pos,line in enumerate(lines):
   m=G.ASSIGN.fullmatch(line)
   if m:
    need(m[1]not in values and m[3]in allowed,"every complete helper instruction is read-only")
    ex=json.loads(m[5])if m[5]else{};arguments=xs(m[4])
    if m[3]=="call":need(ex.get("function")in("so_uget","object_size")and set(ex)=={"function"},"closed complete read-only helper call set")
    value=ex["value"]if m[3]=="const"else(m[3],arguments,tuple(sorted(ex.items())))
    values[m[1]]=value;instructions.append(dict(name=m[1],type=m[2],expression=value));continue
   edge=G.EDGE.fullmatch(line)
   if edge:
    need(pos==len(lines)-1,"complete helper edge")
    finish=("jump",edge[1],xs(edge[2]))if edge[1]else("branch",values[edge[3]],edge[4],xs(edge[5]),edge[6],xs(edge[7]));break
   m=re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n",line)
   need(m is not None and pos==len(lines)-1,"complete helper return");finish=("return",values[m[1]]);break
  need(finish is not None,"no missing whole helper terminator");out[label]=dict(parameters=params,instructions=instructions,terminator=finish)
 need(set(out)=={"start","geometry","population","begin","loop","extent","bounds","next","done","subtract","fallback"}and entry=="start","complete eleven-block helper inventory")
 return out
def helper_range(a,G):
 name="storagegrowth3845_increment";body=a[name];tr=transfers(body,G)
 def v(x):return("arg",x)
 def op(n,*xs):return(n,tuple(xs),())
 need(tr["loop"]["terminator"]==("branch",op("compare.lt",v("li"),v("lc")),"extent",tuple(v(x)for x in("ls","lr","lp","lc","lb","li","le","lt")),"done",(v("lr"),v("lt"))),"complete bounded loop condition and every argument")
 end=op("int.add.wrap",v("no"),v("nl"));tail=op("select",op("compare.eq",end,v("np")),v("nl"),v("nt"))
 need(tr["next"]["terminator"]==("jump","loop",(v("ns"),v("nr"),v("np"),v("nc"),v("nb"),op("int.add.wrap",v("ni"),1),end,tail)),"entire finite increment, end and tail accumulator")
 need(tr["bounds"]["terminator"]==("branch",op("compare.le",v("vl"),op("int.sub.wrap",v("vp"),v("vo"))),"next",tuple(v(x)for x in("vs","vr","vp","vc","vb","vi","vt","vo","vl")),"fallback",(v("vr"),)),"complete nonoverflowing extent bounds")
 need(tr["done"]["terminator"]==("branch",op("compare.gt",v("dr"),v("dt")),"subtract",(v("dr"),v("dt")),"fallback",(v("dr"),)),"complete split of all unsigned tail words")
 need(tr["subtract"]["terminator"]==("return",op("int.sub.wrap",v("sr"),v("st"))),"whole exact unsigned difference return")
 need(tr["fallback"]["terminator"]==("return",v("fr")),"whole fallback original request")
 for label in("start","geometry","population","extent","bounds"):
  edge=tr[label]["terminator"];need(edge[0]=="branch"and edge[4]=="fallback"and len(edge[5])==1,"every declined guard returns original request")
 # The two return formulas partition every possible u64 accumulator. These
 # original instructions are checked above; finite path rows are witnesses.
 rows=[]
 for requested in(4*262144,4*65536):
  low=G.Symbol("every-tail-below-request",minimum=0,maximum=requested-1)
  vm=G.GuardVM(a);vm.terminal_blocks={(name,"subtract")}
  need(vm.run(name,(requested,low),entry="done")==("unchanged-source-block-boundary",name,"subtract",(requested,low)),"entire low-tail domain reaches exact subtraction")
  rows.append(vm.evidence())
  high=G.Symbol("every-tail-at-least-request",minimum=requested,maximum=G.U64_MAX)
  vm=G.GuardVM(a);need(vm.run(name,(requested,high),entry="done")==requested,"entire remaining tail domain returns exact request")
  rows.append(vm.evidence())
 # Checked affine implications: r>=1; t>=0; and r-t>=1 in subtract.
 r=(1,0,0,0);t=(0,1,0,0);diff=sub(r,t)
 assumptions={"request_positive":sub(r,ONE),"tail_nonnegative":t,"subtract_guard_integer":sub(diff,ONE)}
 difference_positive=nonnegative(sub(diff,ONE),[("subtract_guard_integer",1)],assumptions)
 difference_at_most_request=nonnegative(sub(r,diff),[("tail_nonnegative",1)],assumptions)
 return dict(status="PASS_WHOLE_HELPER_POSITIVE_BOUNDED_INCREMENT",actual_sha256=sha(body),all_complete_blocks=tr,
  universal_return_split=dict(variables=["request","tail","unused","constant"],subtract_positive=difference_positive,subtract_at_most_request=difference_at_most_request,
   fallback="exact original positive request; hence 1<=increment<=request for every u64 tail"),
  finite_guard_traces=rows,loop_induction=dict(initial_index=0,maximum_admitted_slots=65536,maximum_admitted_count=65537,
   step="i<count<=slots+1 implies i<=65536, i+1<=count<=65537, no u64 wrap; count-i strictly decreases",
   admission="whole population guard requires count<=slots+1 and exact object_size(slots,pool)",
   read_bounds="extent i reads 139264+128+512*slots+16*i through +15, at most 139264+144+528*slots-1; exact owner length is 139264+144+552*slots+pool",
   no_overflow="offset<=pool<=2^30 followed by length<=pool-offset implies end<=pool; request-minus-tail executes only when request>tail",
   effects="all eleven complete blocks admit only so_uget/object_size and read-only scalar instructions; no writes or allocation",
   early_exit="every failed guard reaches fallback with the unmodified original request"))
def size_and_guard_paths(a,G):
 rows=[]
 for slots in(4,128,65536):
  for pool in(16,1<<20,1<<29):
   vm=G.GuardVM(a,inline={"so_state_size","so_data_base"})
   value=vm.run("object_size",(slots,pool));need(value==OWNER_BASE+144+552*slots+pool,"complete actual owner size formula")
   rows.append(vm.evidence())
 s=G.Symbol("whole-original-owner");slots=G.Symbol("all-original-slot-counts",minimum=4,maximum=65536)
 pool=G.Symbol("all-original-pool-sizes",minimum=16,maximum=MAX_POOL);requested=G.Symbol("all-original-pretarget-requests",maximum=MAX_POOL)
 existing=[]
 for kind in(0,G.Symbol("all-original-positive-kinds",minimum=1,maximum=8)):
  def word(xs):need(xs==(s,0),"same original status read");return 0
  def geom(xs):need(xs[0]==s and xs[1]in(16,24),"same full original geometry reads");return slots if xs[1]==16 else pool
  def available(xs):need(xs==(s,kind),"same original slot requirement");return 1
  def room(xs):need(xs==(s,requested),"same original requested extent");return 1
  vm=G.GuardVM(a,readers={"getw":word,"so_uget":geom,"so_slot_available":available,"so_extent_room":room})
  need(vm.run("storage_capacity",(s,kind,requested))==1,"entire existing-room path returns original success")
  need(not any(n=="storage_capacity"and b=="b12"for n,b in vm.path),"new helper is unreachable for every original pretarget allocation")
  existing.append(vm.evidence())
 return dict(complete_size_paths=rows,existing_room_all_argument_domains=existing,original_guard_max_steps=4096,original_guard_max_depth=128)
def doubling_paths(a,h,G):
 rows=[];s=G.Symbol("entire-original-owner");slots=G.Symbol("all-original-slot-counts",minimum=4,maximum=65536)
 for requested,minimum in((4*262144,20),(4*65536,18)):
  for exponent in range(minimum,30):
   pool=1<<exponent
   for kind in(0,G.Symbol("all-original-positive-slot-kinds",minimum=1,maximum=8)):
    results=[]
    for current in(True,False):
     bodies=a if current else dict(a,storage_capacity=h["storage_capacity"])
     delta=G.Symbol("every-positive-new-increment",minimum=1,maximum=requested)
     def word(xs):need(xs==(s,0),"same original clear status");return 0
     def geom(xs):need(xs[0]==s and xs[1]in(16,24),"same actual whole geometry");return slots if xs[1]==16 else pool
     def available(xs):need(xs==(s,kind),"same no-row-growth request");return 1
     def room(xs):need(xs==(s,requested),"same complete aligned target request");return 0
     def increment(xs):need(xs==(s,requested,pool),"same full added helper arguments");return delta
     vm=G.GuardVM(bodies,inline={"so_align16"},readers={"getw":word,"so_uget":geom,"so_slot_available":available,"so_extent_room":room},
      delegates={"storagegrowth3845_increment":increment}if current else{})
     vm.terminal_blocks={("storage_capacity","b19")}
     value=vm.run("storage_capacity",(s,kind,requested));need(value==("unchanged-source-block-boundary","storage_capacity","b19",(s,slots,pool,slots,2*pool)),"all forwarded original suffix arguments identical")
     results.append(value);rows.append(dict(current=current,requested=requested,pool=pool,proof=vm.evidence()))
    need(results[0]==results[1],"whole old/new successful guard continuation")
 return rows
def prove(a,h,G,C=None):
 need(pin(h["storage_capacity"])==OLD_PIN,"complete original capacity function")
 for name,want in PINS.items():need(name in a and pin(a[name])==want,"entire actual source "+name)
 before=b'  v114:u64 = call(v102) {"function":"so_align16"}\n'
 after=b'  aligned114:u64 = call(v102) {"function":"so_align16"}\n  v114:u64 = call(v100,aligned114,v104) {"function":"storagegrowth3845_increment"}\n'
 actual=a["storage_capacity"];need(actual.count(after)==1,"one exact capacity growth delta")
 inverse=actual.replace(after,before,1);need(inverse==h["storage_capacity"]and inverse.replace(before,after,1)==actual,"whole original function forward and reverse identity")
 need(G.GuardVM(a).max_steps==4096,"unchanged original guard instruction limit")
 return dict(status="PASS_COMPLETE_R4_BWD_STORAGE_GROWTH_DOMAIN",actual_sha256=sha(actual),original_sha256=sha(inverse),
  complete_original_function_inverse=True,all_actual_function_pins=PINS,helper=helper_range(a,G),integer_growth=algebra(a,G),
  original_admission_paths=size_and_guard_paths(a,G),complete_guard_witnesses=doubling_paths(a,h,G),
  required_actual_conditions=dict(requests={"r4":1048576,"backward":262144},request_at_most_pool=True,pool_at_most=1<<29,
   actual_first_fit_prefix_and_original_resource_thresholds=True,actual_owner_geometry_and_reusable_slots=True),
  original_numeric_OOM_rollback_recovery_obligations_unchanged=True,native_executed=False,all_resource7_qualified=False)
def first_fit(spans,amount):
 amount=align(amount)
 for i,(at,length)in enumerate(spans):
  if length>=amount:
   if length==amount:spans.pop(i)
   else:spans[i]=[at+amount,length-amount]
   return dict(offset=at,rounded_bytes=amount)
 raise ValueError("original resource pretarget allocation has no complete fitting extent")
def actual_budget_state(state,suite,setup):
 need(suite in("r4","backward")and isinstance(setup,dict),"one named original resource domain")
 raw=state.raw;pool=state.pool;slots=state.slots;next_id=state.next
 need(type(pool)is int and type(slots)is int and 4<=slots<=65536 and slots&(slots-1)==0,"actual whole slot geometry")
 need(16<=pool<=MAX_POOL//2 and pool%16==0,"actual owner pool within complete growth proof")
 need(len(raw)==OWNER_BASE+144+552*slots+pool,"entire native owner byte geometry")
 spans=[list(x)for x in state.free()];need(len(spans)<=slots+1,"complete original extent table")
 end=-1
 for at,length in spans:
  need(type(at)is type(length)is int and at>=0 and length>0 and at%16==length%16==0 and at>end and at<=pool and length<=pool-at,"all actual ordered aligned free extents")
  end=at+length
 available={}
 for kind in range(1,9):
  rows=[struct.unpack_from("<8Q",raw,OWNER_BASE+128+((kind-1)*slots+i)*64)for i in range(slots)]
  available[kind]=sum(row[1]==0 and row[0]<4294967295 for row in rows)
 need(setup["pool"]==pool,"original recorded pool agrees with raw owner")
 total=sum(n for _,n in spans);largest=max((n for _,n in spans),default=0)
 if suite=="r4":
  need(setup["count"]==262144 and setup["target_result_requested"]==setup["target_result_rounded"]==1048576,"original full R4 result budget")
  need(60*1024<=total<=68*1024 and largest>=32,"unchanged original R4 free-space thresholds")
  need(setup["total_free"]==total and setup["largest_free"]==largest,"original complete R4 extent totals")
  node=setup["source_node"];need(0<node<next_id,"actual original R4 source node")
  w=state.node(node);need(len(w)==84 and w[38]and w[1]==262144 and w[4]==w[5]==w[72]==0 and not any(w[80:84]),"actual complete original R4 ordinary F32 source")
  need(next_id-1<240 and all(state.q(4096+8*((next_id+j)>>8))for j in range(3)),"original three descriptor pages already exist")
  need(state.q(120)<=(1<<64)-4 and min(available[k]for k in(1,2,3,6))>=4,"original no table/incarnation growth")
  prefix=[16,16];target=1048576
 else:
  need(next_id<240 and state.q(4096)!=0 and min(available[k]for k in(1,2,3,6))>=8,"original BWD pages and reusable table slots")
  target=262144;workspace=align(24+24*next_id+72+5*65536);prefix=[workspace,target];pre=sum(prefix)
  need(setup["workspace_rounded"]==workspace and setup["normal_buffer_rounded"]==target and setup["preserve_target_rounded"]==target,"original N65536 workspace, normal and preserve requests")
  need(pre+target//4<=total<=pre+3*target//4,"unchanged original BWD free-space thresholds")
  need(setup["total_free_bytes"]==total and setup["original_free_extents"]==spans,"original complete BWD ordered extent inventory")
  leaf=state.node(setup["leaf_node"]);output=state.node(setup["output_node"])
  need(len(leaf)==len(output)==84 and leaf[38]and output[38]and leaf[1]==output[1]==65536 and leaf[72]==output[72]==0,"actual complete original BWD F32 geometry")
  need(leaf[4]==output[4]==1 and leaf[5]==0 and output[5]==3 and output[6]==setup["leaf_node"]and output[9]==1 and output[10]==0,"original single enabled leaf and op3")
  need(not any(leaf[80:84])and not any(output[80:84]),"original BWD excludes active ViewInfo path")
 need(0<target<=pool,"original target fits at most one complete pool")
 remaining=[x[:]for x in spans];allocated=[first_fit(remaining,n)for n in prefix]
 need(sum(n for _,n in remaining)<target and max((n for _,n in remaining),default=0)<target,"first original no-room allocation is the target")
 if suite=="backward":need(setup["remaining_extents_before_target"]==remaining,"whole original first-fit remainder agrees")
 tail=next((n for at,n in remaining if at+n==pool),0);increment=target-tail if target>tail else target
 need(1<=increment<=target,"actual full helper growth range")
 old=pool
 while old<pool+target:old*=2
 current=pool
 while current<pool+increment:current*=2
 need(old==current==2*pool,"old and current capacity request exact same doubled pool")
 headroom=page(len(raw)+16)+page(5056+16)+65536;next_owner=len(raw)+pool
 need(headroom<page(next_owner+16),"original permitted transaction headroom cannot hold the requested larger owner")
 return dict(status="PASS_ACTUAL_ORIGINAL_STORAGE_GROWTH_BUDGET",suite=suite,original_free_extents=spans,whole_owner_bytes=len(raw),slots=slots,pool=pool,
  table_reusable_slots=available,original_prefix_rounded_bytes=prefix,source_bound_first_fit_allocations=allocated,
  complete_remaining_extents=remaining,target_requested=target,actual_tail_extent=tail,current_increment=increment,
  original_growth_pool=old,current_growth_pool=current,first_growth_owner_bytes=next_owner,original_transaction_headroom=headroom,
  original_numeric_thresholds_unchanged=True,original_OS_limit_rollback_recovery_still_required=True,complete_owner_snapshot_required=True,native_credit=False)
