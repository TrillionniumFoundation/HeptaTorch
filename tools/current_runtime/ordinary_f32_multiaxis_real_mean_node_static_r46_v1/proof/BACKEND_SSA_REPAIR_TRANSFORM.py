import re
TARGETS=("sd_backward","f32_multiaxis_reduce_nograd_r46_v1","native_f32_owned_graph_query_r46_v1","publicinspect_typed_dispatch_v1")
def rename_args(raw,names):
 return ",".join(names.get(x,x)for x in raw.split(","))if raw else""
def rename_block(raw,names):
 lines=raw.splitlines();m=re.fullmatch(r"block (\w+)\(([^()]*)\)",lines[0]);assert m
 out=["block "+m[1]+"("+",".join(names.get(v,v)+":"+t for v,t in (z.split(":")for z in m[2].split(",")))+")"if m[2]else lines[0]]
 for line in lines[1:]:
  m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(.*)",line)
  if m:out.append("  "+names.get(m[1],m[1])+":"+m[2]+" = "+m[3]+"("+rename_args(m[4],names)+")"+m[5]);continue
  m=re.fullmatch(r"  ret\(([^()]*)\)",line)
  if m:out.append("  ret("+rename_args(m[1],names)+")");continue
  m=re.fullmatch(r"  jump (\w+)\(([^()]*)\)",line)
  if m:out.append("  jump "+m[1]+"("+rename_args(m[2],names)+")");continue
  m=re.fullmatch(r"  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)",line);assert m,line
  out.append("  branch "+names.get(m[1],m[1])+" "+m[2]+"("+rename_args(m[3],names)+") "+m[4]+"("+rename_args(m[5],names)+")")
 return"\n".join(out)+"\n"
def transform(P,bodies):
 after={};records={}
 for name in TARGETS:
  before=bodies[name];p=P.parse_whole(before);order=[p["entry"]]+[n for n in p["order"]if n!=p["entry"]]
  all_names={v for b in p["blocks"].values()for v in b["types"]};used=set();nextv=1+max([int(v[1:])for v in all_names if re.fullmatch(r"v[0-9]+",v)]+[-1]);blocks={};renames={}
  for bn in order:
   b=p["blocks"][bn];names={}
   for v in list(dict(b["params"]))+[x["dst"]for x in b["ops"]]:
    if v in used:
     while"v"+str(nextv)in all_names or"v"+str(nextv)in used:nextv+=1
     names[v]="v"+str(nextv);nextv+=1
    used.add(names.get(v,v))
   assert bn!=p["entry"]or not names
   blocks[bn]=rename_block(b["raw"],names);renames[bn]=names
  result=p["header"]+"\n"+"".join(blocks[n]for n in p["order"])+"end\n";assert result!=before,name
  after[name]=result;records[name]={"whole_before":before,"whole_after":result,"old_block_order":p["order"],"new_block_order":p["order"],"block_local_value_renamings":renames,"all_operations_attributes_and_control_destinations_unchanged":True}
 return after,records
