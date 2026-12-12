#!/usr/bin/env python3
"""Execute original RReLU frames and the isolated ordering repair through actual HIA entry."""
import ast,collections,copy,hashlib,json,lzma,re,stat,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
N=B/"integrated-view-saved1177/rrelu-qualification-v1/execution/native"
O=B/"root-rrelu-saved-order-entry-model-v4"
P=B/"view-saved1177-source-v1/source-only-v1/sealed/aggregate.hepta"
C=B/"root-rrelu-saved-order-draft-v1/aggregate.hepta"
SOURCE="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
CANDIDATE="8f45be4f6194ed03ea720bd9555b0b9481eb7a0b846816a829fd27a18984d166"
ORIGINAL="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
BASE=139264;TAG=1<<63;MASK=(1<<64)-1
watched={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def read(p,pin=None):
 p=Path(p);st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"regular single-link complete input")
 b=p.read_bytes();end=p.lstat()
 need((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns,end.st_ctime_ns),"stable complete input")
 need(len(b)==st.st_size and (pin is None or sha(b)==pin),"complete input SHA "+str(p))
 row=dict(bytes=len(b),sha256=sha(b));need(str(p) not in watched or watched[str(p)]==row,"one whole input identity")
 watched[str(p)]=row;return b
def save(p,obj):
 with p.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def make_engine(raw,before,request,O):
 bodies={m[1].decode():m[0] for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
 need(len(bodies)==1347,"complete runtime functions")
 interpreter=read(T/"integrated_activation1177_gradfn_mode/phase_model.py",ORIGINAL)
 original_node=next(n for n in ast.parse(interpreter).body if isinstance(n,ast.FunctionDef) and n.name=="run")
 node=copy.deepcopy(original_node)
 loop=next(n for n in node.body if isinstance(n,ast.For))
 need(ast.dump(loop.iter,include_attributes=False)==ast.dump(ast.parse("range(10000)",mode="eval").body,include_attributes=False),"original model bound")
 loop.iter.args[0].value=1000000
 injected=ast.parse("trace_block(name, block, values)").body[0]
 loop.body.insert(0,injected)
 fallback_original=next(n for n in ast.walk(node) if isinstance(n,ast.Raise) and ast.unparse(n)=="raise ValueError((name, op))")
 replacement=ast.parse("v = extended_primitive(name, op, a, attr, line)").body[0]
 class Extend(ast.NodeTransformer):
  def visit_Raise(self,n):
   return copy.deepcopy(replacement) if ast.dump(n,include_attributes=False)==ast.dump(fallback_original,include_attributes=False) else n
 node=Extend().visit(node)
 old_pattern=r"(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?"
 new_pattern=r"(\w+)(?::\w+)? = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?"
 class VoidPattern(ast.NodeTransformer):
  def visit_Constant(self,n):
   return ast.copy_location(ast.Constant(value=new_pattern),n) if n.value==old_pattern else n
 node=VoidPattern().visit(node)
 class UndoVoid(ast.NodeTransformer):
  def visit_Constant(self,n):
   return ast.copy_location(ast.Constant(value=old_pattern),n) if n.value==new_pattern else n
 class Invert(ast.NodeTransformer):
  def visit_Assign(self,n):
   return copy.deepcopy(fallback_original) if ast.dump(n,include_attributes=False)==ast.dump(replacement,include_attributes=False) else n
 restored=UndoVoid().visit(Invert().visit(copy.deepcopy(node)));restored_loop=next(n for n in restored.body if isinstance(n,ast.For));restored_loop.body.pop(0);restored_loop.iter.args[0].value=10000
 need(ast.dump(restored,include_attributes=False)==ast.dump(original_node,include_attributes=False),"trace plus bounded primitive extension; exact original interpreter inverse")
 definitions={};types_by_function={}
 for n,body in bodies.items():
  text=body.decode();types_by_function[n]=dict(re.findall(r"(\w+):(\w+)",text));entry=re.search(r"entry\((\w+)\)",text)[1];blocks={}
  for m in re.finditer(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",text,re.M|re.S):
   blocks[m[1]]=([v.split(":")[0] for v in m[2].split(",")] if m[2] else [],[x.strip() for x in m[3].splitlines() if x.strip()])
  definitions[n]=(entry,blocks)
 buffers={1:bytearray(before),2:bytearray(1048576),3:bytearray(request),4:bytearray(65536)}
 read_loans=collections.Counter()
 primitive_calls=collections.Counter();calls=collections.Counter();executed=set();stack=[];trace=[];first_error=None;primitive_pins={}
 interesting={"partial_pop","retained_apply","gradient_apply","gradient_finish","incoming_merge_edge","tanhshrink_previous_incoming_merge_edge","incoming_can_accumulate","incoming_construct","dview_construct_incoming","dview_trim_preserve","incoming_drop_value","incoming_bind","native_tanhshrink_merge_layout","ensure_backward_work","incoming_reserve_preserve_storage","partial_check_node","gradient_accumulate","incoming_version_bump"}
 def q(buf,at):
  data=buffers[buf];need(type(at)==int and 0<=at<=len(data)-8,"word read full bounds "+str((buf,at)));return struct.unpack_from("<Q",data,at)[0]
 def write(buf,at,value,width):
  need(not read_loans[buf],"no write during an active read borrow")
  data=buffers[buf];need(type(at)==int and 0<=at<=len(data)-width,"write full bounds "+str((buf,at,width)))
  data[at:at+width]=int(value&((1<<(8*width))-1)).to_bytes(width,"little")
 def addr(buf,at):return dispatch("object_address",[buf,at],None)
 def snapshot():
  out={}
  for n in range(1,q(1,8)):
   p=addr(1,q(1,4096+(n>>8)*8)+(n&255)*672)
   d=[q(1,p+i*8) for i in range(84)]
   selected={str(i):d[i//8] for i in (8,40,48,56,160,168,304,336,384,392,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568)}
   typed={}
   for field,kind in ((448,2),(456,3),(480,3),(536,2),(552,6),(560,2),(568,3)):
    token=d[field//8]
    if not token:continue
    slots=q(1,BASE+16);slot=token&0xffffff
    if token>>24&255==kind and 0<slot<=slots:
     row=BASE+128+((kind-1)*slots+slot-1)*64
     typed[str(field)]={"token":token,"physical_row":row,"words":[q(1,row+j*8) for j in range(8)]}
   out[str(n)]={"descriptor":selected,"typed_rows":typed}
  return {"error":q(1,0),"epoch":q(1,24),"global_incoming":[q(1,i) for i in range(3808,3896,8)],"nodes":out}
 def trace_block(name,block,values):
  if stack:stack[-1]["block"]=block
 extended_ops=collections.Counter()
 def extended_primitive(name,op,args,attrs,line):
  extended_ops[op]+=1
  if op=="buffer.len":
   need(len(args)==1 and args[0] in buffers,"declared modeled buffer");return len(buffers[args[0]])
  if op=="int.cast":
   target=line.split(":",1)[1].split(" ",1)[0]
   need(attrs=={"mode":"wrap"} and target in ("u8","u16","u32","u64","usize"),"only explicit unsigned wrapping cast")
   width={"u8":8,"u16":16,"u32":32,"u64":64,"usize":64}[target];return args[0]&((1<<width)-1)
  if op=="bool.not":need(len(args)==1,"boolean unary");return not args[0]
  if op=="borrow.read":
   need(len(args)==1 and args[0] in buffers,"read borrow of one existing complete buffer")
   read_loans[args[0]]+=1;return args[0]
  if op=="loan.end":
   need(len(args)==1 and read_loans[args[0]]>0,"matching existing read borrow")
   read_loans[args[0]]-=1;return 0
  if op=="buffer.copy_range":
   need(len(args)==5,"five actual copy operands");dst,src,da,sa,count=args
   need(dst in buffers and src in buffers and not read_loans[dst],"existing buffers and exclusive destination")
   need(0<=da<=len(buffers[dst]) and 0<=sa<=len(buffers[src]) and 0<=count<=len(buffers[dst])-da and count<=len(buffers[src])-sa,"both entire copy extents")
   buffers[dst][da:da+count]=bytes(buffers[src][sa:sa+count]);return 0
  if op=="buffer.load":
   target=line.split(":",1)[1].split(" ",1)[0]
   need(target in ("u8","u16","u32","u64","usize"),"explicit unsigned load width")
   width={"u8":1,"u16":2,"u32":4,"u64":8,"usize":8}[target]
   data=buffers[args[0]];at=args[1];need(0<=at<=len(data)-width,"primitive load bounds")
   return int.from_bytes(data[at:at+width],"little")
  if op=="buffer.store":
   operand=re.fullmatch(r"_ = buffer.store\((\w+),(\w+),(\w+)\)",line)
   need(operand is not None,"actual void store instruction")
   kind=types_by_function[name][operand[3]]
   need(kind in ("u8","u16","u32","u64","usize"),"explicit unsigned store width")
   width={"u8":1,"u16":2,"u32":4,"u64":8,"usize":8}[kind]
   write(args[0],args[1],args[2],width);return 0
  if op=="buffer.fill_range":
   need(len(args)==4 and not read_loans[args[0]],"four fill operands and exclusive destination");data=buffers[args[0]];at,length,value=args[1:]
   need(0<=at<=len(data) and 0<=length<=len(data)-at and 0<=value<=255,"complete explicit byte fill bounds")
   data[at:at+length]=bytes([value])*length;return 0
  raise ValueError((name,op))
 env=dict(re=re,json=json,MASK=MASK,FUNCTIONS=definitions,trace_block=trace_block,extended_primitive=extended_primitive)
 exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(T/"integrated_activation1177_gradfn_mode/phase_model.py"),"exec"),env)
 original_run=env["run"]
 io={"getw","putw","get4","put4","so_uget","so_uput","memory_fill","so_fill_range"}
 def dispatch(name,args,memory):
  nonlocal first_error
  calls[name]+=1
  need(name in definitions,"unknown external function "+name)
  if name in io:
   primitive_calls[name]+=1;primitive_pins[name]=sha(bodies[name])
   if name=="getw":return q(args[0],addr(args[0],args[1]))
   if name=="putw":
    write(args[0],addr(args[0],args[1]),args[2],8);return args[2]
   if name=="so_uget":return q(args[0],BASE+args[1])
   if name=="so_uput":write(args[0],BASE+args[1],args[2],8);return 0
   if name=="get4":
    at=addr(args[0],args[1]);data=buffers[args[0]];need(0<=at<=len(data)-4,"four byte read bounds");return int.from_bytes(data[at:at+4],"little")
   if name=="put4":write(args[0],addr(args[0],args[1]),args[2],4);return args[2]
   if name in ("memory_fill","so_fill_range"):
    need(not read_loans[args[0]],"exclusive primitive fill destination")
    at=addr(args[0],args[1]) if name=="memory_fill" else BASE+args[1]
    length=args[2];data=buffers[args[0]];need(0<=at<=len(data) and 0<=length<=len(data)-at,"complete fill bounds")
    data[at:at+length]=bytes([args[3]&255])*length;return 0
  executed.add(name);frame={"name":name,"args":list(args),"block":None};stack.append(frame)
  watched=name in interesting
  if watched:trace.append({"event":"enter","name":name,"args":list(args),"state":snapshot()})
  if name=="terror" and args[1]!=0 and q(1,0)==0 and first_error is None:
   first_error={"requested_error":args[1],"stack":copy.deepcopy(stack),"state":snapshot()}
   (O/"first-error-owner.bin").write_bytes(buffers[1])
  try:
   result=original_run(name,args,memory)
   if watched:trace.append({"event":"return","name":name,"args":list(args),"result":result,"state":snapshot()})
   return result
  finally:stack.pop()
 env["run"]=dispatch
 return dict(run=dispatch,buffers=buffers,read_loans=read_loans,calls=calls,executed=executed,bodies=bodies,primitive_pins=primitive_pins,trace=trace,extended_ops=extended_ops,original_interpreter_AST_sha256=sha(ast.dump(original_node,include_attributes=False).encode()),first_error=lambda:first_error)
def transcript():
 rows=[json.loads(line) for line in read(N/"native-000/owner-events.jsonl","dee68c47c2f0878be2d5e211c40016006b3768922b136b101503f7ba07d4dbbd").splitlines()]
 reqs=read(N/"native-000/requests.frames.bin");resps=read(N/"native-000/responses.frames.bin")
 out=[];rp=sp=0
 for i,row in enumerate(rows,1):
  need(rp+16<=len(reqs) and sp+16<=len(resps),"whole transport prefix")
  qm,qn=struct.unpack_from("<8sQ",reqs,rp);rm,rn=struct.unpack_from("<8sQ",resps,sp);rp+=16;sp+=16
  need(qm==b"HTOWNR01" and rm==b"HTOWNS01" and qn==row["request_bytes"] and rn==row["response_bytes"],"exact original envelope")
  req=reqs[rp:rp+qn];resp=resps[sp:sp+rn];rp+=qn;sp+=rn
  need(len(req)==qn and len(resp)==rn and sha(req)==row["request_sha256"] and sha(resp)==row["response_sha256"] and row["frame"]==i,"whole actual frame")
  out.append((row,req,resp))
 need(len(out)==25 and rp==len(reqs) and sp==len(resps),"all original frames without skipped bytes")
 return out
def owner(row,phase):
 info=row[phase];packed=read(N/info["path"],info["compressed_sha256"]);raw=lzma.decompress(packed)
 need(len(packed)==info["compressed_bytes"] and len(raw)==info["bytes"]==699024 and sha(raw)==info["sha256"],"entire captured Owner")
 return raw
def run_entry(e,request):
 e["buffers"][3]=bytearray(request);e["buffers"][2][:]=b"\0"*len(e["buffers"][2])
 count=e["run"]("entry",[3,2,1,4],None)
 need(not any(e["read_loans"].values()),"every read borrow ended after actual entry")
 need(type(count)==int and 32<=count<=len(e["buffers"][2]),"actual entry response extent")
 response=bytes(e["buffers"][2][:count]);need(response[:8]==b"HTORSP03","actual response bytes")
 return response
def command_like(request,opcode,handle=0,mode=0):
 need(len(request)==96 and struct.unpack_from("<Q",request,8)[0]==1,"original single-command request")
 out=bytearray(request);struct.pack_into("<8Q",out,32,opcode,handle,mode,0,0,0,0,0);return bytes(out)
def status(response):return struct.unpack_from("<Q",response,24)[0]
def value(response):
 need(status(response)==0 and len(response)>=64 and struct.unpack_from("<Q",response,16)[0]==1,"one successful original response")
 return struct.unpack_from("<Q",response,48)[0]
def engine_record(e):
 return dict(actual_HIA_functions={n:sha(e["bodies"][n]) for n in sorted(e["executed"])},calls=dict(e["calls"]),explicit_IO_boundaries=e["primitive_pins"],extended_ops=dict(e["extended_ops"]),original_interpreter_AST_sha256=e["original_interpreter_AST_sha256"],first_error=e["first_error"]())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure unoptimized diagnostic")
 O.mkdir(exist_ok=False);stage="read";started=time.monotonic()
 try:
  parent=read(P,SOURCE);candidate=read(C,CANDIDATE)
  original_engine=read(B/"continuation-inputs/trace-final1177-input4-actual-hia-v4.py","7ef56569eb728c6762be20ccac69c5ca8a840470bff3587d20c23cbf024ead25")
  engine_section=original_engine[original_engine.index(b" bodies={"):original_engine.index(b' env["run"]=dispatch\n')+len(b' env["run"]=dispatch\n')]
  need(sha(engine_section)=="47b1cb5fc996de11c7daf9d41c42f6807d69d401a02e64a71b3905b23705f3ef","complete original engine block")
  original=transcript();row,request,response=original[17];before=owner(row,"before")
  baseline=O/"original";baseline.mkdir();e=make_engine(parent,before,request,baseline)
  stage="original-18-through-24";reproduced=[]
  for index in range(17,24):
   row,request,response=original[index];need(bytes(e["buffers"][1])==owner(row,"before"),"original full before Owner "+str(index+1))
   actual=run_entry(e,request);post=bytes(e["buffers"][1])
   (baseline/("frame-%04d.owner.bin"%(index+1))).write_bytes(post)
   (baseline/("frame-%04d.response.bin"%(index+1))).write_bytes(actual)
   need(actual==response,"exact complete original response "+str(index+1))
   need(post==owner(row,"after"),"exact complete original after Owner "+str(index+1))
   reproduced.append(dict(frame=index+1,response_sha256=sha(actual),owner_sha256=sha(post)))
  audit=e["run"]("so_audit",[1],None);need(audit==9,"original RReLU Saved-generation failure remains")
  save(baseline/"report.json",dict(status="PASS_ORIGINAL_SEVEN_FRAME_MODEL",reproduced=reproduced,audit_status=audit,engine=engine_record(e)))
  stage="repaired-forward";fixed=O/"repaired";fixed.mkdir();e=make_engine(candidate,before,original[17][1],fixed)
  result=run_entry(e,original[17][1]);need(status(result)==0,"repaired forward succeeds")
  output=value(result);checks=[]
  for label,req in (("after-forward",command_like(original[14][1],53)),("saved-input",command_like(original[22][1],107,output,0)),("audit-after-input",command_like(original[14][1],53)),("saved-noise",command_like(original[22][1],107,output,1)),("audit-after-noise",command_like(original[14][1],53))):
   rep=run_entry(e,req);need(status(rep)==0,"actual repaired entry "+label)
   (fixed/(label+".request.bin")).write_bytes(req);(fixed/(label+".response.bin")).write_bytes(rep)
   checks.append(dict(label=label,request_sha256=sha(req),response_sha256=sha(rep),response_words=list(struct.unpack("<"+"Q"*((len(rep)-32)//8),rep[32:]))))
  (fixed/"complete-owner.bin").write_bytes(e["buffers"][1]);save(fixed/"report.json",dict(status="PASS_REPAIRED_REAL_HIA_ENTRY_AND_SAVED_AUDITS_MODEL",output_handle=output,checks=checks,whole_owner_sha256=sha(e["buffers"][1]),engine=engine_record(e)))
  for path,row in list(watched.items()):read(path,row["sha256"])
  report=dict(status="PASS_RRELU_ORDER_REPAIR_ACTUAL_HIA_ENTRY_MODEL",parent_source_sha256=SOURCE,candidate_source_sha256=CANDIDATE,original_complete_frames=7,original_complete_Owner_bytes=699024,original_failed_audit_status=9,repaired_saved_getters=2,repaired_audits=3,exact_original_1176_functions_unchanged=True,actual_HIA_allocator_and_collector_executed=True,explicit_IO_only=True,diagnostic_per_function_block_budget=1000000,original_native_budgets_unchanged=True,OS_allocator_or_growth_executed=False,original_native_failure_retained=True,native_executed=False,Torch_executed=False,compiler_executed=False,complete_inputs=watched,seconds=time.monotonic()-started)
  save(O/"report.json",report);print(json.dumps(dict(status=report["status"],source_sha256=CANDIDATE,report_sha256=sha((O/"report.json").read_bytes()),seconds=report["seconds"])),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL_SOURCE_MODEL",stage=stage,traceback=traceback.format_exc(),native_executed=False,original_native_failure_retained=True));raise
if __name__=="__main__":main()
