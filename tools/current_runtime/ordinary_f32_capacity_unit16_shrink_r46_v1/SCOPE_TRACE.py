def traces(body,target,guarded):
 header,rows=T.split_function(body);B={n:(ps,ls)for n,ps,ls in rows};model=T.FlowModel();entry=rows[0][0]
 initial=[model.node(["arbitrary_entry_parameter",i,t])for i,(n,t)in enumerate(rows[0][1])];found=[]
 def visit(model,name,args,events,conditions,path):
  assert name not in path;path=path+[name];before_count=len(events);term=model.execute(*B[name],args,events)
  for index,event in enumerate(events[before_count:],before_count):
   if event[0]=="call"and event[3]=={"function":target}:
    gates=[]
    for gi,ge in enumerate(events[:index]):
     if ge[0]=="call"and ge[3]=={"function":"valid_f32"}:
      gv=model.node(["opaque_result",gi,*ge]);z=model.const("u64",0)
      eq=model.pure("compare.eq","bool",[gv,z],{});ne=model.pure("compare.ne","bool",[gv,z],{})
      if (eq,False)in conditions or(ne,True)in conditions:gates.append(gi)
    if guarded:assert gates,("target without successful real valid_f32",target,path)
    found.append(dict(path=path,arguments=[model.constants.get(v)for v in event[2]],ordered_events_before_call=events[:index+1],guard_event_indices=gates,conditions=conditions,symbolic_nodes=model.nodes))
  if term[0]=="ret":return
  if term[0]=="jump":
   assert len(term[1])==1;visit(model,term[1][0][0],term[1][0][1],events,conditions,path);return
  assert term[0]=="branch";cv=model.constants.get(term[1])
  if cv is not None:
   assert cv[0]=="bool";edge=term[2][0 if cv[1]else 1];visit(model,*edge,events,conditions+[(term[1],cv[1])],path);return
  for decision,edge in zip((True,False),term[2]):visit(copy.deepcopy(model),*edge,copy.deepcopy(events),conditions+[(term[1],decision)],path)
 visit(model,entry,initial,[],[],[]);assert found,target;return found
