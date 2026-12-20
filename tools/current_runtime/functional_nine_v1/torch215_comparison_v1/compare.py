"""Compare complete frozen observations from actual native and Torch executions."""
import argparse,hashlib,json,math,struct
from fractions import Fraction
from pathlib import Path
PINS={"native":"b50662f07147e42e7ca510ca21208c6243f9fb0d3ca2f22944e30b56d628e65f","torch":"8a09803f51c68328de125b99a65b2ac2dc67c10e00740a467430bc694e3c333b","matrix":"77d27a56a1e82b7a797c59d8b1a10cef44cbb6adb94ea9513db0f8d6bf06876a"}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--native",type=Path,required=True);p.add_argument("--torch",type=Path,required=True);p.add_argument("--matrix",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 inputs={}
 for kind in ("native","torch","matrix"):
  b=getattr(a,kind).read_bytes();assert hashlib.sha256(b).hexdigest()==PINS[kind];inputs[kind]=json.loads(b)
 n,t,m=inputs["native"],inputs["torch"],inputs["matrix"]
 assert n["status"]==t["status"]=="PASS" and n["passed"]==n["total"]==t["passed"]==t["total"]==len(m["cases"])==11
 assert n["inputs_before"]==n["inputs_after"] and t["inputs_before"]==t["inputs_after"]
 assert t["torch_version"]=="2.15.0+cpu" and t["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 assert t["complete_installed_distribution_qualification"] is False and n["torch_executed"] is False and t["native_executed"] is False
 rows=[];observations=elements=byteequal=0
 for case,nrow,trow in zip(m["cases"],n["cases"],t["cases"],strict=True):
  assert case["name"]==nrow["name"]==trow["name"] and nrow["stage"]==trow["stage"]=="complete"
  assert all(x["passed"] for x in nrow["checks"]+trow["checks"])
  assert [x["label"] for x in nrow["observations"]]==[x["label"] for x in trow["observations"]]
  results=[]
  for no,to in zip(nrow["observations"],trow["observations"],strict=True):
   assert no["shape"]==to["shape"] and no["dtype"]==to["dtype"]==case["dtype"]
   assert no["requires_grad"]==to["requires_grad"] and no["is_leaf"]==to["is_leaf"]
   nb,tb=bytes.fromhex(no["data_hex"]),bytes.fromhex(to["data_hex"]);assert len(nb)==len(tb)
   code="f" if case["dtype"]=="float32" else "d";width=4 if code=="f" else 8
   nv=struct.unpack("<"+str(len(nb)//width)+code,nb);tv=struct.unpack("<"+str(len(tb)//width)+code,tb)
   relative,absolute=float(case["tolerance"]["relative"]),float(case["tolerance"]["absolute"])
   errors=[]
   for i,(x,y) in enumerate(zip(nv,tv,strict=True)):
    assert math.isfinite(x) and math.isfinite(y) and math.isclose(x,y,rel_tol=relative,abs_tol=absolute),(case["name"],no["label"],i,x.hex(),y.hex())
    errors.append(abs(x-y))
   strides_equal=no["strides"]==to["strides"]
   if "output_strides" in case and no["label"] in ("forward","forward-after-backward"):assert no["strides"]==to["strides"]==case["output_strides"]
   results.append(dict(label=no["label"],dtype=case["dtype"],shape=no["shape"],elements=len(nv),bytes_identical=nb==tb,native_strides=no["strides"],torch_strides=to["strides"],strides_equal=strides_equal,requires_grad=no["requires_grad"],is_leaf=no["is_leaf"],max_absolute_difference=max(errors,default=0.0),frozen_relative_tolerance=case["tolerance"]["relative"],frozen_absolute_tolerance=case["tolerance"]["absolute"]))
   observations+=1;elements+=len(nv);byteequal+=int(nb==tb)
  rows.append(dict(name=case["name"],status="PASS",observations=results))
 result=dict(schema="heptatorch.functional-nine.native-torch215.comparison.v1",status="PASS_FINITE11",native_report_sha256=PINS["native"],torch_report_sha256=PINS["torch"],matrix_sha256=PINS["matrix"],cases=rows,total_cases=11,total_observations=observations,total_elements=elements,byte_identical_observations=byteequal,recorded_native_checks=n["total_checks"],recorded_native_frames=n["total_frames"],recorded_torch_checks=t["total_checks"],frozen_tolerances_unchanged=True,same_grad_flags=True,clone_preserve_format_equal=True,new_native_or_torch_execution=False,complete_installed_distribution_qualification=False,source33_qualified=False,original35_qualified=False,default_qualified=False,global_ownership_qualified=False)
 assert not a.output.exists();a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps({k:result[k] for k in ["status","total_cases","total_observations","total_elements","byte_identical_observations","recorded_native_checks","recorded_native_frames","recorded_torch_checks"]},sort_keys=True))
if __name__=="__main__":main()
