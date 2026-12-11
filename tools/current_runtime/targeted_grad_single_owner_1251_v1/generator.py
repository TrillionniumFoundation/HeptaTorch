#!/usr/bin/env python3
"""Specialize the actual same-Owner private ABI; preserve all computation and controls."""
import collections,hashlib,json,re,stat,sys,types,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
O=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
PARENT="65bb3b1233a4347225af6a377620f5443e5f661fcd6b02507342b069686b6856"
ORIGINAL="591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200"
BUILD="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
PROVIDER="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
PREFIX="native_targeted_grad_"
PRIVATE={PREFIX+n for n in ("execute","mark","cone","apply","capture")}
COMMAND=PREFIX+"command"
CHANGED=PRIVATE|{COMMAND}
BEFORE_PINS={
 "native_targeted_grad_execute":"e8f4308b2785237bb7748b0390955bf202774161c41bda69f94f2376ea7706ee",
 "native_targeted_grad_mark":"8e130f0aa10076804d3425aeef4854b2dd5aa518873e47e582af96e5d809e3eb",
 "native_targeted_grad_cone":"4283a464e513076d22dfa807c869409f96e7d70517bb9cf01c2cd0f6ad4373f1",
 "native_targeted_grad_apply":"c03dd01b6837bab0d82a4a7a480bf4767f9574eafbaf271aa86c58867fef0254",
 "native_targeted_grad_capture":"939e980d82f8758dda1a3c5a4f4b99fc0cfebb842ff7af92fd6a17de7f2204e4",
 "native_targeted_grad_command":"ca1876af02a4d8b7bf5eca2da3123daf0514c49c40838f4de9f4438542068139"}
EXPECTED_CALLS=collections.Counter((PREFIX+a,PREFIX+b) for a,b in
 (("command","execute"),("execute","mark"),("mark","cone"),("execute","apply"),("apply","capture")))
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat()
 signature=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and signature(a)==signature(z) and len(raw)==a.st_size,"stable whole regular input "+str(p))
 need(pin is None or sha(raw)==pin,"whole input identity "+str(p))
 need(p not in WATCH or WATCH[p]==raw,"unchanged input identity")
 WATCH[p]=raw;return raw
def module(p,pin,name):
 raw=read(p,pin);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(name,raw):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def save(name,v):return write(name,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def edges(block):
 kind,data,_=block["records"][-1]
 return [(data[1],data[2]),(data[3],data[4])] if kind=="branch" else [(data[0],data[1])] if kind=="jump" else []
def restore_normalization(raw,derivation):
 out=bytearray();cursor=0
 for gap in derivation["changed_interfunction_gaps"]:
  at=gap["normalized_offset"];removed=bytes.fromhex(gap["hex"])
  need(cursor<=at<=len(raw) and removed==b"\n"*gap["bytes"],"ordered LF-only ancestor inverse")
  out.extend(raw[cursor:at]);out.extend(removed);cursor=at
 out.extend(raw[cursor:]);return bytes(out)
def prove_same_owner(definitions,alpha,signatures):
 parsed={n:alpha.parse(b,signatures) for n,b in definitions.items()}
 call_rows=[]
 for caller,p in parsed.items():
  for block in p["blocks"]:
   for kind,data,line in block["records"]:
    if kind not in ("instruction","void"):continue
    op,args,attributes=data[2:] if kind=="instruction" else data
    if op!="call":continue
    callee=json.loads(attributes)["function"]
    if callee not in PRIVATE:continue
    argv=alpha.arguments(args);indices=[i for i,t in enumerate(signatures[callee][0]) if t=="mutbuf"]
    need(len(indices)==2,"original two-Owner private ABI")
    owner_args=[argv[i]for i in indices]
    if caller==COMMAND:
     need(callee==PREFIX+"execute" and owner_args[0]==owner_args[1],"sole command entry passes the identical Owner twice")
    else:
     need(caller in PRIVATE,"no independent external private-ABI caller")
     local_owner={v for v,t in block["parameters"]if t=="mutbuf"}
     need(set(owner_args)<=local_owner,"each private call Owner is an entry-derived alias")
    call_rows.append(dict(caller=caller,block=block["name"],callee=callee,arguments=argv,mutable_positions=indices,mutable_arguments=owner_args,whole_line=line))
 need(collections.Counter((x["caller"],x["callee"])for x in call_rows)==EXPECTED_CALLS,"complete aggregate has exactly the five original private callsites")
 block_rows=[];edge_rows=[]
 for name in sorted(PRIVATE):
  p=parsed[name];header=alpha.HEADER.fullmatch(p["header"]);params=alpha.fields(header[2])
  need(len([x for x in params if x[1]=="mutbuf"])==2,"two mutable entry parameters")
  need(params==p["blocks"][0]["parameters"],"literal header and entry parameter equality")
  byname={x["name"]:x for x in p["blocks"]}
  seen={p["blocks"][0]["name"]};pending=list(seen)
  while pending:
   for dst,_ in edges(byname[pending.pop()]):
    if dst not in seen:seen.add(dst);pending.append(dst)
  for block in p["blocks"]:
   owners=[v for v,t in block["parameters"]if t=="mutbuf"]
   need(len(owners)<=2,"no additional mutable context enters a private block")
   need(all(d["kind"]=="parameter" for d in block["definitions"]if d["type"]=="mutbuf"),"no private instruction creates or aliases a new mutable buffer")
   need(all(t!="readbuf"for _,t in block["parameters"]),"no request or reply buffer is collapsed in private ABI")
   block_rows.append(dict(function=name,block=block["name"],mutable_parameters=owners,reachable_from_entry=block["name"]in seen))
   for dst,args in edges(block):
    argv=alpha.arguments(args);target=byname[dst]
    positions=[i for i,(_,t) in enumerate(target["parameters"])if t=="mutbuf"]
    actual=[argv[i]for i in positions]
    need(set(actual)<=set(owners),"every mutable edge operand originates from the source block's same Owner")
    edge_rows.append(dict(function=name,source_block=block["name"],target_block=dst,mutable_positions=positions,mutable_arguments=actual))
 return parsed,dict(status="PASS_COMPLETE_CALL_GRAPH_SAME_OWNER_PRECONDITION",calls=call_rows,blocks=block_rows,edges=edge_rows,sole_external_entry=COMMAND,all_other_external_private_callers_absent=True,no_mutbuf_instruction_definitions=True,proof="The sole external call passes the identical Owner twice. Every private mutable block argument comes only from these same-Owner parameters, and every private interfunction mutable argument does likewise. Induction over CFG edges and the complete five-call acyclic graph establishes the specialization precondition.",scope="Only these five private functions are specialized. The command's distinct reply and Owner buffers remain distinct.")

def specialize(p,alpha,drops):
 private=p["name"]in PRIVATE;header=alpha.HEADER.fullmatch(p["header"])
 header_params=alpha.fields(header[2]);byname={b["name"]:b for b in p["blocks"]}
 block_drop={}
 for b in p["blocks"]:
  positions=[i for i,(_,t)in enumerate(b["parameters"])if t=="mutbuf"]
  block_drop[b["name"]]=positions[1]if private and len(positions)==2 else None
 if private:
  j=drops[p["name"]];newparams=header_params[:j]+header_params[j+1:]
  head=p["header"][:header.start(2)]+",".join(v+":"+t for v,t in newparams)+p["header"][header.end(2):]
 else:head=p["header"]
 pieces=[head];rows=[]
 for b in p["blocks"]:
  params=b["parameters"];j=block_drop[b["name"]];mapping={}
  if j is not None:
   first=next(v for v,t in params if t=="mutbuf");mapping[params[j][0]]=first
   rows.append(dict(kind="remove_redundant_block_owner",block=b["name"],position=j,before=params[j][0],substitute=first,type="mutbuf"))
  filtered=[(v,t)for i,(v,t)in enumerate(params)if i!=j]
  pieces.append("block "+b["name"]+"("+",".join(v+":"+t for v,t in filtered)+")\n")
  def mapped(raw):return [mapping.get(v,v)for v in alpha.arguments(raw)]
  def edge(dst,raw):
   args=mapped(raw);drop=block_drop[dst]
   if drop is not None:args.pop(drop)
   return dst+"("+",".join(args)+")"
  for kind,data,original in b["records"]:
   if kind in ("instruction","void"):
    if kind=="instruction":target,typ,op,args,attrs=data;lead="  "+target+":"+typ+" = "
    else:op,args,attrs=data;lead="  _ = "
    argv=mapped(args)
    if op=="call" and json.loads(attrs)["function"]in PRIVATE:
     callee=json.loads(attrs)["function"];removed=argv.pop(drops[callee])
     rows.append(dict(kind="specialize_private_call",block=b["name"],callee=callee,removed_position=drops[callee],removed_argument=removed,original_line=original))
    line=lead+op+"("+",".join(argv)+")"+attrs+"\n"
   elif kind=="branch":
    condition,left,la,right,ra=data
    line="  branch "+mapping.get(condition,condition)+" "+edge(left,la)+" "+edge(right,ra)+"\n"
   elif kind=="jump":line="  jump "+edge(data[0],data[1])+"\n"
   else:line="  ret("+",".join(mapped(data[0]))+")\n"
   pieces.append(line)
 pieces.append("end\n")
 result="".join(pieces).encode("ascii")
 need(result!=p["text"].encode("ascii"),"each of the six named bodies changes")
 return result,rows
def verify_quotient(old,new,alpha,drops):
 """Recheck every record, scalar operand, operation, attribute and target independently."""
 a=alpha.parse(old);z=alpha.parse(new);private=a["name"]in PRIVATE
 need(a["name"]==z["name"]and [b["name"]for b in a["blocks"]]==[b["name"]for b in z["blocks"]],"all original blocks retained in order")
 dropby={}
 for b in a["blocks"]:
  positions=[i for i,(_,t)in enumerate(b["parameters"])if t=="mutbuf"]
  dropby[b["name"]]=positions[1]if private and len(positions)==2 else None
 for x,y in zip(a["blocks"],z["blocks"],strict=True):
  drop=dropby[x["name"]];aliases={}
  if drop is not None:aliases[x["parameters"][drop][0]]=next(v for v,t in x["parameters"]if t=="mutbuf")
  expected=[v for i,v in enumerate(x["parameters"])if i!=drop]
  need(y["parameters"]==expected,"only redundant mutable block parameter removed")
  need(len(x["records"])==len(y["records"]),"no instruction, branch, or return added or removed")
  def quotient(raw,at=None):
   args=[aliases.get(v,v)for v in alpha.arguments(raw)]
   if at is not None:args.pop(at)
   return args
  for (k,d,_),(kk,dd,_)in zip(x["records"],y["records"],strict=True):
   need(k==kk,"unchanged record kind")
   if k in ("instruction","void"):
    if k=="instruction":
     need(d[:3]==dd[:3]and d[4]==dd[4],"unchanged result, type, operation and attributes")
     op,aa,bb,attrs=d[2],d[3],dd[3],d[4]
    else:
     need(d[0]==dd[0]and d[2]==dd[2],"unchanged void operation and attributes")
     op,aa,bb,attrs=d[0],d[1],dd[1],d[2]
    callee=json.loads(attrs)["function"]if op=="call"else None
    need(quotient(aa,drops[callee]if callee in PRIVATE else None)==alpha.arguments(bb),"exact same-Owner operand quotient; all other operands preserved")
   elif k=="branch":
    need((d[0],d[1],d[3])==(dd[0],dd[1],dd[3]),"identical condition and branch targets")
    need(quotient(d[2],dropby[d[1]])==alpha.arguments(dd[2])and quotient(d[4],dropby[d[3]])==alpha.arguments(dd[4]),"exact branch argument quotient")
   elif k=="jump":
    need(d[0]==dd[0]and quotient(d[1],dropby[d[0]])==alpha.arguments(dd[1]),"exact jump argument quotient")
   else:need(quotient(d[0])==alpha.arguments(dd[0]),"unchanged return operands")
 if not private:
  before='call(v35,v35,v39,v38,v43,v45) {"function":"native_targeted_grad_execute"}'
  after='call(v35,v39,v38,v43,v45) {"function":"native_targeted_grad_execute"}'
  need(old.count(before.encode())==1 and old.replace(before.encode(),after.encode(),1)==new,"command only removes its duplicate Owner call argument; distinct reply buffer and every other byte unchanged")
 return dict(function=a["name"],blocks=len(a["blocks"]),records=sum(len(b["records"])for b in a["blocks"]),all_scalar_operands_operations_attributes_and_control_flow_preserved=True,only_mutbuf_parameters_and_call_edge_operands_specialized=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 O.mkdir(parents=True,exist_ok=False)
 generator=read(Path(__file__).resolve());write("generator.py",generator)
 build=module(T/"build.py",BUILD,"single_owner_fixed_build")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py",ALPHA,"single_owner_fixed_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py",PROVIDER,"single_owner_fixed_signatures")
 parent=read(N/"aggregate.hepta",PARENT);original=read(N/"complete-parent.hepta",ORIGINAL)
 norm=json.loads(read(N/"report.json","0dcb84572edb7af88b6f5bd803d3ddf4bcffbf26be64d21dc755f0e8722be326"))
 normderive=json.loads(read(N/"whole-source-derivation.json","309d7a0826a4671950e597dbd8b131565c732573350c85bb0d38f27753640b7b"))
 need(norm["changed_function_bodies"]==0 and norm["unchanged_complete_functions"]==1251 and restore_normalization(parent,normderive)==original,"entire original30LF normalization inverse to591b")
 baseline=build.parse_source(parent);definitions=baseline["definitions"]
 need(baseline["functions"]==1251 and baseline["blocks"]==16791 and len(definitions)==1251 and build.LIMITS["parameters"]==16,"fixed original1251 parser and original limits")
 for n in CHANGED:need(sha(definitions[n])==BEFORE_PINS[n],"each actual whole original body pinned "+n)
 support={};signatures=provider.signatures(definitions,support)
 for p,b in support.items():need(read(p,sha(b))==b,"whole original ABI support input")
 parsed,precondition=prove_same_owner(definitions,alpha,signatures)
 drops={n:[i for i,t in enumerate(signatures[n][0])if t=="mutbuf"][1]for n in PRIVATE}
 need(drops=={PREFIX+"execute":1,PREFIX+"mark":3,PREFIX+"cone":1,PREFIX+"apply":3,PREFIX+"capture":2},"five original complete mutable ABI positions")
 output={};rewrites={};quotients=[]
 for name in sorted(CHANGED):
  output[name],rewrites[name]=specialize(parsed[name],alpha,drops)
  quotients.append(verify_quotient(definitions[name],output[name],alpha,drops))
 candidate=parent
 for name in sorted(CHANGED):
  need(candidate.count(definitions[name])==1,"unique entire old function replacement")
  candidate=candidate.replace(definitions[name],output[name],1)
 result=build.parse_source(candidate)
 need(result["functions"]==1251 and result["blocks"]==baseline["blocks"]and result["instructions"]==baseline["instructions"],"all function/block/instruction counts unchanged")
 need(set(result["definitions"])==set(definitions)and {n for n in definitions if result["definitions"][n]!=definitions[n]}==CHANGED,"exactly six whole bodies change;1245 are byte identical")
 recovered=candidate
 for name in sorted(CHANGED,reverse=True):
  need(recovered.count(output[name])==1,"unique entire new function inverse")
  recovered=recovered.replace(output[name],definitions[name],1)
 need(recovered==parent and restore_normalization(recovered,normderive)==original,"independent whole six-body inverse then original30LF inverse")
 new_support={};new_sigs=provider.signatures(result["definitions"],new_support)
 need(new_support==support,"original support ABI unchanged")
 audits=[]
 for name,body in result["definitions"].items():
  alpha.audit(body,new_sigs,True);p=alpha.parse(body,new_sigs)
  maximum=max(len(b["parameters"])for b in p["blocks"]);need(maximum<=16,"original16-parameter bound")
  audits.append(dict(name=name,sha256=sha(body),blocks=len(p["blocks"]),maximum_block_parameters=maximum))
 for name in PRIVATE:need(new_sigs[name][0].count("mutbuf")==1,"real private ABI now has exactly one mutable Owner")
 need(new_sigs[COMMAND]==signatures[COMMAND],"command reply/Owner ABI is unchanged")
 # This negative control is precisely the diagnosed wrong-context alternative.
 wrong=dict(definitions)
 before='call(v35,v35,v39,v38,v43,v45) {"function":"native_targeted_grad_execute"}'
 wrong[COMMAND]=wrong[COMMAND].replace(before.encode(),before.replace("v35,v35,","v35,v34,").encode(),1)
 try:prove_same_owner(wrong,alpha,signatures)
 except ValueError as exc:wrong_context=dict(status="REFUSED",reason=str(exc),whole_command_sha256=sha(wrong[COMMAND]))
 else:raise AssertionError("wrong-context reply-buffer substitution must be refused")

 for name in PRIVATE:
  pos=drops[name]
  need(new_sigs[name]==(signatures[name][0][:pos]+signatures[name][0][pos+1:],signatures[name][1]),"only one mutable formal removed from full signature")
 source=write("aggregate.hepta",candidate);write("complete-parent.hepta",parent)
 changed=[]
 for name in sorted(CHANGED):
  old=write("before/"+name+".hepta",definitions[name]);new=write("after/"+name+".hepta",output[name])
  changed.append(dict(name=name,before=old,after=new,parameter_and_call_rewrites=rewrites[name],whole_body_inverse=True))
 precondition_file=save("same-owner-precondition.json",precondition)
 quotient_file=save("instruction-and-control-flow-quotient.json",dict(status="PASS_ALL_SIX_COMPLETE_RECORD_QUOTIENTS",rows=quotients,new_allocations_added=0,instructions_added_or_removed=0,reply_buffer_substitution_used=False,wrong_context_negative_control=wrong_context))
 derivation=save("whole-source-derivation.json",dict(schema="heptatorch.targeted-subset.single-owner-abi.v1",parent_path=str(N/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=sha(candidate),source_bytes=len(candidate),changed_functions=changed,added_functions=[],unchanged_complete_functions=1245,functions=1251,blocks=result["blocks"],instructions=result["instructions"],same_owner_precondition=precondition_file,complete_record_quotients=quotient_file,independent_whole_parent_inverse=True,ancestor_591b_sha256=ORIGINAL,ancestor_normalization_derivation_sha256="309d7a0826a4671950e597dbd8b131565c732573350c85bb0d38f27753640b7b",complete_ancestor_591b_inverse=True,original_parser_sha256=BUILD,original_alpha_sha256=ALPHA,original_signature_provider_sha256=PROVIDER,original_limits=build.LIMITS,mathematical_body_changes=False,alias_cast_or_buffer_copy_introduced=False,native_execution_performed=False,model_result_transferred=False))
 audit=save("all-function-ssa.json",dict(status="PASS_ORIGINAL_ALL1251_PARSER_GLOBAL_SSA_AND_CALL_ABI",source_sha256=sha(candidate),functions=1251,signature_count=len(new_sigs),audits=audits,original_signature_provider_sha256=PROVIDER,original_alpha_sha256=ALPHA))
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all complete source inputs unchanged")
 inputs=save("input-inventory.json",[dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(WATCH.items(),key=lambda item:str(item[0]))])
 report=dict(status="PASS_SINGLE_OWNER_SUBSET1251_COMPLETE_SOURCE_INVERSE_PARSER_SSA_ABI_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),parent_sha256=PARENT,ancestor_591b_sha256=ORIGINAL,functions=1251,blocks=result["blocks"],instructions=result["instructions"],changed_functions=sorted(CHANGED),added_functions=[],unchanged_complete_functions=1245,private_owner_parameters_before=2,private_owner_parameters_after=1,command_reply_and_owner_abi_unchanged=True,private_callsite_count=len(precondition["calls"]),mutable_edge_count=len(precondition["edges"]),complete_parent_inverse=True,complete_ancestor_591b_inverse=True,original_parser_limits_unchanged=True,maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),whole_derivation=derivation,all_function_ssa=audit,input_inventory=inputs,same_owner_precondition=precondition_file,complete_record_quotients=quotient_file,wrong_context_negative_control=wrong_context,all_inputs_unchanged=True,compiler_executed=False,model_executed=False,model_result_transferred=False,reference_changed=False,unsupported_domain_changed=False,native_executed=False,cold_started=False,whole800_source_seal=False)
 save("report.json",report)
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as exc:
  if O.exists()and not (O/"failure.json").exists():save("failure.json",dict(status="FAIL_SINGLE_OWNER_SOURCE_PREPARATION",type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),parent_sha256=PARENT,compiler_executed=False,native_executed=False))
  raise
