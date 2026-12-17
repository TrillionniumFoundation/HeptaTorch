import ast,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
root=Path("/home/agent/heptatorch-generator59-resource300-r3-v1/source")
output=Path("/home/agent/heptatorch-generator59-resource300-r3-v1/source-format-v1")
output.mkdir(parents=True,exist_ok=False)
index=json.loads((root/"source-index.json").read_bytes())
actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
assert actual==set(index["files"])|{"source-index.json"}
for name,row in index["files"].items():
 p=root/name;raw=p.read_bytes()
 assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"] and stat.S_IMODE(p.stat().st_mode)==row["mode"]
 if name.endswith(".py"):compile(raw,str(p),"exec",dont_inherit=True,optimize=0)
proof=json.loads((root/"whole-source-inverses.json").read_bytes())
definitions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
for row in proof["derivations"]:
 before=(root/"basis"/row["name"]).read_bytes();after=(root/row["name"]).read_bytes();inverse=after
 assert len(before)==row["original"]["bytes"] and hashlib.sha256(before).hexdigest()==row["original"]["sha256"]
 assert len(after)==row["derived"]["bytes"] and hashlib.sha256(after).hexdigest()==row["derived"]["sha256"]
 for e in reversed(row["changes"]):
  assert inverse.count(e["after"].encode())==e["count"]==1
  inverse=inverse.replace(e["after"].encode(),e["before"].encode())
 assert inverse==before
 a,b=definitions(before),definitions(after)
 assert a.keys()==b.keys() and sorted(n for n in a if a[n]!=b[n])==sorted(row["changed_function_ASTs"])
rows=[]
for name in ("resume.py","native59.py","pure59.py"):
 command=[sys.executable,"-I","-S","-B",str(root/name),"--help"]
 p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd="/tmp")
 out,err=p.communicate(timeout=60)
 assert p.returncode==0 and not err
 assert b"--project" in out and b"--source-manifest-sha256" in out
 rows.append(dict(argv=command,pid=p.pid,exit_code=p.returncode,stdout=out.decode(),stderr=err.decode(),stdout_bytes=len(out),stdout_sha256=hashlib.sha256(out).hexdigest(),stderr_bytes=len(err),both_EOF=True))
report=dict(schema="heptatorch.original59.resource300.source-format.v1",status="PASS_COMPLETE_SOURCE_CENSUS_WHOLE_INVERSES_AND_THREE_REAL_CLIS",
 complete_files=len(actual),actual_source_index_sha256=hashlib.sha256((root/"source-index.json").read_bytes()).hexdigest(),
 inverse=proof,actual_CLIs=rows,native_executed=False,Torch_executed=False,original59_qualified=False,original131_qualified=False)
(output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","complete_files","actual_source_index_sha256","native_executed")}))
