import re
def blocks(f):
 h,tail=f.split("\nblock ",1);tail="block "+tail;assert tail.endswith("end\n");tail=tail[:-4]
 return h+"\n",{re.match(r"block ([A-Za-z0-9_]+)\(",p).group(1):p for p in re.split(r"(?=^block )",tail,flags=re.M)if p}
projection_pins={}
for name,d in q["projections"].items():
 bh,bb=blocks(d["before"]);ah,ab=blocks(d["after"]);assert bh==ah
 params={e["block"]:e for e in d["parameter_projection"]};assert set(params)==set(bb)==set(ab)
 entry=re.search(r"entry\((\w+)\)",bh).group(1)
 for n,pj in params.items():
  assert bb[n].splitlines()[0]=="block "+n+"("+",".join(x["name"]+":"+x["type"]for x in pj["before"])+")"
  assert[x for x in pj["before"]if x not in pj["removed"]]==pj["retained"]
  if n==entry:assert not pj["removed"]
  lines=["block "+n+"("+",".join(x["name"]+":"+x["type"]for x in pj["retained"])+")"]
  for z in bb[n].splitlines()[1:]:
   if z.strip().startswith(("branch ","jump ")):
    if z.strip().startswith("branch "):assert z.strip().split()[1]not in{x["name"]for x in pj["removed"]}
    def project(m):
     dst=m.group(1);args=m.group(2).split(",")if m.group(2)else[];pd=params[dst];assert len(args)==len(pd["before"])
     kept=[a for a,x in zip(args,pd["before"])if x in pd["retained"]]
     assert not(set(kept)&{x["name"]for x in pj["removed"]})
     return dst+"("+",".join(kept)+")"
    z=re.sub(r"([A-Za-z0-9_]+)\(([^()]*)\)",project,z)
   else:
    for gone in pj["removed"]:assert not re.search(r"\b"+re.escape(gone["name"])+r"\b",z)
   lines.append(z)
  assert"\n".join(lines)+"\n"==ab[n]
 assert q["definitions"][name]==d["after"]
 projection_pins[name]=put(O/"block-projections"/(name+".json"),enc(d))

source_q=None
