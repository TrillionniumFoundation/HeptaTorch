"""Conservative whole-source write obligations. OPEN until every address contract closes."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re

ASSIGN=re.compile(r'  (?:(\w+):(\w+)|(_)) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?\n')
EDGE=re.compile(r'  (?:jump (\w+)\(([^)]*)\)|branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\))\n')
BUFFER_TYPES={"mutbuf","readbuf"}
PRIMITIVES={"putw":1,"put4":1,"memory_fill":1,"typed_store":1,"typed_copy_from_wire":2,
            "so_uput":1,"so_fill_range":1,"so_copy_range":2,
            "rankn_copy_wire_bytes":2,"rankn_copy_buffer_bytes":2,
            "rankn_copy_same_buffer_bytes":2,"u1524_rankn_copy_within_owner":2}
def need(x,m):
 if not x:raise ValueError("write obligations: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def funcs(raw):
 out={}
 for m in re.finditer(rb'^fn (\w+)\([^\n]*entry\((\w+)\)\n[\s\S]*?^end\n',raw,re.M):
  n=m[1].decode();need(n not in out,"unique function "+n);out[n]=m[0]
 return out
def parse(name,body):
 text=body.decode("ascii");head=text.splitlines(True)[0]
 params=re.fullmatch(r'fn \w+\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n',head)
 need(params is not None,"complete header "+name)
 formals=[tuple(v.split(":")) for v in params[1].split(",") if v]
 matches=list(re.finditer(r'^block (\w+)\(([^\n]*)\)\n',text,re.M))
 nodes={};blocks={};calls=[];stores=[];edges=[];types={};operations=collections.Counter()
 for i,m in enumerate(matches):
  b=m[1];bp=[tuple(x.split(":"))for x in m[2].split(",")if x]
  blocks[b]=bp
  for v,t in bp:
   key=b+"."+v;nodes[key]=dict(kind="phi",incoming=[]);types[key]=t
  end=matches[i+1].start()if i+1<len(matches)else len(text)-4
  for line in text[m.end():end].splitlines(True):
   key=None
   am=ASSIGN.fullmatch(line)
   em=EDGE.fullmatch(line)
   if am:
    dst,kind,_,op,args,attrs=am.groups();args=[b+"."+x for x in args.split(",")if x]
    extra=json.loads(attrs)if attrs else {}
    operations[op]+=1
    if op.startswith("buffer."):
     need(op in ("buffer.len","buffer.load","buffer.store","buffer.fill_range","buffer.copy_range","buffer.move_within"),"explicit complete buffer operation classification: "+op)
    if dst:
     key=b+"."+dst;need(key not in nodes,"unique SSA in block");types[key]=kind
     nodes[key]=dict(kind="instruction",operation=op,arguments=args,attributes=extra)
    if op=="call":calls.append(dict(block=b,target=extra["function"],arguments=args,result=key))
    if op in ("buffer.store","buffer.fill_range","buffer.copy_range","buffer.move_within"):
     stores.append(dict(block=b,operation=op,arguments=args,line=line.rstrip()))
   elif em:
    if em[1]:branches=[(em[1],em[2])]
    else:branches=[(em[4],em[5]),(em[6],em[7])]
    for dest,args in branches:edges.append((b,dest,[b+"."+x for x in args.split(",")if x]))
   else:need(re.fullmatch(r'  ret\([^\n]*\)\n',line) is not None,"parsed every instruction "+name+" "+line.strip())
 for b,d,args in edges:
  need(d in blocks and len(args)==len(blocks[d]),"whole branch target/arity")
  for (v,_),a in zip(blocks[d],args):nodes[d+"."+v]["incoming"].append(a)
 entry=params[2];need(entry in blocks and len(formals)==len(blocks[entry]),"full entry arity")
 for i,((formal,t),(v,bt)) in enumerate(zip(formals,blocks[entry])):
  need(t==bt,"exact entry type");k=entry+"."+v
  need(not nodes[k]["incoming"],"entry has no incoming control flow")
  nodes[k]=dict(kind="argument",index=i,name=formal,type=t)
 aliases={k:set()for k,t in types.items()if t in BUFFER_TYPES}
 for i,((_,t),(v,_))in enumerate(zip(formals,blocks[entry])):
  if t in BUFFER_TYPES:aliases[entry+"."+v].add(i)
 for _ in range(len(aliases)+1):
  changed=False
  for k,current in aliases.items():
   node=nodes[k]
   if node["kind"]=="argument":continue
   if node["kind"]=="phi":refs=node["incoming"]
   else:
    need(node["operation"] in ("borrow.read","borrow.mut"),"explicit buffer alias source "+name+" "+node["operation"])
    refs=node["arguments"]
   val=set().union(*(aliases[r]for r in refs))
   if not val<=current:current.update(val);changed=True
  if not changed:break
 else:raise ValueError("buffer alias fixed point failed")
 need(all(aliases[k]for k in aliases),"all complete buffer origins")
 return dict(name=name,body_sha256=sha(body),formals=formals,entry=entry,nodes=nodes,
             calls=calls,stores=stores,operation_counts=dict(operations),buffer_aliases={k:sorted(v)for k,v in aliases.items()})
def collect(bodies,root):
 parsed={n:parse(n,b)for n,b in bodies.items()}
 reachable=set();todo=[root];missing=set()
 while todo:
  n=todo.pop()
  if n in reachable:continue
  if n not in parsed:missing.add(n);continue
  reachable.add(n);todo.extend(c["target"]for c in parsed[n]["calls"])
 need(not missing,"no omitted linked callee: "+repr(sorted(missing)))
 roles={n:{i:set()for i,(_,t)in enumerate(parsed[n]["formals"])if t in BUFFER_TYPES}for n in reachable}
 for i,label in enumerate(("wire","reply","state","scratch")):roles[root][i].add(label)
 for _ in range(10000):
  changed=False
  for n in reachable:
   p=parsed[n]
   for call in p["calls"]:
    callee=call["target"]
    need(len(call["arguments"])==len(parsed[callee]["formals"]),"exact full call arity "+n+" -> "+callee)
    for i,dest in roles[callee].items():
     key=call["arguments"][i];inds=p["buffer_aliases"].get(key)
     need(inds is not None,"exact buffer argument provenance")
     v=set().union(*(roles[n][j]for j in inds))
     if not v<=dest:dest.update(v);changed=True
  if not changed:break
 else:raise ValueError("buffer role fixed point failed")
 def operand_roles(n,key):
  return sorted(set().union(*(roles[n][i]for i in parsed[n]["buffer_aliases"][key])))
 def expression(n,key,depth=6,stack=()):
  if key in stack:return {"cycle":key}
  node=parsed[n]["nodes"][key]
  if depth==0:return {"node":key}
  if node["kind"]=="argument":return {"argument":node["index"],"name":node["name"]}
  if node["kind"]=="phi":
   values=[expression(n,x,depth-1,stack+(key,))for x in node["incoming"]]
   unique={json.dumps(x,sort_keys=True):x for x in values}
   return next(iter(unique.values())) if len(unique)==1 else {"join":list(unique.values())}
  if node["operation"]=="const":return node["attributes"]["value"]
  if node["operation"]=="call":
   return {"call":node["attributes"]["function"],"args":[expression(n,x,depth-1,stack+(key,))for x in node["arguments"]]}
  return {"op":node["operation"],"args":[expression(n,x,depth-1,stack+(key,))for x in node["arguments"]]}
 obligations=[];excluded=[]
 for n in sorted(reachable):
  p=parsed[n]
  for c in p["calls"]:
   target=c["target"]
   if target not in PRIMITIVES:continue
   br=operand_roles(n,c["arguments"][0])
   item=dict(function=n,body_sha256=p["body_sha256"],block=c["block"],target=target,buffer_roles=br,
             address_node=c["arguments"][PRIMITIVES[target]],
             address_expression=expression(n,c["arguments"][PRIMITIVES[target]]),
             scalar_address_domain_proved=False)
   (obligations if "state"in br else excluded).append(item)
  if n not in PRIMITIVES:
   for c in p["stores"]:
    br=operand_roles(n,c["arguments"][0])
    item=dict(function=n,body_sha256=p["body_sha256"],block=c["block"],target=c["operation"],
              buffer_roles=br,address_node=c["arguments"][1 if c["operation"]!="buffer.copy_range"else 2],
              address_expression=expression(n,c["arguments"][1 if c["operation"]!="buffer.copy_range"else 2]),
              scalar_address_domain_proved=False)
    (obligations if "state"in br else excluded).append(item)
 return dict(schema="heptatorch.family-word.full-write-obligations.v3",
   status="OPEN_COMPLETE_FOUR_WRITER_CALL_AND_BUFFER_PROVENANCE_ONLY",root=root,
   functions=len(bodies),reachable_functions=len(reachable),missing_linked_callees=[],
   all_reachable_full_instruction_graphs_parsed=True,all_complete_buffer_roles_propagated=True,
   full_scalar_SSA_graphs={n:parsed[n]for n in sorted(reachable)},
   buffer_roles={n:{str(k):sorted(v)for k,v in rs.items()}for n,rs in roles.items()},
   state_write_obligations=obligations,excluded_other_buffer_writes=excluded,
   address_noninterference_proved=False,native_execution_performed=False)
def link_sources(aggregate, support):
 fs, sp=funcs(aggregate),funcs(support)
 line=re.search(rb"^exports\(([^\n]*)\)\n",support,re.M)
 need(line is not None,"complete linked export declaration")
 exported=set(x.decode()for x in line[1].split(b",")if x)
 need(exported<=sp.keys()and not(exported&fs.keys()),"each imported support export resolves uniquely")
 prefix="linked_rng03_"
 need(not any(n.startswith(prefix)for n in fs|sp),"fresh proof-only source namespace")
 records=[]
 def rewrite(name,body,newname,targets):
  rewritten=body
  changes=[]
  if newname!=name:
   old=("fn "+name+"(").encode();new=("fn "+newname+"(").encode()
   need(rewritten.count(old)==1,"whole namespace header")
   rewritten=rewritten.replace(old,new,1);changes.append((old,new,1))
  for target in sorted(targets):
   old=('"function":"'+target+'"').encode();new=('"function":"'+prefix+target+'"').encode()
   count=rewritten.count(old)
   if count:
    rewritten=rewritten.replace(old,new);changes.append((old,new,count))
  inverse=rewritten
  for old,new,count in reversed(changes):
   need(inverse.count(new)==count,"explicit namespace inverse count")
   inverse=inverse.replace(new,old)
  need(inverse==body,"entire source namespace inverse")
  records.append(dict(function=name,proof_function=newname,original_sha256=sha(body),proof_sha256=sha(rewritten),
    whole_inverse_exact=True,replacements=[dict(before=x.decode(),after=y.decode(),count=z)for x,y,z in changes]))
  return rewritten
 linked={n:rewrite(n,b,n,exported)for n,b in fs.items()}
 linked.update({prefix+n:rewrite(n,b,prefix+n,set(sp))for n,b in sp.items()})
 return linked,dict(original_aggregate_functions=len(fs),linked_support_functions=len(sp),
   exact_exports=sorted(exported),local_name_collisions_preserved=sorted(fs.keys()&sp.keys()),
   production_source_modified=False,whole_function_inverse_records=records)

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--aggregate",type=Path,required=True);ap.add_argument("--support",type=Path,required=True)
 ap.add_argument("--root",required=True);ap.add_argument("--output",type=Path,required=True)
 a=ap.parse_args();b=a.aggregate.read_bytes();s=a.support.read_bytes();fs,link=link_sources(b,s)
 r=collect(fs,a.root);r["namespace_linkage"]=link;r["inputs"]={str(a.aggregate):sha(b),str(a.support):sha(s)}
 need(not a.output.exists(),"fresh output")
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=r["status"],functions=r["functions"],reachable=r["reachable_functions"],
   unresolved_state_write_obligations=len(r["state_write_obligations"]),
   excluded_other_buffer_writes=len(r["excluded_other_buffer_writes"]),
   obligation_targets=dict(collections.Counter(x["target"]for x in r["state_write_obligations"])),
   functions_with_obligations=len({x["function"]for x in r["state_write_obligations"]})),sort_keys=True))
if __name__=="__main__":main()
