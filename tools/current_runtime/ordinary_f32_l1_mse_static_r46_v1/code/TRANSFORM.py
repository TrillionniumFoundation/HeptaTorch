import copy,hashlib,json,re
NAMES=("l1loss3595_binary","mse3608_raw_binary")
HELPER="capacity_f32_l1_mse_binary_body_r46_v1"
PREFIX=("b0","b1","b2","b3")
BODY=("b4","b5","b6","b8","b10","b11","b12","b13","b3")
CARRY={"b4","b6","b8","b10","b11","b12","b13"}
EXPECTED={
 "l1loss3595_binary":(3315,"feb788b63679e73edce7a49873a33e52f80fc06f587474e845bb1efabcfd0a55"),
 "mse3608_raw_binary":(3295,"6d1993f803dc92e46abe93367ab0f892901c47b4623aed13dd3cfdb4b03cafb3")}
def pin(t):
 b=t.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def block_text(rows):return {n:"\n".join(lines)+"\n"for n,p,lines in rows}
def mode_name(b):return "loss_mode_"+b
def render(header,blocks):return header+"\n"+"".join(blocks)+"end\n"
def add_mode(block,mode):
 lines=block.splitlines();lines[0]=lines[0][:-1]+","+mode+":u64)"
 def edge(m):
  n,a=m[1],m[2]
  return n+"("+a+(","if a else"")+mode+")"if n in CARRY else m[0]
 lines[-1]=re.sub(r"(\w+)\(([^()]*)\)",edge,lines[-1])
 return "\n".join(lines)+"\n"
def scalar_arm(name,callee):
 prefix="loss_"+name+"_"
 labels=("s","op","x","y","out","count","i","addr","left","right","mode")
 ns={x:prefix+x for x in labels};args=",".join(ns[x]+(":mutbuf"if x=="s"else":u64")for x in labels)
 return "\n".join([
  "block "+name+"("+args+")",
  "  "+prefix+'value:u64 = call('+ns["op"]+","+ns["left"]+","+ns["right"]+') {"function":"'+callee+'"}',
  "  "+prefix+'stored:u64 = call('+ns["s"]+","+ns["addr"]+","+prefix+'value) {"function":"put4"}',
  "  "+prefix+'one:u64 = const() {"value":1}',
  "  "+prefix+"next:u64 = int.add.wrap("+ns["i"]+","+prefix+"one)",
  "  jump b11("+",".join(ns[x]for x in("s","op","x","y","out","count"))+","+prefix+"next,"+ns["mode"]+")"])+"\n"
def transform(T,before):
 assert set(before)==set(NAMES)
 originals={}
 for n,t in before.items():
  assert (len(t.encode()),hashlib.sha256(t.encode()).hexdigest())==EXPECTED[n]
  header,rows=T.split_function(t);assert header.startswith("fn "+n+"(")
  assert [x[0]for x in rows]==["b0","b1","b2","b3","b4","b5","b6","b8","b10","b11","b12","b13"]
  originals[n]=(header,rows,block_text(rows))
 A=originals[NAMES[0]][2];B=originals[NAMES[1]][2]
 assert [n for n in A if A[n]!=B[n]]==["b6","b12","b13"]
 allocation='  v54:u64 = call(v38,v44,v53,v52) {"function":"tnew"}\n'
 assert B["b6"]==A["b6"].replace(allocation,'  raw_no_grad:u64 = const() {"value":0}\n  v54:u64 = call(v38,v44,v53,raw_no_grad) {"function":"tnew"}\n',1)
 assert B["b12"]==A["b12"].replace('"l1loss3595_scalar_binary"','"mse3602_scalar_binary"',1)
 assert B["b13"]==A["b13"].replace('  v139:u64 = call(v120,v126,v121,v122,v123) {"function":"record"}\n  ret(v139)\n','  ret(v126)\n',1)
 shared={n:add_mode(A[n],mode_name(n))if n in CARRY else A[n]for n in BODY}
 assert shared["b6"].count(allocation)==1
 shared["b6"]=shared["b6"].replace(allocation,'  loss_zero_b6:u64 = const() {"value":0}\n  loss_tracked_b6:bool = compare.eq(loss_mode_b6,loss_zero_b6)\n  loss_grad_b6:u64 = select(loss_tracked_b6,v52,loss_zero_b6)\n  v54:u64 = call(v38,v44,v53,loss_grad_b6) {"function":"tnew"}\n',1)
 lines=shared["b12"].splitlines();point=next(i for i,l in enumerate(lines)if '\"function\":\"l1loss3595_scalar_binary\"'in l)
 assert point==6
 shared["b12"]="\n".join(lines[:point]+[
  '  loss_zero_b12:u64 = const() {"value":0}',
  '  loss_tracked_b12:bool = compare.eq(loss_mode_b12,loss_zero_b12)',
  "  branch loss_tracked_b12 scalar_l1(v110,v111,v112,v113,v116,v117,v119,v134,v132,v133,loss_mode_b12) scalar_mse(v110,v111,v112,v113,v116,v117,v119,v134,v132,v133,loss_mode_b12)"])+"\n"
 shared["b13"]=shared["b13"].splitlines()[0]+"\n"+'  loss_zero_b13:u64 = const() {"value":0}\n  loss_tracked_b13:bool = compare.eq(loss_mode_b13,loss_zero_b13)\n  branch loss_tracked_b13 record_l1(v120,v121,v122,v123,v126) result_mse(v126)\n'
 extra=[scalar_arm("scalar_l1","l1loss3595_scalar_binary"),scalar_arm("scalar_mse","mse3602_scalar_binary"),
 'block record_l1(loss_record_s:mutbuf,loss_record_op:u64,loss_record_x:u64,loss_record_y:u64,loss_record_out:u64)\n  loss_record_result:u64 = call(loss_record_s,loss_record_out,loss_record_op,loss_record_x,loss_record_y) {"function":"record"}\n  ret(loss_record_result)\n',
 'block result_mse(loss_result_out:u64)\n  ret(loss_result_out)\n']
 header="fn "+HELPER+"(v24:mutbuf,v25:u64,v26:u64,v27:u64,loss_mode_b4:u64) -> (u64) effects(read,write,trap) entry(b4)"
 helper=render(header,[shared[n]for n in BODY]+extra)
 after={}
 for mode,n in enumerate(NAMES):
  original_header,rows,blocks=originals[n]
  tail='block b4(v24:mutbuf,v25:u64,v26:u64,v27:u64)\n  loss_wrapper_mode:u64 = const() {"value":'+str(mode)+'}\n  loss_wrapper_result:u64 = call(v24,v25,v26,v27,loss_wrapper_mode) {"function":"'+HELPER+'"}\n  ret(loss_wrapper_result)\n'
  after[n]=render(original_header,[blocks[b]for b in PREFIX]+[tail])
  assert "".join(blocks[b]for b in PREFIX)in after[n]
 return after,helper,dict(whole_before=before,whole_after=after,helper_name=HELPER,helper_whole=helper,old_body_blocks=list(BODY),prefix_blocks=list(PREFIX),mode_parameters={b:mode_name(b)for b in sorted(CARRY)},mode_meaning={"zero":"l1","any_nonzero_u64":"mse"},fixed_wrapper_modes={NAMES[0]:0,NAMES[1]:1},all_original_grad_and_unused_reads_retained=True,no_source_cold_or_behavior=True)
