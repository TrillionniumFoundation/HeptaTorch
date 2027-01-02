import ast,hashlib,json,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
started=time.monotonic();cpu=time.process_time();root=Path("/workspace/library-files/heptatorch-execution-cp175/owner/lowp-clone-public-gradfn-v1/native-prepared-v1")
EXPECTED={"FROZEN_D29_WORKER.py":{"bytes":23254,"sha256":"fe9a30b89a5107c20daf219dcc4aca0b135eb3923955218cd0990bdac8e7796e","git_blob_sha":"ac717f6e1aaf57afd4af466d5aa6b7604ccee5e4"},"FROZEN_REFERENCE_GRAPH_SCENARIO.v1.py":{"bytes":7361,"sha256":"d65b35f6076d03bbea08c21e720688dd403a637ba1eb8617a9aa6645669d7ccd","git_blob_sha":"e81a99ae291514c3c1ab694fda03f1f4094d7dbc"},"GRAPH_SCENARIO.native.v2.py":{"bytes":8047,"sha256":"3378bfa9a2a89873a3c92f808c9a9bee44d2761a9d9c661763388dec0f60bb79","git_blob_sha":"1f46a313eb5b2fbaebda08cf18b75a0d52b578cf"},"NATIVE_GRAPH12.template.v1.py":{"bytes":14788,"sha256":"ddc6d4123d90f9081c11d5c30f750178d77ab4f955df068064e2b9b93221cacc","git_blob_sha":"14bfe735225cdf5eda8d999ff720a9502d211bfa"},"COMPLETE_SCENARIO_INVERSE.v2.json":{"bytes":18046,"sha256":"f9d566e8ff9daf5d25806494be3f3ca042703b6d406eee2a3d13b56f927749ab","git_blob_sha":"a073eb59568357e943953e119b600b5aaab67990"}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
raws={};copies=[]
for name,want in EXPECTED.items():
 p=root/name;b=p.read_bytes();before=pin(b)
 if before!=want:
  assert b.endswith(b"\n")and pin(b[:-1])==want,"only additive transport newline may be normalized"
  b=b[:-1];p.write_bytes(b);assert p.read_bytes()==b
 raws[name]=b;assert pin(b)==want
 copies.append(dict(name=name,before=before,after=pin(b),one_transport_newline_removed=before!=want))
for n,b in raws.items():
 if n.endswith(".py"):compile(b,str(root/n),"exec");ast.parse(b)
def functions(b):
 text=b.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
 return {x.name:"".join(lines[x.lineno-1:x.end_lineno])for x in tree.body if isinstance(x,ast.FunctionDef)}
a=functions(raws["FROZEN_D29_WORKER.py"]);b=functions(raws["NATIVE_GRAPH12.template.v1.py"])
assert all(a[n]==b[n]for n in("load","site_audit","snapshot","caught"))
a=functions(raws["FROZEN_REFERENCE_GRAPH_SCENARIO.v1.py"]);b=functions(raws["GRAPH_SCENARIO.native.v2.py"]);assert a["graph_snapshot"]==b["graph_snapshot"]
r=json.loads(raws["COMPLETE_SCENARIO_INVERSE.v2.json"]);s=r["before"]
for e in r["edits"]:assert s.count(e["before"])==1;s=s.replace(e["before"],e["after"],1)
assert s==r["after"]and s.encode()==raws["GRAPH_SCENARIO.native.v2.py"]
for e in reversed(r["edits"]):assert s.count(e["after"])==1;s=s.replace(e["after"],e["before"],1)
assert s==r["before"]and s.encode()==raws["FROZEN_REFERENCE_GRAPH_SCENARIO.v1.py"]
report=dict(schema="heptatorch.graph12.native-controls-static.v1",status="PASS_COMPLETE_PYTHON_SYNTAX_AND_EXACT_BODY_RELATION",copies=copies,unchanged_original_worker_functions=["load","site_audit","snapshot","caught"],unchanged_graph_snapshot=True,complete_native_scenario_inverse=True,unbound_template_not_executed=True,Torch_executed=False,HIA_executed=False,native_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456))
assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15
rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();out=root/"STATIC_REPORT.v1.json"
with out.open("xb")as f:assert f.write(rb)==len(rb)
assert out.read_bytes()==rb
print(json.dumps(dict(status=report["status"],CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],report=pin(rb))))
