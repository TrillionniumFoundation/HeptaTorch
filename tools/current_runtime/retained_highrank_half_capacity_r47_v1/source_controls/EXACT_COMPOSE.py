"""Exact whole-function, explicit ABI and client composition over one frozen source."""
import itertools
def require(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 import hashlib
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(e):return {k:e[k]for k in("bytes","sha256")}
def body(e):
 b=e["whole_utf8"].encode("utf8");require(pin(b)==identity(e),"complete body identity");return b
def once(raw,before,after,label):
 require(before and raw.count(before)==1,"unique complete preimage: "+label)
 result=raw.replace(before,after,1)
 require(result.count(after)==1 and result.replace(after,before,1)==raw,"complete reversible image: "+label)
 return result
def verify_rows(M,runtime,units,rows,added):
 old=M.parse_source(runtime)
 owners={"tools/current_runtime/source/"+e["path"]:(e,b,u)for e,b,u in units}
 names=[r["name"]for r in rows];fresh=[r["name"]for r in added]
 require(len(names)==len(set(names))and len(fresh)==len(set(fresh))and not(set(names)&set(fresh)),"disjoint exact whole functions")
 for r in rows:
  n=r["name"];a=body(r["before"]);b=body(r["after"])
  require(r["owner"]in owners and n in old["definitions"],"explicit original owner")
  require(old["definitions"][n]==a and owners[r["owner"]][2]["definitions"][n]==a,"aggregate and owner exact whole preimage")
  ah=M.HEADER.match(a);bh=M.HEADER.match(b)
  require(ah is not None and bh is not None and ah[1].decode()==bh[1].decode()==n,"whole function declaration")
  require(M.signature(ah)==M.signature(bh)==old["signatures"][n],"retained complete function ABI")
  if "edits"in r:
   current=a
   for e in r["edits"]:current=once(current,e["before_utf8"].encode(),e["after_utf8"].encode(),n)
   require(current==b,"all explicit product edits")
   for e in reversed(r["edits"]):current=once(current,e["after_utf8"].encode(),e["before_utf8"].encode(),n+" inverse")
   require(current==a,"all explicit product edit inverse")
 for r in added:
  b=body(r);n=r["name"];h=M.HEADER.match(b)
  require(n not in old["definitions"]and r["owner"]in owners,"new function in existing owner")
  require(h is not None and h[1].decode()==n and h[5].startswith(b"entry("),"new complete definition")
 return old,owners
def rewrite_whole_functions(M,raw,replacements,label):
 pieces=[];cursor=0;seen=set()
 for match in M.HEADER.finditer(raw):
  name=match[1].decode()
  if match[5]==b"external()"or name not in replacements:continue
  require(name not in seen,"unique complete definition in "+label);seen.add(name)
  before,after=replacements[name];at=match.start();end=at+len(before)
  require(at>=cursor and raw[at:end]==before,"complete exact preimage at declared boundary: "+label+":"+name)
  require(M.HEADER.match(before)[0]==match[0],"complete header boundary")
  pieces.extend((raw[cursor:at],after));cursor=end
 require(seen==set(replacements),"all explicit complete functions present: "+label)
 pieces.append(raw[cursor:]);return b"".join(pieces)
def apply_rows(M,source,rows,order,reverse=False):
 result=dict(source);runtime="tools/current_runtime/source/runtime.hepta"
 for origin in order:
  plans={}
  for r in rows:
   if r["origin"]!=origin:continue
   a=body(r["after"if reverse else"before"]);b=body(r["before"if reverse else"after"])
   for p in(runtime,r["owner"]):
    plan=plans.setdefault(p,{})
    require(r["name"]not in plan,"unique complete per-owner replacement")
    plan[r["name"]]=(a,b)
  for p,plan in plans.items():result[p]=rewrite_whole_functions(M,result[p],plan,origin+":"+p)
 return result
def compose_rows(M,before,runtime,units,rows,added,origins):
 old,owners=verify_rows(M,runtime,units,rows,added)
 require(set(origins)=={r["origin"]for r in rows}and len(origins)==len(set(origins)),"exact component population")
 canonical=None;orders=[]
 for order in itertools.permutations(origins):
  current=apply_rows(M,before,rows,order)
  if canonical is None:canonical=current
  else:require(current==canonical,"all component orders give identical complete82 bytes")
  require(apply_rows(M,current,rows,tuple(reversed(order)),True)==before,"all component reverse orders give original82 bytes")
  orders.append(list(order))
 return canonical,orders,old,owners
def append_helpers(M,source,owners,added):
 result=dict(source);runtime="tools/current_runtime/source/runtime.hepta";ops=[]
 if not added:return result,ops
 suffix=b"".join(body(r)for r in added)
 result[runtime]+=suffix;ops.append(dict(path=runtime,operation="suffix",offset=len(source[runtime]),whole_utf8=suffix.decode()))
 for owner in sorted({r["owner"]for r in added}):
  selected=[r for r in added if r["owner"]==owner];old=owners[owner][2]["exports"]
  pre=("exports("+",".join(old)+")\n").encode();post=("exports("+",".join(old+[r["name"]for r in selected])+")\n").encode()
  result[owner]=once(result[owner],pre,post,"complete owner exports")
  ops.append(dict(path=owner,operation="replace",before_utf8=pre.decode(),after_utf8=post.decode()))
  suffix=b"".join(body(r)for r in selected);at=len(result[owner]);result[owner]+=suffix
  ops.append(dict(path=owner,operation="suffix",offset=at,whole_utf8=suffix.decode()))
 return result,ops
def imports(M,source,owners,plans,final_runtime):
 result=dict(source);ops=[];defs=M.parse_source(final_runtime)
 for owner,plan in sorted(plans.items()):
  require(owner in owners,"explicit existing import owner")
  old=owners[owner][2];raw=result[owner]
  require(set(plan)=={"add","remove","replace"},"complete explicit import plan")
  changed_before=set();changed_after=set()
  for e in plan["replace"]:
   a=e["before_utf8"].encode();b=e["after_utf8"].encode();am=M.HEADER.fullmatch(a);bm=M.HEADER.fullmatch(b)
   require(am is not None and bm is not None and am[5]==bm[5]==b"external()","whole import replacement ABI")
   an=am[1].decode();bn=bm[1].decode()
   require(an in old["imports"]and bn not in old["signatures"]and an not in changed_before and bn not in changed_after,"one precise new import replacement")
   require(bn in defs["definitions"]and M.signature(bm)==defs["signatures"][bn],"replacement exact callee ABI")
   raw=once(raw,a,b,"import replacement");ops.append(dict(path=owner,operation="replace",before_utf8=e["before_utf8"],after_utf8=e["after_utf8"]))
   changed_before.add(an);changed_after.add(bn)
  for name in plan["remove"]:
   require(name in old["imports"]and name not in changed_before,"explicit unique original import removal")
   hits=[m[0]for m in M.HEADER.finditer(raw)if m[1].decode()==name and m[5]==b"external()"];require(len(hits)==1,"whole removed import")
   a=hits[0];at=raw.index(a);raw=raw[:at]+raw[at+len(a):];ops.append(dict(path=owner,operation="remove",offset=at,whole_utf8=a.decode()))
   changed_before.add(name)
  for item in plan["add"]:
   name=item if isinstance(item,str)else item["name"]
   require(name in defs["definitions"]and name not in old["signatures"]and name not in changed_after,"explicit unique native import addition")
   h=M.HEADER.match(defs["definitions"][name]);require(h is not None and h[5].startswith(b"entry("),"complete defined ABI")
   declaration=h[0][:h.start(5)]+b"external()\n";d=M.HEADER.fullmatch(declaration)
   require(d is not None and M.signature(d)==defs["signatures"][name],"new declaration exact complete ABI")
   require(not any(m[1].decode()==name for m in M.HEADER.finditer(raw)),"no hidden duplicate signature")
   if isinstance(item,str):
    at=raw.index(b")\n",raw.index(b"exports("))+2;raw=raw[:at]+declaration+raw[at:]
    ops.append(dict(path=owner,operation="add",offset=at,whole_utf8=declaration.decode()))
   else:
    require(set(item)=={"name","before_utf8","after_utf8"},"complete anchored import addition")
    a=item["before_utf8"].encode();b=item["after_utf8"].encode();anchor=M.HEADER.fullmatch(a)
    require(anchor is not None and anchor[5]==b"external()"and anchor[1].decode()in old["imports"],"fixed complete original import anchor")
    require(b in(declaration+a,a+declaration),"one exact complete ABI beside preserved anchor")
    raw=once(raw,a,b,"anchored import addition")
    ops.append(dict(path=owner,operation="replace",before_utf8=item["before_utf8"],after_utf8=item["after_utf8"]))
   changed_after.add(name)
  parsed=M.parse_source(raw,unit=True)
  require(set(parsed["imports"])==(set(old["imports"])-changed_before)|changed_after,"complete final import set")
  for n,sig in parsed["imports"].items():
   require(sig==defs["signatures"][n]if n in defs["signatures"]else sig==old["imports"][n],"all callee ABIs retained")
  result[owner]=raw
 return result,ops
def inverse_container_ops(source,ops):
 result=dict(source)
 for e in reversed(ops):
  p=e["path"];raw=result[p];operation=e["operation"]
  if operation=="replace":raw=once(raw,e["after_utf8"].encode(),e["before_utf8"].encode(),"container inverse")
  elif operation=="suffix":
   b=e["whole_utf8"].encode();at=e["offset"];require(raw[at:]==b,"exact helper suffix inverse");raw=raw[:at]
  elif operation=="add":
   b=e["whole_utf8"].encode();at=e["offset"];require(raw[at:at+len(b)]==b,"exact ABI addition inverse");raw=raw[:at]+raw[at+len(b):]
  elif operation=="remove":
   b=e["whole_utf8"].encode();at=e["offset"];require(0<=at<=len(raw),"exact ABI removal offset");raw=raw[:at]+b+raw[at:]
  else:raise AssertionError("unknown container operation")
  result[p]=raw
 return result
def clients(before,rows):
 result={g:dict(v)for g,v in before.items()};proof=[];seen=set()
 for r in rows:
  g=r["group"];name=r["path"];require(g in("client14","canonical_client14")and(g,name)not in seen,"precise client group/file");seen.add((g,name))
  a=body(r["before"]);b=body(r["after"]);require(result[g][name]==a,"whole original client preimage");current=a
  for e in r["edits"]:current=once(current,e["before_utf8"].encode(),e["after_utf8"].encode(),"client edit")
  require(current==b,"complete client forward")
  for e in reversed(r["edits"]):current=once(current,e["after_utf8"].encode(),e["before_utf8"].encode(),"client inverse")
  require(current==a,"complete client inverse");result[g][name]=b
  proof.append(dict(group=g,path=name,before=pin(a),after=pin(b),edits=r["edits"]))
 return result,proof
