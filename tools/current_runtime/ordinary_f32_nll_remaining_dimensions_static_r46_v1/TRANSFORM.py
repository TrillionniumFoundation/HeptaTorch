HELPER="capacity_f32_nll_dimensions_r46_v1"
SITES={
 "classnll3410_forward_none":(("loop","v2","v16","v10",0),("selected","v22","v37","v37",1)),
 "classweight3471_forward_reduced":(("start","v1","v15","v9",0),),
}
def transform(I,name,before):
 p=I.parse_whole(before);assert p["name"]==name and name in SITES
 after=before;edits=[]
 for block,first,last,result,mode in SITES[name]:
  ops=p["blocks"][block]["ops"]
  begin=[i for i,o in enumerate(ops)if o["dst"]==first];end=[i for i,o in enumerate(ops)if o["dst"]==last]
  assert len(begin)==len(end)==1 and end[0]-begin[0]+1==12
  sequence=ops[begin[0]:end[0]+1]
  assert [o["attrs"]for o in sequence if o["op"]=="call"]==[{"function":"dptr"}]+[{"function":"r43_local_getw_scan3920v1_19"}]*4
  assert sequence[0]["args"]==[block+"_s",block+"_input"]
  old="\n".join(o["line"]for o in sequence)+"\n"
  parameter="remaining_nll_dimension_"+block+"_mode"
  assert all(o["dst"]!=parameter for b in p["blocks"].values()for o in b["ops"])
  new='  '+parameter+':u64 = const() {"value":'+str(mode)+'}\n'
  new+='  '+result+':u64 = call('+block+'_s,'+block+'_input,'+parameter+') {"function":"'+HELPER+'"}\n'
  assert before.count(old)==after.count(old)==1
  edits.append(dict(block=block,mode=mode,before=old,after=new,old_offset=before.index(old),new_offset=after.index(old),result=result))
  after=after.replace(old,new,1)
 ap=I.parse_whole(after);assert p["header"]==ap["header"]and p["order"]==ap["order"]
 back=after
 for e in reversed(edits):
  at=e["new_offset"];assert back[at:at+len(e["after"])]==e["after"]
  back=back[:at]+e["before"]+back[at+len(e["after"]):]
 assert back==before
 return after,dict(whole_before=before,whole_after=after,edits=edits,unchanged_existing_helper=HELPER,whole_function_forward_reverse=True)
