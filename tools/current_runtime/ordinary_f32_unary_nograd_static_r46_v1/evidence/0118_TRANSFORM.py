import hashlib,re
NAMES=("half_neg_previous_unary","native_softmin_protocol_nograd_neg")
HELPER="capacity_f32_unary_nograd_body_r46_v1"
PREFIX=("b0","b1","b2","b3","b5")
BODY=("b7","b8","b9","b10","b11","b12")
CARRY={"b7","b9","b10","b11","b12"}
EXPECTED={
 "half_neg_previous_unary":(2711,"25819a074a50fb1dd6f40ec0c1f48ee83f172329c7de54ab4a15cbc7b1744198"),
 "native_softmin_protocol_nograd_neg":(2545,"6de7552b1ca69fde7c1df893ba6808238658c526ac4405fb37338d5a5e521a8b")}
def mode_name(b):return "unary_nograd_mode_"+b
def render(h,blocks):return h+"\n"+"".join(blocks)+"end\n"
def blocks(rows):return {n:"\n".join(lines)+"\n"for n,p,lines in rows}
def carry(block,mode):
 lines=block.splitlines();lines[0]=lines[0][:-1]+","+mode+":u64)"
 def edge(m):
  return m[1]+"("+m[2]+(","if m[2]else"")+mode+")"if m[1]in CARRY else m[0]
 lines[-1]=re.sub(r"(\w+)\(([^()]*)\)",edge,lines[-1])
 return "\n".join(lines)+"\n"
def transform(T,before):
 assert set(before)==set(NAMES);parsed={}
 for n,t in before.items():
  assert (len(t.encode()),hashlib.sha256(t.encode()).hexdigest())==EXPECTED[n]
  h,r=T.split_function(t);bb=blocks(r)
  assert h.startswith("fn "+n+"(")
  expected=list(PREFIX)+[x for x in BODY if x!="b8"or n==NAMES[0]]
  assert [n for n,p,l in r]==expected
  parsed[n]=(h,r,bb)
 A=parsed[NAMES[0]][2];B=parsed[NAMES[1]][2]
 for b in("b2","b3","b5","b9","b11"):assert A[b]==B[b]
 assert A["b10"].replace("b12(v69,v70,v71,v73)","b12(v73)")==B["b10"]
 assert B["b12"]=="block b12(v90:u64)\n  ret(v90)\n"
 aa=A["b7"]
 allocation='  v47:u64 = call(v37,v41,v43,v46) {"function":"tnew"}'
 expected_b=aa.replace(allocation,'  nograd_neg_zero:u64 = const() {"value":0}\n  v47:u64 = call(v37,v41,v43,nograd_neg_zero) {"function":"tnew"}',1).replace('  v48:u64 = const() {"value":0}\n',"",1).replace("compare.eq(v47,v48)","compare.eq(v47,nograd_neg_zero)",1).replace("b8(v37)","b1()",1)
 assert expected_b==B["b7"]
 shared={b:carry(A[b],mode_name(b))if b in CARRY else A[b]for b in BODY}
 inserted=[
  '  shared_grad_zero:u64 = const() {"value":0}',
  '  shared_grad_tracked:bool = compare.eq(unary_nograd_mode_b7,shared_grad_zero)',
  '  shared_grad_argument:u64 = select(shared_grad_tracked,v46,shared_grad_zero)',
  '  v47:u64 = call(v37,v41,v43,shared_grad_argument) {"function":"tnew"}']
 assert shared["b7"].count(allocation)==1
 shared["b7"]=shared["b7"].replace(allocation,"\n".join(inserted),1)
 shared["b12"]='block b12(v86:mutbuf,v87:u64,v88:u64,v90:u64,unary_nograd_mode_b12:u64)\n  finish_zero:u64 = const() {"value":0}\n  finish_tracked:bool = compare.eq(unary_nograd_mode_b12,finish_zero)\n  branch finish_tracked recorded_tail(v86,v87,v88,v90) unrecorded_tail(v90)\n'
 recorded=A["b12"].replace("block b12(","block recorded_tail(",1)
 unrecorded=B["b12"].replace("block b12(","block unrecorded_tail(",1)
 header="fn "+HELPER+"(v37:mutbuf,v38:u64,v39:u64,unary_nograd_mode_b7:u64) -> (u64) effects(read,write,trap) entry(b7)"
 helper=render(header,[shared[b]for b in BODY]+[recorded,unrecorded])
 after={}
 for mode,n in enumerate(NAMES):
  h,r,bb=parsed[n]
  wrapper='block b7(v37:mutbuf,v38:u64,v39:u64)\n  unary_wrapper_mode:u64 = const() {"value":'+str(mode)+'}\n  unary_wrapper_result:u64 = call(v37,v38,v39,unary_wrapper_mode) {"function":"'+HELPER+'"}\n  ret(unary_wrapper_result)\n'
  after[n]=render(h,[bb[b]for b in PREFIX]+[wrapper])
 return after,helper,dict(whole_before=before,whole_after=after,helper_name=HELPER,helper_whole=helper,
  wrapper_prefix_blocks=list(PREFIX),original_body_blocks=list(BODY),mode_parameters={b:mode_name(b)for b in sorted(CARRY)},
  fixed_wrapper_modes={NAMES[0]:0,NAMES[1]:1},mode_meaning={"all_u64_zero":"preserve_original_grad_argument_and_record","all_u64_nonzero":"literal_zero_allocation_and_direct_return"},
  original_unused_grad_read_preserved=True,original_unary_value_and_tget_put4_order_preserved=True,original_loop_wrapping_arithmetic_preserved=True,
  original_two_terminal_wholes={"recorded":A["b12"],"unrecorded":B["b12"]},no_FP_rewrite=True,no_source_cold_or_behavior=True)
