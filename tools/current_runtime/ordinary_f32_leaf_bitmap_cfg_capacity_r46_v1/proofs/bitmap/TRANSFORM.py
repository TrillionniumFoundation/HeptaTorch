import re,json
U64=(1<<64)-1
def blockmap(raw):
 lines=raw.decode().splitlines(True);starts=[(i,re.fullmatch(r"block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)\n",l)) for i,l in enumerate(lines) if l.startswith("block ")];out={}
 for j,(i,m) in enumerate(starts):
  assert m
  end=starts[j+1][0] if j+1<len(starts) else len(lines)-1
  assert m[1] not in out
  out[m[1]]="".join(lines[i:end])
 return out
def transform(raw):
 blocks=blockmap(raw);old=blocks["reserved_classify"];lines=old.splitlines();constants={};fixed=[];expr={}
 for l in lines:
  m=re.fullmatch(r'  ([A-Za-z_][A-Za-z0-9_]*):u64 = const\(\) \{"value":([0-9]+)\}',l)
  if m:constants[m[1]]=int(m[2])
 for l in lines:
  m=re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_]*):bool = compare.eq\(fi,([A-Za-z_][A-Za-z0-9_]*)\)",l)
  if m:fixed.append(constants[m[2]]);expr[m[1]]=("fixed",constants[m[2]])
  m=re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_]*):bool = bool.or\(([^,]+),([^)]+)\)",l)
  if m:
   if m[1]=="in_geometry":expr[m[1]]=("geometry",)
   elif m[2] in expr and m[3] in expr:expr[m[1]]=("or",expr[m[2]],expr[m[3]])
 def flatten(e):
  if e[0]=="or":return flatten(e[1])+flatten(e[2])
  assert e[0] in ("fixed","geometry")
  return [e]
 leaves=flatten(expr["allowed"]);assert len(fixed)==len(set(fixed))==38
 assert sorted(x[1] for x in leaves if x[0]=="fixed")==sorted(fixed) and sum(x==("geometry",) for x in leaves)==1
 assert all(0<=x<1024 and x%8==0 for x in fixed)
 words=[0,0]
 for x in fixed:words[x//512]|=1<<((x//8)&63)
 start=lines.index('  sz:u64 = const() {"value":8}');end=next(i for i,l in enumerate(lines) if l.startswith("  in_geometry:bool = "));geometry="\n".join(lines[start:end+1])
 prefix=["block reserved_classify(fs:mutbuf,fp:u64,fr:u64,fi:u64)"]
 for n,v in (("zero",0),("one",1),("three",3),("nine",9),("63",63),("7",7),("word0",words[0]),("word1",words[1])):
  prefix.append("  cf_"+n+":u64 = const() "+json.dumps({"value":v},separators=(",",":")))
 prefix += [
 "  cf_group:u64 = int.shr.checked(fi,cf_nine)",
 "  cf_is0:bool = compare.eq(cf_group,cf_zero)",
 "  cf_is1:bool = compare.eq(cf_group,cf_one)",
 "  cf_selected0:u64 = select(cf_is0,cf_word0,cf_zero)",
 "  cf_selected:u64 = select(cf_is1,cf_word1,cf_selected0)",
 "  cf_index:u64 = int.shr.checked(fi,cf_three)",
 "  cf_shift:u64 = bit.and(cf_index,cf_63)",
 "  cf_shifted:u64 = int.shr.checked(cf_selected,cf_shift)",
 "  cf_bit:u64 = bit.and(cf_shifted,cf_one)",
 "  cf_present:bool = compare.ne(cf_bit,cf_zero)",
 "  cf_low:u64 = bit.and(fi,cf_7)",
 "  cf_aligned:bool = compare.eq(cf_low,cf_zero)",
 "  cf_fixed:bool = bool.and(cf_present,cf_aligned)"]
 assert lines[-1]=="  branch allowed reserved_next(fs,fp,fr,fi) reserved_zero(fs,fp,fr,fi)"
 new="\n".join(prefix)+"\n"+geometry+"\n  allowed:bool = bool.or(cf_fixed,in_geometry)\n"+lines[-1]+"\n"
 assert raw.count(old.encode())==1;after=raw.replace(old.encode(),new.encode(),1);assert after.replace(new.encode(),old.encode(),1)==raw
 nb=blockmap(after);assert set(blocks)==set(nb) and all(nb[n]==v for n,v in blocks.items() if n!="reserved_classify") and nb["reserved_classify"]==new
 assert 'lp_dtype:u64 = call(lp_s,lp_dtype_at) {"function":"getw"}' in blocks["leaf32_fields"]
 assert 'lp_zero:u64 = const() {"value":0}' in blocks["leaf32_fields"]
 assert 'lp_f32:bool = compare.eq(lp_dtype,lp_zero)' in blocks["leaf32_fields"]
 assert 'lp_leaf:bool = bool.and(lp_plain,lp_f32)' in blocks["leaf32_fields"]
 assert 'branch lp_leaf start(lp_s,lp_n) bad()' in blocks["leaf32_fields"]
 def packed(x):
  group=x>>9;word=words[group] if group<2 else 0
  return bool((word>>((x>>3)&63))&1) and not(x&7)
 support=[]
 for x in range(1024):
  assert packed(x)==(x in fixed)
  support.append({"x":x,"old_fixed":x in fixed,"new_fixed":packed(x),"shift":(x>>3)&63})
 assert max(fixed)<1024 and U64>>9>=2
 proof=dict(old_fixed_offsets=fixed,packed_words=words,complete_support_0_through_1023=support,
 complement=dict(lo=1024,hi=U64,old_false="all 38 constants <1024",new_false="fi>>9 >=2, both selectors false, selected word=0"),
 arbitrary_geometry_result_preserved="Both final predicates are fixed-membership OR the exact same in_geometry SSA.",
 geometry_instruction_bytes=geometry,all_original_checked_operations_unchanged=True,
 new_checked_shift_totality=dict(immediate_shifts=[3,9],variable_shift="(fi >> 3) & 63 in 0..63 for all u64 fi"),
 scope="Only block dominated by existing kind0/dtype0 leaf gate changes; gate and every other block are unchanged.",
 whole_before=raw.decode(),whole_after=after.decode(),block_before=old,block_after=new,complete_whole_function_inverse=True,
 old_instructions=old.count(" = "),new_instructions=new.count(" = "))
 return after,proof
