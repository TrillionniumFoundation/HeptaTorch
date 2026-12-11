#!/usr/bin/env python3
"""Execute the actual two Softmin HIA bodies with explicit original-primitive boundaries.

This checks routing, full raw64 arguments, order, and error propagation. It is
not a numerical runtime or an Owner allocator and grants no native qualification.
"""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
MASK=(1<<64)-1
def need(value,message):
 if not value:raise ValueError("Softmin source model: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def parameters(text):
 return []if not text else [x.split(":")[0]for x in text.split(",")]
def parse(body):
 lines=body.decode("ascii").splitlines()
 header=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",lines[0])
 need(header and lines[-1]=="end","complete native function envelope")
 blocks={};active=None
 for line in lines[1:-1]:
  m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if m:
   need(m[1]not in blocks,"one complete block")
   active=(parameters(m[2]),[]);blocks[m[1]]=active;continue
  need(active is not None and line.startswith("  "),"only complete HIA instructions")
  active[1].append(line.strip())
 need(header[5]in blocks,"actual entry block")
 return dict(name=header[1],parameters=parameters(header[2]),entry=header[5],blocks=blocks)
def simulate(functions,name,arguments,primitive):
 functions={n:parse(b)for n,b in functions.items()}
 steps=[0]
 def execute(fname,args):
  fn=functions[fname];need(len(args)==len(fn["parameters"]),"exact function argument count")
  values=dict(zip(fn["parameters"],args));label=fn["entry"];block_args=list(args)
  while True:
   steps[0]+=1;need(steps[0]<=256,"bounded actual source interpretation")
   names,lines=fn["blocks"][label]
   need(len(names)==len(block_args),"exact branch ABI")
   values.update(zip(names,block_args));transferred=False
   def get(s):need(s in values,"all operands defined");return values[s]
   def actual(s):return []if not s else [get(x)for x in s.split(",")]
   for line in lines:
    m=re.fullmatch(r"ret\(([^)]*)\)",line)
    if m:
     out=actual(m[1]);need(len(out)==1,"one full native return");return out[0]
    m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
    if m:
     condition=get(m[1]);need(type(condition)is bool,"native bool branch")
     label=m[2]if condition else m[4];block_args=actual(m[3]if condition else m[5]);transferred=True;break
    m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
    if m:label=m[1];block_args=actual(m[2]);transferred=True;break
    m=re.fullmatch(r"(\w+):(u64|bool|mutbuf|readbuf) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
    need(m is not None,"only implemented actual native primitives")
    out,typ,op=m[1],m[2],m[3];argv=actual(m[4]);attrs=json.loads(m[5])if m[5]else{}
    if op=="const":need(not argv and set(attrs)=={"value"},"constant ABI");value=attrs["value"]
    elif op=="compare.eq":need(len(argv)==2 and not attrs,"compare ABI");value=argv[0]==argv[1]
    elif op=="bool.and":need(len(argv)==2 and all(type(x)is bool for x in argv)and not attrs,"boolean ABI");value=argv[0]and argv[1]
    elif op=="int.add.wrap":need(len(argv)==2 and all(type(x)is int for x in argv)and not attrs,"integer ABI");value=(argv[0]+argv[1])&MASK
    elif op=="call":
     need(set(attrs)=={"function"},"exact native call attributes")
     target=attrs["function"]
     value=execute(target,argv)if target in functions else primitive(target,argv)
    else:raise ValueError("unsupported native instruction: "+op)
    if typ=="u64":need(type(value)is int and 0<=value<=MASK,"actual uint64 result")
    elif typ=="bool":need(type(value)is bool,"actual boolean result")
    values[out]=value
   need(transferred,"every block returns or transfers control")
 return execute(name,list(arguments))
def forward_case(functions,dim,stage):
 trace=[];returns={"valid_f32":1,"to_view_refresh":1,"unary":311,"softmax":419}
 if stage is not None:returns[stage]=0
 def call(name,args):
  need(name in returns,"only original forward primitives")
  trace.append([name,args]);return returns[name]
 result=simulate(functions,"native_f32_softmin",["owner",17,dim],call)
 expected=[["valid_f32",["owner",17]],["to_view_refresh",["owner",17]],["unary",["owner",6,17]],["softmax",["owner",20,311,dim]]]
 if stage is not None:expected=expected[:[x[0]for x in expected].index(stage)+1]
 need(trace==expected and result==(419 if stage is None else 0),"complete actual primitive order, raw dimension, return and failure boundary")
 return dict(dimension_word=dim,primitive_refusal=stage,result=result,calls=trace)
def dispatch_case(functions,operation,dimension,reserved):
 trace=[];offset=64;request={offset+24:dimension,**{offset+k:v for k,v in zip((32,40,48,56),reserved)}}
 def call(name,args):
  trace.append([name,args])
  if name=="getr":
   need(args[0]=="request"and args[1]in request,"bounded exact raw record access");return request[args[1]]
  if name=="softmin_previous_parameterized_unary":return 617
  if name=="terror":return 0
  if name=="valid_f32":return 1
  if name=="to_view_refresh":return 1
  if name=="unary":return 311
  if name=="softmax":return 419
  raise ValueError("unknown actual call")
 result=simulate(functions,"native_parameterized_elu_unary",["request","owner",offset,operation,17],call)
 if operation!=65563:expected=[["softmin_previous_parameterized_unary",["request","owner",offset,operation,17]]];answer=617
 else:
  expected=[["getr",["request",offset+n]]for n in(32,40,48,56)]
  if any(reserved):expected.append(["terror",["owner",7]]);answer=0
  else:
   expected += [["getr",["request",offset+24]],["valid_f32",["owner",17]],["to_view_refresh",["owner",17]],
    ["unary",["owner",6,17]],["softmax",["owner",20,311,dimension]]];answer=419
 need(trace==expected and result==answer,"complete actual dispatch trace, reserved-word priority and exact delegation")
 return dict(operation=operation,dimension_word=dimension,reserved_words=list(reserved),result=result,calls=trace)
def exercise(functions):
 need(set(functions)=={"native_f32_softmin","native_parameterized_elu_unary"},"exact two new native bodies")
 rows=[]
 dims=(0,1,3,MASK,MASK-2,1<<63,(1<<63)-1)
 for dim in dims:
  for stage in(None,"valid_f32","to_view_refresh","unary","softmax"):rows.append(forward_case(functions,dim,stage))
  rows.append(dispatch_case(functions,65563,dim,(0,0,0,0)))
 for operation in(0,3,6,20,21,65550,65551,65552,65558,65560,65561,65562,65564,MASK):
  rows.append(dispatch_case(functions,operation,MASK,(MASK,MASK,MASK,MASK)))
 for position in range(4):
  for value in(1,7,1<<63,MASK):
   reserved=[0]*4;reserved[position]=value;rows.append(dispatch_case(functions,65563,MASK,tuple(reserved)))
 rows.append(dispatch_case(functions,65563,1<<63,(1,1,1,1)))
 return dict(status="PASS_SOFTMIN_ACTUAL_HIA_ROUTING_MODEL_ONLY",cases=len(rows),
  function_sha256={n:sha(b)for n,b in sorted(functions.items())},observations=rows,
  primitive_implementations="explicit failure/order stubs; existing tensor/allocator implementation not executed",
  actual_native_instructions_interpreted=True,numerical_model=False,whole_Owner_allocator_executed=False,
  native_execution_performed=False,qualifying_numerical_results_transferred=False)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 ppath=HERE/"project.py";spec=importlib.util.spec_from_file_location("softmin_routing_project",ppath);p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile(ppath.read_bytes(),str(ppath),"exec"),p.__dict__)
 result=exercise(p.bodies(b"".join(p.read(HERE/n)for n in p.KERNELS),False))
 a.output.mkdir(parents=True,exist_ok=False)
 with(a.output/"report.json").open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({k:result[k]for k in("status","cases","native_execution_performed")}),flush=True)
if __name__=="__main__":main()
