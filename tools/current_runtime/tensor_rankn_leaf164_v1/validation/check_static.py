#!/usr/bin/env python3
"""Static names/types/whole inverse checks only; no HIA interpreter or compiler."""
from pathlib import Path
import hashlib,json,re
P=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(t):
 b=t.encode();return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
raw=(P/"static-input.json").read_bytes()
need(sha(raw)=="db8260a0c02ebad45abf64b21cb2ff4b18582f1e4b8fd9ba850f44eb3bfcd78d","frozen static input")
v=json.loads(raw);sigs=v["all_function_signatures"]
def inverse(item):
 old=item["before"];new=item["after"]
 need(pin(old["text"])=={k:old[k] for k in ("bytes","sha256","git_blob_sha1")},"whole before pin")
 need(pin(new["text"])=={k:new[k] for k in ("bytes","sha256","git_blob_sha1")},"whole after pin")
 cur=old["text"]
 for e in item["edits"]:
  need(e["count"]==1 and cur.count(e["before"])==1,"one complete forward");cur=cur.replace(e["before"],e["after"],1)
 need(cur==new["text"],"full forward endpoint")
 for e in reversed(item["edits"]):
  need(cur.count(e["after"])==1,"one complete inverse");cur=cur.replace(e["after"],e["before"],1)
 need(cur==old["text"],"full inverse endpoint")
for item in v["changes"]:inverse(item)
for item in v["copied_module_derivations"].values():inverse(item)
modules={x["name"]:x["after"]["text"] for x in v["changes"]}|v["added"]
need(len(v["changes"])==9 and len(v["added"])==12 and len(modules)==21 and len(sigs)==1505,"whole declared populations")
def params(raw):
 if not raw:return []
 pairs=[p.split(":") for p in raw.split(",")]
 need(all(len(x)==2 for x in pairs),"typed parameter list")
 return [tuple(p) for p in pairs]
def args(raw):return [] if not raw else raw.split(",")
totals=dict(functions=0,blocks=0,instructions=0,calls=0,terminators=0)
per_function={}
for name,text in modules.items():
 lines=text.splitlines();head=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",lines[0])
 need(head is not None and head[1]==name and lines[-1]=="end","complete function form "+name)
 need(dict(parameters=[t for _,t in params(head[2])],returns=args(head[3]))==sigs[name],"exact function signature "+name)
 need(len(params(head[2]))<=16 and len(args(head[3]))<=3,"original signature limits")
 need(set(head[4].split(","))=={"read","write","trap"},"complete original effect class")
 blocks={};ordered=[];current=None
 for line in lines[1:-1]:
  b=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if b:
   need(b[1] not in blocks,"unique block "+name+"/"+b[1]);current=b[1];ordered.append(current);blocks[current]=dict(params=params(b[2]),lines=[])
  else:
   need(current is not None and line.startswith("  ") and line.strip(),"nonempty instruction inside block")
   blocks[current]["lines"].append(line.strip())
 need(head[5] in blocks and blocks[head[5]]["params"]==params(head[2]),"entry exact parameter list "+name)
 need(len(blocks)<=256 and len(text.encode())<=1048576,"unchanged source/block limits")
 fstats=dict(blocks=len(blocks),instructions=0,calls=0,terminators=0)
 for label,b in blocks.items():
  variables=dict(b["params"]);need(len(variables)==len(b["params"]) and len(variables)<=16,"block parameter uniqueness/limit")
  need(b["lines"],"nonempty block")
  def types(values):
   need(all(x in variables for x in values),"block-local defined values "+name+"/"+label+" "+str(values))
   return [variables[x] for x in values]
  def edge(target,values):
   need(target in blocks,"existing branch target "+name+"/"+target)
   need(types(values)==[t for _,t in blocks[target]["params"]],"typed edge "+name+"/"+label+"->"+target)
  for i,line in enumerate(b["lines"]):
   ins=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
   if ins:
    need(i<len(b["lines"])-1,"block must end in terminator")
    var,typ,op,rawargs,meta=ins.groups();argv=args(rawargs);aty=types(argv)
    need(var not in variables,"unique block SSA definition")
    if op=="call":
     data=json.loads(meta);target=data["function"];need(target in sigs,"new call resolved internally")
     need(aty==sigs[target]["parameters"] and [typ]==sigs[target]["returns"],"call signature "+name+"->"+target)
     fstats["calls"]+=1
    elif op=="const":
     data=json.loads(meta);need(not argv and typ=="u64" and type(data["value"]) is int and 0<=data["value"]<2**64,"exact uint64 constant")
    elif op.startswith("compare."):
     need(typ=="bool" and len(aty)==2 and aty[0]==aty[1],"typed comparison")
    elif op.startswith("bool."):
     need(typ=="bool" and len(aty) in (1,2) and set(aty)=={"bool"},"typed boolean")
    elif op=="select":
     need(len(aty)==3 and aty[0]=="bool" and aty[1:]==[typ,typ],"typed select")
    else:
     need(op.startswith(("int.","bit.")) and typ=="u64" and len(aty) in (1,2) and set(aty)=={"u64"},"known complete unsigned operation "+op)
    variables[var]=typ;fstats["instructions"]+=1;continue
   need(i==len(b["lines"])-1,"terminator only at final line")
   branch=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
   jump=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
   ret=re.fullmatch(r"ret\(([^)]*)\)",line)
   if branch:
    need(types([branch[1]])==["bool"],"boolean branch condition");edge(branch[2],args(branch[3]));edge(branch[4],args(branch[5]))
   elif jump:edge(jump[1],args(jump[2]))
   else:need(ret is not None and types(args(ret[1]))==sigs[name]["returns"],"typed full function return")
   fstats["terminators"]+=1
 need(fstats["terminators"]==len(blocks),"all blocks terminate")
 per_function[name]=dict(**pin(text),**fstats)
 totals["functions"]+=1
 for k in fstats:totals[k]+=fstats[k]
need("rankn_descriptor_valid" not in v["added"] and all(x["name"]!="rankn_descriptor_valid" for x in v["changes"]),"original noAD validator untouched")
need("rankn_lookup" not in v["added"] and all(x["name"]!="rankn_lookup" for x in v["changes"]),"original 147 lookup untouched")
need(all(x["name"] not in ("rankn_fill_tensor","rankn_fill_address","data_alias") for x in v["changes"]),"exact numerical fill/address/data_alias bodies untouched")
result=dict(schema="runtime-rankn-leaf164-inactive-static-check-v2",status="PASS_STATIC_WHOLE_INVERSES_AND_LOCAL_SSA_TYPES_ONLY",input_sha256=sha(raw),parent=v["parent"],candidate=v["candidate"],changed_parent_functions=9,new_functions=12,unchanged_parent_functions=1484,complete_old_support_call_sites=len(v["unchanged_external_support_calls"]),whole_changed_edits=sum(len(x["edits"]) for x in v["changes"]),whole_copied_edits=sum(len(x["edits"]) for x in v["copied_module_derivations"].values()),totals=totals,modules=per_function,no_HIA_interpretation=True,no_fixed_parser_or_compiler_execution=True,no_Tensor_or_Torch_execution=True,body_status="INACTIVE_PROPOSAL_NOT_SOURCE_QUALIFIED",remaining=["Independent semantic review of full Owner/graph/AD closure remains required.","Half/BF16 AD views are not represented by this strict leaf class.","No native proof of allocation failure or error transaction rollback is granted."])
out=P/"static-report.json"
with out.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(dict(status=result["status"],report=pin(out.read_text()),totals=totals),sort_keys=True))
