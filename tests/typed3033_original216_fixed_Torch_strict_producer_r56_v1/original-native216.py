#!/usr/bin/env python3
"""Actual F64 matmul AD over unary input DAGs with complete original Owner observations."""
import argparse,hashlib,importlib.util,itertools,json,math,os,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7"
NATIVE="bfcbbd35a2c7c6a399b0557d6475035dbc236ab260af74ae1a65749e49810143"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def mod(name):
 s=importlib.util.spec_from_file_location("f64mmad_actual_"+name,HERE/(name+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def linear(index,shape):
 need(len(index)==len(shape),"independent index rank")
 out=0
 for i,n in zip(index,shape):need(0<=i<n,"independent index bounds");out=out*n+i
 return out
def infer(a,b):
 need(1<=len(a)<=4 and 1<=len(b)<=4,"literal low-rank matrix input")
 ak=a[-1];bk=b[0] if len(b)==1 else b[-2]
 need(ak==bk,"inner dimension")
 ab=a[:-2] if len(a)>1 else [];bb=b[:-2] if len(b)>1 else []
 size=max(len(ab),len(bb));aa=[1]*(size-len(ab))+ab;bbb=[1]*(size-len(bb))+bb;batch=[]
 for x,y in zip(aa,bbb):
  need(x==y or x==1 or y==1,"independent broadcast");batch.append(y if x==1 else x)
 m=1 if len(a)==1 else a[-2];n=1 if len(b)==1 else b[-1]
 shape=batch+([] if len(a)==1 else [m])+([] if len(b)==1 else [n])
 return shape,batch,m,n,ak
def independent(a,b,av,bv,seed):
 shape,batch,m,n,k=infer(a,b);out=[0]*math.prod(shape);ga=[0]*len(av);gb=[0]*len(bv)
 ob=itertools.product(*(range(s) for s in batch))
 for bi in ob:
  ai=tuple(0 if d==1 else q for d,q in zip(a[:-2],bi[len(batch)-len(a[:-2]):])) if len(a)>1 else ()
  bj=tuple(0 if d==1 else q for d,q in zip(b[:-2],bi[len(batch)-len(b[:-2]):])) if len(b)>1 else ()
  for r in range(m):
   for c in range(n):
    yi=bi+(() if len(a)==1 else (r,))+(() if len(b)==1 else (c,));j=linear(yi,shape)
    for z in range(k):
     ax=linear((z,) if len(a)==1 else ai+(r,z),a);bx=linear((z,) if len(b)==1 else bj+(z,c),b)
     out[j]+=av[ax]*bv[bx];ga[ax]+=seed[j]*bv[bx];gb[bx]+=seed[j]*av[ax]
 return shape,out,ga,gb
def literals_clone54():
 geometry=[
 ("dot",[3],[3]),("mv",[2,3],[3]),("vm",[3],[3,2]),("mm",[2,3],[3,2]),
 ("bmm",[2,2,3],[2,3,2]),("right_broadcast",[2,2,3],[3,2]),
 ("left_broadcast",[2,3],[2,3,2]),("cross_rank4",[2,1,2,3],[1,3,3,2]),
 ("batch_mv",[2,2,3],[3]),("batch_vm",[3],[2,3,2]),
 ("zero_inner",[2,0],[0,3]),("zero_rows",[0,3],[3,2]),
 ("zero_batch",[0,2,3],[1,3,2]),("empty_dot",[0],[0]),("rank4",[1,2,2,3],[1,2,3,2])]
 rows=[]
 for name,a,b in geometry:
  for ra,rb in ((1,1),(1,0),(0,1)):
   av=[(i*3)%7-3 for i in range(math.prod(a))];bv=[(i*5)%7-3 for i in range(math.prod(b))]
   shape=infer(a,b)[0];seed=[(i%5)-2 for i in range(math.prod(shape))]
   implicit=name in ("dot","empty_dot") and (ra,rb)==(1,1)
   if implicit:seed=[1]
   rows.append(dict(name=name+"_"+str(ra)+str(rb),a=a,b=b,av=av,bv=bv,ra=ra,rb=rb,seed=seed,
                    implicit=implicit,shared=False,clear=len(rows)%4==1,early_release=len(rows)%5==3))
 for name,a in (("shared_dot",[3]),("shared_mm",[2,2]),("shared_batch",[2,2,2])):
  av=[(i*3)%7-3 for i in range(math.prod(a))];shape=infer(a,a)[0]
  rows.append(dict(name=name,a=a,b=a,av=av,bv=av,ra=1,rb=1,seed=[1]*math.prod(shape),implicit=False,shared=True,clear=False,early_release=False))
 for row in rows:row.update(tail_clones=2,input_clone_depth=2,clone_fork="none")
 for shared in list(rows[-3:]):
  for fork in ("leaf","clone"):
   row=dict(shared);row["name"]="fork_"+fork+"_"+row["name"];row["clone_fork"]=fork;rows.append(row)
 return rows
def literals():
 rows=[]
 for operation,name in ((12,"exp"),(13,"log"),(14,"sigmoid"),(15,"tanh")):
  for original in literals_clone54():
   row=dict(original);row["name"]=name+"_"+original["name"];row["input_unary"]=operation
   row["av"]=[1 if operation==13 else 0]*len(original["av"]);row["bv"]=[1 if operation==13 else 0]*len(original["bv"])
   rows.append(row)
 return rows
def same_public(x,y):
 return {k:v for k,v in x.items() if k!="node_words"}=={k:v for k,v in y.items() if k!="node_words"}
def expect(snapshot,shape,values,label):
 expected=struct.pack("<"+"d"*len(values),*values).hex()
 # This independent oracle checks exact dyadic calibration values. The strict actual
 # PyTorch join separately checks every IEEE bit, including both zero signs.
 actual=struct.unpack("<"+"d"*len(values),bytes.fromhex(snapshot["logical_hex"]))
 need(snapshot["dtype"]==4 and snapshot["element_size"]==8 and snapshot["shape"]==shape and snapshot["numel"]==len(values) and all(math.isfinite(x) and x==v for x,v in zip(actual,values)) and len(actual)==len(values),dict(label=label,observed={k:snapshot[k] for k in ("shape","logical_hex","version")},expected=dict(shape=shape,logical_hex=expected)))
def execute(binary,out,index,spec,wire,memory,lifetime,observer):
 n=observer.Observer(binary,out,wire,memory,lifetime);row=dict(name=spec["name"],spec=spec,status="FAIL",error=None);handles=[];held=[];live={}
 def add(token):
  if token and token not in handles:handles.append(token)
  return token
 def release(token):
  n.one((41,token));handles.remove(token)
 try:
  a,_=n.create(dict(dtype=4,shape=spec["a"],values=spec["av"],requires=spec["ra"]));add(a)
  if spec["shared"]:b=a
  else:b,_=n.create(dict(dtype=4,shape=spec["b"],values=spec["bv"],requires=spec["rb"]));add(b)
  before_a=n.tensor(a);before_b=n.tensor(b);initial=lifetime.capture(memory,n.after["bytes"])
  row["before"]=[before_a,before_b];row["lifetime_before"]=initial
  clone_nodes=[];row["input_nodes"]=[]
  def clone_input(parent,role,depth,shape,requires):
   node=parent
   for layer in range(depth):
    node=add(n.one((3,spec["input_unary"],node) if layer==0 and node in (a,b) else (18,node))["value"])
    name="input_"+role+"_"+str(layer)
    if requires:need(n.one((93,node))["value"]==1 and n.one((94,node))["value"]==1,"retain actual input clone")
    row["input_nodes"].append(dict(name=name,snapshot=n.tensor(node)))
    clone_nodes.append(dict(name=name,node=node,role=role,shape=shape,requires=requires))
   return node
  if spec["shared"] and spec["clone_fork"]=="none":
   operand_a=clone_input(a,"shared",spec["input_clone_depth"],spec["a"],1);operand_b=operand_a
  elif spec["shared"] and spec["clone_fork"]=="clone":
   common=clone_input(a,"shared",1,spec["a"],1)
   operand_a=clone_input(common,"a",1,spec["a"],1);operand_b=clone_input(common,"b",1,spec["b"],1)
  else:
   operand_a=clone_input(a,"a",spec["input_clone_depth"],spec["a"],spec["ra"])
   operand_b=clone_input(b,"b",spec["input_clone_depth"],spec["b"],spec["rb"])
  y=add(n.one((32,operand_a,operand_b))["value"]);row["matmul_before_tail"]=n.tensor(y);row["tail_outputs"]=[]
  for _ in range(spec["tail_clones"]):
   y=add(n.one((18,y))["value"]);row["tail_outputs"].append(n.tensor(y))
  observed=n.tensor(y)
  forward={12:1,13:0,14:0.5,15:0}[spec["input_unary"]];derivative={12:1,13:1,14:0.25,15:1}[spec["input_unary"]]
  shape,values,ga,gb=independent(spec["a"],spec["b"],[forward]*len(spec["av"]),[forward]*len(spec["bv"]),spec["seed"])
  leaf_ga=[derivative*x for x in ga];leaf_gb=[derivative*x for x in gb]
  expect(observed,shape,values,"forward")
  need(observed["requires_grad"] and not observed["is_leaf"] and not observed["is_view"],"actual differentiable matmul output")
  row["output_before_retain"]=observed
  need(n.one((93,y))["value"]==1 and n.one((94,y))["value"]==1,"actual retain_grad")
  row["output_after_retain"]=n.tensor(y)
  if spec["implicit"]:seed=0
  else:seed,_=n.create(dict(dtype=4,shape=shape,values=spec["seed"],requires=0));add(seed)
  targets=[("a",a,spec["a"],leaf_ga,spec["ra"]),("b",b,spec["b"],leaf_gb,spec["rb"]),("y",y,shape,spec["seed"],1)]
  if spec["shared"]:targets=[("a",a,spec["a"],[x+z for x,z in zip(leaf_ga,leaf_gb)],1),targets[-1]]
  for item in clone_nodes:
   expected=[x+z for x,z in zip(ga,gb)] if item["role"]=="shared" else (ga if item["role"]=="a" else gb)
   targets.append((item["name"],item["node"],item["shape"],expected,item["requires"]))
  row["cycles"]=[];count=0
  for cycle in range(3):
   need(n.one((57,y,seed,int(cycle<2)))["value"]==1,"actual backward succeeds")
   count+=1;group=[]
   if cycle==1 and spec["clear"] and not spec["early_release"]:count=1
   for name,target,ts,expected,req in targets:
    if cycle and spec["early_release"] and name in ("a","b") and req:
     token=live[name]
    elif cycle and spec["early_release"] and name in ("a","b") and not req:continue
    else:
     token=add(n.one((91,target))["value"])
     need(bool(token)==bool(req),"only required leaves and retained root bind gradients")
     if not token:group.append(dict(name=name,absent=True));continue
    current=n.tensor(token);factor=cycle+1 if name.startswith("input_") else count;expect(current,ts,[factor*x for x in expected],name+" gradient")
    need(not current["requires_grad"] and current["is_leaf"] and not current["is_view"],"ordinary gradient tensor semantics")
    group.append(dict(name=name,gradient=current,token=token));live[name]=token
   row["cycles"].append(group)
   if cycle==0 and spec["clear"] and not spec["early_release"]:
    for name,target,ts,expected,req in targets:
     if req and not name.startswith("input_"):
      held.append((live[name],ts,expected,name))
      need(n.one((92,target,0))["value"]==1 and n.one((91,target))["value"]==0,"clear original binding without consuming held gradient")
   if cycle==0 and spec["early_release"]:
    for t in dict.fromkeys((a,b)):release(t)
  for token,ts,expected,name in held:expect(n.tensor(token),ts,expected,"held cleared "+name)
  status,_=n.issue(wire.packet([(57,y,seed,0)]),"backward-after-graph-freed")
  need(status==5,("freed graph refuses atomically",status))
  if not spec["early_release"]:
   need(same_public(n.tensor(a),before_a) and same_public(n.tensor(b),before_b),"all input public semantics unchanged")
  while handles:release(handles[-1])
  need(n.one((53,))["value"]==1,"original whole Owner audit")
  row["final_lifetime"]=lifetime.finish(memory,n.after["bytes"],initial)
  row["status"]="PASS_ACTUAL_NATIVE_EXACT_DYADIC_F64_UNARY_INPUT_MATMUL_AD"
 except BaseException:row["error"]=traceback.format_exc()
 finally:
  if handles:
   for token in list(reversed(handles)):
    try:release(token)
    except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
  try:n.finish()
  except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
  row.update(frames=len(n.frames),complete_Owner_endpoints=2*len(n.frames),actual_pid=n.s.pid,native_exit_code=n.s.exit_code)
  dump(out/"report.json",row)
 return row
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--build",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--limit",type=int,default=216);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated native diagnostic")
 source=(a.build/"runtime.hepta").read_bytes();image=(a.build/"heptatorch").read_bytes();report=(a.build/"build.json").read_bytes();j=json.loads(report)
 need(pin(source)["sha256"]==SOURCE and pin(image)["sha256"]==NATIVE and j["source_sha256"]==SOURCE and j["native_sha256"]==NATIVE and j["functions"]==3033,"complete actual native build identity")
 cases=literals();need(len(cases)==216 and 1<=a.limit<=216,"fixed literal finite scope");a.out.mkdir(parents=True,exist_ok=False)
 sources={str(p):pin(p.read_bytes()) for p in sorted(HERE.iterdir()) if p.is_file()}
 wire,memory,lifetime,observer=[mod(x) for x in ("protocol","memory","lifetime","probe")]
 dump(a.out/"literal-cases.json",dict(cases=cases,full_scope=216,selected_prefix=a.limit))
 rows=[]
 for i,s in enumerate(cases[:a.limit]):
  r=execute(a.build/"heptatorch",a.out/("%02d"%i),i,s,wire,memory,lifetime,observer);rows.append(r)
  print(json.dumps(dict(index=i,name=s["name"],status=r["status"],error=r["error"],frames=r["frames"])),flush=True)
 need((a.build/"runtime.hepta").read_bytes()==source and (a.build/"heptatorch").read_bytes()==image and (a.build/"build.json").read_bytes()==report,"whole build unchanged")
 for f,w in sources.items():need(pin(Path(f).read_bytes())==w,"whole observer unchanged")
 failures=[r["name"] for r in rows if r["status"]!="PASS_ACTUAL_NATIVE_EXACT_DYADIC_F64_UNARY_INPUT_MATMUL_AD"]
 result=dict(status="PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD" if not failures else "FAIL_FINITE_F64_UNARY_INPUT_MATMUL_AD",cases=len(rows),full_scope_cases=216,tail_clone_depth=2,input_unary_DAGs=True,diagnostic_prefix=a.limit<216,failed=failures,rows=rows,frames=sum(r["frames"] for r in rows),complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows),source=pin(source),native=pin(image),build=pin(report),sources=sources,native_executed=True,actual_PyTorch_reference_executed=False,version_semantics_qualified=False,signed_zero_qualified=False,dyadic_oracle_zero_sign_unspecified=True,full_pytorch_rewrite_complete=False,actual_pid=os.getpid(),actual_argv=sys.orig_argv)
 dump(a.out/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k not in ("rows","sources","actual_argv")}),flush=True);return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
