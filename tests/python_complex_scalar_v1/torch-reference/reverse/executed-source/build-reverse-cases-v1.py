"""Freeze reflected complex-scalar cases before observing a native candidate."""
import ast,hashlib,json,math
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
B=Path("/tmp/HeptaTorch-complex-binary-root-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(name,b):
 p=R/name
 with p.open("xb")as f:f.write(b)
def logical(shape,strides,offset):
 for n in range(math.prod(shape)):
  k=n;index=offset
  for size,stride in reversed(list(zip(shape,strides))):
   index+=(k%size)*stride;k//=size
  yield index
before=(B/"cases-v1.json").read_bytes()
assert pin(before)==dict(bytes=35340,sha256="ceeab2354f2222ac302fd4979da672ee13f425654e6111f16840123dc6c8af03")
old_runner=(B/"run_torch_v1.py").read_bytes()
assert pin(old_runner)==dict(bytes=6345,sha256="63dfbac6466f97c2ca41f5f6819b63a98eeaf8532d7134fcc8e6527d096b50b9")
fixture=json.loads(before);rows=[]
for source in fixture["cases"]:
 row=json.loads(json.dumps(source))
 row["forward_case_id"]=row["id"];row["id"]="reverse_"+row["id"]
 row["legacy_control_id"]=None;row["legacy"]=False;row["operand_order"]="complex_scalar_left"
 c,d=map(Fraction,row["scalar"]);geometry=row["input_geometry"]
 values=[Fraction(row["base_values"][i]) for i in logical(geometry["shape"],geometry["strides"],geometry["storage_offset"])]
 expected=[]
 for a in values:
  op=row["op"]
  if op=="add":pair=(c+a,d)
  elif op=="sub":pair=(c-a,d)
  elif op=="mul":pair=(c*a,d*a)
  else:
   assert a
   pair=(c/a,d/a)
  expected.append([str(x)for x in pair])
 row["expected_values"]=expected;rows.append(row)
fixture.update(schema="heptatorch.complex-scalar-reflected.v1",scope="32 finite no-gradient reflected Python operators with complex scalar on the left of real F32/F64 rank-0..4 Tensor",forward_fixture=pin(before),cases=rows,original_rejection_controls_unchanged=[])
assert len(rows)==32 and len({x["id"] for x in rows})==32
new_fixture=enc(fixture);save("cases-v1.json",new_fixture)
save("forward-cases-v1.json",before);save("forward-torch-runner.py",old_runner)
runner=old_runner.decode();changes=[]
def replace(old,new):
 global runner
 assert runner.count(old)==1,(old,runner.count(old))
 runner=runner.replace(old,new,1);changes.append(dict(before=old,after=new))
replace('"""Actual pinned Torch observations for the frozen positive complex-scalar successor."""','"""Actual pinned Torch observations for frozen reflected complex-scalar operators."""')
replace("import argparse,fcntl,hashlib,json,math,os,stat,struct,sys,time,traceback","import argparse,fcntl,hashlib,json,math,operator,os,stat,struct,sys,time,traceback")
replace('FIXTURE={"bytes":35340,"sha256":"ceeab2354f2222ac302fd4979da672ee13f425654e6111f16840123dc6c8af03"}',"FIXTURE="+repr(pin(new_fixture)))
replace('sources=[R/"run_torch_v1.py",R/"build-cases-v1.py",R/"cases-v1.json",R/"legacy-binary-cases.json",R/"legacy-native-runner.py"]','sources=[R/"run_torch_v1.py",R/"build-reverse-cases-v1.py",R/"cases-v1.json",R/"forward-cases-v1.json",R/"forward-torch-runner.py"]')
replace('y=getattr(torch,spec["op"])(x,scalar);observed=observe(y);row["output"]=observed','y=getattr(operator,"truediv" if spec["op"]=="div" else spec["op"])(scalar,x);observed=observe(y);row["output"]=observed')
ast.parse(runner)
inverse=runner
for change in reversed(changes):
 assert inverse.count(change["after"])==1
 inverse=inverse.replace(change["after"],change["before"],1)
assert inverse.encode()==old_runner
save("run_torch_v1.py",runner.encode())
report=dict(status="FROZEN_BEFORE_NATIVE_OBSERVATION",cases=32,forward_fixture=pin(before),fixture=pin(new_fixture),runner_before=pin(old_runner),runner_after=pin(runner.encode()),changes=changes,whole_runner_inverse_exact=True,all_old_assertions_preserved=True,native_executed=False,Torch_executed=False)
save("derivation.json",enc(report))
print(json.dumps({k:v for k,v in report.items()if k!="changes"},sort_keys=True),flush=True)

