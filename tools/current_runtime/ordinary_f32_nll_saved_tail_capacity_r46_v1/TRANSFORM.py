import copy,json,re
NAME="capacity_f32_nll_saved_tail_r46_v1"
MODES={"classnd3595_previous_classnll3410_nll":0,"classnd3595_previous_classweight3471_nll":1,"classnd3595_nll":2}
PREFIX=("start","create","forward","none","reduced")
CARRY={"record","needs_saved","save_input","save_target"}
COMMON=("record","needs_saved","save_input","save_target","done","zero")
def roles(block,params):
 out=[]
 for p,ty in params:
  assert p.startswith(block+"_"),(block,p)
  role=p[len(block)+1:];assert role in("s","input","target","weight","out","mode"),(block,p)
  out.append((role,ty))
 assert len({r for r,t in out})==len(out)
 return out
def render(header,rows):return header+"\n"+"\n".join("\n".join(lines)for name,params,lines in rows)+"\nend\n"
def transform(T,texts):
 assert set(texts)==set(MODES)
 parsed={n:T.split_function(text)for n,text in texts.items()}
 maps={n:{bn:(pa,li)for bn,pa,li in rows}for n,(h,rows)in parsed.items()}
 for n,(h,rows)in parsed.items():
  assert h.startswith("fn "+n+"(")and [bn for bn,pa,li in rows[:5]]==list(PREFIX)
  expected=set(PREFIX)|set(COMMON)
  if MODES[n]:expected.add("save_weight")
  if MODES[n]==2:expected.add("weight_needed")
  assert set(maps[n])==expected and len(maps[n])==len(rows)
  for bn in set(maps[n])-set(PREFIX):roles(bn,maps[n][bn][0])
 base=maps["classnd3595_previous_classweight3471_nll"];optional=maps["classnd3595_nll"];helper_rows=[]
 def edges_with_mode(bn,term):
  def edge(m):
   dest,args=m.group(1),m.group(2)
   if dest in CARRY:return dest+"("+args+","+bn+"_mode)"
   if bn=="save_target"and dest=="save_weight":return "weight_dispatch("+args+","+bn+"_mode)"
   return m.group(0)
  return re.sub(r"(\w+)\(([^()]*)\)",edge,term)
 for bn in("record","needs_saved","save_input","save_target"):
  pa,li=base[bn];pa=copy.deepcopy(pa)+[[bn+"_mode","u64"]]
  li=list(li);li[0]="block "+bn+"("+",".join(p+":"+ty for p,ty in pa)+")";li[-1]=edges_with_mode(bn,li[-1]);helper_rows.append((bn,pa,li))
 extra="""block weight_dispatch(weight_dispatch_s:mutbuf,weight_dispatch_weight:u64,weight_dispatch_out:u64,weight_dispatch_mode:u64)
  nll_tail_dispatch_zero:u64 = const() {"value":0}
  nll_tail_dispatch_skip:bool = compare.eq(weight_dispatch_mode,nll_tail_dispatch_zero)
  branch nll_tail_dispatch_skip done(weight_dispatch_s,weight_dispatch_out) weight_mode(weight_dispatch_s,weight_dispatch_weight,weight_dispatch_out,weight_dispatch_mode)
block weight_mode(weight_mode_s:mutbuf,weight_mode_weight:u64,weight_mode_out:u64,weight_mode_mode:u64)
  nll_tail_dispatch_one:u64 = const() {"value":1}
  nll_tail_dispatch_mandatory:bool = compare.eq(weight_mode_mode,nll_tail_dispatch_one)
  branch nll_tail_dispatch_mandatory save_weight(weight_mode_s,weight_mode_weight,weight_mode_out) weight_needed(weight_mode_s,weight_mode_weight,weight_mode_out)
"""
 _,er=T.split_function("fn temporary() -> (u64) effects(read,write,trap) entry(weight_dispatch)\n"+extra+"end\n");helper_rows.extend(er)
 pa,li=optional["weight_needed"];li=list(li)
 li=[re.sub(r"\bv56\b","nll_tail_optional_zero",re.sub(r"\bv57\b","nll_tail_optional_nonzero",line))for line in li]
 helper_rows.append(("weight_needed",copy.deepcopy(pa),li))
 for bn in("save_weight","done","zero"):
  pa,li=base[bn];helper_rows.append((bn,copy.deepcopy(pa),list(li)))
 params=helper_rows[0][1];header="fn "+NAME+"("+",".join(p+":"+ty for p,ty in params)+") -> (u64) effects(read,write,trap) entry(record)"
 helper=render(header,helper_rows);hh,hr=T.split_function(helper);hm={bn:(pa,li)for bn,pa,li in hr}
 assert [bn for bn,pa,li in hr]==["record","needs_saved","save_input","save_target","weight_dispatch","weight_mode","weight_needed","save_weight","done","zero"]
 def canonical(bn,pa,li):
  env={p:("parameter",r)for (p,ty),(r,rt)in zip(pa,roles(bn,pa))};ops=[]
  for i,line in enumerate(li[1:-1]):
   dst,ty,op,args,attrs,at=T.instruction(line);assert dst not in env
   ops.append({"type":ty,"operation":op,"arguments":[env[a]for a in args],"attributes":attrs});env[dst]=("instruction_result",i)
  return ops,env,T.parse_terminator(li[-1])
 def make_term(bn,term,env,old_map=None,mode=None):
  if term["kind"]=="ret":return {"kind":"ret","values":[env[a]for a in term["args"]]}
  edges=[]
  for dest,args in term["edges"]:
   if old_map is None:edges.append({"target":dest,"arguments":[env[a]for a in args]});continue
   params2=hm[dest][0];assert len(params2)==len(args)
   by_role={r:env[a]for ((p,ty),(r,rt),a)in zip(params2,roles(dest,params2),args)}
   if dest=="weight_dispatch":
    assert bn=="save_target"and by_role["mode"]==("parameter","mode")
    dest={0:"done",1:"save_weight",2:"weight_needed"}[mode]
   assert dest in old_map,(bn,dest,mode)
   edges.append({"target":dest,"arguments":[by_role[r]for r,ty in roles(dest,old_map[dest][0])]})
  out={"kind":term["kind"],"edges":edges}
  if term["kind"]=="branch":out["condition"]=env[term["condition"]]
  return out
 dispatch_proofs={}
 for mode in(0,1,2):
  target="weight_dispatch";incoming={"s":"S","weight":"W","out":"O","mode":mode};walk=[]
  while target in("weight_dispatch","weight_mode"):
   pa,li=hm[target];vals={p:incoming[r]for (p,ty),(r,rt)in zip(pa,roles(target,pa))};operations=[]
   for line in li[1:-1]:
    dst,ty,op,args,attrs,at=T.instruction(line)
    if op=="const":assert ty=="u64"and set(attrs)=={"value"}and type(attrs["value"])is int;v=attrs["value"]
    else:assert op=="compare.eq"and ty=="bool"and not attrs;v=vals[args[0]]==vals[args[1]]
    vals[dst]=v;operations.append({"line":line,"value":v})
   term=T.parse_terminator(li[-1]);assert term["kind"]=="branch"
   dest,args=term["edges"][0 if vals[term["condition"]]else 1];npa=hm[dest][0]
   incoming={r:vals[a]for (p,ty),(r,rt),a in zip(npa,roles(dest,npa),args)}
   walk.append({"block":target,"complete_lines":li,"operations":operations,"selected_target":dest,"forwarded_roles":incoming});target=dest
  assert target=={0:"done",1:"save_weight",2:"weight_needed"}[mode]
  assert incoming==({"s":"S","out":"O"}if mode==0 else{"s":"S","weight":"W","out":"O"})
  dispatch_proofs[str(mode)]=walk
 wrappers={};whole_inverse={};mode_proofs={}
 for name,mode in MODES.items():
  header,rows=parsed[name];old=maps[name];wrows=copy.deepcopy(rows[:5]);pa,record=old["record"]
  calls=["record_s","record_input","record_target"]
  lines=[record[0],"  nll_tail_wrapper_mode:u64 = const() "+json.dumps({"value":mode},separators=(",",":"))]
  if mode==0:lines.append('  nll_tail_wrapper_weight:u64 = const() {"value":0}');calls.append("nll_tail_wrapper_weight")
  else:calls.append("record_weight")
  calls+=["record_out","nll_tail_wrapper_mode"]
  lines.append("  nll_tail_wrapper_result:u64 = call("+",".join(calls)+") "+json.dumps({"function":NAME},separators=(",",":")))
  lines.append("  ret(nll_tail_wrapper_result)");wrows.append(("record",copy.deepcopy(pa),lines));wrows.append(("zero",copy.deepcopy(old["zero"][0]),list(old["zero"][1])))
  after=render(header,wrows);ah,ar=T.split_function(after);assert ah==header
  assert ar[:5]==rows[:5]and ar[-1]==rows[-1]
  assert all(NAME not in line for bn,pa,li in rows for line in li)
  proofs={}
  for bn in set(old)-set(PREFIX):
   opa,oli=old[bn];npa,nli=hm[bn]
   op,oe,ot=canonical(bn,opa,oli);np,ne,nt=canonical(bn,npa,nli)
   assert op==np,(name,bn,"full typed instruction alpha sequence")
   oldterm=make_term(bn,ot,oe);newterm=make_term(bn,nt,ne,old,mode)
   assert oldterm==newterm,(name,bn,oldterm,newterm)
   proofs[bn]={"whole_original_block":oli,"whole_helper_block":nli,"original_parameters":opa,"helper_parameters":npa,"complete_typed_instruction_sequence":op,"specialized_terminator":newterm,"all_opaque_order_and_results_preserved":True}
  original_tail="\n".join("\n".join(li)for bn,pa,li in rows[5:-1])+"\n";new_record="\n".join(lines)+"\n"
  assert texts[name].count(original_tail)==1 and texts[name].replace(original_tail,new_record,1)==after
  assert after.count(new_record)==1 and after.replace(new_record,original_tail,1)==texts[name]
  wrappers[name]=after;whole_inverse[name]={"whole_before":texts[name],"whole_after":after,"old_tail":original_tail,"new_record":new_record,"original_offset":texts[name].index(original_tail),"new_offset":after.index(new_record)}
  mode_proofs[name]={"mode":mode,"prefix_whole_blocks":list(PREFIX),"all_prefix_blocks_byte_identical":True,"wrapper_call_arguments":calls,"all_original_tail_blocks":proofs,"pure_mode_dispatch":dispatch_proofs[str(mode)],"arbitrary_opaque_results_and_nonzero_branch_values":True,"saved_writes_precede_original_failure_checks":True}
 proof={"schema":"heptatorch.nll_saved_tail.constant_mode.whole_effect.r46.v1","helper":NAME,"modes":MODES,"helper_whole":helper,"mode_proofs":mode_proofs,"whole_inverses":whole_inverse,"no_native_Torch_or_cold_execution":True,"no_machine_or_image_gain_claim":True}
 return wrappers,helper,proof
