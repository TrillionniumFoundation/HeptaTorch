#!/usr/bin/env python3
"""Finite normal elementary-to-matmul capability probe; no Torch or full-API qualification."""
import argparse,hashlib,importlib.util,json,math,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="0071b4a2f82aca7735f88b1041a00b7d338b3de5f7d53bacf601e46ff12d1ffa"
IMAGE="cd399bc100e74eee95c8bf68a8210eae7d0c6169f8ed57b76805ad6a340b889c"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return b
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def mod(n):
 p=HERE/(n+".py");s=importlib.util.spec_from_file_location("elementary_matmul_probe_"+n.replace("-","_"),p)
 m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def population():
 rows=[]
 for family in ("neg","square","multiply_right"):
  for side in ("left","right"):
   for geometry,a,b in (("dot",[3],[3]),("mm",[2,3],[3,2]),("broadcast",[2,2,3],[3,2])):
    av=[(-2,0,3)[i%3] for i in range(math.prod(a))]
    bv=[(2,-1,1)[i%3] for i in range(math.prod(b))]
    rows.append(dict(name=family+"-"+side+"-"+geometry,family=family,side=side,a=a,b=b,av=av,bv=bv,
                     requires_a=True,requires_b=True,right_scalar=3,cycles=3))
 return rows
def transform(values,family):
 if family=="neg":return [-x for x in values],[-1]*len(values)
 if family=="square":return [x*x for x in values],[2*x for x in values]
 need(family=="multiply_right","fixed operation population")
 return [3*x for x in values],[3]*len(values)
def integer_equal(snapshot,shape,values,label):
 need(snapshot["dtype"]==4 and snapshot["element_size"]==8 and snapshot["shape"]==shape
      and snapshot["numel"]==len(values),"complete literal geometry "+label)
 b=bytes.fromhex(snapshot["logical_hex"])
 need(len(b)==8*len(values),"all actual value bytes "+label)
 actual=struct.unpack("<"+"d"*len(values),b)
 need(all(math.isfinite(x) and x==y for x,y in zip(actual,values)),"exact independent integer value "+label)
def native_case(binary,out,spec,wire,memory,lifetime,observer,original):
 n=observer.Observer(binary,out,wire,memory,lifetime);handles=[];held=[];row=dict(spec=spec,status="FAIL",phase="create",error=None,snapshots={},cycles=[])
 def add(h):
  if h and h not in handles:handles.append(h)
  return h
 def create(shape,values,requires):
  h,hs=n.create(dict(dtype=4,shape=shape,values=values,requires=int(requires)))
  need(hs==[h],"literal root has exactly one actual public handle");return add(h)
 def release(h):
  n.one((41,h));handles.remove(h)
 def snap(h,key):
  value=n.tensor(h);row["snapshots"][key]=value;return value
 try:
  a=create(spec["a"],spec["av"],True);b=create(spec["b"],spec["bv"],True)
  row["initial"]=[n.tensor(a),n.tensor(b)];initial=lifetime.capture(memory,n.after["bytes"])
  source=a if spec["side"]=="left" else b
  original_values=spec["av"] if spec["side"]=="left" else spec["bv"]
  values,derivative=transform(original_values,spec["family"])
  row["phase"]="elementary"
  if spec["family"]=="neg":command=(3,6,source)
  elif spec["family"]=="square":command=(3,16,source)
  else:
   constant=create([], [3],False);command=(2,3,source,constant)
  status,records=n.issue(wire.packet([command]),"normal-"+spec["family"])
  row["elementary_status"]=status
  need(status==0 and len(records)==1,"ordinary valid differentiable elementary call")
  u=add(records[0]["value"]);observed=snap(u,"elementary")
  shape=spec["a"] if spec["side"]=="left" else spec["b"]
  integer_equal(observed,shape,values,"elementary")
  need(observed["requires_grad"] and not observed["is_leaf"] and not observed["is_view"],"normal computed elementary Tensor")
  need(n.one((93,u))["value"]==1 and n.one((94,u))["value"]==1,"retain computed operand")
  operand_a=u if spec["side"]=="left" else a;operand_b=u if spec["side"]=="right" else b
  av=values if spec["side"]=="left" else spec["av"];bv=values if spec["side"]=="right" else spec["bv"]
  output_shape=original.infer(spec["a"],spec["b"])[0]
  seed_values=[1+(i%3) for i in range(math.prod(output_shape))]
  want_shape,want,ga,gb=original.independent(spec["a"],spec["b"],av,bv,seed_values)
  row["phase"]="matmul"
  status,records=n.issue(wire.packet([(32,operand_a,operand_b)]),"normal-elementary-operand-matmul")
  row["matmul_status"]=status
  need(status==0 and len(records)==1,"ordinary valid matmul accepts the complete computed operand")
  y=add(records[0]["value"]);observed=snap(y,"matmul")
  integer_equal(observed,want_shape,want,"matmul")
  need(observed["requires_grad"] and not observed["is_leaf"] and not observed["is_view"],"normal computed matmul Tensor")
  need(n.one((93,y))["value"]==1 and n.one((94,y))["value"]==1,"retain matmul result")
  seed=create(want_shape,seed_values,False)
  incoming=ga if spec["side"]=="left" else gb
  leaf_a=[g*d for g,d in zip(ga,derivative)] if spec["side"]=="left" else ga
  leaf_b=[g*d for g,d in zip(gb,derivative)] if spec["side"]=="right" else gb
  targets=[("a",a,spec["a"],leaf_a),("b",b,spec["b"],leaf_b),("elementary",u,shape,incoming),("matmul",y,want_shape,seed_values)]
  row["integer_recipe"]=dict(output=want,gradient_a=leaf_a,gradient_b=leaf_b,operand_gradient=incoming,seed=seed_values)
  for cycle in range(3):
   row["phase"]="backward-"+str(cycle)
   status,records=n.issue(wire.packet([(57,y,seed,int(cycle<2))]),row["phase"])
   row.setdefault("backward_statuses",[]).append(status)
   need(status==0 and len(records)==1 and records[0]["value"]==1,"ordinary backward through elementary matmul chain")
   snapshots={}
   for name,target,target_shape,gradient in targets:
    g=add(n.one((91,target))["value"]);need(g>0,"all required leaf/retained gradients exist")
    actual=n.tensor(g);factor=(1 if cycle==0 else cycle) if name in ("a","b") else cycle+1
    integer_equal(actual,target_shape,[factor*x for x in gradient],"cycle"+str(cycle)+"/"+name)
    need(not actual["requires_grad"] and actual["is_leaf"] and not actual["is_view"],"ordinary bound gradient Tensor")
    snapshots[name]=actual
    if cycle==0 and name in ("a","b"):held.append((g,target_shape,gradient,name))
   row["cycles"].append(snapshots)
   if cycle==0:
    for target in (a,b):
     need(n.one((92,target,0))["value"]==1 and n.one((91,target))["value"]==0,"clear leaf binding without consuming held old gradient")
  row["held"]=[]
  for h,shape,want,name in held:
   actual=n.tensor(h);integer_equal(actual,shape,want,"held "+name);row["held"].append(dict(name=name,snapshot=actual))
  row["phase"]="freed-graph"
  status,records=n.issue(wire.packet([(57,y,seed,0)]),"backward-after-graph-release")
  need(status==5 and records==[],"freed graph refuses with complete original rollback")
  need(original.same_public(n.tensor(a),row["initial"][0]) and original.same_public(n.tensor(b),row["initial"][1]),"all leaf public semantics unchanged")
  row["phase"]="release"
  while handles:release(handles[-1])
  need(n.one((53,))["value"]==1,"original complete Owner audit")
  row["final_lifetime"]=lifetime.finish(memory,n.after["bytes"],initial)
  row["status"]="PASS_CAPABILITY_AND_EXACT_INTEGER_VALUES"
 except BaseException:row["error"]=traceback.format_exc()
 finally:
  for h in list(reversed(handles)):
   try:release(h)
   except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
  try:n.finish()
  except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
  row.update(frames=len(n.frames),complete_Owner_endpoints=2*len(n.frames),actual_native_pid=n.s.pid,native_exit_code=n.s.exit_code)
  dump(out/"report.json",row)
 return row
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--build",type=Path,required=True);p.add_argument("--build-report-sha256",required=True);p.add_argument("--source-index-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"real isolated capability controller")
 index_raw=read(HERE/"source-index.json");need(pin(index_raw)["sha256"]==a.source_index_sha256,"whole external source index")
 index=json.loads(index_raw);need({x.name for x in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"all and only frozen source")
 for name,w in index["files"].items():need(pin(read(HERE/name))=={k:w[k] for k in ("bytes","sha256")},"whole source "+name)
 src=read(a.build/"runtime.hepta");image=read(a.build/"heptatorch");br=read(a.build/"build.json");b=json.loads(br)
 need(pin(src)==dict(bytes=10222049,sha256=SOURCE) and pin(image)==dict(bytes=11702272,sha256=IMAGE),"whole exact common3128 source and ELF")
 need(pin(br)["sha256"]==a.build_report_sha256 and b["source_sha256"]==SOURCE and b["native_sha256"]==IMAGE
      and b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["functions"]==3131 and b["units_planned"]==len(b["units"])==59,"complete exact actual per-build report")
 a.output.mkdir();wire,memory,lifetime,observer,original=[mod(n) for n in ("protocol","memory","lifetime","probe","basis-native54")]
 specs=population();need(len(specs)==18 and len({x["name"] for x in specs})==18,"complete independent18 population")
 dump(a.output/"cases.json",dict(cases=specs));rows=[]
 for i,s in enumerate(specs):
  row=native_case(a.build/"heptatorch",a.output/("%02d"%i),s,wire,memory,lifetime,observer,original);rows.append(row)
  print(json.dumps(dict(index=i,name=s["name"],status=row["status"],phase=row["phase"],elementary_status=row.get("elementary_status"),matmul_status=row.get("matmul_status"),backward_statuses=row.get("backward_statuses"),error=row["error"])),flush=True)
 need(read(a.build/"runtime.hepta")==src and read(a.build/"heptatorch")==image and read(a.build/"build.json")==br,"whole exact build unchanged")
 need(read(HERE/"source-index.json")==index_raw,"whole source index unchanged")
 for name,w in index["files"].items():need(pin(read(HERE/name))=={k:w[k] for k in ("bytes","sha256")},"all source bytes unchanged")
 need("torch" not in sys.modules,"no host Torch executed")
 failed=[r["spec"]["name"] for r in rows if r["status"]!="PASS_CAPABILITY_AND_EXACT_INTEGER_VALUES"]
 result=dict(schema="heptatorch.common3128.elementary-matmul-normal18.v1",status="FAIL" if failed else "PASS_FINITE_NORMAL_CAPABILITY_INTEGER_VALUES",
  cases=18,failed=failed,rows=rows,source=pin(src),native=pin(image),build=pin(br),source_index=pin(index_raw),sources=index["files"],
  frames=sum(r["frames"] for r in rows),complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows),
  actual_controller_pid=os.getpid(),actual_argv=sys.orig_argv,native_executed=True,Torch_executed=False,
  original35_qualification=False,strict_fixed_Torch_join=False,Version_semantics_qualified=False,signed_zero_qualified=False,
  independent_raw_semantic_replay=False,full_pytorch_rewrite_complete=False)
 dump(a.output/"report.json",result);print(json.dumps({k:result[k] for k in ("status","cases","failed","frames","complete_Owner_endpoints")}),flush=True)
 return int(bool(failed))
if __name__=="__main__":raise SystemExit(main())
