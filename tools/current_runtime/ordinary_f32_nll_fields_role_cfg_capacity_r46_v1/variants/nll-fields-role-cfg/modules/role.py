import copy,hashlib,json,re
OWNER="nll_saved_failure_owner32_r46_v1"
HELPER="nll_saved_role_metadata32_r46_v1"
ANCHOR_SHA="a5a3b3a74b0477278a661e014d582a311832bc3abff005b53ee148f2113f9eea"
REGION=("role","typed_role","private_logsoftmax_role","metadata","guard")
def blocks(text):
 h,tail=text.split("\nblock ",1);tail="block "+tail;assert tail.endswith("end\n");out={}
 for part in re.split(r"(?=^block )",tail[:-4],flags=re.M):
  if not part:continue
  lines=part.splitlines();m=re.fullmatch(r"block (\w+)\(([^()]*)\)",lines[0]);assert m
  out[m[1]]={"params":[tuple(x.split(":"))for x in m[2].split(",")]if m[2]else[],"lines":lines,"text":part}
 return h,out
def replace_once(s,a,b):
 assert s.count(a)==1,(a[:80],s.count(a));return s.replace(a,b,1)
def transform(text,anchor):
 assert hashlib.sha256(anchor.encode()).hexdigest()==ANCHOR_SHA
 h,bb=blocks(text);ah,ab=blocks(anchor);assert h==ah
 for n in REGION:assert bb[n]["text"]==ab[n]["text"]
 role=bb["role"]["lines"];at=next(i for i,l in enumerate(role)if l.startswith("  nll_role_p:u64 = "))
 guard=bb["guard"]["lines"];assert guard[-3]=='  nv142:u64 = const() {"value":1}'and guard[-2]=="  nv143:u64 = int.add.wrap(gk,nv142)"
 parent="\n".join(role[:at])+"\n"
 parent+='  nll_role_checked:bool = call(ys,nv119,nv117) {"function":"'+HELPER+'"}\n'
 parent+=guard[-3]+"\n"+guard[-2].replace("(gk,","(yk,")+"\n"
 parent+="  branch nll_role_checked roles(ys,yi,yl,yr,ya,yb,yw,yd,nv143) invalid()\n"
 made=replace_once(text,bb["role"]["text"],parent)
 for n in REGION[1:]:made=replace_once(made,bb[n]["text"],"")
 start="block start(ys:mutbuf,nv119:u64,nv117:bool)\n"+"\n".join(role[at:-1])+"\n"
 start+="  branch nll_role_private_input private_logsoftmax_role(ys,nv119) typed_role(ys,nv119)\n"
 typed="block typed_role(ots:mutbuf,otn:u64)\n"+"\n".join(bb["typed_role"]["lines"][1:-1])+"\n  branch nv122 metadata(ots,otn) invalid_result()\n"
 private="block private_logsoftmax_role(nps:mutbuf,npn:u64)\n"+"\n".join(bb["private_logsoftmax_role"]["lines"][1:-1])+"\n  branch nll_private_ok metadata(nps,npn) invalid_result()\n"
 meta="block metadata(zs:mutbuf,zn:u64)\n"+"\n".join(bb["metadata"]["lines"][1:-1])+"\n  branch nv138 guard(zs,zn) invalid_result()\n"
 g="block guard(gs:mutbuf,gn:u64)\n"+"\n".join(guard[1:-3])+"\n  ret(nv141)\n"
 bad='block invalid_result()\n  rzero:u64 = const() {"value":0}\n  rone:u64 = const() {"value":1}\n  rfalse:bool = compare.eq(rzero,rone)\n  ret(rfalse)\n'
 new="fn "+HELPER+"(ys:mutbuf,nv119:u64,nv117:bool) -> (bool) effects(read,write,trap) entry(start)\n"+start+typed+private+meta+g+bad+"end\n"
 nh,nb=blocks(made);assert h==nh
 for n in bb:
  if n not in REGION:assert bb[n]["text"]==nb[n]["text"]
 restored=replace_once(made,nb["role"]["text"],"".join(bb[n]["text"]for n in REGION));assert restored==text
 delta={"whole_before":text,"whole_after":made,"old_region":{n:bb[n]["text"]for n in REGION},"new_owner_region":nb["role"]["text"],"new_helper":new,"full_inverse":True,"all_other_blocks_bytes_unchanged":True}
 return made,new,delta

def prove(before,after,new,model_class):
 model=model_class();helpers={HELPER:new};_,oldblocks=blocks(before);_,newblocks=blocks(after)
 def run(text,entry,args,allowed,events,conditions,trail):
  _,bb=blocks(text)
  def block(name,args,events,conditions,trail):
   assert len(trail)<100;trail=trail+[name];b=bb[name];assert len(args)==len(b["params"]);env={n:v for(n,t),v in zip(b["params"],args)}
   yield from instruction(b,1,env,events,conditions,trail)
  def instruction(b,i,env,events,conditions,trail):
   if i<len(b["lines"])-1:
    line=b["lines"][i];m=re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert m,line
    dst,ty,op,argv,at=m.groups();avs=[env[x]for x in argv.split(",")]if argv else[];attrs=json.loads(at)if at else{}
    if op=="call"and attrs.get("function")in helpers:
     assert set(attrs)=={"function"};callee=attrs["function"];ht=helpers[callee]
     for term,ce,cc,ct in run(ht,"start",avs,set(blocks(ht)[1]),events,conditions,trail):
      assert term[0]=="ret"and len(term[1])==1;ee=dict(env);assert dst not in ee;ee[dst]=term[1][0]
      yield from instruction(b,i+1,ee,ce,cc,ct)
     return
    ev=list(events)
    if op=="const":assert avs==[]and set(attrs)=={"value"};value=model.const(ty,attrs["value"])
    elif op=="call":
     assert set(attrs)=={"function"};callee=attrs["function"]
     assert callee in("getw","dptr","typed_autograd217_gradient_structure","nll_saved_private_logsoftmax_header32_r46_v1","nll_saved_metadata32_r46_v1")
     ev.append({"callee":callee,"result_type":ty,"args":avs});value=model.node(["opaque_result",len(ev)-1,callee,ty,avs])
    else:value=model.op(op,ty,avs,attrs)
    ee=dict(env);assert dst not in ee;ee[dst]=value
    yield from instruction(b,i+1,ee,ev,conditions,trail);return
   term=b["lines"][-1]
   if term.startswith("  ret("):
    yield ["ret",[env[x]for x in term[6:-1].split(",")]if term[6:-1]else[]],events,conditions,trail;return
   edges=[[m[1],[env[x]for x in m[2].split(",")]if m[2]else[]]for m in re.finditer(r"(\w+)\(([^()]*)\)",term)]
   if term.startswith("  branch "):
    assert len(edges)==2;cond=env[term.split()[1]]
    if cond in model.values:
     assert model.values[cond][0]=="bool";choices=[(edges[0]if model.values[cond][1]else edges[1],conditions)]
    else:choices=[(edges[0],conditions+[[cond,True]]),(edges[1],conditions+[[cond,False]])]
   else:assert term.startswith("  jump ")and len(edges)==1;choices=[(edges[0],conditions)]
   for edge,cond in choices:
    if edge[0]not in allowed:yield ["jump",edge],events,cond,trail
    else:yield from block(edge[0],edge[1],events,cond,trail)
  yield from block(entry,args,events,conditions,trail)
 assert oldblocks["role"]["params"]==newblocks["role"]["params"];params=oldblocks["role"]["params"];args=[model.node(["parameter",n,t])for n,t in params]
 old=list(run(before,"role",args,set(REGION),[],[],[]));newpaths=list(run(after,"role",args,{"role"},[],[],[]))
 def canonical(paths):return sorted([{"exit":t,"events":e,"conditions":c}for t,e,c,tr in paths],key=lambda x:json.dumps(x,sort_keys=True))
 assert canonical(old)==canonical(newpaths)and len(old)==len(newpaths)==8
 assert model.checked==[]
 return {"schema":"heptatorch.nll-role-subgraph.closed-effect-proof.r46.v1","whole_before":before,"whole_after":after,"whole_new_helper":new,"all8_complete_symbolic_paths_equal":canonical(old),"before_paths_with_block_trails":old,"after_paths_with_block_trails":newpaths,"symbolic_nodes":model.nodes,"all_input_parameters_and_all_opaque_call_results_symbolic":True,"all_opaque_calls_read_order_values_and_first_trap_preserved":True,"all_non_target_blocks_unchanged":True,"no_added_checked_operations":True,"new_helper_only_bounded_original_validation_subgraph":True}
