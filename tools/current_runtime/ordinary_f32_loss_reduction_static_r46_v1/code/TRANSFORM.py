import hashlib,re
NAMES=("l1loss3595_reduce","mse_reduce_order_tensor")
HELPER="capacity_f32_loss_reduce_body_r46_v1"
PREFIX=("b0","b1","b2","b3")
BODY=("b4","b6","b7","b8","b9","b10","b12","b1")
CARRY={"b4","b6"}
EXPECTED={
 "l1loss3595_reduce":(2611,"b2934e03ee8e07883c79cf9006a9679d2d036808fcbd93064336df2bbd7fdf6f"),
 "mse_reduce_order_tensor":(3033,"ea4a188420194da1292c96470c84277588e8d4e89b29f85af9a3a41a030ddad0")}
def mode_name(b):return "reduce_mode_"+b
def block_text(rows):return {n:"\n".join(lines)+"\n"for n,p,lines in rows}
def render(header,blocks):return header+"\n"+"".join(blocks)+"end\n"
def add_mode(block,mode):
 lines=block.splitlines();lines[0]=lines[0][:-1]+","+mode+":u64)"
 def edge(m):
  n,a=m[1],m[2]
  return n+"("+a+(","if a else"")+mode+")"if n in CARRY else m[0]
 lines[-1]=re.sub(r"(\w+)\(([^()]*)\)",edge,lines[-1])
 return "\n".join(lines)+"\n"
def transform(T,before):
 assert set(before)==set(NAMES)
 originals={}
 for n,t in before.items():
  assert (len(t.encode()),hashlib.sha256(t.encode()).hexdigest())==EXPECTED[n]
  header,rows=T.split_function(t)
  expected_order=["b0","b1","b2","b3","b4","b6"]+(["mse_ordered"]if n==NAMES[1]else[])+["b7","b8","b9","b10","b12"]
  assert [x[0]for x in rows]==expected_order
  assert header.startswith("fn "+n+"(")
  originals[n]=(header,rows,block_text(rows))
 A=originals[NAMES[0]][2];B=originals[NAMES[1]][2]
 assert set(B)==set(A)|{"mse_ordered"}
 assert [n for n in A if A[n]!=B[n]]==["b6"]
 a=A["b6"].splitlines();b=B["b6"].splitlines()
 assert len(a)==6 and len(b)==9 and a[:-1]==b[:5]
 assert a[-1]=="  jump b7(v39,v40,v41,v43,v47,v48,v48)"
 assert b[5:]==[
  '  mse_dense:u64 = call(v39,v41) {"function":"is_dense"}',
  '  mse_one:u64 = const() {"value":1}',
  '  mse_dense_ok:bool = compare.eq(mse_dense,mse_one)',
  '  branch mse_dense_ok mse_ordered(v39,v40,v41,v43,v47) b7(v39,v40,v41,v43,v47,v48,v48)']
 shared={n:add_mode(A[n],mode_name(n))if n in CARRY else A[n]for n in BODY}
 base=shared["b6"].splitlines()
 shared["b6"]="\n".join(base[:-1]+[
  '  reduce_zero_b6:u64 = const() {"value":0}',
  '  reduce_l1_b6:bool = compare.eq(reduce_mode_b6,reduce_zero_b6)',
  '  branch reduce_l1_b6 b7(v39,v40,v41,v43,v47,v48,v48) mse_dispatch(v39,v40,v41,v43,v47,v48)'])+"\n"
 dispatch="block mse_dispatch(v39:mutbuf,v40:u64,v41:u64,v43:u64,v47:u64,v48:u64)\n"+"\n".join(b[5:])+"\n"
 header="fn "+HELPER+"(v21:mutbuf,v22:u64,v23:u64,reduce_mode_b4:u64) -> (u64) effects(read,write,trap) entry(b4)"
 helper=render(header,[shared["b4"],shared["b6"],dispatch,B["mse_ordered"]]+[shared[n]for n in BODY if n not in CARRY])
 after={}
 for mode,n in enumerate(NAMES):
  original_header,rows,blocks=originals[n]
  tail='block b4(v21:mutbuf,v22:u64,v23:u64)\n  reduce_wrapper_mode:u64 = const() {"value":'+str(mode)+'}\n  reduce_wrapper_result:u64 = call(v21,v22,v23,reduce_wrapper_mode) {"function":"'+HELPER+'"}\n  ret(reduce_wrapper_result)\n'
  after[n]=render(original_header,[blocks[b]for b in PREFIX]+[tail])
  assert "".join(blocks[b]for b in PREFIX)in after[n]
 return after,helper,dict(whole_before=before,whole_after=after,helper_name=HELPER,helper_whole=helper,
  prefix_blocks=list(PREFIX),shared_original_body_blocks=list(BODY),mode_parameters={b:mode_name(b)for b in sorted(CARRY)},
  fixed_wrapper_modes={NAMES[0]:0,NAMES[1]:1},mode_meaning={"all_u64_zero":"l1","all_u64_nonzero":"mse"},
  mse_ordered_original_whole=B["mse_ordered"],mse_dispatch_original_instructions=b[5:],only_mode_dispatch_added=True,
  no_mode_carried_around_loop=True,all_original_FP_memory_record_and_unused_reads_retained=True,no_source_cold_or_behavior=True)
