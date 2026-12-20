"""Read-only conditional source-order check. No native or Torch execution."""
import argparse,collections,copy,hashlib,json,re,struct
from pathlib import Path
MASK=(1<<64)-1
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def sha(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def split_args(s):return [] if not s else s.split(",")
class Function:
 def __init__(self,body):
  self.body=body
  m=re.match(r"fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n",body);assert m,"header"
  self.name,self.entry=m.groups();self.blocks={}
  matches=list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n",body,re.M))
  for i,m in enumerate(matches):
   name,parameters=m.groups();assert name not in self.blocks
   end=matches[i+1].start() if i+1<len(matches) else body.rindex("\nend\n")
   lines=body[m.end():end].strip().splitlines();assert lines
   self.blocks[name]=dict(parameters=[p.split(":")[0] for p in split_args(parameters)],lines=[x.strip() for x in lines])
  assert self.entry in self.blocks
 def calls(self):
  return [(b,i,json.loads(m.group(1))["function"]) for b,v in self.blocks.items() for i,line in enumerate(v["lines"]) if (m:=re.search(r" = call\([^)]*\) (\{.*\})$",line))]
 def edges(self):
  result={}
  for b,v in self.blocks.items():
   line=v["lines"][-1]
   if m:=re.fullmatch(r"branch \w+ (\w+)\([^)]*\) (\w+)\([^)]*\)",line):result[b]=list(m.groups())
   elif m:=re.fullmatch(r"jump (\w+)\([^)]*\)",line):result[b]=[m.group(1)]
   else:assert line.startswith("ret("),line;result[b]=[]
   assert all(x in self.blocks for x in result[b])
  return result
 def dominators(self):
  edges=self.edges();seen={self.entry};todo=[self.entry]
  while todo:
   for x in edges[todo.pop()]:
    if x not in seen:seen.add(x);todo.append(x)
  dom={n:({n} if n==self.entry else set(seen)) for n in seen};changed=True
  while changed:
   changed=False
   for n in sorted(seen-{self.entry}):
    parents=[p for p in seen if n in edges[p]]
    value={n}|set.intersection(*(dom[p] for p in parents))
    if value!=dom[n]:dom[n]=value;changed=True
  return {n:sorted(v) for n,v in sorted(dom.items())}
class ReachedForbidden(Exception):pass
class VM:
 """Exact scalar operations; every external helper premise is explicit."""
 def __init__(self,functions,execute,mem=None,request=None,output=None,lengths=None,premises=None):
  self.functions=functions;self.execute=set(execute);self.mem=dict(mem or {});self.request=dict(request or {});self.output=dict(output or {});self.lengths=lengths or {}
  self.premises=dict(premises or {});self.events=[];self.writes=[];self.steps=0
 def call(self,name,args):
  self.events.append(dict(event="call",function=name,args=args))
  if name in self.execute:return self.run(name,args)
  if name in ("f64ad_seed","f64binaryad_retain","f64ad_accumulate","f64mixed3128_linear_step","f64savedfix_accumulate_body"):raise ReachedForbidden(name)
  if name=="dptr":return 100000+672*args[1]
  if name in ("getw","so_uget"):
   space=self.output if args[0]=="output" else self.mem
   assert args[1] in space,("missing-word",name,args);return space[args[1]]
  if name=="getr":
   assert args[0]=="request" and args[1] in self.request,("missing-request-word",args);return self.request[args[1]]
  if name=="putw":
   space=self.output if args[0]=="output" else self.mem;space[args[1]]=args[2];self.writes.append(dict(space=args[0],offset=args[1],value=args[2]));return args[2]
  if name in self.premises:
   value=self.premises[name];self.events.append(dict(event="external-premise",function=name,args=args,result=value));return value
  raise AssertionError(("unmodelled-call",name,args))
 def run(self,name,args):
  fn=self.functions[name];block=fn.entry
  while True:
   self.steps+=1;assert self.steps<=20000,"source-step-bound"
   b=fn.blocks[block];assert len(args)==len(b["parameters"]),(name,block,args,b["parameters"])
   env=dict(zip(b["parameters"],args));self.events.append(dict(event="block",function=name,block=block,args=args))
   for line in b["lines"]:
    if m:=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line):
     cond,yes,ya,no,na=m.groups();assert type(env[cond]) is bool
     target,vals=(yes,ya) if env[cond] else (no,na);args=[env[x] for x in split_args(vals)];self.events.append(dict(event="branch",function=name,block=block,condition=env[cond],target=target));block=target;break
    if m:=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line):block,vals=m.groups();args=[env[x] for x in split_args(vals)];break
    if m:=re.fullmatch(r"ret\(([^)]*)\)",line):
     vals=[env[x] for x in split_args(m.group(1))];assert len(vals)==1;self.events.append(dict(event="return",function=name,block=block,value=vals[0]));return vals[0]
    m=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line);assert m,("instruction",name,block,line)
    var,typ,op,vals,metadata=m.groups();a=[env[x] for x in split_args(vals)];md=json.loads(metadata) if metadata else {}
    if op=="const":value=md["value"]
    elif op=="call":value=self.call(md["function"],a)
    elif op=="buffer.len":value=self.lengths[a[0]]
    elif op=="int.cast":assert md["mode"]=="wrap";value=a[0]&((1<<32)-1 if typ=="u32" else MASK)
    elif op in ("int.add.wrap","int.sub.wrap","int.mul.wrap"):value={"int.add.wrap":lambda:a[0]+a[1],"int.sub.wrap":lambda:a[0]-a[1],"int.mul.wrap":lambda:a[0]*a[1]}[op]()&MASK
    elif op.startswith("compare."):value={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1]}[op.split(".")[1]]()
    elif op in ("bool.and","bool.or"):assert all(type(x) is bool for x in a);value=(a[0] and a[1]) if op=="bool.and" else (a[0] or a[1])
    elif op in ("bit.or","bit.and"):value=(a[0]|a[1]) if op=="bit.or" else (a[0]&a[1])
    elif op=="select":assert type(a[0]) is bool;value=a[1] if a[0] else a[2]
    else:raise AssertionError(("unmodelled-instruction",op))
    env[var]=value
   else:raise AssertionError(("missing-terminator",name,block))
def pin(c,n):return dict(name=n,bytes=c[n]["bytes"],sha256=c[n]["sha256"],captured_relative=c[n]["captured_relative"])
def functions(c):return {n:Function(x["body"]) for n,x in c.items()}
def backend_case(f,kind,retain):
 p=100000+672*2;mem={0:0,p:1,p+8:2,p+32:1,p+40:kind,p+48:1,p+280:0,p+296:77,p+328:0,120024:88,120032:41,130016:42}
 assumptions={"f64ad_node_valid":1,"valid":1,"gradient_shape_matches":1,"so_saved_live":120000,"so_version_live":130000}
 vm=VM(f,["f64clonejoin_previous_backward","f64ad_chain_check","graph_saved_check","so_saved_check","terror"],mem=mem,premises=assumptions)
 answer=vm.run("f64clonejoin_previous_backward",["state",2,3,retain])
 assert answer==0 and vm.mem[0]==6,("error-return",answer,vm.mem[0])
 assert vm.writes==[dict(space="state",offset=0,value=6)],("writes",vm.writes)
 calls=[e["function"] for e in vm.events if e["event"]=="call"]
 assert "f64ad_seed" not in calls and "f64binaryad_retain" not in calls and "f64ad_accumulate" not in calls and calls.count("so_saved_check")==1
 return dict(kind=kind,retain_graph=retain,logical_witness_not_physical_memory=True,external_premises=assumptions,root_descriptor=dict(rank=1,count=2,requires_grad=1,kind=kind,parent=1,input_saved=0,output_saved=77,saved_released=0),version_witness=dict(saved=41,current=42),return_value=answer,state_error=vm.mem[0],writes_within_executed_bodies=vm.writes,steps=vm.steps,events=vm.events)
def ordering(f):
 b=f["f64clonejoin_previous_backward"];calls=b.calls();dom=b.dominators()
 seeds=[(x,i) for x,i,n in calls if n=="f64ad_seed"];retains=[(x,i) for x,i,n in calls if n=="f64binaryad_retain"];checks=[(x,i) for x,i,n in calls if n=="f64ad_chain_check"]
 assert seeds==[("allocate",0)] and retains==[("retained_accumulate",0)] and checks==[("preflight",0)],("call-order",seeds,retains,checks)
 assert b.blocks["preflight"]["lines"][-1]=="branch v26 allocate(preflight_s,preflight_node,preflight_seed,preflight_retain) zero()","failure-edge"
 assert b.blocks["zero"]["lines"]==['v65:u64 = const() {"value":0}',"ret(v65)"]
 assert "preflight" in dom["allocate"] and "preflight" in dom["retained_accumulate"]
 return dict(preflight_dominates_seed_and_retention=True,failed_preflight_target="zero",zero_has_no_calls=True,seed_calls=seeds,retention_calls=retains,chain_calls=checks,whole_backend_dominators=dom)
def alternate(f):
 vm=VM(f,["f64partial2850_unary"],premises={"f64partial2850_retain":1,"f64partial2850_check":0})
 result=vm.run("f64partial2850_unary",["state",2,3,1]);calls=[x["function"] for x in vm.events if x["event"]=="call"]
 assert calls==["f64partial2850_retain","f64partial2850_check"] and result==0,calls
 return dict(status="PASS_DIFFERENT_PATH_ORDER",ordinary57_path=False,calls=calls,events=vm.events)
def marker_case(f,opcode,request=None):
 request=dict(request or {0:3688527548797375560,8:1,16:96,24:0,32:opcode,40:4311744515,48:4311744514,56:1,64:0,72:1,80:1,88:0})
 output={0:3688536413609874504,8:3,16:1,24:0,32:142,40:6,48:6072914162617762865,56:0}
 vm=VM(f,["native_targeted_grad_commit_error","native_targeted_grad_error_single_request"],request=request,output=output,lengths={"request":96,"output":64})
 answer=vm.run("native_targeted_grad_commit_error",["request","output",64]);expected=6 if opcode==142 else 0
 assert answer==expected,("marker-opcode",opcode,answer,expected)
 return dict(request_opcode=opcode,return_value=answer,events=vm.events)
def owner_boundary(text,check_pin=True):
 if check_pin:assert sha(text)=="7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"
 assert 'semantic_status:u64 = call(s8,o8,semantic_size) {"function":"native_targeted_grad_commit_error"}' in text
 assert 'branch semantic_selected semantic_header(' in text
 assert 'branch semantic_clean semantic_commit(so,sold,snext,se,rw_semantic) failed(' in text
 assert 'semantic_error_size:u64 = call(co,ce) {"function":"reply_error"}' in text
 assert '  _ = owner.drop(cold)\n  ret(cnext,semantic_error_result)' in text
 assert '  _ = owner.drop(trialf)\n  sizef:u64 = call(of,statusf) {"function":"reply_error"}\n  resultf:u32 = int.cast(sizef) {"mode":"wrap"}\n  ret(originalf,resultf)' in text
 return dict(marker_checked_before_ordinary_status=True,marked_commit_requires_state_header_zero=True,ordinary_failure_drops_trial_and_returns_original=True,ordinary57_is_not_selected_by_current_142_predicate=True,internal_marker_replaced_by_reply_error_before_external_return=True)
def route(c):
 names=["dtype_original_object_command","backward_command","scanad3845_previous_backward_command","ranknf64suffix_previous_backward_command","ranknmmad3128_previous_backward_command","view_previous_backward_command","backward_execute","halfmmad2962_previous_backward_execute","unifiedhalf2876_previous_backward_execute","f64ad_backward","f64binaryad_previous_f64ad_backward","f64clonejoin_previous_backward","f64ad_chain_check","graph_saved_check","so_saved_check"]
 for a,b in zip(names,names[1:]):assert b in re.findall(r'"function":"([^"]+)"',c[a]["body"]),(a,b)
 q=collections.deque([["command"]]);seen=set();front=None
 while q:
  p=q.popleft();n=p[-1]
  if n=="dtype_original_object_command":front=p;break
  if n in seen:continue
  seen.add(n)
  if n in c:
   for x in re.findall(r'"function":"([^"]+)"',c[n]["body"]):
    if x in c and x not in seen:q.append(p+[x])
 assert front
 selectors=[
  ("scanad3845_selected","Own kind 5 or 11 differs from both SCAN tags 63320 and 63321."),
  ("ranknf64suffix_local","Local suffix accepts only kind 14/15 and rank >4; rank1 kind5/11 is not selected."),
  ("ranknf64prefix_leaf","The rank >4 condition excludes the rank1 parent."),
  ("ranknmmad3128_selected","Kind25 and a high-rank parent are required, excluding kinds5/11."),
  ("halfclone2806_selected","Dtype5/6 only, excluding F64 dtype4."),
  ("f64binaryad_node_valid","Requires binary kind1..4, excluding kinds5/11."),
  ("f64clonejoin_link_valid","Requires clone kind17, excluding kinds5/11."),
  ("to_view_refresh","D664=0 takes immediate normal return1. Other paths are not marked read-only."),
  ("f64ad_saved_valid","Checks live identities/extent and a live version row, not equality of saved/current counters.")
 ]
 return dict(core_route=[pin(c,n) for n in names],frontend_callgraph_only=[pin(c,n) for n in front],frontend_full_protocol_qualified=False,selectors=[dict(**pin(c,n),reason=reason) for n,reason in selectors])
def replace_once(text,old,new):
 assert text.count(old)==1,(old,text.count(old));return text.replace(old,new)
def check_ieee_and_parser(root,f):
 import base64,importlib.util,sys
 evidence=root/"evidence";actual=json.loads((evidence/"actual-failure-frames.json").read_bytes())
 for x in actual["extracted_inputs"]:
  b=(evidence/x["destination"]).read_bytes()
  if x["encoding"]=="base64":b=base64.b64decode(b[:-1],validate=True)
  assert len(b)==x["bytes"] and sha(b)==x["sha256"]
 total=0;markers=[]
 for row in actual["cases"]:
  case=evidence/row["case"];index=[json.loads(x) for x in (case/"frames.jsonl").read_bytes().splitlines()]
  req=base64.b64decode((case/"requests.frames.b64").read_bytes());resp=base64.b64decode((case/"responses.frames.b64").read_bytes())
  rq=rs=0;matched=[]
  for fr in index:
   a=req[rq:rq+fr["request"]["bytes"]];b=resp[rs:rs+fr["response"]["bytes"]]
   assert len(a)==fr["request"]["bytes"] and sha(a)==fr["request"]["sha256"]
   assert len(b)==fr["response"]["bytes"] and sha(b)==fr["response"]["sha256"]
   if fr["frame"]==row["frame"]:
    assert a.hex()==row["request_hex"] and b.hex()==row["response_hex"] and rq==row["request_offset"] and rs==row["response_offset"]
    assert len(a)==112 and a[:8]==b"HTOWNR01" and struct.unpack_from("<Q",a,8)[0]==96
    words=struct.unpack("<12Q",a[16:]);assert words[0]==3688527548797375560 and words[1:4]==(1,96,0) and words[4]==57 and words[8:]==(0,0,0,0)
    markers.append(marker_case(f,57,{i*8:w for i,w in enumerate(words)}));matched.append(fr["frame"])
   rq+=len(a);rs+=len(b)
  assert rq==len(req) and rs==len(resp) and matched==[49];total+=len(index)
 assert total==140
 name="unary_error_prefix_frozen_native";spec=importlib.util.spec_from_file_location(name,evidence/"frozen_native.py")
 module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
 vm=VM(f,["reply_error"],output={0:3688536413609874504,8:3,16:1,24:0,32:142,40:6,48:6072914162617762865,56:0})
 returned=vm.run("reply_error",["output",6]);assert returned==32
 reply=b"".join(struct.pack("<Q",vm.output[i]) for i in range(0,returned,8));assert reply==bytes.fromhex(actual["cases"][0]["response_hex"])[16:]
 try:module._parse_response(reply)
 except module.NativeError as e:assert e.status==6;observed=dict(exception="NativeError",status=e.status)
 else:raise AssertionError("normalized error was accepted")
 marker=struct.pack("<8Q",3688536413609874504,3,1,0,142,6,6072914162617762865,0)
 try:module._parse_response(marker)
 except module.ProtocolError:marker_rejected=True
 else:raise AssertionError("internal marker reached public parser")
 return dict(whole_stream_frames=total,real_failed_frames=2,actual57_existing_marker_checks=markers,reply_error_function_return_bytes=returned,normalized_reply_hex=reply.hex(),observed_python_exception=observed,unconverted_marker_rejected=marker_rejected,parser_sha256=sha((evidence/"frozen_native.py").read_bytes()),native_executed=False,python_native_process_started=False)
def run(root,recovered,out):
 out.mkdir(parents=True,exist_ok=False);c=json.loads((recovered/"catalog.json").read_bytes());f=functions(c);owners=(recovered/"capture-v1/owners.hepta").read_text()
 order=ordering(f);cases=[backend_case(f,k,r) for k in [5,11] for r in [0,1]];alt=alternate(f);markers=[marker_case(f,o) for o in [57,142]];boundary=owner_boundary(owners);ieee=check_ieee_and_parser(root,f);mutations=[]
 def control(name,target,old,new,checker):
  changed=replace_once(c[target]["body"],old,new);cc=copy.deepcopy(c);cc[target]["body"]=changed
  try:checker(functions(cc))
  except Exception as e:mutations.append(dict(name=name,target=target,original_sha256=c[target]["sha256"],changed_sha256=sha(changed),old=old,new=new,rejected=True,reason=type(e).__name__+": "+str(e)));return
  raise AssertionError(("mutation-not-rejected",name))
 control("preflight_failure_enters_allocation","f64clonejoin_previous_backward","branch v26 allocate(preflight_s,preflight_node,preflight_seed,preflight_retain) zero()","branch v26 zero() allocate(preflight_s,preflight_node,preflight_seed,preflight_retain)",lambda x:backend_case(x,5,1))
 control("early_seed_before_preflight","f64clonejoin_previous_backward",'  v24:u64 = call(preflight_s,preflight_node) {"function":"f64ad_chain_check"}','  forbidden_seed:u64 = call(preflight_s,preflight_node,preflight_seed) {"function":"f64ad_seed"}\n  v24:u64 = call(preflight_s,preflight_node) {"function":"f64ad_chain_check"}',lambda x:backend_case(x,5,1))
 control("early_retained_accumulation","f64clonejoin_previous_backward",'  v24:u64 = call(preflight_s,preflight_node) {"function":"f64ad_chain_check"}','  forbidden_retain:u64 = call(preflight_s,preflight_node,preflight_seed) {"function":"f64binaryad_retain"}\n  v24:u64 = call(preflight_s,preflight_node) {"function":"f64ad_chain_check"}',lambda x:backend_case(x,11,1))
 control("wrong_saved_side","f64ad_chain_check",'v23:u64 = const() {"value":296}','v23:u64 = const() {"value":280}',lambda x:backend_case(x,11,1))
 control("wrong_version_error_status","graph_saved_check",'v18:u64 = const() {"value":6}','v18:u64 = const() {"value":9}',lambda x:backend_case(x,5,1))
 control("retention_order_reversed_in_other_partial_path","f64partial2850_unary",'"function":"f64partial2850_retain"','"function":"f64partial2850_check"',alternate)
 control("broadening_existing142_request_to57","native_targeted_grad_error_single_request",'v26:u64 = const() {"value":142}','v26:u64 = const() {"value":57}',lambda x:marker_case(x,57))
 altered=replace_once(owners,"  _ = owner.drop(trialf)\n  sizef:u64","  _ = owner.drop(originalf)\n  sizef:u64")
 try:owner_boundary(altered,False)
 except AssertionError:mutations.append(dict(name="discard_original_on_ordinary_error",target="owners.step_impl",original_sha256=sha(owners),changed_sha256=sha(altered),rejected=True,reason="ordinary failure ownership frame changed"))
 else:raise AssertionError("owner mutation not rejected")
 report=dict(schema="heptatorch.peer.unary-error-prefix.conditional-source-trace.v1",status="PASS_CONDITIONAL_SOURCE_ORDER_AND_REFUSAL_CHECK",
  semantic_parity_status="FAIL_TORCH_FAILURE_PREFIX_PARITY_6_OF_8",
  correction="For these ordinary opcode57 own F64 ReLU/sqrt failures, Saved version preflight returns before seed creation or output retained accumulation. Rollback also occurs but is not the explanation for a seed already stored in the trial.",
  source_sha256="049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1",native_sha256="ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3",build_sha256="63852cbc4e2244ec49f1718f118be0dd7845d4c8b4965642a09c1b103caf5796",
  source_body_census={n:pin(c,n) for n in sorted(c)},route=route(c),ordering=order,conditional_backend_traces=cases,other_partial_path=alt,current142_marker_checks=markers,owner_boundary=boundary,actual_frame_and_parser_replay=ieee,negative_controls=mutations,
  premises=["Normal admitted own-node path: live public F64 root, rank1/count2, kind5/11, requires1, D664=0, D328=0, live output Saved token and live version identity.","Root/seed validators and shape checks return1 normally without modifying retained-gradient bindings; the explicit seed is valid and same shape.","Saved counter differs from the current counter at the root's own D296 token; successful descriptor and slot reads, no concurrent mutation.","The scalar interpreter models uint64 wrapping and 64-bit usize only for the executed source bodies; external helper return assumptions are enumerated in every trace."],
  limits=["No native trial-memory instrumentation or new native/Torch execution.","No claim that all validators, allocation geometry, pointer provenance, owner separation or every opcode57 path has been proved.","The frontend chain is a captured full-body call-graph census; the conditional source-order proof starts at f64clonejoin_previous_backward.","The separately captured f64partial2850_unary retain-before-check path is not ordinary57 here.","This source identity is not transferred to the later 82f750/7ebe candidate."],
  original_hia_modified=False,owners_modified=False,support_modified=False,native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,global_ownership_qualified=False,default_promoted=False)
 (out/"report.json").write_bytes(enc(report));(out/"negative-controls.json").write_bytes(enc(dict(status="PASS_ALL_MUTATIONS_REJECTED",count=len(mutations),controls=mutations)))
 return dict(status=report["status"],report=dict(bytes=len(enc(report)),sha256=sha(enc(report))),negative_controls=len(mutations),conditional_cases=len(cases),source_bodies=len(c))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--recovered",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args();print(json.dumps(run(a.root,a.recovered,a.output),sort_keys=True))
