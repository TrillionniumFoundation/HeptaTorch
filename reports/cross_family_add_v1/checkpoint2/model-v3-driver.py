import ast,hashlib,json,os,sys,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross-add224-model92-v3");root.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();files=json.loads(raw);(root/"payload.json").write_bytes(raw);(root/"producer.py").write_text(sys.argv[1])
source=root/"source";source.mkdir()
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
report=dict(status="RUNNING",native_executed=False,Torch_executed=False)
try:
 for name,text in files.items():
  ast.parse(text);p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(text);p.chmod(0o400)
 sys.path.insert(0,str(source));import model,cases
 before={str(p.relative_to(source)):pin(p)for p in source.rglob("*")if p.is_file()}
 ref=Path("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1")
 assert json.loads((ref/"report.json").read_bytes())["status"]=="PASS_ACTUAL_PRIVATE_TORCH92_WITH_FULL_CUSTODY"
 paths=[ref/"reference/observations.jsonl",ref/"reference/report.json",ref/"source/recipes.jsonl"]
 original={str(p):pin(p)for p in paths}
 result=model.validate(paths[0].read_bytes(),json.loads(paths[1].read_bytes()),paths[2].read_bytes())
 assert before=={str(p.relative_to(source)):pin(p)for p in source.rglob("*")if p.is_file()}
 assert original=={str(p):pin(p)for p in paths}
 report.update(status="PASS_COMPLETE92_RECORDS_AND_SUPPORTED64_INTEGER_MODEL_ONLY",validation=result,producer_files=before,reference_inputs=original)
except BaseException as ex:report.update(status="FAIL",error=str(ex),traceback=traceback.format_exc());raise
finally:(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items()if k not in("validation","producer_files","reference_inputs")}))
