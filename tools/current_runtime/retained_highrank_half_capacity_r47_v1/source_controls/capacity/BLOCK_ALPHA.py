"""Parse block-local HIA and identify exact alpha-equivalent non-entry blocks."""
import collections,hashlib,json,re
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
HEADER=re.compile(r"fn ("+NAME+r")\((.*)\) -> \((.*)\) effects\((.*)\) entry\(("+NAME+r")\)")
BLOCK=re.compile(r"block ("+NAME+r")\((.*)\)")
ASSIGN=re.compile(r"  (.*?) = ("+NAME+r"(?:\."+NAME+r")*)\(([^()]*)\)(.*)")
BRANCH=re.compile(r"  branch ("+NAME+r") ("+NAME+r")\(([^()]*)\) ("+NAME+r")\(([^()]*)\)")
JUMP=re.compile(r"  jump ("+NAME+r")\(([^()]*)\)")
RET=re.compile(r"  ret\(([^()]*)\)")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def typed(s,discard=False):
 if not s:return []
 if discard and s.startswith("("):need(s.endswith(")"),"parenthesized lhs");s=s[1:-1]
 out=[]
 for x in s.split(","):
  x=x.strip()
  if discard and x=="_":out.append(("_",None));continue
  m=re.fullmatch("("+NAME+"):("+NAME+")",x);need(m is not None,"typed declaration "+x);out.append(m.groups())
 return out
def arguments(s,values):
 if not s:return []
 out=[]
 for name in s.split(","):
  name=name.strip();need(re.fullmatch(NAME,name)is not None and name in values,"nonlocal or unparsed operand "+name);out.append(values[name])
 return out
def parse_function(raw):
 text=raw.decode("ascii");lines=text.splitlines();need(text.endswith("\nend\n")and lines[-1]=="end","whole function")
 h=HEADER.fullmatch(lines[0]);need(h is not None,"whole header")
 starts=[(i,BLOCK.fullmatch(line))for i,line in enumerate(lines)if line.startswith("block ")]
 need(starts and all(m is not None for _,m in starts),"whole blocks")
 blocks={};all_names=set()
 for k,(i,m)in enumerate(starts):
  label=m[1];need(label not in blocks,"unique label");last=starts[k+1][0]if k+1<len(starts)else len(lines)-1
  params=typed(m[2]);values={};instructions=[];terminal=None;rows=lines[i:last]
  for pos,(n,t)in enumerate(params):
   need(n!="_"and n not in values and n not in all_names,"unique named parameter")
   values[n]=("p",pos,t);all_names.add(n)
  for line_no,line in enumerate(rows[1:],i+2):
   need(terminal is None,"no instruction after terminator")
   a=ASSIGN.fullmatch(line)
   if a:
    outs=typed(a[1],True);args=arguments(a[3],values);attrs=a[4]
    if attrs:need(attrs.startswith(" {")and isinstance(json.loads(attrs),dict),"complete attribute object")
    op=a[2];ordinal=len(instructions);types=[]
    for pos,(n,t)in enumerate(outs):
     types.append(t)
     if n!="_":need(n not in values and n not in all_names,"unique result");values[n]=("v",ordinal,pos,t);all_names.add(n)
    instructions.append(dict(types=types,operation=op,arguments=args,attributes=attrs,line=line_no))
    continue
   b=BRANCH.fullmatch(line)
   if b:terminal=("branch",arguments(b[1],values)[0],b[2],arguments(b[3],values),b[4],arguments(b[5],values));continue
   j=JUMP.fullmatch(line)
   if j:terminal=("jump",j[1],arguments(j[2],values));continue
   r=RET.fullmatch(line)
   if r:terminal=("ret",arguments(r[1],values));continue
   need(line in("  unreachable","  trap"),"unsupported statement "+line);terminal=(line.strip(),)
  need(terminal is not None,"explicit terminator")
  blocks[label]=dict(params=params,instructions=instructions,terminal=terminal,text="\n".join(rows)+"\n")
 need(h[5]in blocks and typed(h[2])==blocks[h[5]]["params"],"formal entry binding")
 for b in blocks.values():
  term=b["terminal"];edges=[]
  if term[0]=="branch":edges=[(term[2],term[3]),(term[4],term[5])]
  elif term[0]=="jump":edges=[(term[1],term[2])]
  for target,args in edges:
   need(target in blocks and len(args)==len(blocks[target]["params"]),"edge arity")
   need([v[-1]for v in args]==[p[1]for p in blocks[target]["params"]],"edge types")
 return dict(header=lines[0],entry=h[5],name=h[1],blocks=blocks)
def normalized(block,aliases=None):
 aliases={}if aliases is None else aliases
 term=list(block["terminal"])
 if term[0]=="branch":term[2]=aliases.get(term[2],term[2]);term[4]=aliases.get(term[4],term[4])
 elif term[0]=="jump":term[1]=aliases.get(term[1],term[1])
 ins=[{k:v for k,v in x.items()if k!="line"}for x in block["instructions"]]
 return json.dumps(dict(parameters=[t for _,t in block["params"]],instructions=ins,terminal=term),sort_keys=True,separators=(",",":"))
def groups(parsed):
 keys={};rows=[]
 for name,block in parsed["blocks"].items():
  if name==parsed["entry"]:continue
  key=normalized(block)
  if key in keys:rows.append(dict(drop=name,keep=keys[key],instructions=len(block["instructions"]),source=pin(block["text"].encode()),canonical_source=pin(parsed["blocks"][keys[key]]["text"].encode())))
  else:keys[key]=name
 return rows
