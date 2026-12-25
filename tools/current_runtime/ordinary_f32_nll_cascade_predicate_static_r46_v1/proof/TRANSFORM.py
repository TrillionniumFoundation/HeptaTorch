TARGET="classnll3410_forward_reduced"
PREDICATE="capacity_f32_nll_cascade_predicate_r46_v1"
DIMENSIONS="capacity_f32_nll_dimensions_r46_v1"
MASK="classnll3410_batch_mask"
HELPER="fn capacity_f32_nll_cascade_predicate_r46_v1(pred_s:mutbuf,pred_input:u64,pred_row:u64,pred_level:u64) -> (bool) effects(read,write,trap) entry(pred)\nblock pred(pred_s:mutbuf,pred_input:u64,pred_row:u64,pred_level:u64)\n  pred_zero:u64 = const() {\"value\":0}\n  pred_count:u64 = call(pred_s,pred_input,pred_zero) {\"function\":\"capacity_f32_nll_dimensions_r46_v1\"}\n  pred_mask:u64 = call(pred_count,pred_level) {\"function\":\"classnll3410_batch_mask\"}\n  pred_bits:u64 = bit.and(pred_row,pred_mask)\n  pred_ok:bool = compare.eq(pred_bits,pred_zero)\n  ret(pred_ok)\nend\n"
def transform(I,before):
 p=I.parse_whole(before);assert p["name"]==TARGET and len(p["blocks"])==23
 hp=I.parse_whole(HELPER);assert hp["name"]==PREDICATE and len(hp["blocks"])==1
 after=before;edits=[]
 for level in range(7):
  bn="cascade"+str(level);b=p["blocks"][bn];ops=b["ops"]
  assert len(ops)==(5 if level==0 else 6)
  zeros=[o for o in ops if o["op"]=="const"and o["type"]=="u64"and o["attrs"]=={"value":0}]
  assert len(zeros)==1;zero=zeros[0]
  levels=[o for o in ops if o["op"]=="const"and o["type"]=="u64"and o["attrs"]=={"value":level}]
  assert len(levels)==1;lv=levels[0]
  calls=[o for o in ops if o["op"]=="call"];assert len(calls)==2
  dim,mask=calls
  assert dim["attrs"]=={"function":DIMENSIONS}and dim["args"]==[bn+"_s",bn+"_input",zero["dst"]]and dim["type"]=="u64"
  assert mask["attrs"]=={"function":MASK}and mask["args"]==[dim["dst"],lv["dst"]]and mask["type"]=="u64"
  bit,cmp=ops[-2:]
  assert(bit["op"],bit["type"],bit["args"],bit["attrs"])==("bit.and","u64",[bn+"_row",mask["dst"]],{})
  assert(cmp["op"],cmp["type"],cmp["args"],cmp["attrs"])==("compare.eq","bool",[bit["dst"],zero["dst"]],{})
  assert b["term"]["kind"]=="branch"and b["term"]["condition"]==cmp["dst"]
  assert[op["op"]for op in ops]==(["const","call","call","bit.and","compare.eq"]if level==0 else(["const","const","call","call","bit.and","compare.eq"]if level==1 else["const","call","const","call","bit.and","compare.eq"]))
  raw=b["raw"];lines=raw.splitlines()
  kept=[zero["line"]]+([]if level==0 else[lv["line"]])
  call="  "+cmp["dst"]+":bool = call("+",".join([bn+"_s",bn+"_input",bn+"_row",lv["dst"]])+") "+I.json.dumps({"function":PREDICATE},separators=(",",":"))
  new="\n".join([lines[0]]+kept+[call,lines[-1]])+"\n"
  assert after.count(raw)==1
  edits.append(dict(block=bn,level=level,whole_before=raw,whole_after=new,old_offset=before.index(raw),new_offset=after.index(raw),original_zero=zero["line"],original_level=lv["line"],original_term=lines[-1]))
  after=after.replace(raw,new,1)
 a=I.parse_whole(after);assert p["header"]==a["header"]and p["order"]==a["order"]and p["entry"]==a["entry"]
 for bn in p["order"]:assert p["blocks"][bn]["params"]==a["blocks"][bn]["params"]and p["blocks"][bn]["term"]==a["blocks"][bn]["term"]
 back=after
 for e in reversed(edits):
  assert back.count(e["whole_after"])==1;back=back.replace(e["whole_after"],e["whole_before"],1)
 assert back==before
 return after,HELPER,dict(target=TARGET,new_helper=PREDICATE,whole_before=before,whole_after=after,whole_helper=HELPER,edits=edits,full_function_forward_reverse=True)
