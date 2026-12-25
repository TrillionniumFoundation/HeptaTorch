import copy
TARGET="avgpool2d_options_r46_v1"
HELPER="capacity_f32_pool_rank_extent_word_r46_v1"
READER="r43_local_getw_scan3920v1_19"
SITES=(
 ("b14","pool_v173_rank","v175","v161","v170",72,"pool_v173_base"),
 ("b15","pool_v200_rank","v202","v178","v187",80,"pool_v200_base"),
 ("b17","pool_v227_rank","v229","v205","v214",88,"pool_v227_base"),
 ("b26","pool_v368_rank","v370","v327","v336",80,"v366"),
 ("b26","pool_v374_rank","v376","v327","v336",88,"v372"))
def helper_body():
 return """fn capacity_f32_pool_rank_extent_word_r46_v1(s:mutbuf,descriptor:u64,byte_offset:u64) -> (u64) effects(read,write,trap) entry(read_word)
block read_word(s:mutbuf,descriptor:u64,byte_offset:u64)
  rank:u64 = call(s,descriptor) {"function":"r43_local_getw_scan3920v1_19"}
  eight:u64 = const() {"value":8}
  rank_bytes:u64 = int.mul.wrap(rank,eight)
  relative:u64 = int.add.wrap(rank_bytes,byte_offset)
  address:u64 = int.add.wrap(descriptor,relative)
  word:u64 = call(s,address) {"function":"r43_local_getw_scan3920v1_19"}
  ret(word)
end
"""
def transform(I,before):
 p=I.parse_whole(before);assert p["name"]==TARGET
 edits=[];after=before
 for bn,start,end,state,descriptor,offset,offset_var in SITES:
  b=p["blocks"][bn];ops=b["ops"];a=[i for i,o in enumerate(ops)if o["dst"]==start];z=[i for i,o in enumerate(ops)if o["dst"]==end]
  assert len(a)==len(z)==1 and a[0]<z[0]
  selected=ops[a[0]:z[0]+1];old="\n".join(o["line"]for o in selected)+"\n"
  assert selected[0]["op"]==selected[-1]["op"]=="call"and selected[0]["attrs"]==selected[-1]["attrs"]=={"function":READER}
  assert selected[0]["args"]==[state,descriptor]
  assert [o["op"]for o in selected if o["op"]!="const"]==["call","int.mul.wrap","int.add.wrap","int.add.wrap","call"]
  defs={o["dst"]:o for o in ops};assert defs[offset_var]["op"]=="const"and defs[offset_var]["attrs"]=={"value":offset}
  new=(defs[offset_var]["line"]+"\n")if bn!="b26"else""
  new+='  '+end+':u64 = call('+state+','+descriptor+','+offset_var+') {"function":"'+HELPER+'"}\n'
  assert before.count(old)==after.count(old)==1
  oldpos=before.index(old);newpos=after.index(old)
  after=after.replace(old,new,1)
  edits.append(dict(block=bn,first=start,last=end,fixed_offset=offset,argument_offset=offset_var,before=old,after=new,old_offset=oldpos,new_offset=newpos,count=1))
 hp=helper_body();ap=I.parse_whole(after);h=I.parse_whole(hp)
 assert p["header"]==ap["header"]and p["order"]==ap["order"]
 assert {n for n in p["order"]if p["blocks"][n]["raw"]!=ap["blocks"][n]["raw"]}=={"b14","b15","b17","b26"}
 for n in p["order"]:assert p["blocks"][n]["params"]==ap["blocks"][n]["params"]and p["blocks"][n]["term"]==ap["blocks"][n]["term"]
 back=after
 for e in reversed(edits):
  pos=e["new_offset"];assert back[pos:pos+len(e["after"])]==e["after"]
  back=back[:pos]+e["before"]+back[pos+len(e["after"]):]
 assert back==before
 return after,hp,dict(whole_before=before,whole_after=after,whole_helper=hp,edits=edits,only_five_original_straight_line_read_sequences_replaced=True,all_CGF_edges_block_parameters_and_terminators_unchanged=True,all_other_whole_blocks_unchanged=True,complete_function_forward_reverse_exact=True)
