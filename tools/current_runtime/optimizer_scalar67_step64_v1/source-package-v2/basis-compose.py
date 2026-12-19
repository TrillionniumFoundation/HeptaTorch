#!/usr/bin/env python3
"""Compose HTOPT067 from one complete frozen 3811 source; no native execution."""
import argparse,ast,hashlib,json,re,stat,sys
from pathlib import Path
PARENT={"bytes":12464498,"sha256":"73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859"}
PAIR={"bytes":14698,"sha256":"1ea0df76badea6c5b145a80bab959b63e01b4102afbd77545ed738318c11fc50"}
NATIVE={"bytes":13209600,"sha256":"8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3"}
FIXED={
"adam.py":{"bytes":40308,"sha256":"5ecb37579ebbec6cdcf4aa69b394136b98d425144a549d679c6369f9c76146b8"},
"adamw.py":{"bytes":7535,"sha256":"b9cbfb1e2112b61d7aa88b0f8e2a777ddae9cca5e348e231256f1e39f06f1d92"},
"optimizer.py":{"bytes":52695,"sha256":"4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b"}
}
OLD_MAGIC=3906362865473246280
NEW_MAGIC=3978420459511174216
CLONES=[
("adam_scalar66_frame_valid","adam_scalar67_frame_valid"),
("adam_scalar66_versioned_entry","adam_scalar67_versioned_entry"),
("adam_scalar66_ua_entry","adam_scalar67_ua_entry"),
("adam_scalar66_optimizer_command","adam_scalar67_optimizer_command"),
("adam_scalar66_command","adam_scalar67_command"),
("adam_scalar66_step","adam_scalar67_step"),
("adam_scalar66_step_loop","adam_scalar67_step_loop"),
("adam_scalar66_apply","adam_scalar67_apply"),
("adam_scalar65_config","adam_scalar67_config")
]
VALIDATOR="""fn adam_scalar67_exponent_word_valid(word:u64) -> (u64) effects() entry(start)
block start(word:u64)
  zero:u64 = const() {"value":0}
  is_zero:bool = compare.eq(word,zero)
  branch is_zero accepted() finite(word)
block finite(f_word:u64)
  infinity:u64 = const() {"value":9218868437227405312}
  ordered:bool = compare.lt(f_word,infinity)
  branch ordered magnitude(f_word) rejected()
block magnitude(m_word:u64)
  one_word:u64 = const() {"value":4607182418800017408}
  at_least_one:bool = compare.ge(m_word,one_word)
  branch at_least_one exponent(m_word) rejected()
block exponent(e_word:u64)
  shift52:u64 = const() {"value":52}
  e_value:u64 = int.shr.checked(e_word,shift52)
  all_integral:u64 = const() {"value":1075}
  integral:bool = compare.ge(e_value,all_integral)
  branch integral accepted() fractional(e_word,e_value)
block fractional(r_word:u64,r_exponent:u64)
  bias_fraction:u64 = const() {"value":1075}
  shift:u64 = int.sub.wrap(bias_fraction,r_exponent)
  one:u64 = const() {"value":1}
  power:u64 = int.shl.checked(one,shift)
  mask:u64 = int.sub.wrap(power,one)
  remainder:u64 = bit.and(r_word,mask)
  r_zero:u64 = const() {"value":0}
  is_integral:bool = compare.eq(remainder,r_zero)
  branch is_integral accepted() rejected()
block accepted()
  yes:u64 = const() {"value":1}
  ret(yes)
block rejected()
  no:u64 = const() {"value":0}
  ret(no)
end
"""
STEP_WORD="""fn adam_scalar67_step_word(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  dtype:u64 = call(s,node) {"function":"tensor_dtype"}
  zero:u64 = const() {"value":0}
  narrow:bool = compare.eq(dtype,zero)
  branch narrow f32(s,node) other(s,node,dtype)
block f32(f_s:mutbuf,f_node:u64)
  f_zero:u64 = const() {"value":0}
  f_old:u64 = call(f_s,f_node,f_zero) {"function":"tget"}
  f_one:u64 = const() {"value":1065353216}
  f_updated:u64 = call(f_old,f_one) {"function":"addf"}
  f_wide:u64 = call(f_updated) {"function":"widen32"}
  jump validate(f_s,f_wide)
block other(o_s:mutbuf,o_node:u64,o_dtype:u64)
  four:u64 = const() {"value":4}
  wide:bool = compare.eq(o_dtype,four)
  branch wide f64(o_s,o_node) unsupported(o_s)
block f64(d_s:mutbuf,d_node:u64)
  d_zero:u64 = const() {"value":0}
  d_one:u64 = const() {"value":1}
  eight:u64 = const() {"value":8}
  at:u64 = call(d_s,d_node,d_zero) {"function":"taddr"}
  actual:u64 = call(d_s,at) {"function":"object_address"}
  old:u64 = call(d_s,actual,eight) {"function":"rmsprop_math_load_le"}
  updated:u64 = call(old,d_one,d_one) {"function":"rmsprop_math_step_word"}
  jump validate(d_s,updated)
block validate(v_s:mutbuf,v_word:u64)
  valid:u64 = call(v_word) {"function":"adam_scalar67_exponent_word_valid"}
  v_zero:u64 = const() {"value":0}
  integral:bool = compare.ne(valid,v_zero)
  nonzero:bool = compare.ne(v_word,v_zero)
  allowed:bool = bool.and(integral,nonzero)
  branch allowed accepted(v_word) invalid(v_s)
block accepted(a_word:u64)
  ret(a_word)
block invalid(i_s:mutbuf)
  code:u64 = const() {"value":7}
  failed:u64 = call(i_s,code) {"function":"terror"}
  ret(failed)
block unsupported(u_s:mutbuf)
  dtype_error:u64 = const() {"value":9}
  refused:u64 = call(u_s,dtype_error) {"function":"terror"}
  ret(refused)
end
"""
def need(v,message):
 if not v:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(st):return (st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_nlink,st.st_mtime_ns,st.st_ctime_ns)
def read(path,want=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole source "+str(p))
 raw=p.read_bytes();need(identity(a)==identity(p.lstat()) and len(raw)==a.st_size,"stable source "+str(p))
 if want is not None:need(pin(raw)==want,"entire frozen source "+str(p))
 return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(read(path,pin(raw))==raw,"whole written file")
def functions(source):
 rows=list(re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",source,re.M|re.S))
 out={}
 for m in rows:
  name=m.group(1);need(name not in out,"unique fully named function");out[name]=m.group()
 need(len(rows)==len(re.findall(r"^fn ",source,re.M)),"all complete functions")
 return out
def edited(original,pairs):
 s=original;changes=[]
 for before,after,count in pairs:
  need(before!=after and s.count(before)==count,"exact edit "+before);s=s.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 rev=s
 for row in reversed(changes):
  need(rev.count(row["after"])==row["count"],"exact reverse edit");rev=rev.replace(row["after"],row["before"])
 need(rev==original,"whole function inverse")
 return s,dict(original=pin(original.encode()),derived=pin(s.encode()),changes=changes)
def clone(original,old,new,extra=()):
 pairs=[("fn "+old+"(","fn "+new+"(",1)]
 for oldcallee,newcallee in CLONES:
  token='"function":"'+oldcallee+'"';count=original.count(token)
  if count:pairs.append((token,'"function":"'+newcallee+'"',count))
 if str(OLD_MAGIC) in original:pairs.append((str(OLD_MAGIC),str(NEW_MAGIC),original.count(str(OLD_MAGIC))))
 pairs.extend(extra)
 return edited(original,pairs)
def build(source):
 old=functions(source);need(len(old)==3811,"complete3811 parent")
 new={};inverses={}
 for basis,target in CLONES:
  extra=[]
  if basis=="adam_scalar66_apply":extra.append(('"function":"owned_adam_step_exponent"','"function":"adam_scalar67_step_word"',1))
  if basis=="adam_scalar65_config":extra.append(('"function":"powcompat_power"','"function":"adam_scalar67_power_word"',2))
  new[target],inverses[target]=clone(old[basis],basis,target,extra)
 # Both legacy public dispatchers stay byte-complete in private aliases.
 for basis,target in (("entry","adam_scalar67_previous_entry"),("frame_valid","adam_scalar67_previous_frame_valid")):
  new[target],inverses[target]=edited(old[basis],[("fn "+basis+"(","fn "+target+"(",1)])
 power_edits=[
  ("fn powcompat_power(","fn adam_scalar67_power_word(",1),
  ('  p23:u64 = const() {"value":4294967295}\n  p24:bool = compare.gt(p10,p23)\n','  p23:u64 = call(p10) {"function":"adam_scalar67_exponent_word_valid"}\n  p24:bool = compare.eq(p23,p19)\n',1),
  ('  p63:u64 = call(p59) {"function":"integer_i64_to_f64"}\n','  p63:u64 = bit.or(p59,p59)\n',1)
 ]
 new["adam_scalar67_power_word"],inverses["adam_scalar67_power_word"]=edited(old["powcompat_power"],power_edits)
 new["adam_scalar67_exponent_word_valid"]=VALIDATOR
 new["adam_scalar67_step_word"]=STEP_WORD
 need(len(new)==14 and not(set(new)&set(old)),"exact14 new private functions")
 entry,entry_inverse=edited(old["entry"],[
  (str(OLD_MAGIC),str(NEW_MAGIC),1),
  ('"function":"adam_scalar66_versioned_entry"','"function":"adam_scalar67_versioned_entry"',1),
  ('"function":"adam_scalar66_previous_entry"','"function":"adam_scalar67_previous_entry"',1)])
 frame,frame_inverse=edited(old["frame_valid"],[
  (str(OLD_MAGIC),str(NEW_MAGIC),1),
  ('"function":"adam_scalar66_frame_valid"','"function":"adam_scalar67_frame_valid"',1),
  ('"function":"adam_scalar66_previous_frame_valid"','"function":"adam_scalar67_previous_frame_valid"',1)])
 before_header=source.splitlines(keepends=True)[0];after_header="hia-asm.v1 hepta.hia.program.v8 combined_scalar67_step64_v1\n"
 need(before_header=="hia-asm.v1 hepta.hia.program.v8 combined_scalar66_powcompat3811_v1\n","exact parent header")
 candidate=source.replace(old["entry"],entry,1).replace(old["frame_valid"],frame,1)
 candidate=after_header+candidate[len(before_header):]
 appended="\n"+"\n".join(new.values())
 candidate+=appended
 reverse=candidate[:-len(appended)];reverse=before_header+reverse[len(after_header):]
 reverse=reverse.replace(entry,old["entry"],1).replace(frame,old["frame_valid"],1)
 need(reverse==source,"complete parent recovered byte for byte")
 current=functions(candidate);need(len(current)==3825,"complete3825 successor")
 need(set(current)==set(old)|set(new),"closed exact function population")
 for name,body in old.items():
  if name not in ("entry","frame_valid"):need(current[name]==body,"every old function unchanged "+name)
 need(current["adam_scalar67_previous_entry"].replace("fn adam_scalar67_previous_entry(","fn entry(",1)==old["entry"],"legacy whole entry alias")
 need(current["adam_scalar67_previous_frame_valid"].replace("fn adam_scalar67_previous_frame_valid(","fn frame_valid(",1)==old["frame_valid"],"legacy whole frame alias")
 for name,body in new.items():
  need(functions(body)=={name:body},"entire new function")
  for callee in re.findall(r'"function":"([^"]+)"',body):need(callee in current,"complete callee closure "+callee)
 for name in ("powcompat_power","adam_default_f64_step_exponent","adam_default_previous_step_exponent","owned_adam_step_exponent","adam_scalar65_config","adam_scalar66_apply"):
  need(current[name]==old[name],"original constrained interface unchanged "+name)
 return candidate,old,new,dict(clones=inverses,entry=entry_inverse,frame_valid=frame_inverse,header=dict(before=before_header,after=after_header),appended=pin(appended.encode()),whole_reverse=pin(reverse.encode()))
def fixed_semantics(root):
 original={name:read(root/name,want).decode() for name,want in FIXED.items()}
 nodes={name:ast.parse(text) for name,text in original.items()}
 single=[n for n in ast.walk(nodes["adam.py"]) if isinstance(n,ast.FunctionDef) and n.name=="_single_tensor_adam"]
 need(len(single)==1,"fixed single Tensor optimizer body")
 body=ast.get_source_segment(original["adam.py"],single[0])
 for token in ("step_t += 1","step = _get_value(step_t)","bias_correction1 = 1 - beta1**step","bias_correction2 = 1 - beta2**step"):
  need(token in body,"actual fixed scalar step order "+token)
 vals=[n for n in ast.walk(nodes["optimizer.py"]) if isinstance(n,ast.FunctionDef) and n.name=="_get_value" and not isinstance(n.body[0],ast.Expr)]
 need(len(vals)==1 and "x.item()" in ast.get_source_segment(original["optimizer.py"],vals[0]),"actual public scalar extraction")
 need("class AdamW(Adam)" in original["adamw.py"] and "decoupled_weight_decay=True" in original["adamw.py"],"same actual AdamW scalar path")
 return dict(commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",files=FIXED,single_tensor_adam=pin(body.encode()),tensor_step_increment_precedes_item=True,python_binary64_scalar_power_uses_actual_step_item=True,no_u32_cast_in_selected_torch_body=True)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked source composition")
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("parent","parent-pair","fixed-torch","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args();raw=read(a.parent,PARENT);pair_raw=read(a.parent_pair,PAIR);pair=json.loads(pair_raw)
 need(pair["source"]==PARENT and pair["native"]==NATIVE and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY" and pair["all_products_whole_bytes_and_modes_identical"],"complete actual frozen parent pair")
 semantics=fixed_semantics(a.fixed_torch)
 candidate,old,new,inverses=build(raw.decode())
 need(not a.output.exists() and not a.output.is_symlink(),"independent absent source output");a.output.mkdir(parents=True)
 write(a.output/"aggregate.hepta",candidate.encode())
 basis_names=set(x[0] for x in CLONES)|{"entry","frame_valid","powcompat_power","owned_adam_step_exponent","adam_default_f64_step_exponent","adam_default_previous_step_exponent","adam_default_increment_step","powcompat_exp","powcompat_log","widen32"}
 for name in sorted(basis_names):write(a.output/"basis-functions"/(name+".hepta"),old[name].encode())
 for name,body in new.items():write(a.output/"functions"/(name+".hepta"),body.encode())
 current=functions(candidate)
 for name in ("entry","frame_valid"):write(a.output/"functions"/(name+".hepta"),current[name].encode())
 write(a.output/"function-inverses.json",enc(inverses))
 record=dict(schema="heptatorch.scalar67.step64-complete-source.v1",status="PASS_COMPLETE_SOURCE_AND_WHOLE_PARENT_INVERSE_ONLY",parent=PARENT,parent_pair=PAIR,parent_native=NATIVE,source=pin(candidate.encode()),parent_functions=3811,functions=3825,new_functions=14,changed_original_functions=["entry","frame_valid"],all_old_function_bodies_preserved_in_place_or_exact_alias=True,entire_parent_reverse_equal=True,original_u32_power_and_step_interfaces_unchanged=True,old_064_065_066_protocol_contracts_preserved=True,new_protocol="HTOPT067",new_protocol_version=1,new_power_domain="binary64 nonnegative finite integral exponent; +0 allowed in component",new_optimizer_step_domain="actual updated positive finite integral F32 or F64 Tensor step, represented as exact binary64 word",fractional_or_nonfinite_step_qualification=False,unbounded_integer_counter_claimed=False,parameter_dtypes=[0,4],fixed_torch_semantics=semantics,complete_parent_function_index=[dict(name=n,**pin(b.encode())) for n,b in old.items()],complete_new_function_index=[dict(name=n,**pin(b.encode())) for n,b in new.items()],whole_inverse=inverses,integer_to_f64_power_conversion_removed_only_from_new_interface=True,original_log_exp_fma_math_unchanged=True,no_native_executed=True,no_Torch_executed=True,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
 write(a.output/"source-proof.json",enc(record))
 need(read(a.parent,PARENT)==raw and read(a.parent_pair,PAIR)==pair_raw,"parent whole bytes unchanged after composition")
 print(json.dumps({k:record[k] for k in ("status","source","parent_functions","functions","new_functions","new_protocol")}),flush=True)
if __name__=="__main__":main()
