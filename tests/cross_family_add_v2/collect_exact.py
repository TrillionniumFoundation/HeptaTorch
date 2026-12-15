import hashlib,json,sys
_adaptation=json.loads("{\"schema\":\"heptatorch.cross-family-terminal-add.reference-producer-adapter.v1\",\"original_bytes\":6445,\"original_sha256\":\"b1b28f07e27c4efffc4fd90d612d0b35d2c9f5c5a86aee1634d6e82594c63089\",\"changes\":[[\"root=Path(\\\"/data/heptatorch-1b03-cross217220-reference88-v1\\\")\",\"root=Path(\\\"/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1\\\")\",1],[\"schema=\\\"heptatorch.cross-family-views.reference88-custody.v1\\\"\",\"schema=\\\"heptatorch.cross-family-terminal-add.reference92-custody.v1\\\"\",1],[\"\\\"frozen_cross88_cases\\\"\",\"\\\"frozen_add92_cases\\\"\",1],[\"need(len(recipes)==196274 and sha(recipes)==\\\"010ae0d7b908d8a43ef42e1146768e08f2ad88f39001722b52d225e38156e969\\\",\\\"exact all88 fixed recipes\\\")\",\"need(len(recipes)==195136 and sha(recipes)==\\\"0c19ef4ae428521eb35126d6cff3814f80e37cf662b7a2a166bfb38823782e5a\\\",\\\"exact all92 fixed recipes\\\")\",1],[\"\\\"fixed_cross88_supervisor\\\"\",\"\\\"fixed_add92_supervisor\\\"\",1],[\"run(\\\"actual-Torch88\\\",\",\"run(\\\"actual-Torch92\\\",\",1],[\"need(actual[\\\"status\\\"]==\\\"PASS_ACTUAL_PRIVATE_TORCH88_CAPTURE\\\"and actual[\\\"cases\\\"]==88 and actual[\\\"supported\\\"]==80 and actual[\\\"backwards\\\"]==500,\\\"complete predetermined actual80/8 and500 calls\\\")\",\"need(actual[\\\"status\\\"]==\\\"PASS_ACTUAL_PRIVATE_TORCH92_CAPTURE\\\"and actual[\\\"cases\\\"]==92 and actual[\\\"supported\\\"]==64 and actual[\\\"native_domain_refusals\\\"]==28 and actual[\\\"backwards\\\"]==452 and actual[\\\"backward_attempts\\\"]==476,\\\"complete predetermined actual64/28 and452 successful-population backward events plus24 refusal attempts\\\")\",1],[\"status=\\\"PASS_ACTUAL_PRIVATE_TORCH88_WITH_FULL_CUSTODY\\\"\",\"status=\\\"PASS_ACTUAL_PRIVATE_TORCH92_WITH_FULL_CUSTODY\\\"\",1],[\"cases=88,supported=80,native_domain_refusals=8,backwards=500\",\"cases=92,supported=64,native_domain_refusals=28,backwards=452,backward_attempts=476\",1],[\"before=None\\ntry:\",\"report[\\\"producer_adaptation\\\"]=dict(_adaptation,whole_original_producer_inverse=True)\\nbefore=None\\ntry:\",1]],\"all_private_census_custodian_supervisor_stream_and_immutable_input_predicates_unchanged\":true}")
_restored=sys.argv[1].split("\n# EXACT_REFERENCE_BODY\n",1)[1]
for _before,_after,_count in reversed(_adaptation["changes"]):
 if _restored.count(_after)!=_count:raise AssertionError("whole original outer producer inverse context")
 _restored=_restored.replace(_after,_before)
if len(_restored.encode())!=_adaptation["original_bytes"]or hashlib.sha256(_restored.encode()).hexdigest()!=_adaptation["original_sha256"]:raise AssertionError("complete original full-custody producer inverse")
# EXACT_REFERENCE_BODY
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1");root.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();payload=json.loads(raw);(root/"payload.json").write_bytes(raw);(root/"producer.py").write_text(sys.argv[1])
out=(root/"quiet.stdout").open("xb");err=(root/"quiet.stderr").open("xb");os.dup2(out.fileno(),1);os.dup2(err.fileno(),2)
prefix=Path("/data/heptatorch-1b03-original35/private-v2")
manifest=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
prior=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source")
checker=prior/"tests/common2019_base270_v1/reference.py";supervisor=prior/"tests/current_runtime_process.py"
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def file(p):
 before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"whole ordinary single-link file")
 h=hashlib.sha256();n=0
 with p.open("rb") as stream:
  while True:
   b=stream.read(1<<20)
   if not b:break
   h.update(b);n+=len(b)
 after=p.lstat();fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
 need(n==before.st_size and all(getattr(before,k)==getattr(after,k)for k in fields),"whole stable complete file")
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(after.st_mode),physical=[getattr(after,k)for k in fields])
def save(p,x):
 temporary=p.with_name(p.name+".tmp");temporary.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n");temporary.replace(p)
def census():
 result={}
 for p in sorted(prefix.rglob("*")):
  need(not p.is_symlink(),"private prefix has no symlink")
  if p.is_file():result[str(p.relative_to(prefix))]=file(p)
 need(len(result)==17482,"complete17482 immutable private files")
 return result
report=dict(schema="heptatorch.cross-family-terminal-add.reference92-custody.v1",status="STAGING",processes=[],native_executed=False,full_pytorch_rewrite_complete=False)
report["producer_adaptation"]=dict(_adaptation,whole_original_producer_inverse=True)
before=None
try:
 source=root/"source";source.mkdir()
 for name,text in payload.items():
  p=source/name;need(name in("cases.py","reference.py","snapshot.py"),"fixed actual producer population");p.write_text(text);p.chmod(0o400);ast.parse(p.read_bytes())
 spec=importlib.util.spec_from_file_location("frozen_add92_cases",source/"cases.py");cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
 recipes=b"".join(cases.canonical(x)+b"\n" for x in cases.rows())
 need(len(recipes)==195136 and sha(recipes)=="0c19ef4ae428521eb35126d6cff3814f80e37cf662b7a2a166bfb38823782e5a","exact all92 fixed recipes")
 (source/"recipes.jsonl").write_bytes(recipes);(source/"recipes.jsonl").chmod(0o400)
 report["producer_files"]={p.name:file(p)for p in source.iterdir()}
 inputs={str(p):file(p)for p in(checker,supervisor,manifest)}
 need(inputs[str(checker)]["sha256"]=="3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954","complete fixed custodian")
 need(inputs[str(supervisor)]["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","complete original process tree supervisor")
 need(inputs[str(manifest)]["sha256"]=="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3","complete original copy manifest")
 report["external_inputs"]=inputs;before=census();save(root/"private-before.json",before)
 report["private_before"]=file(root/"private-before.json")
 spec=importlib.util.spec_from_file_location("fixed_add92_supervisor",supervisor);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
 def run(label,argv):
  target=root/"processes"/label;target.mkdir(parents=True)
  row=process.execute(argv,target,1800,cwd=prior,mirror_stderr=False)
  report["processes"].append(dict(stage=label,receipt=str(target/"runner.json"),receipt_identity=file(target/"runner.json")))
  save(root/"report.json",report)
  need(row["started"]and row["exit_code"]==0 and row["stdout_EOF"]and row["stderr_EOF"]and not row.get("timed_out")and not row.get("execution_error")and not row["forced_cleanup"]and not row["cleanup_errors"]and not row["running_descendants_after_cleanup"],"complete clean supervised "+label)
  for ch in("stdout","stderr"):
   fact=file(target/("runner."+ch));need(fact["bytes"]==row[ch+"_bytes"]and fact["sha256"]==row[ch+"_sha256"],"entire child stream")
 python=str(prefix/"bin/python3.12")
 report["status"]="RUNNING";save(root/"report.json",report)
 run("installation-before",[python,"-I","-B",str(checker),"--prefix",str(prefix),"--manifest",str(manifest),"--output",str(root/"installation-before.json")])
 run("actual-Torch92",[python,"-I","-B",str(source/"reference.py"),"--output",str(root/"reference")])
 run("installation-after",[python,"-I","-B",str(checker),"--prefix",str(prefix),"--manifest",str(manifest),"--output",str(root/"installation-after.json")])
 actual=json.loads((root/"reference/report.json").read_bytes())
 need(actual["status"]=="PASS_ACTUAL_PRIVATE_TORCH92_CAPTURE"and actual["cases"]==92 and actual["supported"]==64 and actual["native_domain_refusals"]==28 and actual["backwards"]==452 and actual["backward_attempts"]==476,"complete predetermined actual64/28 and452 successful-population backward events plus24 refusal attempts")
 need((root/"installation-before.json").read_bytes()==(root/"installation-after.json").read_bytes(),"whole original custodian output unchanged")
 report.update(status="PASS_ACTUAL_PRIVATE_TORCH92_WITH_FULL_CUSTODY",reference_report=file(root/"reference/report.json"),observations=file(root/"reference/observations.jsonl"),cases=92,supported=64,native_domain_refusals=28,backwards=452,backward_attempts=476,full17_snapshots=actual["full17_snapshots"],fields=actual["fields"],complete_private_reference_custody=True)
except BaseException as error:
 report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());raise
finally:
 try:
  if before is not None:
   after=census();save(root/"private-after.json",after);need(before==after,"entire17482 physical identities bytes modes unchanged");report["whole17482_private_unchanged"]=True
  if "producer_files"in report:need(report["producer_files"]=={p.name:file(p)for p in source.iterdir()},"all full frozen producer inputs unchanged")
  if "external_inputs"in report:need(all(file(Path(p))==fact for p,fact in inputs.items()),"all full custodian supervisor manifest unchanged")
 except BaseException as error:
  report.update(status="FAIL",custody_error=str(error));raise
 finally:save(root/"report.json",report)
