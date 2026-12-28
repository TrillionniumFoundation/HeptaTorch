"""Apply only the two exact same-unit function forwards; preserve canonical bodies."""
import hashlib,re
def need(v,m):
 if not v:raise ValueError(m)
RX=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n",re.M)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def functions(raw):
 rows=list(RX.finditer(raw));need(len({m[1]for m in rows})==len(rows),"unique whole function definitions")
 return {m[1].decode():m[0]for m in rows}
def apply_container(raw,spec,owner=None,reverse=False):
 rows=[r for r in spec["pairs"]if owner is None or r["owner"]==owner]
 need(rows,"exact nonempty selected pair population");before=raw;F=functions(raw);changes=[]
 for r in reversed(rows)if reverse else rows:
  c=r["canonical"]["whole_utf8"].encode();old=r["before"]["whole_utf8"].encode();new=r["after"]["whole_utf8"].encode()
  x,y=(new,old)if reverse else(old,new)
  need(F.get(r["canonical"]["name"])==c and raw.count(c)==1,"entire unchanged canonical definition")
  need(F.get(r["name"])==x and raw.count(x)==1,"entire exact wrapper preimage")
  at=raw.index(x);raw=raw[:at]+y+raw[at+len(x):]
  need(raw[at:at+len(y)]==y,"whole exact wrapper replacement")
  changes.append(dict(name=r["name"],owner=r["owner"],offset=at,before=pin(x),after=pin(y)))
 after=functions(raw);need(set(after)==set(F),"no function added or removed")
 expected={r["name"]:r["before"if reverse else"after"]["whole_utf8"].encode()for r in rows}
 for n,b in F.items():need(after[n]==expected.get(n,b),"all other whole functions unchanged")
 return raw,dict(before=pin(before),after=pin(raw),changes=changes,reverse=reverse)
def local_closure(unit_raw,spec,owner):
 F=functions(unit_raw);edges={n:sorted(set(x.decode()for x in re.findall(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',b)))for n,b in F.items()}
 rows=[]
 for r in spec["pairs"]:
  if r["owner"]!=owner:continue
  need(r["name"]in F and r["canonical"]["name"]in F,"same-unit actual definitions")
  todo=[r["canonical"]["name"]];seen=set()
  while todo:
   name=todo.pop()
   if name in seen:continue
   seen.add(name);todo.extend(x for x in edges[name]if x in F)
  need(r["name"]not in seen,"canonical cannot call its wrapper transitively")
  rows.append(dict(wrapper=r["name"],canonical=r["canonical"]["name"],reachable_local=sorted(seen),
   exact_edges={n:edges[n]for n in sorted(seen)},external_frontier=sorted({x for n in seen for x in edges[n]if x not in F})))
 return rows
