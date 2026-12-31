"""Prove one unreachable-block deletion and inspect complete native CFGs.
Keyword-shaped SSA identifiers are contextual in the pinned native parser.
This verifier does not blacklist them and does not execute the native compiler.
"""
import copy,hashlib,json,re
NAME=rb"[A-Za-z_][A-Za-z_0-9]*"
HEADER=re.compile(rb"fn ("+NAME+rb")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(("+NAME+rb")\)\n")
BLOCK=re.compile(rb"^block ("+NAME+rb")\(([^\n]*)\)\n",re.M)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def inspect(raw):
 need(type(raw)is bytes and raw.endswith(b"\nend\n"),"complete defined function")
 h=HEADER.match(raw);need(h is not None,"complete function header")
 matches=list(BLOCK.finditer(raw));need(matches and matches[0].start()==h.end(),"first complete block after header")
 stop=len(raw)-4;blocks={};order=[];edges={};declarations={}
 for i,m in enumerate(matches):
  name=m[1].decode();need(name not in blocks,"unique block label")
  end=matches[i+1].start()if i+1<len(matches)else stop
  body=raw[m.start():end];lines=body.splitlines()
  need(len(lines)>=2 and all(l.startswith(b"  ")for l in lines[1:]),"complete block lines")
  term=lines[-1].strip();targets=[]
  if term.startswith(b"jump "):
   j=re.fullmatch(rb"jump ("+NAME+rb")\(([^)]*)\)",term);need(j is not None,"whole jump")
   targets=[j[1].decode()]
  elif term.startswith(b"branch "):
   j=re.fullmatch(rb"branch ("+NAME+rb") ("+NAME+rb")\(([^)]*)\) ("+NAME+rb")\(([^)]*)\)",term)
   need(j is not None,"whole branch");targets=[j[2].decode(),j[4].decode()]
  elif term.startswith(b"ret("):
   need(re.fullmatch(rb"ret\([^)]*\)",term)is not None,"whole return")
  else:need(re.fullmatch(rb'trap\(\) \{[^\n]*\}',term)is not None,"whole trap terminal")
  blocks[name]=body;order.append(name);edges[name]=targets
  for line in lines[1:-1]:need(b" = "in line,"every nonterminal is a declared instruction")
  declarations[name]=m[2].decode()
 need(h[5].decode()in blocks,"entry block is defined")
 need(all(t in blocks for ts in edges.values()for t in ts),"all CFG targets defined")
 entry=h[5].decode();seen=set();pending=[entry]
 while pending:
  name=pending.pop()
  if name in seen:continue
  seen.add(name);pending.extend(edges[name])
 return dict(function=h[1].decode(),entry=entry,header=raw[:h.end()],blocks=blocks,order=order,
  edges=edges,reachable=[n for n in order if n in seen],unreachable=[n for n in order if n not in seen],
  incoming={n:sum(n==t for ts in edges.values()for t in ts)for n in order},
  parameters=declarations)
def summary(x):
 return dict(function=x["function"],entry=x["entry"],blocks=len(x["blocks"]),order=x["order"],edges=x["edges"],
  incoming=x["incoming"],reachable=x["reachable"],unreachable=x["unreachable"],
  block_identities={n:pin(b)for n,b in x["blocks"].items()})
def verify(S):
 need(S["schema"]=="r47.native-complex-leaf-cfg-repair.v1","fixed repair schema")
 before=S["before"]["whole_utf8"].encode();after=S["after"]["whole_utf8"].encode()
 need(pin(before)==ident(S["before"])and pin(after)==ident(S["after"]),"whole function endpoints")
 need(len(S["exact_edits"])==1,"one exact deletion")
 e=S["exact_edits"][0];removed=e["before"].encode()
 need(e["after"]=="" and before.count(removed)==1 and before[e["offset"]:e["offset"]+len(removed)]==removed,"single exact block at original offset")
 need(before.replace(removed,b"",1)==after and after[:e["offset"]]+removed+after[e["offset"]:]==before,"whole forward and inverse")
 a,b=inspect(before),inspect(after)
 need(a["function"]==b["function"]==S["function"]and a["header"]==b["header"],"original ABI/entry bytes")
 need(a["unreachable"]==S["deleted_unreachable_blocks"]==["good"]and not b["unreachable"],"only the deleted block is unreachable")
 need(a["incoming"]["good"]==0 and removed==a["blocks"]["good"],"no incoming edge and complete deleted block")
 need(a["reachable"]==b["reachable"]==S["reachable_blocks"],"same entire reachable set/order")
 need(set(a["blocks"])-{"good"}==set(b["blocks"]),"no other block added or deleted")
 for name in b["blocks"]:
  need(a["blocks"][name]==b["blocks"][name]and a["edges"][name]==b["edges"][name],"every reachable block byte and outgoing edge equal")
 need(before.count(b" = ")-after.count(b" = ")==1,"one dead constant removed")
 need(re.findall(rb'"function"\s*:\s*"[^"]+"',before)==re.findall(rb'"function"\s*:\s*"[^"]+"',after),"all calls same ordered bytes")
 return dict(status="PASS_COMPLETE_UNREACHABLE_BLOCK_REMOVAL_EQUIVALENCE",before=pin(before),after=pin(after),
  before_cfg=summary(a),after_cfg=summary(b),deleted_block=pin(removed),all_reachable_block_bytes_identical=True,
  all_reachable_effects_calls_returns_and_edges_identical=True,whole_function_inverse=True,
  contextual_end_identifiers_unchanged=True,scope="All executions entering the declared entry follow identical complete reachable blocks; no historical/native qualification is transferred.",
  compiler_executed=False,native_executed=False)
def all_cfg(builder,runtime,units):
 agg=builder.parse_source(runtime);rows=[];bad=[]
 def collect(scope,unit,parsed):
  for name,body in parsed["definitions"].items():
   x=inspect(body);row=dict(scope=scope,unit=unit,**summary(x),source=pin(body));rows.append(row)
   if x["unreachable"]:bad.append(dict(scope=scope,unit=unit,function=name,unreachable=x["unreachable"]))
 collect("aggregate",None,agg)
 for entry,raw,parsed in units:
  check=builder.parse_source(raw,unit=True);need(check["definitions"]==parsed["definitions"],"whole native unit parse")
  collect("unit",entry["name"],check)
 need(len(units)==64,"all original64 units")
 return dict(status="FAIL_NATIVE_CFG_REACHABILITY"if bad else"PASS_ALL_NATIVE_CFG_REACHABILITY",
  aggregate_functions=len(agg["definitions"]),unit_function_instances=sum(r["scope"]=="unit"for r in rows),
  units=64,violations=bad,rows=rows,compiler_executed=False,native_executed=False,
  same_pinned_native_check_graph_requires_every_declared_block_reachable=True)
def negative_controls(S):
 good=verify(S);a=S["before"]["whole_utf8"];b=S["after"]["whole_utf8"];results=[]
 def attempt(label,after):
  t=copy.deepcopy(S);t["after"]={"whole_utf8":after,**pin(after.encode())}
  try:verify(t)
  except (ValueError,KeyError)as e:results.append(dict(name=label,rejected=True,error=str(e)))
  else:raise ValueError("mutation accepted: "+label)
 attempt("change-live-constant",b.replace('"value":65536','"value":65535',1))
 attempt("redirect-live-edge",b.replace("binding(ds,dnode) bad()","binding(ds,dnode) retains(ds,dnode)",1))
 attempt("delete-live-block",b[:b.index("block bad()")]+"end\n")
 attempt("retain-unreachable-block",a)
 attempt("change-return",b.replace("ret(holds_valid)","ret(rnode)",1))
 dead=inspect(a.encode());need(dead["unreachable"]==["good"],"original dead-block negative")
 inserted=b[:-4]+"block cfg_unreachable()\n  cfg_dead:u64 = const() {\"value\":0}\n  ret(cfg_dead)\nend\n"
 inserted_cfg=inspect(inserted.encode())
 need(inserted_cfg["unreachable"]==["cfg_unreachable"]and inserted_cfg["reachable"]==inspect(b.encode())["reachable"],"independent CFG checker detects newly inserted dead block")
 dangling=b.replace("fields(s,node) bad()","cfg_missing(s,node) bad()",1)
 need(dangling!=b,"exact dangling-edge mutation")
 try:inspect(dangling.encode())
 except ValueError as e:edge_error=str(e)
 else:raise ValueError("independent CFG checker accepted undefined edge")
 return dict(status="PASS_CFG_REPAIR_NEGATIVE_CONTROLS",negative_controls=results,original_dead_block_detected=True,count=len(results),
  independent_CFG_controls=[dict(name="new-dead-block",detected=True,unreachable=inserted_cfg["unreachable"]),dict(name="undefined-target",rejected=True,error=edge_error)])
