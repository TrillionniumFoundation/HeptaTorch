import re
def parseblocks(t):
 header,tail=t.split("\nblock ",1);assert tail.endswith("end\n");tail="block "+tail[:-4]
 blocks={re.match(r"block (\w+)\(",x)[1]:x for x in re.split(r"(?=^block )",tail,flags=re.M)if x}
 return header+"\n",blocks
h,blocks=parseblocks(compressed);params={};live={};edges={}
for bn,body in blocks.items():
 lines=body.splitlines();pt=re.fullmatch(r"block \w+\(([^)]*)\)",lines[0])[1];ps=[{"name":v.split(":")[0],"type":v.split(":")[1]}for v in pt.split(",")]if pt else[]
 params[bn]=ps;pn={x["name"]for x in ps};used=set();ed=[]
 for line in lines[1:]:
  if line.strip().startswith(("jump ","branch ")):
   if line.strip().startswith("branch "):used.add(line.strip().split()[1])
   for dst,arg in re.findall(r"(\w+)\(([^()]*)\)",line):ed.append((dst,arg.split(",")if arg else[]))
  elif line.strip().startswith("ret("):used.update(x for x in line.strip()[4:-1].split(",")if x)
  else:
   m=re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert m,line
   used.update(m[4].split(",")if m[4]else[])
 live[bn]=pn&used;edges[bn]=ed
entry=re.search(r"entry\((\w+)\)",h)[1];live[entry]={x["name"]for x in params[entry]}
iterations=0
while True:
 previous={k:set(v)for k,v in live.items()}
 for bn,ed in edges.items():
  own={p["name"]for p in params[bn]}
  for dst,args in ed:
   assert len(args)==len(params[dst])
   for arg,parameter in zip(args,params[dst]):
    if parameter["name"]in live[dst]and arg in own:live[bn].add(arg)
 iterations+=1
 if previous==live:break
 assert iterations<=len(blocks)+1
proj=[{"block":bn,"before":ps,"retained":[v for v in ps if v["name"]in live[bn]],"removed":[v for v in ps if v["name"]not in live[bn]]}for bn,ps in params.items()]
pm={x["block"]:x for x in proj};parts=[]
for bn,body in blocks.items():
 ps=pm[bn];lines=["block "+bn+"("+",".join(v["name"]+":"+v["type"]for v in ps["retained"])+")"]
 for line in body.splitlines()[1:]:
  if line.strip().startswith(("branch ","jump ")):
   def edge(m):
    dst,args=m[1],m[2].split(",")if m[2]else[]
    return dst+"("+",".join(a for a,p in zip(args,params[dst])if p["name"]in live[dst])+")"
   line=re.sub(r"(\w+)\(([^()]*)\)",edge,line)
  lines.append(line)
 parts.append("\n".join(lines)+"\n")
projected=h+"".join(parts)+"end\n"
new_projection={"method":"complete fixed-point block parameter liveness; every original noncontrol instruction retained","before":compressed,"after":projected,"parameter_projection":proj}
projection_pin=parameter_verify(new_projection,"combined")
