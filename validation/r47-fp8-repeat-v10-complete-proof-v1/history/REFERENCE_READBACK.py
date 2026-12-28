import hashlib,json,resource,signal,sys,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(20)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
Q=json.loads(sys.argv[1]);b=Path(Q["proof"]["compressed"]["path"]).read_bytes();need(pin(b)=={k:Q["proof"]["compressed"][k]for k in("bytes","sha256")},"full proof")
z=zlib.decompressobj();raw=z.decompress(b,Q["proof"]["decoded"]["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==Q["proof"]["decoded"],"complete decoded proof");P=json.loads(raw)
ref=Path(Q["references"]["path"]).read_bytes();need(pin(ref)=={k:Q["references"][k]for k in("bytes","sha256")},"whole fixed original references");refs={r["case_id"]:r for r in json.loads(ref)["rows"]}
rows=[]
for case in P["model"]["cases"]:
 r=refs[case["case_id"]]["reference"];whole=r["whole_utf8"].encode();need(pin(whole)["sha256"]==r["sha256"],"complete original member");reference=json.loads(whole)
 errors=[]
 for actual in case["repeated"]:
  expected=reference["backward"][actual["ordinal"]-1]["result"]["error"];need(actual["original_reference_error"]==expected,"complete original error object")
  errors.append(dict(ordinal=actual["ordinal"],whole_error=expected))
 rows.append(dict(case_id=case["case_id"],reference_member=pin(whole),errors=errors))
print(json.dumps(dict(schema="r47.fp8-complete-original-reference-error-readback.v1",proof=Q["proof"],references=Q["references"],cases=rows,complete_eight_original_error_objects_equal=True,model_executed=False),sort_keys=True),flush=True)
