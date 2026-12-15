import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);root=Path("/home/qian-qi/heptatorch-1b03-exact-raw-recovery-v1");root.mkdir(exist_ok=False)
code=p["code"].encode();ast.parse(code);compile(code,str(root/"publish.py"),"exec",dont_inherit=True,optimize=0)
(root/"publish.py").write_bytes(code);(root/"publish.py").chmod(0o400)
pins={}
for name,c in p["configs"].items():
 raw=Path(c["prepared_report"]["path"]).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==c["prepared_report"]["sha256"]
 old=json.loads(raw);assert old["tree"]==c["expected_tree"]and old["prefix"]==c["prefix"]and old["parent"]==c["source_parent"]
 if c["expected_files"]is None:c["expected_files"]=len(old["staged"])
 assert c["expected_files"]==len(old["staged"])and len({x["path"]for x in old["staged"]})==c["expected_files"]
 b=(json.dumps(c,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();path=root/(name+".json");path.write_bytes(b);path.chmod(0o400)
 pins[name]=dict(path=str(path),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),expected_files=c["expected_files"])
report=dict(schema="heptatorch.exact-raw-recovery.source-stage.v1",status="PREPARED_COMPLETE_SOURCE_AND_CONFIGS_NOT_PUBLISHED",
 source=dict(path=str(root/"publish.py"),bytes=len(code),sha256=hashlib.sha256(code).hexdigest()),configs=pins,AST_compile_complete=True,remote_mutation=False,native_executed=False)
(root/"stage-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True))
