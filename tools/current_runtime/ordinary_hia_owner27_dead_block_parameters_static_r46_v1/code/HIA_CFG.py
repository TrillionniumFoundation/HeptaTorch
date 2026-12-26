"""Lossless parser for the pinned HIA text grammar; no execution or optimization."""
import hashlib,re
NAME=rb"[A-Za-z_][A-Za-z_0-9]*"
HEADER=re.compile(rb"fn ("+NAME+rb")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(("+NAME+rb")\))\n")
BLOCK=re.compile(rb"block ("+NAME+rb")\(([^\n]*)\)\n")
OP=re.compile(rb"  (.+) = ("+NAME+rb"(?:\."+NAME+rb")*)\(([^\n()]*)\)([^\n]*)\n")
BRANCH=re.compile(rb"  branch ("+NAME+rb") ("+NAME+rb")\(([^\n()]*)\) ("+NAME+rb")\(([^\n()]*)\)\n")
JUMP=re.compile(rb"  jump ("+NAME+rb")\(([^\n()]*)\)\n")
RET=re.compile(rb"  ret\(([^\n()]*)\)\n")
def need(v,msg):
 if not v:raise ValueError(msg)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def names(raw):
 out=raw.split(b",")if raw else[]
 need(all(re.fullmatch(NAME,x)for x in out),"non-variable operand")
 return tuple(x.decode("ascii")for x in out)
def parameters(raw):
 parts=raw.split(b",")if raw else[]
 need(all(re.fullmatch(NAME+rb":"+NAME,x)for x in parts),"invalid typed parameter")
 pairs=tuple(tuple(x.decode("ascii").split(":"))for x in parts)
 need(len({n for n,t in pairs})==len(pairs),"duplicate parameter")
 return pairs
def outputs(raw):
 if raw==b"_":return ()
 if raw.startswith(b"(")and raw.endswith(b")"):raw=raw[1:-1]
 return parameters(raw)
def terminal(raw):
 m=BRANCH.fullmatch(raw)
 if m:return dict(kind="branch",condition=m[1].decode(),returns=(),edges=(
  dict(target=m[2].decode(),args=names(m[3]),span=m.span(3)),
  dict(target=m[4].decode(),args=names(m[5]),span=m.span(5))),raw=raw)
 m=JUMP.fullmatch(raw)
 if m:return dict(kind="jump",condition=None,returns=(),edges=(dict(target=m[1].decode(),args=names(m[2]),span=m.span(2)),),raw=raw)
 m=RET.fullmatch(raw)
 if m:return dict(kind="ret",condition=None,returns=names(m[1]),edges=(),raw=raw)
 raise ValueError("unsupported terminator: "+repr(raw))
def function(raw):
 lines=raw.splitlines(keepends=True)
 need(lines and lines[-1]==b"end\n","function framing")
 h=HEADER.fullmatch(lines[0]);need(h is not None and h[5]!=b"external()","definition header")
 entry=h[6].decode();blocks=[];current=None;at=len(lines[0]);definitions={};uses=[]
 for line in lines[1:-1]:
  bh=BLOCK.fullmatch(line)
  if bh:
   if current is not None:need(current["term"]is not None,"missing terminator")
   current=dict(name=bh[1].decode(),params=parameters(bh[2]),param_span=(at+bh.start(2),at+bh.end(2)),header=line,ops=[],term=None,term_offset=None)
   need(all(b["name"]!=current["name"]for b in blocks),"duplicate block")
   blocks.append(current)
   for n,t in current["params"]:
    need(n not in definitions,"function SSA redefinition "+n);definitions[n]=(current["name"],t,"parameter")
  else:
   need(current is not None and current["term"]is None,"instruction outside block or after terminator")
   op=OP.fullmatch(line)
   if op:
    defs=outputs(op[1]);args=names(op[3])
    for n,t in defs:
     need(n not in definitions,"function SSA redefinition "+n);definitions[n]=(current["name"],t,"operation")
    current["ops"].append(dict(raw=line,opcode=op[2].decode(),args=args,outputs=defs,attributes=op[4]))
    uses.extend(args)
   else:
    tm=terminal(line);current["term"]=tm;current["term_offset"]=at
    if tm["condition"]:uses.append(tm["condition"])
    uses.extend(tm["returns"])
    for edge in tm["edges"]:uses.extend(edge["args"])
  at+=len(line)
 need(blocks and all(b["term"]is not None for b in blocks),"empty or unterminated definition")
 by={b["name"]:b for b in blocks};need(entry in by,"absent entry")
 need(by[entry]["params"]==parameters(h[2]),"entry ABI names/types differ")
 need(set(uses)<=set(definitions),"undeclared SSA operands")
 result_types=tuple(x.decode()for x in h[3].split(b","))if h[3]else()
 for b in blocks:
  tm=b["term"]
  if tm["condition"]:need(definitions[tm["condition"]][1]=="bool","non-bool branch")
  if tm["kind"]=="ret":need(tuple(definitions[x][1]for x in tm["returns"])==result_types,"return types")
  for e in tm["edges"]:
   need(e["target"]in by,"unknown block")
   target=by[e["target"]]
   need(len(e["args"])==len(target["params"]),"edge arity")
   need(tuple(definitions[x][1]for x in e["args"])==tuple(t for n,t in target["params"]),"edge types")
 return dict(name=h[1].decode(),raw=raw,header=lines[0],entry=entry,blocks=blocks,by_name=by,definitions=definitions)
def owner(raw):
 need(type(raw)is bytes and raw.endswith(b"\n"),"immutable LF source")
 first=re.match(rb"hia-asm\.v1 hepta\.hia\.program\.v8 "+NAME+rb"\n",raw);need(first is not None,"program header")
 at=first.end()
 if raw[at:].startswith(b"exports("):
  en=raw.find(b")\n",at);need(en>=0,"exports");at=en+2
 definitions=[];spans=[];all_names=set()
 while at<len(raw):
  h=HEADER.match(raw,at);need(h is not None,"unknown top-level at "+str(at))
  name=h[1].decode();need(name not in all_names,"duplicate function");all_names.add(name)
  if h[5]==b"external()":at=h.end();continue
  end=raw.find(b"\nend\n",h.end());need(end>=0,"missing end")
  end+=5;f=function(raw[at:end]);definitions.append(f);spans.append((at,end,name));at=end
 need(at==len(raw)and definitions,"owner coverage")
 return dict(raw=raw,definitions=definitions,by_name={f["name"]:f for f in definitions},spans=spans)
def edit(raw,edits):
 out=raw;end=len(raw)+1
 for e in sorted(edits,key=lambda e:e["offset"],reverse=True):
  at=e["offset"];old=e["before"];new=e["after"]
  need(0<=at and at+len(old)<=end and out[at:at+len(old)]==old,"overlap or mismatched edit")
  out=out[:at]+new+out[at+len(old):];end=at
 return out
def nonfunctions(o):
 raw=o["raw"]
 for a,b,n in reversed(o["spans"]):raw=raw[:a]+b"@@FUNCTION:"+n.encode()+b"@@\n"+raw[b:]
 return raw
def terminal_skeleton(t):
 return edit(t["raw"],[dict(offset=e["span"][0],before=t["raw"][e["span"][0]:e["span"][1]],after=b"@EDGE_ARGS@")for e in t["edges"]])
