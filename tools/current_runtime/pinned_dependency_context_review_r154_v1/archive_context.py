"""Archive the exact existing pinned-call review and complete identity contexts."""
import ast,base64,hashlib,json
from pathlib import Path
def sha(d):return hashlib.sha256(d).hexdigest()
def pin(d):return dict(bytes=len(d),sha256=sha(d))
def need(x,m):
 if not x:raise ValueError(m)
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
BASE=Path("/dev/shm/heptatorch-owner-generator-supplement-r154-v1")
OUT=Path("/dev/shm/heptatorch-owner-pinned-context-r154-v1/out")
PKG=dict(bytes=19628991,sha256="b12cfa39d31b8f7d15c6ae023b975f93a3217b6c33a0f14f5558912b6a13fd6a")
READS={"pinned-call-review.json":dict(bytes=69480,sha256="03223a3eb29644e445a042a859db3fc80dca15c93bfaa43c7d4f1c33213a7825"),"resolved-pinned-call-review.json":dict(bytes=38507,sha256="27fec37094c70022679b2c292f1eae363eb50a78f8d85bbbe51145fac2d3ac2b")}
SELECTED=["tests/current_runtime_f64_fixtures.py","tests/public_f64_logical/run736.py","tools/current_runtime/qualification.py","tools/current_runtime/build.py","tools/current_runtime/successor_admission/actual-profile.json","tools/current_runtime/successor_admission/cold3398-actual-readback.json","tools/current_runtime/successor_admission/cold3398-qualification.py.json","tools/current_runtime/successor_admission/actual-profile3398-inverse.json"]
def main():
 need(not OUT.exists(),"fresh independent output")
 raw=(BASE/"out/final-package.json").read_bytes();need(pin(raw)==PKG,"complete original final package")
 package=json.loads(raw);need(len(package["files"])==len(package["pins"])==188,"all original package paths")
 allfiles={k:base64.b64decode(v,validate=True) for k,v in package["files"].items()}
 need({k:pin(v) for k,v in allfiles.items()}==package["pins"],"all 188 complete file pins")
 reviews={}
 for name,expected in READS.items():
  d=(BASE/name).read_bytes();need(pin(d)==expected,"existing review bytes")
  reviews[name]=json.loads(d)
 full=reviews["pinned-call-review.json"];resolved=reviews["resolved-pinned-call-review.json"]
 need(len(full)==178 and len(resolved)==65,"actual scan populations")
 need(sum(x["match"] for x in resolved)==53 and sum(not x["match"] for x in resolved)==12,"exact resolved outcomes")
 inputs={name:dict(pin=pin(allfiles[name]),base64=base64.b64encode(allfiles[name]).decode()) for name in SELECTED}
 fixture=allfiles[SELECTED[0]].decode();public=allfiles[SELECTED[1]].decode()
 def constant(text,name):
  xs=[x for x in ast.parse(text).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in x.targets)]
  need(len(xs)==1,"unique constant "+name);return ast.literal_eval(xs[0].value)
 profile=json.loads(allfiles[SELECTED[4]])
 contexts=[]
 def body(text,name):
  nodes=[x for x in ast.walk(ast.parse(text)) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name==name]
  need(len(nodes)==1,"unique complete function "+name);n=nodes[0]
  return dict(name=name,line=n.lineno,end_line=n.end_lineno,whole_text="\n".join(text.splitlines()[n.lineno-1:n.end_lineno])+"\n")
 expected=constant(fixture,"CURRENT_SHARED_ADMISSION");actual=sha(allfiles["tools/current_runtime/qualification.py"])
 need(expected=="124902dbf149160d4b815908f7c46e56f5f7d1241cdbafb32fbacb4bfc64d49d" and actual=="d1e2027a9e0d24594cb1d86f02e99198798943c2ccf0eb1d9c098cae522571d9","qualification mismatch exact")
 contexts.append(dict(caller=SELECTED[0],constant="CURRENT_SHARED_ADMISSION",expected=expected,actual=actual,dependency="tools/current_runtime/qualification.py",functions=[body(fixture,"bind_shared_admission")]))
 expected=constant(fixture,"CURRENT_PARTITION");actual=profile["manifest_sha256"]
 need(expected=="bdcb9ead97799274133cc422262e206bfe624fbc20e4c398414df5dda39a3654" and actual=="683c91fbe89df0f50d072065e098f240ccf95031ebbfbeed34c49e927aaca6a0","partition mismatch exact")
 contexts.append(dict(caller=SELECTED[0],constant="CURRENT_PARTITION",expected=expected,actual=actual,dependency=profile["source_manifest"],functions=[body(fixture,"candidate_admission"),body(fixture,"cold_admission")],additional_existing_predicate="cold_admission also requires len(physical)==129; this review has not established that count for the new reader"))
 expected=constant(public,"BUILDER_SHA");actual=sha(allfiles["tools/current_runtime/build.py"])
 need(expected=="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d" and actual=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46","builder mismatch exact")
 contexts.append(dict(caller=SELECTED[1],constant="BUILDER_SHA",expected=expected,actual=actual,dependency="tools/current_runtime/build.py",functions=[body(public,"admit")]))
 report=dict(schema="heptatorch.original33-future35-pinned-context-review.r154.v1",status="COMPLETE_CONTEXT_ARCHIVE_THREE_UNRESOLVED_FUTURE_GATE_IDENTITIES",complete_final_package=PKG,package_files=188,existing_review_pins=READS,scan_counts=dict(literal_calls=178,resolved=65,matching=53,mismatched=12,unresolved=113),contexts=contexts,complete_context_inputs={k:v["pin"] for k,v in inputs.items()},scope=dict(current_H2_candidate_modified=False,original33_or_native_or_Torch_or_observer_executed=False,full35_qualified=False,three_digest_replacements_sufficient=False,unresolved_calls_proven_safe=False,conditional_family_invariance_claim=False,other_ten_mismatches_are_preserved_historical_basis_calls=True,original_scan_executed_before_this_archival_module=True))
 OUT.mkdir(parents=True)
 for name in READS:(OUT/name).write_bytes((BASE/name).read_bytes())
 (OUT/"complete-context-inputs.json").write_bytes(enc(inputs));(OUT/"report.json").write_bytes(enc(report))
 need(pin((BASE/"out/final-package.json").read_bytes())==PKG,"complete package reread")
 for name,p in READS.items():need(pin((BASE/name).read_bytes())==p,"existing review reread")
 print(json.dumps(dict(status=report["status"],contexts=3,complete_package_files=188,report=pin((OUT/"report.json").read_bytes()),context_inputs=pin((OUT/"complete-context-inputs.json").read_bytes())),sort_keys=True))
if __name__=="__main__":main()
