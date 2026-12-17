import ast,hashlib,json,pathlib,sys
r=pathlib.Path("/home/agent/heptatorch-generator131-r3-v6/original24-copy-source-v2")
old=pathlib.Path("/home/agent/heptatorch-generator131-r3-v6/original24-format-v2/source")
inv=json.loads(r.parent.joinpath("original24-copy-v2-source-inverse.json").read_bytes())
idx=json.loads((r/"source-index.json").read_bytes())
assert idx["file_count"]==len(idx["files"])==7
assert {p.name for p in r.iterdir()}==set(idx["files"])|{"source-index.json"}
for n,row in idx["files"].items():
 raw=(r/n).read_bytes()
 assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"] and (r/n).stat().st_mode&511==row["mode"]
 if n.endswith(".py"):compile(raw,str(r/n),"exec",dont_inherit=True,optimize=0)
base=(old/"source.py").read_bytes();derived=(r/"source.py").read_bytes();current=base
for e in inv["edits"]:
 a=e["before"].encode();b=e["after"].encode();assert current.count(a)==e["count"] and b not in current;current=current.replace(a,b)
assert current==derived
for e in reversed(inv["edits"]):
 a=e["before"].encode();b=e["after"].encode();assert current.count(b)==e["count"];current=current.replace(b,a)
assert current==base
def funcs(raw):return {x.name:ast.dump(x,include_attributes=False) for x in ast.parse(raw).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
a,b=funcs(base),funcs(derived);assert a.keys()==b.keys()
assert {n for n in a if a[n]!=b[n]}=={"own","bindings"}
for n in ("worker.py","run.py","reference_trace.py"):assert (r/n).read_bytes()==(old/n).read_bytes()
report=dict(status="PASS_ALL8_SOURCE_BYTES_AST_AND_WHOLE_ORIGINAL_SOURCE_INVERSE",source_files=8,
 source_manifest_sha256=hashlib.sha256((r/"source-index.json").read_bytes()).hexdigest(),
 changed_original_function_ASTs=["bindings","own"],original_comparison_worker_coordinator_and_replay_unchanged=True,
 native_executed=False,Torch_executed=False,source_stage_executed=False,original24_qualified=False,
 actual_process=dict(argv=sys.orig_argv,isolated=sys.flags.isolated,no_site=sys.flags.no_site,optimize=sys.flags.optimize))
p=r.parent/"original24-copy-v2-format-report.json";p.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report))
