import hashlib,importlib.util,json,lzma,struct,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
D=B/"threshold-empty-successor-full-v1"
O=B/"threshold-empty-successor-full-v1-analysis";O.mkdir(exist_ok=False)
R=B/"development"
p=R/"tools/current_runtime/empty_saved_view_lifetime/validation/threshold_tail_readback.py"
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="f479b1be8dc0fd24d656ffab4081ec57b388e0a72ee280bde39500db764635ad"
spec=importlib.util.spec_from_file_location("threshold_failed_tail_reader",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(raw,str(p),"exec"),m.__dict__)
q=m.module(p.parent.parent/"qualify.py","failed_tail_helpers",m.QUALIFIER);ctx=q.helpers()
life,Memory=ctx["life"],ctx["Memory"]
capture=json.loads((D/"empty-tail/capture.json").read_bytes())
events=[json.loads(x) for x in (D/"empty-tail/owner-events.jsonl").read_bytes().splitlines()]
owners=m.Owners(D/"empty-tail",capture,life,Memory)
first,last=events[0]["before"],events[-1]["after"]
before=owners.owner(first);after=owners.owner(last)
bc=life.counts(before,Memory);ac=life.counts(after,Memory)
requests=m.frames((D/"empty-tail/requests.frames.bin").read_bytes(),b"HTOWNR01")
responses=m.frames((D/"empty-tail/responses.frames.bin").read_bytes(),b"HTOWNS01")
assert len(events)==len(requests)==len(responses)==49
rows=[]
for index in list(range(min(3,len(events))))+list(range(max(3,len(events)-5),len(events))):
 event=events[index]
 rows.append(dict(event=event,commands=[list(x) for x in m.command_words(requests[index])],response_hex=responses[index].hex()))
diff={k:{"before":bc.get(k),"after":ac.get(k)} for k in sorted(set(bc)|set(ac)) if bc.get(k)!=ac.get(k)}
counts={}
for name in ("partial-cases.json","cases.json","partial-controls.json","controls.json"):
 path=D/name
 if path.is_file():
  data=path.read_bytes();obj=json.loads(data);counts[name]={"type":type(obj).__name__,"count":len(obj),"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"last":obj[-1] if isinstance(obj,list) and obj else None}
result=dict(schema="heptatorch.threshold-full-failed-tail-diagnostic.v1",original_status="FAIL",native_reexecuted=False,Torch_reexecuted=False,baseline_counts=bc,after_counts=ac,counts_diff=diff,baseline_owner=first,after_owner=last,frame_summary=rows,existing_case_records=counts,root_files=[{"name":p.name,"bytes":p.stat().st_size} for p in sorted(D.iterdir()) if p.is_file()],reader_source_sha256=hashlib.sha256(raw).hexdigest())
(O/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
(O/"script.py").write_bytes(Path(sys.argv[0]).read_bytes()) if sys.argv[0]!="-c" else None
print(json.dumps(result,sort_keys=True))

