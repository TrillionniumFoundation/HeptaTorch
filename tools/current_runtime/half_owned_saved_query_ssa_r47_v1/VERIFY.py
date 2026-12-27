#!/usr/bin/env python3
"""Independent exact control-expression proof; no compiler or application execution."""
import hashlib,json,re,types
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
NAME=r"[A-Za-z_][A-Za-z_0-9]*"
DECL=re.compile(r"("+NAME+r"):("+NAME+r")")
HEAD=re.compile(r"block ("+NAME+r")\(([^\n]*)\)\n")
INST=re.compile(r"  ("+NAME+r"):("+NAME+r") = ([A-Za-z_0-9.]+)\(([^)]*)\)(?: (\{.*\}))?")
TERM=re.compile(r"  branch ("+NAME+r") ("+NAME+r")\(([^)]*)\) ("+NAME+r")\(([^)]*)\)")
ALLOWED={"const","compare.eq","compare.le","bool.and","bool.or"}
def params(text):
 if not text:return []
 out=[]
 for p in text.split(","):
  m=DECL.fullmatch(p);need(m is not None,"typed parameter")
  out.append(m.groups())
 return out
def blocks(raw):
 text=raw.decode();starts=list(HEAD.finditer(text));need(starts and text.endswith("end\n"),"complete function")
 out={}
 for i,m in enumerate(starts):
  end=starts[i+1].start()if i+1<len(starts)else len(text)-4
  name=m[1];need(name not in out,"unique block")
  out[name]=text[m.start():end]
 return text[:starts[0].start()],out
def parse_block(text):
 h=HEAD.match(text);need(h is not None,"block header")
 lines=text[h.end():].splitlines()
 need(lines and TERM.fullmatch(lines[-1])is not None,"branch block")
 return params(h[2]),lines[:-1],TERM.fullmatch(lines[-1])
def values(args,env):
 out=[]
 for n in args.split(",")if args else []:
  need(n in env,"defined operand "+n);out.append(env[n])
 return out
def interpret(lines,env,allow_calls):
 env=dict(env)
 for line in lines:
  m=INST.fullmatch(line);need(m is not None,"complete scalar instruction")
  name,kind,op,arguments,attributes=m.groups()
  need(name not in env,"single definition "+name)
  args=values(arguments,env);attr=json.loads(attributes)if attributes else {}
  if op=="call":
   need(allow_calls,"no effect moved")
   need(set(attr)=={"function"},"call attributes")
   expr=("call",kind,name,attr["function"],tuple(args))
  else:
   available=ALLOWED|({"int.add.wrap","compare.ne"}if allow_calls else set())
   need(op in available,"only known original prefix or total projected operation")
   if op=="const":
    need(kind=="u64" and not args and set(attr)=={"value"} and type(attr["value"])is int and 0<=attr["value"]<2**64,"integer literal")
    expr=("const",kind,attr["value"])
   else:
    need(not attr and len(args)==2,"binary pure instruction")
    if op.startswith("compare."):need(kind=="bool" and all(a[0]=="u64"for a in args),"u64 comparison")
    elif op=="int.add.wrap":need(allow_calls and kind=="u64" and all(a[0]=="u64"for a in args),"unchanged prefix u64 wrap")
    else:need(kind=="bool" and all(a[0]=="bool"for a in args),"boolean operation")
    expr=(op,tuple(args))
  env[name]=(kind,expr)
 return env
def edge(term,index,env):
 name=term[index];args=term[index+1];return name,tuple(values(args,env))
def bind_edge(block_text,target,arguments,env):
 ps,lines,term=parse_block(block_text)
 need(HEAD.match(block_text)[1]==target,"edge target")
 vals=values(arguments,env)
 need(len(ps)==len(vals),"edge arity")
 bound={}
 for (name,kind),value in zip(ps,vals):
  need(kind==value[0],"edge type");bound[name]=value
 return interpret(lines,bound,False),term
def pair(old,new,predecessor,gate):
 op,ol,ot=parse_block(old[predecessor]);np,nl,nt=parse_block(new[predecessor])
 need(op==np and nl[:len(ol)]==ol,"entire original predecessor instructions unchanged")
 need(ot[3]==nt[3],"original success edge argument text")
 need(ot[2]==nt[2] and ot[4]==nt[4]==gate,"original target choices")
 base={n:(t,("input",i,t))for i,(n,t)in enumerate(op)}
 oe=interpret(ol,base,True);ne=interpret(nl,base,True)
 need(oe[ot[1]]==ne[nt[1]],"original real branch condition identical")
 need(edge(ot,2,oe)==edge(nt,2,ne),"real success edge identical")
 og,ogt=bind_edge(old[gate],gate,ot[5],oe)
 ng,ngt=bind_edge(new[gate],gate,nt[5],ne)
 need(og[ogt[1]]==ng[ngt[1]],"complete half predicate expression identical")
 need(edge(ogt,2,og)==edge(ngt,2,ng),"half success arguments identical")
 need(edge(ogt,4,og)==edge(ngt,4,ng),"half rejection arguments identical")
 _,nlines,_=parse_block(new[gate]);need(nlines==[],"new gate is only the original branch")
 # Every new predecessor instruction is total and cannot read, write, call or trap.
 interpret(nl[len(ol):],oe,False)
 return {"predecessor":predecessor,"gate":gate,"original_prefix_byte_identical":True,"new_total_operations":len(nl)-len(ol),"real_edge_identical":True,"half_predicate_expression_identical":True,"both_half_edges_identical":True}
def declarations(raw):
 text=raw.decode();names=set();head=text.splitlines()[0]
 h=re.fullmatch(r"fn "+NAME+r"\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\("+NAME+r"\)",head)
 need(h is not None,"function ABI")
 for name,kind in params(h[1]):names.add(name)
 bp=0;out=0
 for line in text.splitlines()[1:]:
  if line.startswith("block "):
   m=HEAD.fullmatch(line+"\n");need(m is not None,"block parse")
   ps=params(m[2]);bp+=len(ps);names.update(n for n,t in ps)
  elif line.startswith("  ")and" = "in line:
   lhs=line.split(" = ",1)[0].strip()
   if lhs=="_":continue
   if lhs.startswith("("):need(lhs.endswith(")"),"multi-result");lhs=lhs[1:-1]
   ps=params(lhs);out+=len(ps);names.update(n for n,t in ps)
 return {"typed_names":len(names),"highest_slot":max(0,len(names)-1),"block_parameters":bp,"instruction_outputs":out}
def verify(before,after,spec,checker_raw,profile_raw):
 need(pin(before)=={k:spec["whole_before"][k]for k in("bytes","sha256")}and before==spec["whole_before"]["text"].encode(),"full before")
 need(pin(after)=={k:spec["whole_after"][k]for k in("bytes","sha256")}and after==spec["whole_after"]["text"].encode(),"full after")
 prior=before
 for e in spec["exact_edits"]:
  a,b=e["before"].encode(),e["after"].encode();need(prior.count(a)==1,"unique exact forward block");prior=prior.replace(a,b,1)
 need(prior==after,"whole forward")
 for e in reversed(spec["exact_edits"]):
  a,b=e["after"].encode(),e["before"].encode();need(prior.count(a)==1,"unique inverse block");prior=prior.replace(a,b,1)
 need(prior==before,"whole inverse")
 oh,ob=blocks(before);nh,nb=blocks(after);need(oh==nh and set(ob)==set(nb),"ABI and all block identities")
 changed={n for n in ob if ob[n]!=nb[n]}
 need(changed=={"sg_fields","sg_half_gate","ax_fields","ax_half_gate"},"exact four changed blocks")
 # Every projected gate has exactly its stated one predecessor.
 for pre,g in (("sg_fields","sg_half_gate"),("ax_fields","ax_half_gate")):
  for bodies in (ob,nb):
   callers=[n for n,b in bodies.items()if any(re.search(r"(?<![A-Za-z_0-9])"+g+r"\(",line)for line in b.splitlines()[1:])]
   need(callers==[pre],"unique predecessor")
 proofs=[pair(ob,nb,"sg_fields","sg_half_gate"),pair(ob,nb,"ax_fields","ax_half_gate")]
 oldcalls=[l for l in before.splitlines()if b" = call("in l];newcalls=[l for l in after.splitlines()if b" = call("in l]
 need(oldcalls==newcalls and len(oldcalls)==195,"entire ordered call stream")
 want=spec["compiler_slot_contract"]
 need(pin(checker_raw)=={k:want["checker"][k]for k in("bytes","sha256")},"fixed original SSA checker")
 need(pin(profile_raw)=={k:want["profile"][k]for k in("bytes","sha256")},"fixed original compiler profile")
 profile=json.loads(profile_raw)
 need(profile["compiler"]["executable_sha256"]==spec["failed_cold"]["compiler"]["sha256"],"same exact native compiler")
 need(profile["unchanged_per_unit_limits"]["highest_ssa_slot"]==want["limit"]==2047,"unmodified SSA bound")
 mod=types.ModuleType("frozen_ssa_checker_for_readonly_function_audit");mod.__file__="frozen/check.py"
 exec(compile(checker_raw,mod.__file__,"exec"),mod.__dict__)
 b=declarations(before);a=declarations(after)
 need(mod.highest_slot(before)==b["highest_slot"]==2055,"exact failed SSA")
 need(mod.highest_slot(after)==a["highest_slot"]==2047,"exact candidate SSA")
 need(b["typed_names"]-a["typed_names"]==8 and b["block_parameters"]-a["block_parameters"]==5 and b["instruction_outputs"]-a["instruction_outputs"]==3,"all eight declarations accounted")
 return {"schema":"r47.half-owned-query.ssa-expression-equivalence.v1","status":"PASS_EXACT_SOURCE_EQUIVALENCE_ONLY","before":pin(before),"after":pin(after),"changed_blocks":sorted(changed),"unchanged_blocks":len(ob)-len(changed),"predicates":proofs,"before_declarations":b,"after_declarations":a,"original_highest_ssa_slot_limit":2047,"ordered_calls":len(oldcalls),"all_other_block_bytes_identical":True,"whole_forward_inverse":True,"native_compiler_executed":False,"new_native_executed":False}
