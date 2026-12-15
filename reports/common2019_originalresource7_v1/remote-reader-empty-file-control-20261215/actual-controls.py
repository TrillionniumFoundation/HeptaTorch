import ast,hashlib,json,sys,textwrap,types
from pathlib import Path
args=json.load(sys.stdin)
out=Path("/data/heptatorch-1b03-originalresource7-archive-controls-v1/remote-fetch-controls");out.mkdir(exist_ok=False)
source=args["source"].encode();assert len(source)==11373 and hashlib.sha256(source).hexdigest()=="698aff358c3f7e2abf7fcda4e4485f99c5ae462ffa349887ae6f853164208d69"
path=out/"read_remote.py";path.write_bytes(source)
tree=ast.parse(source);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
node=next(n for n in main.body if isinstance(n,ast.FunctionDef) and n.name=="fetch")
body=textwrap.dedent(ast.get_source_segment(source.decode(),node))
assert len(body.encode())==4945 and hashlib.sha256(body.encode()).hexdigest()=="2ad5bb3f926663779d064e77c87e07edcaaa541510eef6c8f76c2648b7ac7081"
module=types.ModuleType("resource7_actual_fetch_controls");module.__file__=str(path)
exec(compile(source,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
actual=Path("/data/heptatorch-1b03-originalsum32-publication-v1/report.json");raw=actual.read_bytes();publication=json.loads(raw)
assert publication["status"]=="PASS_COMPLETE_ORIGINALSUM32_RAW_OBJECTS_PUBLISHED" and publication["commit"]=="011ad2e4377df65e27184d00517a85efd89eaa55"
items=[x for x in publication["staged"] if x["path"].endswith(("/archive-verify.stderr","/archive-verify-receipt.json"))]
assert len(items)==2 and sum(x["bytes"]==0 for x in items)==1
module.OUTPUT=out/"actual";module.OUTPUT.mkdir();(module.OUTPUT/"requests").mkdir();(module.OUTPUT/"files").mkdir()
module.PREFIX=publication["prefix"];module.args=types.SimpleNamespace(commit=publication["commit"])
exec(compile(body,str(path)+":complete-fetch-function","exec",dont_inherit=True,optimize=0),module.__dict__)
results=[]
for index,item in enumerate(items):
 before=Path(item["source"]).read_bytes()
 assert module.identity(before)=={k:item[k] for k in ("bytes","sha256")} and module.blob_sha(before)==item["git_blob_sha1"]
 result=module.fetch((index,item))
 assert result["status"]=="PASS_WHOLE_REMOTE_BLOB" and result["chunks"] and any(x["success"] for x in result["chunks"])
 assert Path(item["source"]).read_bytes()==before
 results.append(result)
empty=next(x for x in results if x["bytes"]==0)
receipt=json.loads(Path(empty["chunks"][-1]["receipt"]).read_bytes())
assert receipt["success"] is True and receipt["status_code"]==200 and receipt["request"]["range"] is None and receipt["request"]["method"]=="GET" and receipt["body"]["bytes"]==0
assert actual.read_bytes()==raw
report=dict(status="PASS_TWO_ACTUAL_REMOTE_FETCH_CONTROLS_ONLY",cases=2,actual_empty_HTTP_GET_verified=True,actual_nonempty_range_or_full_GET_verified=True,source_sha256=hashlib.sha256(source).hexdigest(),complete_function_sha256=hashlib.sha256(body.encode()).hexdigest(),complete_function_body_executed_without_changes=True,fixture_publication_commit=publication["commit"],fixture_publication_sha256=hashlib.sha256(raw).hexdigest(),full_resource7_remote_readback_executed=False,native_executed=False,qualification="transport-control-only",results=results)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items() if k!="results"},sort_keys=True))
