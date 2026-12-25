import re,json,copy
TARGET="classnll3410_forward_reduced"
NAME="capacity_f32_nll_dimensions_r46_v1"
MODES={TARGET:None}
BLOCKS=("start","loop","selected","cascade0","cascade1","cascade2","cascade3","cascade4","cascade5","cascade6")
READER="r43_local_getw_scan3920v1_19"
HELPER="""fn capacity_f32_nll_dimensions_r46_v1(dim_s:mutbuf,dim_input:u64,dim_mode:u64) -> (u64) effects(read,write,trap) entry(dim)
block dim(dim_s:mutbuf,dim_input:u64,dim_mode:u64)
  dim_p:u64 = call(dim_s,dim_input) {"function":"dptr"}
  dim_rank:u64 = call(dim_s,dim_p) {"function":"r43_local_getw_scan3920v1_19"}
  dim_one:u64 = const() {"value":1}
  dim_rank1:bool = compare.eq(dim_rank,dim_one)
  dim_96:u64 = const() {"value":96}
  dim_a96:u64 = int.add.wrap(dim_p,dim_96)
  dim_first:u64 = call(dim_s,dim_a96) {"function":"r43_local_getw_scan3920v1_19"}
  dim_batch:u64 = select(dim_rank1,dim_one,dim_first)
  dim_second:u64 = call(dim_s,dim_a96) {"function":"r43_local_getw_scan3920v1_19"}
  dim_104:u64 = const() {"value":104}
  dim_a104:u64 = int.add.wrap(dim_p,dim_104)
  dim_third:u64 = call(dim_s,dim_a104) {"function":"r43_local_getw_scan3920v1_19"}
  dim_columns:u64 = select(dim_rank1,dim_second,dim_third)
  dim_zero:u64 = const() {"value":0}
  dim_take_batch:bool = compare.eq(dim_mode,dim_zero)
  dim_result:u64 = select(dim_take_batch,dim_batch,dim_columns)
  ret(dim_result)
end
"""
def render(header,rows):return header+"\n"+"\n".join("\n".join(lines)for n,p,lines in rows)+"\nend\n"
def expression(op,ty,args,attrs):
 if op=="const":return("const",ty,attrs["value"])
 if op=="compare.eq"and all(a[0]=="const"for a in args):return("const","bool",args[0][2]==args[1][2])
 if op=="select"and args[0][0]=="const":return args[1]if args[0][2]else args[2]
 assert op in("compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not"),op
 return(op,ty,tuple(args),json.dumps(attrs,sort_keys=True,separators=(",",":")))
def symbolic_block(T,params,lines,expand):
 events=[];env={n:("input",i,ty)for i,(n,ty)in enumerate(params)}
 hh,hrows=T.split_function(HELPER);assert len(hrows)==1
 def instructions(ls,e):
  for line in ls:
   dst,ty,op,args,attrs,_=T.instruction(line);av=[e[a]for a in args]
   if op=="call"and attrs.get("function")==NAME:
    assert expand and attrs=={"function":NAME}
    assert av[-1]in(("const","u64",0),("const","u64",1))
    hn,hp,hl=hrows[0];he=dict(zip([n for n,t in hp],av));instructions(hl[1:-1],he)
    tr=T.parse_terminator(hl[-1]);assert tr["kind"]=="ret"and len(tr["args"])==1
    e[dst]=he[tr["args"][0]]
   elif op=="call"or ".checked"in op:
    events.append((op,ty,tuple(av),json.dumps(attrs,sort_keys=True,separators=(",",":"))))
    e[dst]=("opaque",len(events)-1,ty)
   else:e[dst]=expression(op,ty,av,attrs)
 instructions(lines[1:-1],env)
 term=T.parse_terminator(lines[-1])
 if term["kind"]=="ret":boundary=("ret",tuple(env[a]for a in term["args"]))
 else:boundary=(term["kind"],env[term["condition"]]if "condition"in term else None,tuple((d,tuple(env[a]for a in aa))for d,aa in term["edges"]))
 return dict(opaque_events=events,boundary=boundary)
def transform(T,inputs):
 assert set(inputs)=={TARGET};before=inputs[TARGET]
 header,rows=T.split_function(before);mapping={n:(p,ls)for n,p,ls in rows}
 assert render(header,rows)==before and set(BLOCKS)<=set(mapping)
 after_rows=[];edits=[];proofs={};prefixes={}
 for n,p,ls in rows:
  if n not in BLOCKS:after_rows.append((n,p,ls));continue
  parsed=[T.instruction(x)for x in ls[1:-1]]
  starts=[i for i,r in enumerate(parsed)if r[2]=="call"and r[4]=={"function":"dptr"}and r[3]==[n+"_s",n+"_input"]]
  assert len(starts)==1,(n,starts)
  st=starts[0]+1;region=ls[st:st+12];assert len(region)==12
  rs=[T.instruction(x)for x in region];defs={r[0]:r for r in rs}
  reads=[r for r in rs if r[2]=="call"]
  assert [r[4]for r in reads]==[{"function":"dptr"}]+[{"function":READER}]*4
  sels=[r for r in rs if r[2]=="select"];assert len(sels)==1
  live=sels[0][0];mode=1 if n=="selected"else 0
  outside=ls[st+12:]
  used=set()
  for line in outside[:-1]:used.update(T.instruction(line)[3])
  term=T.parse_terminator(outside[-1])
  used.update(term.get("args",[]))
  if "condition"in term:used.add(term["condition"])
  for d,aa in term.get("edges",[]):used.update(aa)
  external=set(defs)&used;assert live in external
  retained=[]
  for line in region:
   r=T.instruction(line)
   if r[0]in external-{live}:
    assert r[1:5]==("u64","const",[],{"value":1}), (n,r)
    retained.append(line)
  assert {T.instruction(x)[0]for x in retained}==external-{live}
  mode_name=n+"_capacity_dimensions_mode";assert mode_name not in before
  replacement=retained+["  "+mode_name+':u64 = const() {"value":'+str(mode)+'}',"  "+live+":u64 = call("+n+"_s,"+n+"_input,"+mode_name+') {"function":"'+NAME+'"}']
  newls=ls[:st]+replacement+ls[st+12:]
  oldtrace=symbolic_block(T,p,ls,False);newtrace=symbolic_block(T,p,newls,True)
  assert oldtrace==newtrace,(n,oldtrace,newtrace)
  after_rows.append((n,p,newls))
  oldtext="\n".join(region)+"\n";newtext="\n".join(replacement)+"\n"
  assert before.count(oldtext)==1
  edits.append(dict(block=n,mode=mode,old_offset=before.index(oldtext),before=oldtext,after=newtext,live_return=live,other_liveouts=sorted(external-{live}),region_read_count=4,dptr_call_count=1))
  prefixes[n]=dict(before=region,after=replacement,arbitrary_value_specialization=mode,whole_original_block="\n".join(ls)+"\n",whole_new_block="\n".join(newls)+"\n")
  proofs[n]=dict(original=oldtrace,expanded_helper=newtrace,exact_for_all_block_parameters_and_each_ordered_opaque_return=True)
 after=render(header,after_rows);out=[];pos=0;shift=0
 for e in sorted(edits,key=lambda x:x["old_offset"]):
  at=e["old_offset"];assert at>=pos and before[at:at+len(e["before"])]==e["before"]
  out.extend((before[pos:at],e["after"]));e["new_offset"]=at+shift;shift+=len(e["after"])-len(e["before"]);pos=at+len(e["before"])
 out.append(before[pos:]);assert "".join(out)==after
 inv=after
 for e in reversed(sorted(edits,key=lambda x:x["old_offset"])):
  at=e["new_offset"];assert inv[at:at+len(e["after"])]==e["after"];inv=inv[:at]+e["before"]+inv[at+len(e["after"]):]
 assert inv==before
 arows={n:(p,ls)for n,p,ls in after_rows}
 for n,p,ls in rows:
  np,nls=arows[n];assert p==np and ls[0]==nls[0]and ls[-1]==nls[-1]
  assert symbolic_block(T,p,ls,False)==symbolic_block(T,np,nls,True)
  if n not in BLOCKS:assert ls==nls
 hh,hr=T.split_function(HELPER);assert hr[0][1]==[["dim_s","mutbuf"],["dim_input","u64"],["dim_mode","u64"]]
 effect=dict(status="PASS_TEN_ORDERED_NLL_DIMENSION_REGIONS_COMPLETE_FIXED_MODE_INLINE_EQUIVALENCE",target=TARGET,helper=NAME,whole_before=before,whole_after=after,complete_helper=HELPER,edits=edits,prefixes=prefixes,block_proofs=proofs,all_original_blocks_compared=True,whole_inverse_exact=True,original_four_reads_and_duplicate96_read_preserved=True,all_original_FP_checked_and_other_calls_order_unchanged=True,all_original_CFG_edges_and_block_parameters_byte_equal=True,all_helper_modes_fixed_0_or_1=True,new_imports=0,new_module_edges=0)
 return {TARGET:after},HELPER,effect
