import gzip,json,hashlib,runpy,sys,traceback,resource,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=Path("/workspace/scratch/d5c0a953b5f8/f64-saved105-reference-local-analysis-v1/restored")
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
start=time.monotonic()
sources={}
for rel,h in (
 ("shared-producer/cases.py","3ff380692e82b3f7fd5b750b74d4b0b1bcdf899a8e5790fec6df52d52c770dc9"),
 ("shared-producer/reference.py","7abb052af8d20678919fa65466bd9bcc7e198c83ace97aa9c44991391f4bf1bd"),
 ("shared-producer/engine.py","8b6cd9292b82ffc9f819fb9e60c66ecad381ff5369838d7a8c4f6d4984ad4390"),
 ("actual105/reference/observations.jsonl.gz","615acf6ace6c5d3ecf64bc4d4bbdf74e3e7961c2d211db06572fd72d331fa85e")):
 raw=(BASE/rel).read_bytes();need(sha(raw)==h,"whole original "+rel);sources[rel]=dict(bytes=len(raw),sha256=h)
cases=runpy.run_path(str(BASE/"shared-producer/cases.py"))["cases"]()
rows=[json.loads(x) for x in gzip.decompress((BASE/"actual105/reference/observations.jsonl.gz").read_bytes()).splitlines()]
need(len(cases)==len(rows)==105,"all original cases")
life=runpy.run_path(str(HERE/"lifetime.py"))
proofs=[];failures=[]
for index,(sample,row) in enumerate(zip(cases,rows)):
 try:proofs.append(dict(index=index,proof=life["plan"](sample,row)))
 except BaseException as exc:failures.append(dict(index=index,id=sample["id"],error=str(exc),traceback=traceback.format_exc()))
for rel,pin in sources.items():need(sha((BASE/rel).read_bytes())==pin["sha256"],"whole input unchanged")
result=dict(schema="heptatorch.f64-saved105.live-reference-analysis-attempt.v1",status="PASS_REFERENCE_LIVE_GENERATIONS" if not failures else "FAIL_REFERENCE_LIVE_GENERATIONS_RETAINED",
 original_reference_sources=sources,proofs=proofs,failures=failures,cases=105,successful_plans=len(proofs),
 reused_pointer_cases=[p["index"] for p in proofs if p["proof"]["retired_constant_reuses"]],
 actual_native_executed=False,Torch_executed=False,original_native73_PASS32_FAIL_unchanged=True,
 elapsed_seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
p=HERE/"report-v1.json";need(not p.exists(),"fresh report");p.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=result["status"],successful_plans=len(proofs),failures=[{k:v for k,v in x.items() if k!="traceback"} for x in failures],reused_pointer_cases=result["reused_pointer_cases"],report=dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes())),peak_rss_bytes=result["peak_rss_bytes"])))
sys.exit(int(bool(failures)))
