"""Classify all captured pair-division FMA domains without rerunning either backend."""
import argparse,collections,hashlib,importlib.util,json,math,os,sys
from pathlib import Path
ap=argparse.ArgumentParser(allow_abbrev=False)
ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
args=ap.parse_args();R=args.root;D=args.output;assert not D.exists();D.mkdir()
sys.path.insert(0,str(R/"offline-fma-v1"));import model
sys.path.insert(0,str(R/"source"));import common
paths=[Path(__file__).resolve(),R/"offline-fma-v1/model.py",R/"source/common.py",R/"frozen-v1/frozen-plan.json",
 R/"frozen-v1/cases-v1.json",R/"torch-v1/report.json",R/"torch-v1/cases-result.json",
 R/"native-candidate-v1/report.json",R/"native-candidate-v1/cases-result.json"]
before={str(p):model.read(p)[1] for p in paths}
assert before[str(R/"offline-fma-v1/model.py")]["sha256"]=="9d443004d7b4956fe2eee50df84373526adef8d9f0e2a86f2d43213a9d4d9db5"
assert before[str(R/"source/common.py")]["sha256"]=="118953bba5f77bb911e6c3c26db44fc5f10c80a6b9b6804ebf2e85e3d7f2e8d6"
plan=json.loads(model.read(R/"frozen-v1/frozen-plan.json")[0])
assert before[str(R/"frozen-v1/cases-v1.json")]["sha256"]==plan["fixture"]["sha256"]
specs=json.loads(model.read(R/"frozen-v1/cases-v1.json")[0])["cases"]
torch={x["id"]:x for x in json.loads(model.read(R/"torch-v1/cases-result.json")[0])}
native={x["id"]:x for x in json.loads(model.read(R/"native-candidate-v1/cases-result.json")[0])}
counts=collections.Counter();categories=collections.Counter();nonfinite_differences=[];finite_ratio_violations=[]
modes={str(m):dict(cases=0,passed_cases=0,components=0,passed_components=0,exact_components=0,failures=[]) for m in (0,6,7)}
rows=[]
for spec in specs:
 if spec["op"]!="div":continue
 reference=torch[spec["id"]];actual=native[spec["id"]]
 assert reference["status"]==actual["status"]=="CAPTURED"
 operands={x["label"]:x for x in reference["inputs_before"] if x["label"] in ("left","right")}
 operands={k:dict(shape=v["shape"],dtype=v["dtype"],expected_words=v["words"]) for k,v in operands.items()}
 assert set(operands)=={"left","right"}
 output=reference["output"];f=model.Format(4 if output["dtype"]=="complex64" else 8)
 wanted=bytes.fromhex(output["words"]);shape=output["shape"];assert len(wanted)==math.prod(shape)*2*f.w
 current={str(m):dict(passed=True,failures=[],components=0,exact_components=0,passed_components=0) for m in (0,6,7)}
 for linear in range(math.prod(shape)):
  q=linear;coordinates=[]
  for dim in reversed(shape):q,c=divmod(q,dim);coordinates.append(c)
  assert q==0;coordinates.reverse()
  a,b,c,d=model.element(operands["left"],coordinates,f)+model.element(operands["right"],coordinates,f)
  ac=c&~f.sign;ad=d&~f.sign;left=f.decode(c)[0]!="nan" and f.decode(d)[0]!="nan" and ac>=ad
  if left and ac==ad==0:counts["zero_denominator_branch"]+=1
  else:
   rat=f.div(d,c) if left else f.div(c,d);rk,_,rv=f.decode(rat)
   counts["ratio_"+rk]+=1
   if rv is not None:
    counts["finite_ratio_abs_le_one"]+=abs(rv)<=1
    if abs(rv)>1:finite_ratio_violations.append(dict(id=spec["id"],element=linear,ratio=f.raw(rat)))
   triples=[("denominator",d,rat,c),("real",b,rat,a),("imag",f.neg(a),rat,b)] if left else [
    ("denominator",c,rat,d),("real",a,rat,b),("imag",b,rat,f.neg(a))]
   for label,x,y,z in triples:
    kinds=[f.decode(t)[0] for t in (x,y,z)];nonfinite=any(k in ("inf","nan") for k in kinds)
    categories[str(f.w*8)+"/"+label+"/"+"/".join(kinds)]+=1
    if rv is not None and abs(rv)<=1 and kinds[0] in ("finite","zero"):
     counts["finite_factor_bounded_ratio_products"]+=1
     assert f.decode(f.mul(x,y))[0] in ("finite","zero")
    if nonfinite:
     counts["nonfinite_fma_calls"]+=1;exact=f.fma(x,y,z);separate=f.add(f.mul(x,y),z)
     if not f.same(exact,separate):
      nonfinite_differences.append(dict(id=spec["id"],element=linear,part=label,width=f.w,ratio_kind=rk,
       a=f.raw(x),b=f.raw(y),c=f.raw(z),exact=f.desc(exact),separate=f.desc(separate)))
  for mask in (0,6,7):
   result,steps=model.complex_div(f,a,b,c,d,mask);cur=current[str(mask)]
   for lane,bits in enumerate(result):
    got=bytes.fromhex(f.raw(bits));expect=wanted[(2*linear+lane)*f.w:(2*linear+lane+1)*f.w]
    check=common.compare_component(common.classify(got),common.classify(expect))
    cur["components"]+=1;cur["passed_components"]+=check["passed"];cur["exact_components"]+=check["exact_word_equal"]
    if not check["passed"]:
     cur["passed"]=False;cur["failures"].append(dict(element=linear,lane=lane,comparison=check,intermediate=steps))
 for mask,cur in current.items():
  total=modes[mask];total["cases"]+=1;total["passed_cases"]+=cur["passed"]
  for key in ("components","passed_components","exact_components"):total[key]+=cur[key]
  if not cur["passed"]:total["failures"].append(spec["id"])
 rows.append(dict(id=spec["id"],family=spec["family"],width=f.w,shape=shape,modes=current))
assert len(rows)==160
model.save(D/"case-models.json",model.enc(rows));model.save(D/"fma-operand-categories.json",model.enc(dict(sorted(categories.items()))))
assert before=={str(p):model.read(p)[1] for p in paths}
report=dict(status="PASS_OFFLINE_DOMAIN_ANALYSIS",cases=160,modes=modes,counts=dict(counts),
 finite_ratio_violations=finite_ratio_violations,nonfinite_fma_vs_separate_differences=nonfinite_differences,
 original_inputs=before,all_original_inputs_physically_unchanged=True,native_executed=False,torch_executed=False,
 fixture_changed=False,policy_changed=False,
 limitations="This checks the recorded operand domain. It does not certify the existing HIA fma64 helper or a general nonfinite fallback. Finite |ratio|<=1 prevents finite multiplicand product overflow; the separate overflow+opposite-infinity generic counterexample is outside that bounded-ratio subdomain.")
model.save(D/"report.json",model.enc(report))
print(json.dumps({k:v for k,v in report.items() if k not in ("original_inputs","nonfinite_fma_vs_separate_differences")},sort_keys=True),flush=True)
