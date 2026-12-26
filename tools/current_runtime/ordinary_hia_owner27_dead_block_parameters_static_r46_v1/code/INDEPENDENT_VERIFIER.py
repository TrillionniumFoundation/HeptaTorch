"""Independent deletion certificate verifier; deliberately no liveness solver."""
def verify(C,before,after):
 A=C.owner(before);B=C.owner(after)
 C.need(list(A["by_name"])==list(B["by_name"]),"function set/order changed")
 C.need(C.nonfunctions(A)==C.nonfunctions(B),"non-function bytes changed")
 report=[];total=0;operation_count=0;edge_count=0
 for name,a in A["by_name"].items():
  b=B["by_name"][name]
  C.need(a["header"]==b["header"]and a["entry"]==b["entry"],"function ABI or entry changed")
  C.need([x["name"]for x in a["blocks"]]==[x["name"]for x in b["blocks"]],"block order changed")
  positions={};removed=set();blockrows=[]
  for old,new in zip(a["blocks"],b["blocks"]):
   selected=[];cursor=0
   for param in new["params"]:
    while cursor<len(old["params"])and old["params"][cursor]!=param:cursor+=1
    C.need(cursor<len(old["params"]),"parameters are not an exact ordered typed subsequence")
    selected.append(cursor);cursor+=1
   if old["name"]==a["entry"]:C.need(old["header"]==new["header"],"entry parameters changed")
   expected=b",".join((n+":"+t).encode()for n,t in new["params"])
   lo,hi=old["param_span"]
   expected_header=old["header"][:old["header"].index(b"(")+1]+expected+b")\n"
   C.need(new["header"]==expected_header,"block header outside parameter list changed")
   positions[old["name"]]=tuple(selected)
   deleted=[(i,n,t)for i,(n,t)in enumerate(old["params"])if i not in selected]
   removed.update(n for i,n,t in deleted);total+=len(deleted)
   C.need([o["raw"]for o in old["ops"]]==[o["raw"]for o in new["ops"]],"operation bytes/order changed")
   operation_count+=len(old["ops"])
   blockrows.append(dict(block=old["name"],original_parameters=[list(p)for p in old["params"]],
    retained_parameters=[list(p)for p in new["params"]],retained_positions=selected,deleted=[list(x)for x in deleted],
    ordered_operations=[o["raw"].decode()for o in old["ops"]],before_terminator=old["term"]["raw"].decode(),
    after_terminator=new["term"]["raw"].decode()))
  for old,new,row in zip(a["blocks"],b["blocks"],blockrows):
   x=old["term"];y=new["term"]
   C.need(C.terminal_skeleton(x)==C.terminal_skeleton(y),"control/return/condition/targets changed")
   C.need(x["kind"]==y["kind"]and x["condition"]==y["condition"]and x["returns"]==y["returns"],"terminator changed")
   C.need(len(x["edges"])==len(y["edges"]),"edge count changed")
   row["edges"]=[]
   for ordinal,(oe,ne)in enumerate(zip(x["edges"],y["edges"])):
    C.need(oe["target"]==ne["target"],"edge target/order changed")
    indices=positions[oe["target"]]
    C.need(ne["args"]==tuple(oe["args"][i]for i in indices),"wrong edge positional projection")
    C.need(not removed.intersection(ne["args"]),"deleted value still passed to retained target parameter")
    row["edges"].append(dict(ordinal=ordinal,target=oe["target"],positions=list(indices),before=list(oe["args"]),after=list(ne["args"])))
    edge_count+=1
   observed=set(y["returns"])
   if y["condition"]:observed.add(y["condition"])
   for op in new["ops"]:observed.update(op["args"])
   C.need(not removed.intersection(observed),"deleted value used by operation/branch/return")
  report.append(dict(function=name,before=C.pin(a["raw"]),after=C.pin(b["raw"]),entry=a["entry"],
   entry_header_whole_unchanged=True,deleted_value_names=sorted(removed),blocks=blockrows))
 return dict(schema="independent-positional-deletion-certificate-v1",status="PASS_ALL_BLOCK_PARAMETER_PROJECTIONS",
  before=C.pin(before),after=C.pin(after),function_count=len(report),blocks=sum(len(r["blocks"])for r in report),
  operation_count=operation_count,edge_count=edge_count,deleted_parameters=total,
  changed_functions=[r["function"]for r in report if r["before"]!=r["after"]],functions=report,
  no_liveness_algorithm_or_transform_called=True,all_nonfunction_bytes_equal=True,
  every_opaque_call_read_write_FP_checked_trap_operation_whole_byte_equal=True,
  all_entry_ABI_and_control_paths_preserved=True,
  mathematical_statement="For every entry valuation and every path, projection relates corresponding block environments; every retained operation, condition and return has identical operands. Loop relation is inductive and independent of numeric ranges.")
