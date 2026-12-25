import re

def guard_boundary(body,name,flags,protocol):
 head,rows=T.split_function(body);entry=re.search(r" entry\((\w+)\)$",head)[1];blocks={n:(p,l)for n,p,l in rows}
 params=blocks[entry][0];env={p:("argument",i,t)for i,(p,t)in enumerate(params)}
 if name=="indexed_add":env[params[7][0]]=("protocol",protocol)
 node=entry;seen=[];events=[]
 while True:
  assert node not in seen;seen.append(node);ps,lines=blocks[node]
  for line in lines[1:-1]:
   dst,ty,op,args,attrs,_=T.instruction(line);vals=[env[x]for x in args]
   if op=="call":
    callee=attrs["function"]
    if callee=="valid_f32":
     v=vals[1];assert v[0]=="argument"and v[1]in flags;env[dst]=("guard",v[1],flags[v[1]])
     events.append(["valid_f32",v[1],"nonzero"if flags[v[1]]else"zero"])
    elif callee=="terror":assert vals[1][0]=="constant";events.append(["terror",vals[1][2]]);env[dst]=("constant","u64",0)
    else:return dict(accepted=True,events=events,first_body_call=callee,paths=seen)
   elif op=="const":env[dst]=("constant",ty,attrs["value"])
   elif op in("compare.eq","compare.ne"):
    a,b=vals
    if a[0]=="guard":assert b==("constant","u64",0);eq=not a[2]
    elif a[0]=="protocol":assert b[0]=="constant"and b[2]in(39,40);eq=a[1]==b[2]
    else:assert a[0]==b[0]=="constant";eq=a==b
    env[dst]=eq if op=="compare.eq"else not eq
   elif op=="bool.and":assert all(type(x)is bool for x in vals);env[dst]=vals[0]and vals[1]
   else:raise AssertionError(("unexpected prefix operation",name,node,line))
  term=T.parse_terminator(lines[-1])
  if term["kind"]=="ret":
   assert [env[x]for x in term["args"]]==[("constant","u64",0)]
   return dict(accepted=False,events=events,first_body_call=None,paths=seen)
  if term["kind"]=="branch":
   cond=env[term["condition"]];assert type(cond)is bool;dest,args=term["edges"][0 if cond else 1]
  else:dest,args=term["edges"][0]
  values=[env[x]for x in args];target=blocks[dest][0];assert len(values)==len(target)
  env=dict(zip((p for p,t in target),values));node=dest
