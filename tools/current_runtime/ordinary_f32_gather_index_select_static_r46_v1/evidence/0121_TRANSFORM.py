import hashlib,json,re
NAMES=("gather","typed_index_select_previous")
HELPER="capacity_f32_indexed_copy_body_r46_v1"
EXPECTED={
 "gather":(13426,"3db5245e13794786e4183609236b9216ed548b8aa5985cbdc6e40371775a2014"),
 "typed_index_select_previous":(9090,"5050fb693eebfe4086766f7a706f558f0282331a62fde8f35515292f05d39812")}
TYPES={"r":"readbuf","s":"mutbuf"}
def op(dst,kind,args=(),attrs=None,ty="u64"):return (dst,ty,kind,list(args),attrs)
def c(dst,value):return op(dst,"const",attrs={"value":value})
def call(dst,name,*args):return op(dst,"call",args,{"function":name})
def calc(dst,kind,*args):return op(dst,kind,args)
def cmp(dst,kind,*args):return op(dst,kind,args,ty="bool")
def jump(dest,*args):return ("jump",dest,args)
def branch(cond,a,aa,b,ba):return ("branch",cond,a,aa,b,ba)
def ret(value):return ("ret",value)
def block(name,params,ops,term):
 names={x:name+"_"+x for x in params}
 lines=["block "+name+"("+",".join(names[x]+":"+TYPES.get(x,"u64")for x in params)+")"]
 for dst,ty,kind,args,attrs in ops:
  assert dst not in names and all(a in names for a in args),(name,dst,args)
  names[dst]=name+"_"+dst
  line="  "+names[dst]+":"+ty+" = "+kind+"("+",".join(names[a]for a in args)+")"
  if attrs is not None:line+=" "+json.dumps(attrs,separators=(",",":"),sort_keys=True)
  lines.append(line)
 def edge(d,aa):return d+"("+",".join(names[a]for a in aa)+")"
 if term[0]=="jump":lines.append("  jump "+edge(term[1],term[2]))
 elif term[0]=="branch":lines.append("  branch "+names[term[1]]+" "+edge(term[2],term[3])+" "+edge(term[4],term[5]))
 else:assert term[0]=="ret";lines.append("  ret("+names[term[1]]+")")
 return "\n".join(lines)+"\n"
def helper_body():
 B=[];G="r43_local_getw_scan3920v1_19"
 entry=("r","s","x","a","rank","xp","n","wire","bound","mode")
 valid=entry+("i",)
 allocation=("r","s","x","a","rank","xp","n","wire","mode")
 copying=allocation+("buf","owner")
 copying_i=copying+("i",)
 shaped=("s","x","a","rank","xp","n","mode","buf","owner")
 shaped_i=shaped+("i",)
 meta=("s","x","a","n","mode","buf","owner","out")
 output=("s","x","n","mode","out","desc","i")
 B.append(block("start",entry,[c("zero",0)],jump("validate",*entry,"zero")))
 B.append(block("validate",valid,[cmp("more","compare.lt","i","n")],branch("more","read_index",valid,"allocate",allocation)))
 B.append(block("read_index",valid,[c("eight",8),calc("off","int.mul.wrap","i","eight"),calc("at","int.add.wrap","wire","off"),call("word","getr","r","at"),cmp("bad","compare.ge","word","bound")],branch("bad","bad_index",("s",),"advance",valid)))
 B.append(block("advance",valid,[c("one",1),calc("next","int.add.wrap","i","one")],jump("validate",*entry,"next")))
 B.append(block("bad_index",("s",),[c("error",7),call("result","terror","s","error")],ret("result")))
 B.append(block("allocate",allocation,[c("eight",8),calc("bytes","int.mul.wrap","n","eight"),call("buf","alloc","s","bytes"),c("owner_at",80),call("owner",G,"s","owner_at"),c("zero",0),cmp("failed","compare.eq","buf","zero")],branch("failed","zero",(),"copy_start",copying)))
 B.append(block("zero",(),[c("result",0)],ret("result")))
 B.append(block("copy_start",copying,[c("zero",0)],jump("copy_loop",*copying,"zero")))
 B.append(block("copy_loop",copying_i,[cmp("more","compare.lt","i","n")],branch("more","copy_word",copying_i,"copy_done",shaped)))
 B.append(block("copy_word",copying_i,[c("eight",8),calc("off","int.mul.wrap","i","eight"),calc("dest","int.add.wrap","buf","off"),calc("source","int.add.wrap","wire","off"),call("word","getr","r","source"),call("stored","putw","s","dest","word"),c("one",1),calc("next","int.add.wrap","i","one")],jump("copy_loop",*copying,"next")))
 B.append(block("copy_done",shaped,[c("zero",0),cmp("is_gather","compare.eq","mode","zero")],branch("is_gather","output_allocate",shaped,"shape_start",shaped)))
 B.append(block("shape_start",shaped,[c("zero",0)],jump("shape_loop",*shaped,"zero")))
 B.append(block("shape_loop",shaped_i,[cmp("more","compare.lt","i","rank")],branch("more","shape_word",shaped_i,"output_allocate",shaped)))
 B.append(block("shape_word",shaped_i,[c("shape_off",96),calc("shape","int.add.wrap","xp","shape_off"),c("eight",8),calc("off","int.mul.wrap","i","eight"),calc("at","int.add.wrap","shape","off"),call("old_dim",G,"s","at"),cmp("selected","compare.eq","i","a"),op("dim","select",("selected","n","old_dim")),c("scratch",2048),calc("target","int.add.wrap","scratch","off"),call("written","putw","s","target","dim"),c("one",1),calc("next","int.add.wrap","i","one")],jump("shape_loop",*shaped,"next")))
 B.append(block("output_allocate",shaped,[c("shape",2048),c("requires_off",32),calc("requires_at","int.add.wrap","xp","requires_off"),call("requires",G,"s","requires_at"),call("out","tnew","s","rank","shape","requires"),c("zero",0),cmp("failed","compare.eq","out","zero")],branch("failed","zero",(),"metadata",meta)))
 B.append(block("metadata",meta,[call("desc","dptr","s","out"),c("axis_off",176),calc("axis_at","int.add.wrap","desc","axis_off"),call("axis_saved","putw","s","axis_at","a"),c("index_off",184),calc("index_at","int.add.wrap","desc","index_off"),call("indices_saved","putw","s","index_at","buf"),call("desc_again","dptr","s","out"),c("owner_off",264),calc("owner_at","int.add.wrap","desc_again","owner_off"),call("owner_saved","putw","s","owner_at","owner"),c("gather_kind",27),c("index_kind",26),c("zero",0),cmp("is_gather","compare.eq","mode","zero"),op("kind","select",("is_gather","gather_kind","index_kind")),call("recorded","record","s","out","kind","x","zero")],jump("output_loop","s","x","n","mode","out","desc","zero")))
 B.append(block("output_loop",output,[c("zero",0),cmp("is_gather","compare.eq","mode","zero")],branch("is_gather","output_compare",output+("n",),"output_count",output)))
 B.append(block("output_count",output,[c("count_off",8),calc("at","int.add.wrap","desc","count_off"),call("count",G,"s","at")],jump("output_compare",*output,"count")))
 B.append(block("output_compare",output+("count",),[cmp("more","compare.lt","i","count")],branch("more","output_source",output,"result",("out",))))
 B.append(block("output_source",output,[c("zero",0),cmp("is_gather","compare.eq","mode","zero")],branch("is_gather","gather_source",output,"index_source",output)))
 B.append(block("gather_source",output,[call("source","indexed_gather_forward_source","s","out","i","x")],jump("write",*output,"source")))
 B.append(block("index_source",output,[call("source","index_select_source","s","out","i")],jump("write",*output,"source")))
 B.append(block("write",output+("source",),[c("data_off",16),calc("data_at","int.add.wrap","desc","data_off"),call("data",G,"s","data_at"),c("four",4),calc("off","int.mul.wrap","i","four"),calc("at","int.add.wrap","data","off"),call("word","tget","s","x","source"),call("written","put4","s","at","word"),c("one",1),calc("next","int.add.wrap","i","one")],jump("output_loop","s","x","n","mode","out","desc","next")))
 B.append(block("result",("out",),[],ret("out")))
 head="fn "+HELPER+"("+",".join("start_"+x+":"+TYPES.get(x,"u64")for x in entry)+") -> (u64) effects(read,write,trap) entry(start)"
 return head+"\n"+"".join(B)+"end\n"
def transform(T,before):
 assert set(before)==set(NAMES);after={};records={}
 for mode,n in enumerate(NAMES):
  t=before[n];assert (len(t.encode()),hashlib.sha256(t.encode()).hexdigest())==EXPECTED[n]
  h,rows=T.split_function(t);bb={name:"\n".join(lines)+"\n"for name,ps,lines in rows};order=[name for name,ps,lines in rows]
  cut="b46"if mode==0 else"b16";idx=order.index(cut);prefix=order[:idx]
  cutlines=bb[cut].splitlines()
  if mode==0:
   assert cutlines==[
    "block b46(v628:readbuf,v629:mutbuf,v630:u64,v631:u64,v635:u64,v636:u64,v638:u64,v640:u64,v641:u64)",
    '  v642:u64 = const() {"value":0}',
    "  jump b47(v628,v629,v630,v631,v635,v636,v638,v642,v640,v641)"]
   args="v628,v629,v630,v631,v635,v636,v638,v640,v641,v642"
   extra=[]
  else:
   assert cutlines[-2:]==['  v212:u64 = const() {"value":0}',"  jump b17(v194,v195,v196,v197,v198,v199,v202,v203,v211,v212)"]
   args="v194,v195,v196,v197,v203,v202,v198,v199,v211,indexed_wrapper_mode"
   extra=['  indexed_wrapper_mode:u64 = const() {"value":1}']
  newcut="\n".join(cutlines[:-1]+extra+['  indexed_wrapper_result:u64 = call('+args+') {"function":"'+HELPER+'"}',"  ret(indexed_wrapper_result)"])+"\n"
  after[n]=h+"\n"+"".join(bb[b]for b in prefix)+newcut+"end\n"
  records[n]=dict(mode=mode,entry_cut=cut,unchanged_prefix_blocks=prefix,whole_old_cut=bb[cut],whole_new_cut=newcut,whole_removed_tail={b:bb[b]for b in order[idx+1:]},original_order=order)
 helper=helper_body()
 return after,helper,dict(whole_before=before,whole_after=after,helper_name=HELPER,helper_whole=helper,records=records,
  fixed_wrapper_modes={NAMES[0]:0,NAMES[1]:1},mode_meaning={"all_u64_zero":"gather_current_frozen_suffix","all_u64_nonzero":"index_select_original_suffix"},
  repeated_count_read_preserved_for_index_select=True,gather_count_not_reloaded=True,
  two_descriptor_reads_at_metadata_preserved=True,allocation_owner_read_after_alloc_even_on_zero=True,
  index_select_only_shape_loop_preserved=True,all_memory_FP_and_record_calls_opaque_unchanged=True,
  no_native_Torch_source_cold_or_machine_gain=True)
