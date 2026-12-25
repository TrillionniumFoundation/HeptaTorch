"""Exact admitted Conv mode projection with a package-local artifact reader."""
import hashlib,json,re
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def j(read,e):return json.loads(read(e["path"],e))
def conv_projection(read,E,before):
 D=j(read,E["details"]);SC=j(read,E["scope"])
 assert D["whole_before"].encode()==before and D["before"]==pin(before)
 assert SC["helper_before"]["sha256"]==pin(before)["sha256"]and SC["owner"]=="scan3920v1_19"
 producer=read(E["producer"]["path"],E["producer"]).decode();a=producer.index("def parseblocks(t):");z=producer.index('projection_pin=parameter_verify(new_projection,"combined")',a);segment=producer[a:z]
 assert segment==D["exact_liveness_producer_segment"]
 env=dict(re=re,compressed=before.decode());exec(compile(segment,E["producer"]["path"]+"#whole-liveness","exec"),env)
 full=env["live"];assert {n:sorted(v)for n,v in full.items()}==D["complete_fixed_point_parameters"]
 # Compute the same least fixed point independently, using all original noncontrol operands.
 blocks=env["blocks"];params=env["params"];entry=env["entry"]
 independent={};edges={}
 for n,body in blocks.items():
  ls=body.splitlines();ps={x["name"]for x in params[n]};used=set()
  for line in ls[1:-1]:
   m=re.fullmatch(r"  (\w+):\w+ = [\w.]+\(([^()]*)\)(?: .*)?",line);assert m,line;used.update(m[2].split(",")if m[2]else[])
  term=ls[-1];edges[n]=[(m[1],m[2].split(",")if m[2]else[])for m in re.finditer(r"(\w+)\(([^()]*)\)",term)]if not term.startswith("  ret(")else[]
  if term.startswith("  ret("):used.update(term[6:-1].split(","))
  elif term.startswith("  branch "):used.add(term.split()[1])
  independent[n]=ps&used
 independent[entry]={x["name"]for x in params[entry]}
 while True:
  old={n:set(v)for n,v in independent.items()}
  for n in blocks:
   ps={x["name"]for x in params[n]}
   for dest,args in edges[n]:
    assert len(args)==len(params[dest])
    for arg,p in zip(args,params[dest]):
     if p["name"]in independent[dest]and arg in ps:independent[n].add(arg)
  if old==independent:break
 assert independent==full
 dead={}
 for n,ps in params.items():
  modes=[x["name"]for x in ps if x["name"].startswith("cap_mode_")];assert len(modes)==1 and ps[-1]["name"]==modes[0]
  if modes[0]not in full[n]:dead[n]=modes[0]
 assert dead==D["dead_mode_parameters"]and len(dead)==10
 keep={n:{x["name"]for x in ps}for n,ps in params.items()}
 for n,x in dead.items():keep[n].remove(x)
 env["live"]=keep;render=segment[segment.index('proj=[{"block":bn,'):];assert render==D["exact_render_segment"]
 exec(compile(render,E["producer"]["path"]+"#whole-render","exec"),env)
 pj=env["new_projection"];pj["method"]="restricted subset of the complete fixed-point solution: remove only dead cap_mode_* block parameters; retain every other original parameter"
 result=env["projected"].encode();assert result==D["whole_projected_static_only"].encode()and pin(result)==D["projected"]
 validator=read(E["validator"]["path"],E["validator"]).decode();vcore=validator[validator.index("def blocks(f):"):validator.index("\nsource_q=")];assert vcore==D["exact_original_verifier_core"]
 def verify_put(path,b):
  ep=D["parameter_verifier"];assert read(ep["path"],ep)==b;return ep
 scope=dict(re=re,q=dict(projections={D["helper"]:pj},definitions={D["helper"]:result.decode()}),O=Path("/unused-static-verifier-output"),put=verify_put,enc=enc)
 exec(compile(vcore,E["validator"]["path"]+"#whole-parameter-verifier","exec"),scope)
 assert D["removed_edge_arguments"]==29 and len(blocks)==36 and len(env["blocks"])==36
 return result,D

