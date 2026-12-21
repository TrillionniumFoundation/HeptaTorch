"""Freeze positive complex-scalar successors without editing the original rejection fixture."""
import hashlib,json,math
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=Path("/tmp/HeptaTorch-f64-nested-root-review-v1/public-restoration-v1/restored/root-regressions-new-v2/binary")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def strides(shape):
 result=[];s=1
 for n in reversed(shape):result.append(s);s*=max(n,1)
 return list(reversed(result))
def logical(shape,step,offset):
 result=[]
 for n in range(math.prod(shape)):
  k=n;index=offset
  for size,stride in reversed(list(zip(shape,step))):index+=(k%size)*stride;k//=size
  result.append(index)
 return result
families=[
 dict(name="original_f32",dtype="float32",base_shape=[2],base_values=["1","2"],scalar=["1","2"],view=None,output_strides=[1],legacy=True),
 dict(name="f64_vector",dtype="float64",base_shape=[2],base_values=["1","2"],scalar=["1","2"],view=None,output_strides=[1],legacy=False),
 dict(name="f32_scalar",dtype="float32",base_shape=[],base_values=["3/2"],scalar=["-1/2","1/4"],view=None,output_strides=[],legacy=False),
 dict(name="f64_scalar",dtype="float64",base_shape=[],base_values=["-5/4"],scalar=["2","-1"],view=None,output_strides=[],legacy=False),
 dict(name="f32_transpose",dtype="float32",base_shape=[2,3],base_values=["1","-2","3/2","-1/4","4","-8"],scalar=["-1/2","1/4"],view=dict(shape=[3,2],strides=[1,3],offset=0),output_strides=[1,3],legacy=False),
 dict(name="f64_offset_wide",dtype="float64",base_shape=[7],base_values=["1/4","4398046511105/4","-8796093022207/8","-2","4","8","-1/2"],scalar=["-1/2","1/4"],view=dict(shape=[2,2],strides=[3,1],offset=1),output_strides=[2,1],legacy=False),
 dict(name="f32_empty",dtype="float32",base_shape=[0,2],base_values=[],scalar=["1","2"],view=None,output_strides=[2,1],legacy=False),
 dict(name="f64_empty",dtype="float64",base_shape=[2,0],base_values=[],scalar=["1","2"],view=None,output_strides=[1,1],legacy=False)
]
old=(OLD/"cases.json").read_bytes();assert pin(old)==dict(bytes=34187,sha256="70bc7258add51cb0cc63c256d396d665b00e663f8a6f6ceee56ee7494136da29")
controls=[x for x in json.loads(old)["argument_controls"]if x["kind"]=="bad_other_complex"]
assert len(controls)==4 and {x["op"]for x in controls}=={"add","sub","mul","div"}and all(x["exception"]=="TypeError"for x in controls)
rows=[]
for family in families:
 shape=family["base_shape"]if family["view"]is None else family["view"]["shape"]
 step=strides(shape)if family["view"]is None else family["view"]["strides"]
 offset=0 if family["view"]is None else family["view"]["offset"]
 values=[Fraction(family["base_values"][i])for i in logical(shape,step,offset)]
 c,d=map(Fraction,family["scalar"])
 for op in ["add","sub","mul","div"]:
  expected=[]
  for a in values:
   if op=="add":pair=(a+c,d)
   elif op=="sub":pair=(a-c,-d)
   elif op=="mul":pair=(a*c,a*d)
   else:den=c*c+d*d;pair=(a*c/den,-a*d/den)
   expected.append([str(x)for x in pair])
  row={**family,"id":family["name"]+"_"+op,"op":op,"requires_grad":False,"input_geometry":dict(shape=shape,strides=step,storage_offset=offset),"expected_dtype":"complex64"if family["dtype"]=="float32"else"complex128","expected_values":expected,"expected_shape":shape,"expected_storage_offset":0,"expected_requires_grad":False,"expected_is_leaf":True,"expected_output_aliases_base":False,"comparison_tolerance":{"rtol":3e-6 if family["dtype"]=="float32"else 1e-13,"atol":3e-6 if family["dtype"]=="float32"else 1e-13}}
  row.pop("name");row["legacy_control_id"]=op+"_bad_other_complex"if family["legacy"]else None
  rows.append(row)
fixture={"schema":"heptatorch.complex-scalar-positive-successor.v1","scope":"32 finite no-gradient positive cases with complex Python scalars; does not qualify complete complex dtype or AD","reference":{"torch_version":"2.15.0+cpu","torch_git_version":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","interpreter_bytes":32185208,"interpreter_sha256":"56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574","torch_init_sha256":"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db","torch_C_sha256":"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"},"legacy_fixture":pin(old),"original_rejection_controls_unchanged":controls,"legacy_controls_still_required_to_reject_on_new_frontend":False,"output_words_recorded":True,"general_bitwise_IEEE_equivalence_claimed":False,"cases":rows}
assert len(rows)==32 and len({x["id"]for x in rows})==32
for name,b in [("cases-v1.json",enc(fixture)),("legacy-binary-cases.json",old),("legacy-native-runner.py",(OLD/"run_native_v2.py").read_bytes())]:
 p=R/name
 with p.open("xb")as f:f.write(b)
print(json.dumps({"files":[{"path":name,**pin((R/name).read_bytes())}for name in ["cases-v1.json","legacy-binary-cases.json","legacy-native-runner.py"]],"cases":32,"legacy_inputs_reproduced":4},sort_keys=True))

