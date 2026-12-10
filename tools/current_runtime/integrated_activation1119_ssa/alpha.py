#!/usr/bin/env python3
"""Deterministic function-wide SSA naming with a lossless block-local inverse."""
import collections,json,re
NAME=r"[A-Za-z_][A-Za-z_0-9]*"
HEADER=re.compile(r"fn ("+NAME+r")\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(("+NAME+r")\)\n")
BLOCK=re.compile(r"block ("+NAME+r")\(([^)]*)\)\n")
INSTRUCTION=re.compile(r"  ("+NAME+r"):("+NAME+r") = ("+NAME+r"(?:\."+NAME+r")*)\(([^)]*)\)([^\n]*)\n")
VOID=re.compile(r"  _ = ("+NAME+r"(?:\."+NAME+r")*)\(([^)]*)\)([^\n]*)\n")
BRANCH=re.compile(r"  branch ("+NAME+r") ("+NAME+r")\(([^)]*)\) ("+NAME+r")\(([^)]*)\)\n")
JUMP=re.compile(r"  jump ("+NAME+r")\(([^)]*)\)\n")
RETURN=re.compile(r"  ret\(([^)]*)\)\n")
def need(ok,message):
 if not ok:raise ValueError(message)
def fields(raw):
 if not raw:return []
 result=[]
 for item in raw.split(","):
  need(re.fullmatch(NAME+":"+NAME,item) is not None,"exact typed variable")
  result.append(tuple(item.split(":")))
 return result
def arguments(raw):
 if not raw:return []
 out=raw.split(",");need(all(re.fullmatch(NAME,x) for x in out),"only variable operands");return out
def parse(body,signatures=None):
 text=body.decode("ascii");header=HEADER.match(text)
 need(header is not None and text.endswith("end\n"),"complete native function envelope")
 matches=list(re.finditer(r"(?m)^block "+NAME+r"\([^\n]*\)\n",text))
 need(matches and matches[0].start()==header.end(),"no bytes before first block")
 blocks=[];names=set()
 for i,match in enumerate(matches):
  end=matches[i+1].start() if i+1<len(matches) else len(text)-4
  raw=text[match.start():end];lines=raw.splitlines(keepends=True);bh=BLOCK.fullmatch(lines[0])
  name=bh[1];need(name not in names,"unique block target");names.add(name)
  params=fields(bh[2]);need(len({v for v,t in params})==len(params),"unambiguous original block parameters")
  values=dict(params);defs=[dict(name=v,type=t,kind="parameter") for v,t in params];records=[]
  terminal=False
  for line in lines[1:]:
   need(not terminal,"no instructions after a terminal")
   if im:=INSTRUCTION.fullmatch(line):
    target,kind,op,args,attributes=im.groups();used=arguments(args)
    need(target not in values,"unambiguous original same-block definition")
    need(all(v in values for v in used),"no cross-block free or forward references")
    if op=="call":
     attr=json.loads(attributes);need(set(attr)=={"function"},"exact native call target attribute")
     if signatures is not None:
      need(attr["function"] in signatures,"declared original call")
      sig=signatures[attr["function"]]
      need(tuple(values[v] for v in used)==sig[0] and (kind,)==sig[1],"complete original call ABI")
    records.append(("instruction",im.groups(),line))
    values[target]=kind;defs.append(dict(name=target,type=kind,kind="instruction"))
   elif vm:=VOID.fullmatch(line):
    op,args,attributes=vm.groups();used=arguments(args)
    need(all(v in values for v in used),"no free or forward operand in a void instruction")
    if op=="call" and signatures is not None:
     attr=json.loads(attributes);need(set(attr)=={"function"} and attr["function"] in signatures,"declared void call")
     sig=signatures[attr["function"]]
     need(tuple(values[v] for v in used)==sig[0] and sig[1]==(),"complete void call ABI")
    records.append(("void",vm.groups(),line))
   elif bm:=BRANCH.fullmatch(line):
    condition,left,la,right,ra=bm.groups()
    need(condition in values and values[condition]=="bool","local boolean branch condition")
    for a in (arguments(la),arguments(ra)):need(all(v in values for v in a),"no cross-block branch free reference")
    records.append(("branch",bm.groups(),line));terminal=True
   elif jm:=JUMP.fullmatch(line):
    target,args=jm.groups();need(all(v in values for v in arguments(args)),"no cross-block jump free reference")
    records.append(("jump",jm.groups(),line));terminal=True
   elif rm:=RETURN.fullmatch(line):
    used=arguments(rm[1]);need(all(v in values for v in used),"no cross-block return free reference")
    results=tuple(header[3].split(",")) if header[3] else ()
    need(tuple(values[v] for v in used)==results,"unchanged complete return ABI")
    records.append(("return",rm.groups(),line));terminal=True
   else:raise ValueError("unparsed block instruction or terminal: "+line)
  need(terminal,"one terminal in each block")
  blocks.append(dict(name=name,parameters=params,definitions=defs,records=records,values=values,raw=raw))
 by_name={b["name"]:b for b in blocks}
 need(header[5] in by_name and blocks[0]["name"]==header[5],"exact first entry block")
 need(tuple(t for n,t in fields(header[2]))==tuple(t for n,t in blocks[0]["parameters"]),"unchanged entry ABI")
 for block in blocks:
  kind,data,_=block["records"][-1]
  edges=[(data[1],data[2]),(data[3],data[4])] if kind=="branch" else [(data[0],data[1])] if kind=="jump" else []
  for target,args in edges:
   need(target in by_name,"declared branch target")
   need(tuple(block["values"][v] for v in arguments(args))==tuple(t for v,t in by_name[target]["parameters"]),
        "complete unchanged branch and block parameter ABI")
 return dict(header=header[0],name=header[1],blocks=blocks,text=text)
def map_args(raw,mapping):
 return ",".join(mapping.get(v,v) for v in arguments(raw))
def rewrite(parsed,maps):
 pieces=[parsed["header"]]
 for block in parsed["blocks"]:
  mapping=maps.get(block["name"],{})
  pieces.append("block "+block["name"]+"("+",".join(mapping.get(v,v)+":"+t for v,t in block["parameters"])+")\n")
  for kind,data,original in block["records"]:
   if kind=="instruction":
    target,typ,op,args,attributes=data
    line="  "+mapping.get(target,target)+":"+typ+" = "+op+"("+map_args(args,mapping)+")"+attributes+"\n"
   elif kind=="void":
    op,args,attributes=data
    line="  _ = "+op+"("+map_args(args,mapping)+")"+attributes+"\n"
   elif kind=="branch":
    condition,left,la,right,ra=data
    line="  branch "+mapping.get(condition,condition)+" "+left+"("+map_args(la,mapping)+") "+right+"("+map_args(ra,mapping)+")\n"
   elif kind=="jump":
    target,args=data;line="  jump "+target+"("+map_args(args,mapping)+")\n"
   else:line="  ret("+map_args(data[0],mapping)+")\n"
   pieces.append(line)
 pieces.append("end\n")
 result="".join(pieces).encode("ascii")
 if not maps:need(result==parsed["text"].encode("ascii"),"lossless complete original lexical reconstruction")
 return result
def signature_table(bodies):
 result={}
 for name,body in bodies.items():
  header=HEADER.match(body.decode("ascii"));need(header is not None and name==header[1],"whole named header")
  result[name]=(tuple(t for v,t in fields(header[2])),tuple(header[3].split(",")) if header[3] else ())
 return result
def audit(body,signatures=None,global_unique=True):
 parsed=parse(body,signatures);rewrite(parsed,{})
 definitions=[dict(block=b["name"],**d) for b in parsed["blocks"] for d in b["definitions"]]
 counts=collections.Counter(d["name"] for d in definitions)
 duplicate=sorted(n for n,c in counts.items() if c>1)
 if global_unique:need(not duplicate,"function-wide SSA names, including every block parameter, must be unique")
 return dict(function=parsed["name"],blocks=len(parsed["blocks"]),definitions=len(definitions),
             duplicate_names=duplicate,duplicate_definitions=[d for d in definitions if d["name"] in duplicate])
def normalize(body,signatures=None):
 parsed=parse(body,signatures);rewrite(parsed,{})
 reserved={d["name"] for b in parsed["blocks"] for d in b["definitions"]}
 seen=set();maps={};rows=[]
 for block in parsed["blocks"]:
  mapping={}
  for definition in block["definitions"]:
   name=definition["name"]
   if name in seen:
    stem="ssa_"+block["name"]+"_"+name;new=stem;number=0
    while new in reserved:
     number+=1;new=stem+"_"+str(number)
    reserved.add(new);mapping[name]=new
    rows.append(dict(block=block["name"],before=name,after=new,type=definition["type"],kind=definition["kind"]))
   seen.add(name)
  if mapping:maps[block["name"]]=mapping
 changed=rewrite(parsed,maps);audit(changed,signatures,True)
 need(restore(changed,rows,signatures)==body,"complete alpha inverse without instruction or control flow changes")
 return changed,rows
def restore(body,rows,signatures=None):
 parsed=parse(body,signatures);maps={}
 for row in rows:
  need(set(row)=={"block","before","after","type","kind"},"complete alpha mapping fields")
  mapping=maps.setdefault(row["block"],{})
  need(row["after"] not in mapping and row["before"] not in mapping.values(),"injective per-block alpha mapping")
  mapping[row["after"]]=row["before"]
 blocks={b["name"]:b for b in parsed["blocks"]}
 for row in rows:
  need(row["block"] in blocks,"mapped actual block")
  defs=blocks[row["block"]]["definitions"]
  need(sum(d["name"]==row["after"] and d["type"]==row["type"] and d["kind"]==row["kind"] for d in defs)==1,
       "mapping names an exact actual variable definition")
 result=rewrite(parsed,maps);parse(result,signatures)
 return result
