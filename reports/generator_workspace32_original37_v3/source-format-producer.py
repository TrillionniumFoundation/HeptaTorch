from pathlib import Path
import hashlib,json,os,subprocess,sys,time
R=Path("/home/agent/heptatorch-generator131-r3-v34")
old=R/"original37-v2-basis";new=R/"original37-v3";out=R/"original37-v3-format-v2"
out.mkdir(exist_ok=False)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
inverse=json.loads((R/"original37-v3-whole-inverse.json").read_bytes())
old_index=json.loads((old/"source-index.json").read_bytes());new_raw=(new/"source-index.json").read_bytes();index=json.loads(new_raw)
assert pin(new_raw)=={k:inverse["derived_source_manifest"][k] for k in ("bytes","sha256")}
assert index["schema"]=="heptatorch.generator131.original37-complete-source.v3" and len(index["files"])==7
assert {p.name for p in new.iterdir()}==set(index["files"])|{"source-index.json"}
for directory,manifest in ((old,old_index),(new,index)):
 for name,expected in manifest["files"].items():
  raw=(directory/name).read_bytes()
  assert pin(raw)=={k:expected[k] for k in ("bytes","sha256")} and (directory/name).stat().st_mode&0o777==expected["mode"]
  if name.endswith(".py"):compile(raw,str(directory/name),"exec",dont_inherit=True,optimize=0)
for row in inverse["files"]:
 name=row["name"];raw=(new/name).read_text()
 if name=="shared.py":
  for edit in reversed(inverse["shared_counted_replacements"]):
   assert raw.count(edit["after"])==edit["count"]==1
   raw=raw.replace(edit["after"],edit["before"])
 if name=="README.md":
  appendix=inverse["readme_appendix"];assert raw.endswith(appendix);raw=raw[:-len(appendix)]
 assert raw.encode()==(old/name).read_bytes()
 for key,directory in (("original",old),("derived",new)):
  assert pin((directory/name).read_bytes())=={k:row[key][k] for k in ("bytes","sha256")}
for name in ("native37.py","pure37.py","replay.py","run.py"):assert (old/name).read_bytes()==(new/name).read_bytes()
actual=[]
for name in ("run.py","native37.py","pure37.py"):
 argv=[sys.executable,"-I","-S","-B",str(new/name),"--help"];started=time.monotonic()
 p=subprocess.Popen(argv,cwd=new,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 stdout,stderr=p.communicate(timeout=30)
 row=dict(argv=argv,pid=p.pid,exit_code=p.returncode,stdout=stdout.decode(),stderr=stderr.decode(),stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=hashlib.sha256(stdout).hexdigest(),stderr_sha256=hashlib.sha256(stderr).hexdigest(),both_EOF=True,elapsed_seconds=time.monotonic()-started)
 actual.append(row);assert p.returncode==0 and not stderr
report=dict(status="PASS_WHOLE_ORIGINAL37_V2_INVERSE_AND_ACTUAL_THREE_ISOLATED_CLIS",source_index=pin(new_raw),files=index["files"],complete_original_v2_inverse=inverse,actual_processes=actual,actual_native37_executed=False,actual_pure37_executed=False,source_only=True,original37_qualified=False,original131_qualified=False)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],source_index=pin(new_raw),actual_CLIs=len(actual),whole_original_files=len(inverse["files"]),source_only=True),sort_keys=True))
