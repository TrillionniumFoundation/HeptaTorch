import re,json,hashlib
U64=(1<<64)-1
NAME="capacity_f32_elu_celu_gelu_forward_r46_v1"
WORD="capacity_f32_elu_celu_gelu_forward_word_r46_v1"
MODES={"native_parameterized_elu":66,"native_f32_celu":79,"native_f32_gelu":80}
SUFFIX=("start","failure","layout","convert","loop","element","complete","result","record_node")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(raw):
 text=raw.decode();head,body=text.split("\n",1)
 assert re.fullmatch(r"fn \w+\([^)]*\) -> \(u64\) effects\(read,write,trap\) entry\(\w+\)",head)
 pieces=re.findall(r"(?m)^block [\s\S]*?(?=^block |^end\n)",body)
 assert "".join(pieces)+"end\n"==body
 blocks={}
 for p in pieces:
  lines=p.splitlines(keepends=True);m=re.fullmatch(r"block (\w+)\(([^)]*)\)\n",lines[0]);assert m and m[1]not in blocks
  params=[tuple(a.split(":"))for a in m[2].split(",")]if m[2]else[]
  assert all(len(a)==2 and a[1]in("u64","mutbuf","bool")for a in params)
  blocks[m[1]]=dict(params=params,lines=lines[1:],whole=p)
 return head,blocks
def word_helper():
 return ("""fn """+WORD+"""(s:mutbuf,x:u64,count:u64,p:u64,strides:u64,alpha:u64,inverse:u64,index:u64,word:u64,kind:u64) -> (u64) effects(read,write,trap) entry(route)
block route(s:mutbuf,x:u64,count:u64,p:u64,strides:u64,alpha:u64,inverse:u64,index:u64,word:u64,kind:u64)
  gelu_code:u64 = const() {"value":80}
  gelu_selected:bool = compare.eq(kind,gelu_code)
  branch gelu_selected gelu(s,x,count,p,strides,alpha,index,word) bound(s,p,strides,alpha,inverse,index,word,kind)
block gelu(gs:mutbuf,gx:u64,gn:u64,gp:u64,gstr:u64,ga:u64,gi:u64,gw:u64)
  gp_phase:u64 = call(gs,gp,gi,gstr,gstr) {"function":"native_gelu_aten_phase"}
  gp_execution:u64 = call(gs,gx,gn,ga,gp_phase) {"function":"native_gelu_onednn_execution_phase"}
  gp_value:u64 = call(gw,ga,gp_execution) {"function":"native_gelu_forward_word"}
  ret(gp_value)
block bound(bs:mutbuf,bp:u64,bstr:u64,ba:u64,br:u64,bi:u64,bw:u64,bkind:u64)
  bp_phase:u64 = call(bs,bp,bi,bstr,bstr) {"function":"native_parameterized_leaky_phase"}
  celu_code:u64 = const() {"value":79}
  celu_selected:bool = compare.eq(bkind,celu_code)
  branch celu_selected celu(bw,ba,br,bp_phase) elu(bw,ba,bp_phase)
block celu(cw:u64,ca:u64,cr:u64,cp:u64)
  cp_value:u64 = call(cw,ca,cr,cp) {"function":"native_celu_forward_word"}
  ret(cp_value)
block elu(ew:u64,ea:u64,ep:u64)
  ep_value:u64 = call(ew,ew,ea,ep) {"function":"native_parameterized_elu_forward_word"}
  ret(ep_value)
end
""").encode()
def helper():
 blocks=[];envs={}
 def block(label,fields):
  tag=label.replace("cap_","")
  env={f:tag+"_"+f for f in fields};envs[label]=env
  ps=",".join(env[f]+(":mutbuf"if f=="s"else":u64")for f in fields)
  out=["block "+label+"("+ps+")\n"];blocks.append(out);return env,out,tag
 def call(e,o,t,n,fn,args):
  v=t+"_"+n;o.append("  "+v+":u64 = call("+",".join(args)+') {"function":"'+fn+'"}\n');return v
 def const(o,t,n,value):
  v=t+"_"+n;o.append('  '+v+':u64 = const() {"value":'+str(value)+"}\n");return v
 def op(o,t,n,kind,args,typ="u64"):
  v=t+"_"+n;o.append("  "+v+":"+typ+" = "+kind+"("+",".join(args)+")\n");return v
 def args(e,fields):return ",".join(e[f]for f in fields)
 def go(o,label,values):o.append("  jump "+label+"("+",".join(values)+")\n")
 base=["s","x","raw","y","req","count","p","kind"]
 state=["s","x","raw","y","req","count","p","strides","alpha","inverse","i","kind"]
 e,o,t=block("cap_start",["s","x","raw","kind"])
 p=call(e,o,t,"p","dptr",[e["s"],e["x"]]);rank=call(e,o,t,"rank","r43_local_getw_scan3920v1_16",[e["s"],p])
 off=const(o,t,"shape_offset",96);shape=op(o,t,"shape","int.add.wrap",[p,off])
 off=const(o,t,"grad_offset",32);address=op(o,t,"grad_address","int.add.wrap",[p,off]);req=call(e,o,t,"requires","r43_local_getw_scan3920v1_16",[e["s"],address])
 off=const(o,t,"count_offset",8);address=op(o,t,"count_address","int.add.wrap",[p,off]);count=call(e,o,t,"count","r43_local_getw_scan3920v1_16",[e["s"],address])
 y=call(e,o,t,"y","tnew",[e["s"],rank,shape,req]);zero=const(o,t,"zero",0);failed=op(o,t,"failed","compare.eq",[y,zero],"bool")
 o.append("  branch "+failed+" cap_failure() cap_layout("+",".join([e["s"],e["x"],e["raw"],y,req,count,p,e["kind"]])+")\n")
 e,o,t=block("cap_failure",[]);zero=const(o,t,"zero",0);o.append("  ret("+zero+")\n")
 e,o,t=block("cap_layout",base)
 ready=call(e,o,t,"ready","integer_pointwise_layout",[e["s"],e["y"],e["x"],e["x"]]);zero=const(o,t,"zero",0);failed=op(o,t,"failed","compare.eq",[ready,zero],"bool")
 o.append("  branch "+failed+" cap_failure() cap_convert("+args(e,base)+")\n")
 e,o,t=block("cap_convert",base);code=const(o,t,"gelu_code",80);selected=op(o,t,"is_gelu","compare.eq",[e["kind"],code],"bool")
 o.append("  branch "+selected+" cap_gelu_convert("+args(e,base)+") cap_bound_convert("+args(e,base)+")\n")
 e,o,t=block("cap_gelu_convert",base);zero=const(o,t,"zero",0);alpha=op(o,t,"alpha","bit.or",[e["raw"],zero]);go(o,"cap_convert_done",[e[f]for f in base]+[alpha,zero])
 e,o,t=block("cap_bound_convert",base);alpha=call(e,o,t,"alpha","native_hardtanh_bound_convert",[e["s"],e["raw"]]);code=const(o,t,"celu_code",79);selected=op(o,t,"is_celu","compare.eq",[e["kind"],code],"bool")
 o.append("  branch "+selected+" cap_celu_inverse("+args(e,base)+","+alpha+") cap_elu_inverse("+args(e,base)+","+alpha+")\n")
 e,o,t=block("cap_celu_inverse",base+["alpha"]);inv=call(e,o,t,"inverse","native_celu_forward_inverse",[e["s"],e["raw"]]);go(o,"cap_convert_done",[e[f]for f in base]+[e["alpha"],inv])
 e,o,t=block("cap_elu_inverse",base+["alpha"]);zero=const(o,t,"inverse",0);go(o,"cap_convert_done",[e[f]for f in base]+[e["alpha"],zero])
 e,o,t=block("cap_convert_done",base+["alpha","inverse"])
 zero=const(o,t,"zero",0);error=call(e,o,t,"error","r43_local_getw_scan3920v1_16",[e["s"],zero]);failed=op(o,t,"failed","compare.ne",[error,zero],"bool")
 off=const(o,t,"stride_offset",128);strides=op(o,t,"strides","int.add.wrap",[e["p"],off])
 loopvals=[e[f]for f in ["s","x","raw","y","req","count","p"]]+[strides,e["alpha"],e["inverse"],zero,e["kind"]]
 o.append("  branch "+failed+" cap_failure() cap_loop("+",".join(loopvals)+")\n")
 e,o,t=block("cap_loop",state);more=op(o,t,"more","compare.lt",[e["i"],e["count"]],"bool")
 complete=["s","x","raw","y","req","kind"]
 o.append("  branch "+more+" cap_element("+args(e,state)+") cap_complete("+args(e,complete)+")\n")
 e,o,t=block("cap_element",state);word=call(e,o,t,"word","tget",[e["s"],e["x"],e["i"]])
 value=call(e,o,t,"value",WORD,[e[f]for f in ["s","x","count","p","strides","alpha","inverse","i"]]+[word,e["kind"]])
 address=call(e,o,t,"address","taddr",[e["s"],e["y"],e["i"]]);call(e,o,t,"stored","put4",[e["s"],address,value]);one=const(o,t,"one",1);nxt=op(o,t,"next","int.add.wrap",[e["i"],one]);go(o,"cap_loop",[nxt if f=="i"else e[f]for f in state])
 e,o,t=block("cap_complete",complete);zero=const(o,t,"zero",0);nograd=op(o,t,"no_grad","compare.eq",[e["req"],zero],"bool")
 o.append("  branch "+nograd+" cap_result("+e["y"]+") cap_record_node("+",".join([e["s"],e["x"],e["raw"],e["y"],zero,e["kind"]])+")\n")
 e,o,t=block("cap_result",["y"]);o.append("  ret("+e["y"]+")\n")
 e,o,t=block("cap_record_node",["s","x","raw","y","zero","kind"]);p=call(e,o,t,"descriptor","dptr",[e["s"],e["y"]]);off=const(o,t,"slope_offset",176);address=op(o,t,"address","int.add.wrap",[p,off]);call(e,o,t,"saved","putw",[e["s"],address,e["raw"]]);r=call(e,o,t,"recorded","record",[e["s"],e["y"],e["kind"],e["x"],e["zero"]]);o.append("  ret("+r+")\n")
 header="fn "+NAME+"(start_s:mutbuf,start_x:u64,start_raw:u64,start_kind:u64) -> (u64) effects(read,write,trap) entry(cap_start)\n"
 return (header+"".join("".join(b)for b in blocks)+"end\n").encode()
def evalop(op,args):
 if all(isinstance(x,(int,bool))for x in args):
  if op=="int.add.wrap":return (args[0]+args[1])&U64
  if op=="int.mul.wrap":return (args[0]*args[1])&U64
  if op=="bit.or":return args[0]|args[1]
  if op=="compare.eq":return args[0]==args[1]
  if op=="compare.ne":return args[0]!=args[1]
  if op=="compare.lt":return args[0]<args[1]
 assert op in("int.add.wrap","int.mul.wrap","bit.or","compare.eq","compare.ne","compare.lt"),op
 return (op,tuple(args))
def forward_transform(originals):
 assert set(originals)==set(MODES)
 H=helper();hh,hb=parse(H);W=word_helper();wh,wb=parse(W);before={};after={};audit=[];coverage=set();seen_ops=set()
 hmap={"cap_start":"start","cap_failure":"failure","cap_layout":"layout","cap_convert":"convert","cap_loop":"loop","cap_element":"element","cap_complete":"complete","cap_result":"result","cap_record_node":"record_node"}
 def input_h(block,mode,v):
  if block in("start","layout","convert","complete","record_node"):return v+[mode]
  if block in("loop","element"):
   return v+[mode]if mode==79 else v[:9]+[0,v[9],mode]
  return v
 def output_h(block,mode,v):
  if block in("start","layout","convert","complete","record_node"):
   assert v[-1]==mode;return v[:-1]
  if block in("loop","element"):
   assert v[-1]==mode
   if mode==79:return v[:-1]
   assert v[9]==0;return v[:9]+[v[10]]
  return v
 def run_word(vals,trace):
  at="route";env=dict(zip([a for a,t in wb[at]["params"]],vals));assert len(env)==len(vals)
  while True:
   coverage.add("word:"+at)
   for lineid,l in enumerate(wb[at]["lines"]):
    seen_ops.add(("word:"+at,lineid))
    m=re.fullmatch(r'  (\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?\n',l)
    if m:
     name,typ,op,argtext,attr=m.groups();args=[env[x]for x in argtext.split(",")]if argtext else[];meta=json.loads(attr)if attr else None
     if op=="const":assert typ=="u64"and not args and set(meta)=={"value"}and 0<=meta["value"]<=U64;value=meta["value"]
     elif op=="call":
      assert typ=="u64"and set(meta)=={"function"}and meta["function"]not in(NAME,WORD)
      trace.append((meta["function"],tuple(args)));value=("opaque_call_result",len(trace)-1)
     else:assert meta is None;value=evalop(op,args)
     assert name not in env;env[name]=value;continue
    m=re.fullmatch(r"  ret\((\w+)\)\n",l)
    if m:assert lineid==len(wb[at]["lines"])-1;return env[m[1]]
    m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)\n",l);assert m and lineid==len(wb[at]["lines"])-1,l
    condition=env[m[1]];assert isinstance(condition,bool)
    dest,values=(m[2],m[3])if condition else(m[4],m[5]);new_vals=[env[x]for x in values.split(",")]if values else[]
    at=dest;env=dict(zip([a for a,t in wb[at]["params"]],new_vals));assert len(env)==len(new_vals);break
 def run(blocks,at,vals,mode,is_helper):
  env=dict(zip([a for a,t in blocks[at]["params"]],vals));assert len(env)==len(vals)
  trace=[];path=[];consumed=[]
  while True:
   path.append(at)
   if is_helper:coverage.add(at)
   for lineid,l in enumerate(blocks[at]["lines"]):
    consumed.append((at,lineid))
    if is_helper:seen_ops.add((at,lineid))
    m=re.fullmatch(r'  (\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?\n',l)
    if m:
     name,typ,op,argtext,attr=m.groups();args=[env[x]for x in argtext.split(",")]if argtext else[];meta=json.loads(attr)if attr else None
     if op=="const":assert typ=="u64"and not args and set(meta)=={"value"}and 0<=meta["value"]<=U64;value=meta["value"]
     elif op=="call":
      assert typ=="u64"and set(meta)=={"function"}
      if is_helper and meta["function"]==WORD:value=run_word(args,trace)
      else:trace.append((meta["function"],tuple(args)));value=("opaque_call_result",len(trace)-1)
     else:
      assert meta is None;value=evalop(op,args)
     assert name not in env;env[name]=value;continue
    m=re.fullmatch(r"  ret\(([^)]*)\)\n",l)
    if m:
     assert lineid==len(blocks[at]["lines"])-1
     return dict(calls=trace,terminal=("ret",tuple(env[x]for x in m[1].split(","))),path=path,consumed=consumed)
    m=re.fullmatch(r"  jump (\w+)\(([^)]*)\)\n",l)
    if m:targets=[(m[1],[env[x]for x in m[2].split(",")]if m[2]else[])];condition=None
    else:
     m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)\n",l);assert m,l
     condition=env[m[1]];targets=[(m[2],[env[x]for x in m[3].split(",")]if m[3]else[]),(m[4],[env[x]for x in m[5].split(",")]if m[5]else[])]
    assert lineid==len(blocks[at]["lines"])-1
    if isinstance(condition,bool):targets=[targets[0]if condition else targets[1]];condition=None
    if not is_helper:
     terminal=("jump",targets[0][0],tuple(targets[0][1]))if condition is None else("branch",condition,targets[0][0],tuple(targets[0][1]),targets[1][0],tuple(targets[1][1]))
     return dict(calls=trace,terminal=terminal,path=path,consumed=consumed)
    if all(t in hmap for t,args in targets):
     targets=[(hmap[t],output_h(hmap[t],mode,args))for t,args in targets]
     terminal=("jump",targets[0][0],tuple(targets[0][1]))if condition is None else("branch",condition,targets[0][0],tuple(targets[0][1]),targets[1][0],tuple(targets[1][1]))
     return dict(calls=trace,terminal=terminal,path=path,consumed=consumed)
    assert condition is None and len(targets)==1 and targets[0][0]not in hmap,(at,condition,targets)
    at,vals=targets[0];env=dict(zip([a for a,t in blocks[at]["params"]],vals));assert len(env)==len(vals);break
 for n,mode in MODES.items():
  old=originals[n];head,bb=parse(old);assert all(x in bb for x in SUFFIX)
  prefix=old[:old.index(b"block start(")];assert set(bb)==set(SUFFIX)|{m[1].decode()for m in re.finditer(rb"(?m)^block (\w+)\(",prefix)}
  params=bb["start"]["params"];assert params==[("s","mutbuf"),("x","u64"),("slope_raw","u64")]
  delegated='block start(s:mutbuf,x:u64,slope_raw:u64)\n  capacity_selector:u64 = const() {"value":'+str(mode)+'}\n  capacity_value:u64 = call(s,x,slope_raw,capacity_selector) {"function":"'+NAME+'"}\n  ret(capacity_value)\n'
  new=prefix+delegated.encode()+bb["failure"]["whole"].encode()+b"end\n";nh,nb=parse(new);assert nh==head and new[:len(prefix)]==prefix and nb["failure"]["whole"]==bb["failure"]["whole"]
  assert set(nb)=={m[1].decode()for m in re.finditer(rb"(?m)^block (\w+)\(",prefix)}|{"start","failure"}
  comparisons=[]
  for block in SUFFIX:
   vals=[("block_input",i,t)for i,(a,t)in enumerate(bb[block]["params"])]
   a=run(bb,block,vals,mode,False);hat=next(k for k,v in hmap.items()if v==block);z=run(hb,hat,input_h(block,mode,vals),mode,True)
   assert a["calls"]==z["calls"]and a["terminal"]==z["terminal"],(n,block,a,z)
   comparisons.append(dict(block=block,complete_original_block=bb[block]["whole"],original_trace=a,helper_trace=z,all_calls_arguments_order_equal=True,all_branch_returns_and_continuation_bindings_equal=True))
  before[n]=old;after[n]=new
  audit.append(dict(name=n,mode=mode,before=pin(old),after=pin(new),whole_prefix=prefix.decode(),unchanged_early_guards_refresh_and_errors=True,complete_old_suffix_blocks=comparisons,complete_wrapper=delegated,helper_call_constant_selector=True,whole_original_reconstruction=pin(prefix+"".join(bb[x]["whole"]for x in bb if x in SUFFIX).encode()+b"end\n")))
  assert prefix+"".join(bb[x]["whole"]for x in bb if x in SUFFIX).encode()+b"end\n"==old
 assert coverage==set(hb)|{"word:"+b for b in wb}
 assert seen_ops=={(b,i)for b in hb for i in range(len(hb[b]["lines"]))}|{("word:"+b,i)for b in wb for i in range(len(wb[b]["lines"]))}
 assert max(len(x["params"])for x in hb.values())==12 and max(len(x["params"])for x in wb.values())==10
 proof=dict(status="PASS_THREE_COMPLETE_F32_FORWARD_SUFFIX_BISIMULATIONS_AND_WHOLE_RECONSTRUCTION",functions=audit,new_helper=pin(H),new_word_helper=pin(W),complete_new_word_helper=W.decode(),word_helper_fully_symbolically_inlined=True,all3_modes_exact=True,all_helper_blocks_covered=sorted(coverage),all_helper_instructions_consumed=len(seen_ops),opaque_call_results_arbitrary=True,all_actual_read_write_FP_trap_calls_and_order_preserved=True,all_non_target_prefix_bytes_unchanged=True,max_block_parameters=12,new_helper_parameters=4,word_helper_parameters=10,no_F64_tensor_or_highrank_route_changed=True,no_FP_or_native_or_Torch_executed=True,behavior_qualified=False)
 return after,{NAME:H,WORD:W},proof
