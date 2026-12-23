"""Finite over-approximation of every audit status and error write."""
import json,re,hashlib
U64=(1<<64)-1
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("complete audit status/error source: "+m)
def union(x,y):
 if x is None or y is None:return None
 z=x|y
 return None if len(z)>8 else z
def returns(bodies,name,G,C,contracts):
 _,entry,parsed=G.parse(bodies[name]);_,blocks=C.blocks(bodies[name])
 incoming={entry:tuple(None for _ in blocks[entry]["params"])};pending=[entry];updates=0;terminal={}
 while pending:
  label=pending.pop(0);row=blocks[label];values=dict(zip(row["params"],incoming[label]));updates+=1
  need(updates<=4096,"finite conservative dataflow fixed point")
  for position,line in enumerate(row["lines"]):
   ret=re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z_0-9]*)\)\n",line)
   if ret:
    need(position==len(row["lines"])-1,"full status return terminator");terminal[label]=values[ret[1]];continue
   edge=G.EDGE.fullmatch(line)
   if edge:
    need(position==len(row["lines"])-1,"full status CFG terminator")
    targets=[(edge[1],edge[2])]if edge[1]else[(edge[4],edge[5]),(edge[6],edge[7])]
    for target,spelling in targets:
     args=spelling.split(",")if spelling else[];data=tuple(values[x]for x in args);need(len(data)==len(blocks[target]["params"]),"complete CFG argument arity")
     previous=incoming.get(target);joined=data if previous is None else tuple(union(x,y)for x,y in zip(previous,data))
     if previous is None or joined!=previous:
      incoming[target]=joined
      if target not in pending:pending.append(target)
    continue
   m=G.ASSIGN.fullmatch(line);need(m is not None,"every status SSA instruction parsed");op=m[3];args=[values[x]for x in m[4].split(",")]if m[4]else[];extra=json.loads(m[5])if m[5]else{}
   if op=="const":value=frozenset((extra["value"],))
   elif op=="call":value=contracts.get(extra["function"])
   elif op.startswith("compare.")or op.startswith("bool."):value=frozenset((False,True))
   elif op=="select":
    value=union(args[1],args[2])
   elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or"):
    if any(x is None for x in args):value=None
    else:
     fun={"int.add.wrap":lambda x,y:(x+y)&U64,"int.sub.wrap":lambda x,y:(x-y)&U64,"int.mul.wrap":lambda x,y:(x*y)&U64,"bit.and":lambda x,y:x&y,"bit.or":lambda x,y:x|y}[op]
     value=frozenset(fun(x,y)for x in args[0]for y in args[1]);value=None if len(value)>8 else value
   elif op in("int.shr.checked","int.shl.checked","int.div.checked","int.rem.checked","int.cast"):value=None
   else:raise ValueError("unadmitted status dataflow operation "+op)
   values[m[1]]=value
 need(terminal and all(x is not None and x<=frozenset((0,9))for x in terminal.values()),"every complete possible normal status belongs to {0,9}")
 return dict(function=name,sha256=sha(bodies[name]),all_return_blocks={k:sorted(v)for k,v in terminal.items()},all_reachable_blocks=len(incoming),complete_function_blocks=len(blocks),fixed_point_updates=updates,join_widening_is_only_to_all_u64=True,no_path_or_branch_discarded=True,normal_return_range_only=True,actual_trap_and_lifetime_observations_still_required=True)
def prove(a,h,G,C):
 contract={name:frozenset((0,9))for name in("history_audit","to_view_audit","binary_saved_audit")}
 rows=[returns(h,"history_audit",G,C,{}),returns(h,"binary_saved_audit",G,C,{}),returns(h,"to_view_audit",G,C,{})]
 rows.extend(returns(bodies,name,G,C,contract)for bodies,name in((h,"scalar_previous_dtype_audit"),(a,"halfclone2806_global_dtype_audit")))
 need(a["terror"]==h["terror"],"complete original error writer")
 s=G.Symbol("complete-owner");errors=[]
 for before in(0,G.Symbol("every-positive-original-error",minimum=1)):
  writes=[]
  def read(args):need(args==(s,0),"only original error header read");return before
  def write(args):need(args==(s,0,9),"only exact original error header write");writes.append(args);return 0
  vm=G.GuardVM(a,inline={"terror"},readers={"getw":read},delegates={"putw":write});value=vm.run("terror",(s,9))
  need(value==0 and writes==([(s,0,9)]if before==0 else[]),"preserve every existing error and all non-error state")
  errors.append(dict(previous=repr(before),writes=writes,evidence=vm.evidence()))
 return json.loads(json.dumps(dict(status="PASS_COMPLETE_AUDIT_STATUS_RANGE_AND_ERROR_FOOTPRINT",whole_status_ranges=rows,whole_error_writer=errors,error_header_offset=0,all_descriptor_and_owner_metadata_unmodified_by_error_writer=True,native_execution=False),default=repr))
