"""Execute the pinned C32 packed addition through complete original integer HIA.
This component tests arithmetic values, not SOURCE/native/Owner admission.
"""
import hashlib,json,re,types
def need(x,m):
 if not x: raise AssertionError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e): return {k:e[k] for k in ("bytes","sha256")}
def enc(o): return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def half_sum(a,b):
 need(0<=a<=65535 and 0<=b<=65535,"half inputs")
 ma=a&32767;mb=b&32767
 if ma>31744 or mb>31744:return 32256
 if ma==31744:
  return 32256 if mb==31744 and ((a^b)&32768) else a
 if mb==31744:return b
 def lattice(x):
  e=(x>>10)&31;f=x&1023
  v=f if e==0 else (1024+f)<<(e-1)
  return -v if x&32768 else v
 total=lattice(a)+lattice(b)
 if total==0:return 32768 if a==32768 and b==32768 else 0
 sign=32768 if total<0 else 0;v=abs(total)
 if v<1024:return sign|v
 shift=max(0,v.bit_length()-11);q=v>>shift
 if shift:
  rem=v&((1<<shift)-1);half=1<<(shift-1)
  if rem>half or (rem==half and q&1):q+=1
 if q==2048:q=1024;shift+=1
 exponent=shift+1
 return sign|31744 if exponent>=31 else sign|(exponent<<10)|(q-1024)
def packed_sum(a,b):
 return half_sum(a&65535,b&65535)|(half_sum((a>>16)&65535,(b>>16)&65535)<<16)
def verify(spec_raw,closure_raw,vm_raw,reference_raw):
 S=json.loads(spec_raw);D=json.loads(closure_raw);C=json.loads(reference_raw)
 need(pin(vm_raw)=={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"},"complete original VM")
 need(S["function"]=="normalization_cast_add_word_r46_v1","one arithmetic function")
 old={};closure={}
 for n,e in D["functions"].items():
  b=e["whole_utf8"].encode();need(pin(b)==ident(e),"whole HIA "+n);old[n]=e["whole_utf8"];closure[n]=pin(b)
 need(len(old)==22 and old[S["function"]]==S["before"]["whole_utf8"],"complete closure and before")
 a=S["before"]["whole_utf8"];b=S["after"]["whole_utf8"]
 need(pin(a.encode())==ident(S["before"]) and pin(b.encode())==ident(S["after"]),"whole endpoints")
 value=a
 for e in S["exact_edits"]:
  need(value.count(e["before"])==1,"unique forward");value=value.replace(e["before"],e["after"],1)
 need(value==b,"whole forward")
 for e in reversed(S["exact_edits"]):
  need(value.count(e["after"])==1,"unique inverse");value=value.replace(e["after"],e["before"],1)
 need(value==a,"whole inverse")
 new=dict(old);new[S["function"]]=b
 need(set(re.findall(r'{"function":"([^"]+)"}',b))==set(re.findall(r'{"function":"([^"]+)"}',a)),"no new callee")
 module=types.ModuleType("complete_original_vm");exec(compile(vm_raw,"ORIGINAL_VM.py","exec"),module.__dict__)
 raw=bytearray(139968);raw[8:16]=(1).to_bytes(8,"little");raw[139280:139288]=(1).to_bytes(8,"little")
 oldvm=module.VM(old,raw);newvm=module.VM(new,raw)
 initial=bytes(raw);records=[]
 def test(label,dtype,left,right,expected):
  actual=newvm.call(S["function"],[dtype,left,right])
  need(actual==expected,"candidate "+label+" expected "+hex(expected)+" got "+hex(actual))
  records.append(dict(label=label,dtype=dtype,left=left,right=right,expected=expected,actual=actual))
  return actual
 old_actual=oldvm.call(S["function"],[13,0x3c003c00,0x3c003c00])
 need(old_actual!=0x40004000,"original packed C32 defect reproduced")
 test("original defect witness corrected",13,0x3c003c00,0x3c003c00,0x40004000)
 positive=[0,1,2,0x1ff,0x3ff,0x400,0x401,0x7ff,0x800,0x3555,0x3800,0x3bff,0x3c00,0x3c01,0x3fff,0x4000,0x57ff,0x5800,0x63ff,0x6400,0x77ff,0x7800,0x7bfe,0x7bff,0x7c00,0x7c01,0x7d55,0x7e00,0x7fff]
 words=positive+[x|32768 for x in positive]
 for i,x in enumerate(words):
  for j,y in enumerate(words):
   left=x|(words[(i*7+j*3)%len(words)]<<16);right=y|(words[(j*11+i*5+1)%len(words)]<<16)
   test("boundary pair %d/%d"%(i,j),13,left,right,packed_sum(left,right))
 state=0x4312e1d9
 for i in range(256):
  state=(1664525*state+1013904223)&0xffffffff;left=state
  state=(1664525*state+1013904223)&0xffffffff;right=state
  test("deterministic independent lanes %d"%i,13,left,right,packed_sum(left,right))
 regressions={
  0:[0,0x80000000,1,0x3f000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc00000],
  4:[0,0x8000000000000000,1,0x3fe0000000000000,0x3ff0000000000000,0xbff0000000000000,0x7ff0000000000000,0xfff0000000000000,0x7ff8000000000000],
  5:[0,0x8000,1,0x3800,0x3c00,0xbc00,0x7c00,0xfc00,0x7e00],
  6:[0,0x8000,1,0x3f00,0x3f80,0xbf80,0x7f80,0xff80,0x7fc0]}
 for dtype,values in regressions.items():
  for i,left in enumerate(values):
   for j,right in enumerate(values):
    expected=oldvm.call(S["function"],[dtype,left,right])
    test("unchanged dtype %d pair %d/%d"%(dtype,i,j),dtype,left,right,expected)
 need(C["case"]["id"]==792 and C["case"]["source"]=="complex32" and len(C["expected"]["backward"])==3,"exact original case792")
 seed_bytes=bytes.fromhex(C["case"]["backward"][0]["seed_raw_hex"])
 seeds=[int.from_bytes(seed_bytes[i:i+4],"little")for i in range(0,len(seed_bytes),4)]
 gradient=[];updates=[]
 for repeat,row in enumerate(C["expected"]["backward"]):
  converted=[newvm.call("normalization_cast_word_r46_v1",[0,5,x])for x in seeds]
  if repeat==0:gradient=converted
  else:gradient=[test("case792 repeat %d element%d"%(repeat,i),13,x,y,packed_sum(x,y))for i,(x,y)in enumerate(zip(gradient,converted))]
  raw_hex=b"".join(x.to_bytes(4,"little")for x in gradient).hex()
  expected=row["after"]["root_grad"]["value"]
  need(raw_hex==expected["raw_hex"],"all three fixed case792 gradient arrays")
  updates.append(dict(repeat=repeat,actual_raw_hex=raw_hex,expected_raw_hex=expected["raw_hex"],reference_version=expected["version"],version_executed=False))
 mutants=[
  ("old packed F64 route",b.replace("  branch cx32_selected complex32_add(cx32_left,cx32_right) f64(cx32_left,cx32_right)","  branch cx32_selected f64(cx32_left,cx32_right) f64(cx32_left,cx32_right)",1)),
  ("wrong BF16 component",b.replace('  cx32_half:u64 = const() {"value":5}','  cx32_half:u64 = const() {"value":6}',1)),
  ("imaginary sum uses real inputs",b.replace("call(cx32_ai32,cx32_bi32)","call(cx32_ar32,cx32_br32)",1)),
  ("swapped output components",b.replace("bit.or(cx32_real_half,cx32_imag_bits)","bit.or(cx32_imag_half,cx32_imag_bits)",1)),
  ("incorrect output shift",b.replace('  cx32_shift:u64 = const() {"value":16}','  cx32_shift:u64 = const() {"value":15}',1))]
 negatives=[]
 witnesses=[(0x3c003800,0x40003c00),(0xbc000001,0x3c000001),(0x38003c00,0x38003c00)]
 for label,mut in mutants:
  need(mut!=b,"distinct executed mutant")
  mf=dict(new);mf[S["function"]]=mut;mv=module.VM(mf,raw);caught=[]
  for left,right in witnesses:
   expected=packed_sum(left,right)
   try:
    result=mv.call(S["function"],[13,left,right]);failure=None
   except Exception as exc:
    result=None;failure=dict(type=type(exc).__name__,message=str(exc))
   if failure is not None or result!=expected:caught.append(dict(left=left,right=right,expected=expected,actual=result,error=failure))
  need(caught,"mutant must fail "+label);negatives.append(dict(label=label,body=pin(mut.encode()),witnesses=caught))
 need(bytes(oldvm.memory)==initial and bytes(newvm.memory)==initial,"arithmetic does not mutate modeled storage")
 return dict(schema="r47.complex32.packed-add.original-hia-model.v1",status="PASS_COMPLETE_INTEGER_HIA_PACKED_COMPLEX32_ADDITION",original_vm=pin(vm_raw),vm_core_modified=False,primitive_whitelist_expanded=False,
  inputs=dict(spec=pin(spec_raw),closure=pin(closure_raw),reference_member=pin(reference_raw)),
  original_defect=dict(dtype=13,left=0x3c003c00,right=0x3c003c00,actual=old_actual,expected=0x40004000),
  component_before=ident(S["before"]),component_after=ident(S["after"]),whole_forward_inverse=True,
  complete_closure=closure,records=records,control_count=len(records),mutants=negatives,mutant_count=len(negatives),original_case792_three_arithmetic_updates=updates,
  actual_original_calls=oldvm.calls,actual_candidate_calls=newvm.calls,actual_original_steps=oldvm.steps,actual_candidate_steps=newvm.steps,
  numeric_oracle="Independent exact integer half lattice and ties-to-even rounding, with canonical addition NaN semantics",
  synthetic_vm_storage=True,Owner_executed=False,version_flow_executed=False,reference_executed=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,
  qualifications=dict(full_SOURCE=None,cold=None,native=None))
