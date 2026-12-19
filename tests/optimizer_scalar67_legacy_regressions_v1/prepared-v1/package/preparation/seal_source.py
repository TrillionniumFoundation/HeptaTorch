from pathlib import Path
import ast,hashlib,json
P=Path("/run/heptatorch-scalar67-legacy-regressions-v1/package")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=[]
changes=[["run_all.py","preparation/basis-joint3815-run_all.py",[["3815 paired build","3825 paired build"],["\"joint3815_original_process_supervisor\"","\"scalar67legacy_original_process_supervisor\""],["\"parent\",\"basis-source\",\"reference48\"","\"parent\",\"reference48\""],[",\"--parent\",a.parent.resolve(),\"--basis-source\",a.basis_source.resolve()]",",\"--parent\",a.parent.resolve()]"],["heptatorch.joint3815.frozen-matrices.v1","heptatorch.scalar67.legacy-frozen-matrices.v1"],["original_public14_image_admission_preserved=True","complete_3825_source_and_existing_cold_image_admitted=True"]]],["boundary88/run_native.py","preparation/basis-joint3815-boundary-run_native.py",[["the original full 3815 image gate","the complete source and cold 3825 image gate"],["\"parent\",\"basis-source\"","\"parent\""],["a.parent.resolve(),a.basis_source.resolve(),read","a.parent.resolve(),read"],["boundary3815","boundary3825"],["build-v1/native-first/heptatorch","native-v2/build/native-first/heptatorch"],["source-v1/aggregate.hepta","source-v3/aggregate.hepta"]]]]
for name,basis,edits in changes:
 before=(P/basis).read_bytes();s=before.decode();record=[]
 for old,new in edits:
  count=s.count(old);assert count>0,(name,old);s=s.replace(old,new);record.append(dict(before=old,after=new,count=count))
 reverse=s
 for row in reversed(record):
  assert reverse.count(row["after"])==row["count"];reverse=reverse.replace(row["after"],row["before"])
 assert reverse.encode()==before;ast.parse(s);(P/name).write_text(s)
 rows.append(dict(path=name,basis=basis,before=pin(before),after=pin(s.encode()),edits=record,whole_original_inverse=True))
(P/"controller-inverses.json").write_text(json.dumps(dict(files=rows),sort_keys=True,indent=2)+"\n")
updates=[]
for component in ("public48","wide8","beta27"):
 path=P/component/"source-lock.json";old=path.read_bytes();lock=json.loads(old)
 for row in lock["files"]:
  b=(P/component/row["path"]).read_bytes();new=pin(b)
  if new!={k:row[k]for k in("bytes","sha256")}:
   assert row["path"]in("native.py","run_native.py"),row["path"]
   updates.append(dict(component=component,path=row["path"],before={k:row[k]for k in("bytes","sha256")},after=new));row.update(new)
 path.write_text(json.dumps(lock,sort_keys=True,indent=2)+"\n")
assert len(updates)==6
component=P/"boundary88";rows=[dict(path=p.relative_to(component).as_posix(),**pin(p.read_bytes()))for p in sorted(component.rglob("*"))if p.is_file()and p.name!="source-lock.json"]
(component/"source-lock.json").write_text(json.dumps(dict(schema="heptatorch.scalar67.unchanged-boundary88-source.v1",files=rows),sort_keys=True,indent=2)+"\n")
(P/"child-lock-updates.json").write_text(json.dumps(updates,sort_keys=True,indent=2)+"\n")
for p in P.rglob("*"):
 if p.is_file():p.chmod(0o644)
rows=[dict(path=p.relative_to(P).as_posix(),**pin(p.read_bytes()))for p in sorted(P.rglob("*"))if p.is_file()and p!=P/"source-lock.json"]
lock=dict(schema="heptatorch.scalar67.complete-legacy-regressions-source-lock.v1",files=rows)
(P/"source-lock.json").write_text(json.dumps(lock,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status="PASS_COMPLETE_PREPARED_CONSUMER_INVERSES_AND_CLOSURE",files=len(rows)+1,controller_inverses=2,child_lock_updates=len(updates),source_lock=pin((P/"source-lock.json").read_bytes())),sort_keys=True))
