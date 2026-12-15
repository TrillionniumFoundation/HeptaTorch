import sys,json,hashlib,pathlib
P=pathlib.Path
out=P("/home/qian-qi/heptatorch-1b03-cross-add224-model92-diagnosis-v1");out.mkdir(exist_ok=False)
(out/"producer.py").write_text(sys.argv[1])
sys.path.insert(0,"/home/qian-qi/heptatorch-1b03-cross-add224-model92-v2/source");import model
path=P("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1/reference/observations.jsonl")
raw=path.read_bytes();failures=[]
for line in raw.splitlines():
 row=json.loads(line)
 for event in row["events"]:
  want=model.relation_map(row["spec"],event["images"]);got=event["relations"]
  if want!=got:
   different={k:dict(expected=want.get(k),actual=got.get(k))for k in sorted(set(got)|set(want))if want.get(k)!=got.get(k)}
   failures.append(dict(index=row["spec"]["index"],label=event["label"],different=different))
   break
report=dict(reference=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),failures=failures)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(failed_cases=len(failures),first=failures[:2])))
