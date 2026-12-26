import copy,hashlib,json,re
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pnames(s):
 if not s:return []
 out=[]
 for item in s.split(","):
  m=re.fullmatch(r"(\w+):(readbuf|mutbuf|u64|bool|f32|f64)",item);assert m,("parameter",item)
  out.append((m[1],m[2]))
 assert len(dict(out))==len(out)
 return out
def arguments(s):return s.split(",")if s else[]
def one_instruction(line):
 m=re.fullmatch(r"  (\w+:\w+(?:,\w+:\w+)*) = ([\w.]+)\(([^()]*)\)(?: (.*))?",line);assert m,("instruction",line)
 lhs,op,args,rawattrs=m.groups();outputs=[tuple(x.split(":"))for x in lhs.split(",")];assert 1<=len(outputs)<=3
 assert len({n for n,t in outputs})==len(outputs)
 assert len(outputs)==1 or op=="call",("multiple outputs require a call",line)
 result=dict(outputs=outputs,op=op,args=arguments(args),attrs=json.loads(rawattrs)if rawattrs else{},rawattrs=rawattrs,line=line)
 if len(outputs)==1:result.update(dst=outputs[0][0],type=outputs[0][1])
 return result
def one_term(line):
 m=re.fullmatch(r"  ret\(([^()]*)\)",line)
 if m:return dict(kind="ret",values=arguments(m[1]))
 m=re.fullmatch(r"  jump (\w+)\(([^()]*)\)",line)
 if m:return dict(kind="jump",edges=[(m[1],arguments(m[2]))])
 m=re.fullmatch(r"  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)",line);assert m,("terminator",line)
 return dict(kind="branch",condition=m[1],edges=[(m[2],arguments(m[3])),(m[4],arguments(m[5]))])
def parse_whole(text):
 assert text.endswith("\nend\n")
 lines=text.splitlines();h=lines[0]
 m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) entry\((\w+)\)",h);assert m,h
 fn,hps,hrets,heffects,entry=m.groups();blocks={};order=[];i=1
 while i<len(lines)-1:
  bm=re.fullmatch(r"block (\w+)\(([^()]*)\)",lines[i]);assert bm,lines[i]
  bn=bm[1];assert bn not in blocks;ps=pnames(bm[2]);start=i;i+=1
  while i<len(lines)-1 and not lines[i].startswith("block "):i+=1
  raw=lines[start:i];assert len(raw)>=2
  ops=[one_instruction(z)for z in raw[1:-1]];term=one_term(raw[-1]);env=dict(ps)
  for op in ops:
   assert set(op["args"])<=set(env)and all(dst not in env for dst,ty in op["outputs"]),(fn,bn,op)
   if op["op"]=="const":
    assert len(op["outputs"])==1 and not op["args"]and set(op["attrs"])=={"value"}
    v=op["attrs"]["value"];assert(op["type"]=="u64"and type(v)is int and 0<=v<2**64)or(op["type"]=="bool"and type(v)is bool)
   for dst,ty in op["outputs"]:env[dst]=ty
  if term["kind"]=="ret":
   assert [env[v]for v in term["values"]]==arguments(hrets),(fn,bn,"return")
  else:
   if term["kind"]=="branch":assert env[term["condition"]]=="bool"
   for d,a in term["edges"]:assert set(a)<=set(env)
  blocks[bn]=dict(name=bn,params=ps,ops=ops,term=term,raw="\n".join(raw)+"\n",types=env);order.append(bn)
 assert lines[-1]=="end"and entry in blocks and blocks[entry]["params"]==pnames(hps)
 for bn,b in blocks.items():
  for d,a in b["term"].get("edges",[]):
   assert d in blocks and[b["types"][v]for v in a]==[ty for p,ty in blocks[d]["params"]],(fn,bn,d,"typed edge")
 reached={entry};todo=[entry];pred={n:set()for n in blocks}
 for n,b in blocks.items():
  for d,a in b["term"].get("edges",[]):pred[d].add(n)
 while todo:
  n=todo.pop()
  for d,a in blocks[n]["term"].get("edges",[]):
   if d not in reached:reached.add(d);todo.append(d)
 dom={n:({entry}if n==entry else set(reached))for n in reached}
 while True:
  old=copy.deepcopy(dom)
  for n in reached-{entry}:
   pp=pred[n]&reached;assert pp
   dom[n]={n}|set.intersection(*(old[p]for p in pp))
  if old==dom:break
 return dict(name=fn,header=h,entry=entry,params=pnames(hps),returns=arguments(hrets),effects=arguments(heffects),order=order,blocks=blocks,reachable=sorted(reached),dominators={n:sorted(v)for n,v in dom.items()})



