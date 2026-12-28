"""Exact-source model of the existing Owner rollback path for FP8 errors.
The original semantic selector and reply writer execute in the pinned HIA VM.
Post-entry Owner control uses opaque buffer identities. The scalar reply
classifier has no Owner argument; both zero/nonzero results are covered.
This is a bounded model, not native or full owners.step_impl execution.
"""
import hashlib,json,re,struct
OWNERS={"bytes":20509,"sha256":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"}
STATUSES=(64214,64215,64216,64217)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def extract(raw,name):
 m=re.search(rb"(?m)^fn "+re.escape(name.encode())+rb"\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n",raw)
 need(m is not None,"whole entry body "+name);return m[0]
def parse(body):
 rows=list(re.finditer(rb"(?m)^block (\w+)\(([^\n]*)\)\n",body));out={}
 for j,m in enumerate(rows):
  stop=rows[j+1].start()if j+1<len(rows)else body.rfind(b"end\n")
  params=[]if not m[2]else[x.decode().split(":")for x in m[2].split(b",")]
  out[m[1].decode()]=(params,[x.strip()for x in body[m.end():stop].decode().splitlines()if x.strip()])
 return out
def run(blocks,status,preserve,hints,reply):
 target="ordinary_status";values=["request","output","original","trial",64,1048576,hints[0],hints[1],status,32,False,"scratch"]
 trace=[];dropped=[];steps=0;visits=[]
 while True:
  steps+=1;need(steps<=16,"finite exact rollback flow")
  need(target in blocks,"actual block")
  params,lines=blocks[target];need(len(values)==len(params),"original edge arity")
  env=dict(zip([x[0]for x in params],values));types=dict(params);visits.append(target);moved=False
  def take(s):return []if not s else[env[x]for x in s.split(",")]
  for line in lines:
   if line.startswith("branch "):
    m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);need(m is not None,"original branch")
    need(type(env[m[1]])is bool,"boolean branch")
    target,values=(m[2],take(m[3]))if env[m[1]]else(m[4],take(m[5]));moved=True;break
   if line.startswith("jump "):
    m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line);need(m is not None,"original jump")
    target,values=m[1],take(m[2]);moved=True;break
   if line.startswith("ret("):
    m=re.fullmatch(r"ret\(([^)]*)\)",line);need(m is not None,"original return")
    result=take(m[1]);need(result==["original",32]and dropped==["trial"],"only trial dropped; original Owner returned")
    return dict(status=status,scalar_classifier_nonzero=preserve,hints=list(hints),blocks=visits,operations=trace,returned_owner="original",returned_bytes=32,dropped=dropped,original_owner_capability_never_borrowed_or_written=True)
   if line.startswith("_ = owner.drop("):
    m=re.fullmatch(r"_ = owner.drop\((\w+)\)",line);need(m is not None,"exact owner.drop")
    value=env[m[1]];need(types[m[1]]=="buffer"and value=="trial"and not dropped,"one trial drop only")
    dropped.append(value);trace.append(dict(operation="owner.drop",buffer=value));continue
   m=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line);need(m is not None,"exact scalar/control operation")
   name,kind,op,args,attrs=m.groups();a=take(args);at={}if attrs is None else json.loads(attrs)
   if op=="const":need(not a and set(at)=={"value"},"exact const");v=at["value"]
   elif op=="int.cast":need(len(a)==1 and at=={"mode":"wrap"}and type(a[0])is int,"wrapping cast");v=a[0]&((1<<({"u32":32,"u64":64}[kind]))-1)
   elif op in("compare.eq","compare.ne","compare.gt"):
    need(len(a)==2 and not at,"scalar comparison");v={"compare.eq":lambda:a[0]==a[1],"compare.ne":lambda:a[0]!=a[1],"compare.gt":lambda:a[0]>a[1]}[op]()
   elif op in("bool.or","bool.and"):
    need(len(a)==2 and all(type(x)is bool for x in a)and not at,"boolean operation");v=(a[0]or a[1])if op=="bool.or"else(a[0]and a[1])
   elif op=="select":need(len(a)==3 and type(a[0])is bool and not at,"typed select");v=a[1]if a[0]else a[2]
   elif op=="call":
    need(set(at)=={"function"},"complete function attribute");callee=at["function"]
    if callee=="scalartypereply3323_valid_size":
     need(a==["request","output",32],"classifier has no Owner capability");v=1 if preserve else 0
     trace.append(dict(operation="external_scalar_classifier",callee=callee,args=a,outcome=v,quantification="all u64 outcomes projected by original compare.ne(...,0)"))
    elif callee=="reply_error":
     need(a==["output",status],"original error reply arguments");v=reply(status);need(v==32,"full reply writer result")
     trace.append(dict(operation="complete_original_reply_writer",callee=callee,args=a,returned=v))
    else:raise AssertionError("unexpected error-path call "+callee)
   else:raise AssertionError("unexpected error-path operation "+op)
   need((type(v)is bool)if kind=="bool"else(type(v)is int and 0<=v<(1<<({"u32":32,"u64":64,"usize":64}[kind]))),"exact scalar result type")
   env[name]=v;types[name]=kind
  need(moved,"complete original terminator")
def verify(vm_module,functions,owners_raw,runtime_definitions):
 need(pin(owners_raw)==OWNERS,"complete unchanged Owner support")
 step=extract(owners_raw,"step_impl");trial=extract(owners_raw,"make_trial")
 need(b"trial:buffer,ok:bool = buffer.try_new(amount)"in trial,"fresh trial allocation")
 need(b"source3:readbuf = borrow.read(s3)"in trial and b"target3:mutbuf = borrow.mut(t3)"in trial,"original cloning capabilities")
 need(b'returned8:u32 = call(s8,o8,m8,rw_execute) {"function":"entry"}'in step,"entry receives trial loan")
 need(b'semantic_status:u64 = call(s8,o8,semantic_size) {"function":"native_targeted_grad_commit_error"}'in step,"full original semantic selector")
 need(b"branch semantic_selected semantic_header(o8,original8,trial8,semantic_status,rw_execute) ordinary_status("in step,"ordinary-error transition")
 rows=[];selectors=[];visited=set()
 def fresh():
  b=bytearray(180000);b[8:16]=(1).to_bytes(8,"little");b[139280:139288]=(64).to_bytes(8,"little")
  return vm_module.VM(functions,b)
 def response(status):
  v=fresh();before=bytes(v.memory)
  result=v.call("runtime__reply_error",[1,status]);expected=struct.pack("<8s3Q",b"HTORSP03",3,0,status)
  need(result==32 and bytes(v.memory[:32])==expected and bytes(v.memory[32:])==before[32:],"full original 32-byte response")
  visited.update(v.calls);return result
 blocks=parse(step)
 for status in STATUSES:
  need(response(status)==32,"response size")
  v=fresh();before=bytes(v.memory);selected=v.call("runtime__native_targeted_grad_commit_error",[0,1,32])
  need(selected==0 and bytes(v.memory)==before,"full semantic selector declines 32-byte reply without state write")
  need(set(v.calls)<=set(("runtime__native_targeted_grad_commit_error","runtime__unary57_previous_142_commit_error_v1","runtime__unary57_commit_error_v1","runtime__f64axis_commit_error_v1")),"no reader reached before 64-byte gates")
  visited.update(v.calls);selectors.append(dict(status=status,returned_size=32,result=selected,calls=v.calls,steps=v.steps,full_memory_unchanged=True))
  for preserve in(False,True):
   for hints in((0,0),(65,0),(0,1048577),((1<<64)-1,(1<<64)-1)):
    rows.append(run(blocks,status,preserve,hints,response))
 old_branch=b"branch ok commit(old,next,n,rw_ordinary) scalar_error_candidate(os,oo,old,next,sl,po,hs,hp,er,n,rw_ordinary)"
 new_branch=b"branch ok scalar_error_candidate(os,oo,old,next,sl,po,hs,hp,er,n,rw_ordinary) commit(old,next,n,rw_ordinary)"
 mutants=[
 ("return_trial_on_scalar",b"ret(roriginal,rreturned)",b"ret(rtrial,rreturned)"),
 ("drop_original_on_scalar",b"_ = owner.drop(rtrial)",b"_ = owner.drop(roriginal)"),
 ("return_trial_on_failed",b"ret(originalf,resultf)",b"ret(trialf,resultf)"),
 ("drop_original_on_failed",b"_ = owner.drop(trialf)",b"_ = owner.drop(originalf)"),
 ("treat_fp8_as_allocation",b'space10:u64 = const() {"value":3}',b'space10:u64 = const() {"value":64214}'),
 ("commit_nonzero_status",old_branch,new_branch)]
 rejected=[]
 for name,old,new in mutants:
  need(step.count(old)==1,"unique mutation "+name);changed=step.replace(old,new,1);bad=False
  try:
   for status in STATUSES:
    for preserve in(False,True):run(parse(changed),status,preserve,((1<<64)-1,(1<<64)-1),response)
  except (AssertionError,KeyError,TypeError):bad=True
  need(bad,"semantic rollback mutation detected "+name);rejected.append(dict(name=name,before_span=old.decode(),after_span=new.decode(),mutated_source=pin(changed),detected=True))
 source={}
 for name in sorted(visited):
  need(name.startswith("runtime__"),"full runtime function aliases")
  original=name.removeprefix("runtime__");raw=runtime_definitions[original]
  source[original]=dict(source=pin(raw),whole_utf8=raw.decode())
 return dict(schema="r47.fp8-existing-owner-error-rollback-model.v1",status="PASS_EXACT_ORDINARY_ERROR_CONTROL_FLOW_MODEL_ONLY",owners=OWNERS,step_impl=dict(source=pin(step),whole_utf8=step.decode()),make_trial=dict(source=pin(trial),whole_utf8=trial.decode()),complete_original_functions=source,semantic_selector=selectors,rollback_rows=rows,mutations=rejected,scalar_reply_classifier_scope="No Owner argument; all zero/nonzero outcomes covered. Its request/output behavior is not modeled here.",owner_primitive_assumption="Original buffer.try_new creates a distinct fresh Owner; owner.drop releases only its operand.",source_gate_executed=False,compiler_executed=False,native_executed=False,full_owners_step_impl_executed=False)
