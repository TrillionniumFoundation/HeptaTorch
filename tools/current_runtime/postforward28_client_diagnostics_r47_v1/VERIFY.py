"""Read the complete recorded model and recheck the exact two-client patch."""
import base64,hashlib,json,pathlib,zlib
from APPLY import apply
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main(root=None):
 root=P(root) if root else P(__file__).parent
 spec=json.loads((root/"PATCH_SPEC.json").read_bytes())
 report=json.loads((root/"actual/REPORT.json").read_bytes())
 assert report["status"]=="PASS_BOUNDED_CLIENT_DIAGNOSTICS_MODEL"
 transport=(root/"actual/MODEL_COMPLETE.json.zlib.b64").read_bytes()
 assert pin(transport)=={k:report["transport"][k] for k in ("bytes","sha256")}
 packed=base64.b64decode(transport,validate=False);assert pin(packed)==report["compressed"]
 raw=zlib.decompress(packed);assert pin(raw)=={k:report["complete_model"][k] for k in ("bytes","sha256")}
 complete=json.loads(raw);assert complete["model_only"] and not complete["native_executed"] and not complete["Torch_executed"]
 checks={}
 for c in complete["clients"]:
  role=c["role"];before=(root/"original"/role/"_tensor.py").read_bytes();after=(root/"candidate"/role/"_tensor.py").read_bytes()
  assert apply(before,role,spec)==after
  assert len(c["fixed"])==84 and c["counts"]["changed_error_fields"]==240
  assert all(x["candidate"]==x["expected"] for x in c["fixed"])
  assert len(c["unchanged_paths"])==88 and len(c["negative_requires_leaf"])==24
  assert len(c["malformed_metadata"])==7 and len(c["mutations"])==6
  assert all(x["rejected"] and x["result"]!=x["required"] for x in c["mutations"])
  for bad_role,bad_source in ((role,after),(role,before+b"\n"),("unknown",before)):
   try:apply(bad_source,bad_role,spec)
   except ValueError:pass
   else:raise AssertionError("invalid application accepted")
  checks[role]=dict(complete_model_cases=len(c["fixed"]),whole_module_inverse=True,apply_negative_controls=3)
 assert set(checks)=={"canonical_client14","client14"}
 result=dict(status="PASS_COMPLETE_RECORDED_MODEL_AND_TWO_CLIENT_APPLICATION",clients=checks,model_bytes=len(raw),native_executed=False,Torch_executed=False,native_qualification_pending=True)
 print(json.dumps(result,sort_keys=True))
 return result
if __name__=="__main__":main()
