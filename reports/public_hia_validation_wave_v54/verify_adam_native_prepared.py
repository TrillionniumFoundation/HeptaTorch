from pathlib import Path
import ast,hashlib,json,subprocess,sys
ROOT=Path("/run/heptatorch-root-workbench/wave49-evidence")
BASE=ROOT/"checkout/tools/current_runtime"
P=BASE/"combined_core3700_adam_order_v1/native-package"
OLD=BASE/"combined_core3700_v2/native-package"
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(p):return json.loads(p.read_bytes())
m=js(P/"native-source-manifest.json")
assert len(m["files"])==14 and m["functions"]==3700 and m["source_input_count"]==5
expected=set(m["files"])|{"native-source-manifest.json"}
assert {p.relative_to(P).as_posix() for p in P.rglob("*") if p.is_file()}==expected
for name,want in m["files"].items():
 raw=(P/name).read_bytes();assert pin(raw)==want
 assert (P/name).stat().st_mode&0o777==0o644 and not (P/name).is_symlink()
 if name.endswith(".py"):ast.parse(raw,filename=name)
reports=[]
for name,record,count in (("build.py","adam-order-build-derivation.json",9),("resource_build.py","adam-order-resource-derivation.json",6)):
 d=js(P/record);before=(OLD/name).read_bytes();after=(P/name).read_bytes()
 assert pin(before)==d["original"] and pin(after)==d["derived"] and len(d["changes"])==count
 text=before.decode()
 for e in d["changes"]:
  assert text.count(e["before"])==e["count"];text=text.replace(e["before"],e["after"],e["count"])
 assert text.encode()==after
 for e in reversed(d["changes"]):
  assert text.count(e["after"])==e["count"];text=text.replace(e["after"],e["before"],e["count"])
 assert text.encode()==before
 old,new=ast.parse(before),ast.parse(after)
 def assignments(tree,key):return [ast.dump(n.value,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in n.targets)]
 for key in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):assert assignments(old,key)==assignments(new,key)
 if name=="build.py":
  def phase(tree):return [ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="phase"]
  assert len(phase(old))==1 and phase(old)==phase(new)
  start=before.index(b"        need(successor['status']");end=before.index(b"        part=builder",start)
  assert after.count(before[start:end])==1
 reports.append(dict(file=name,original=pin(before),derived=pin(after),edits=count,entire_forward_and_reverse=True,all_original_limits_unchanged=True))
for name in ("native-basis-process.py","native-basis-resource.py"):
 assert (P/name).read_bytes()==(OLD/name).read_bytes()
for name in ("compose.py","source-lock.json","component-lock.json","contract.json","README.md"):
 assert (P/"source-package"/name).read_bytes()==(BASE/"combined_core3700_adam_order_v1/source-package"/name).read_bytes()
cli=[]
for name in ("build.py","resource_build.py"):
 argv=[sys.executable,"-I","-S","-B",str(P/name),"--help"]
 r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
 assert r.returncode==0 and not r.stderr
 for flag in (b"--common-native",b"--patch-package",b"--actual-common",b"--basis-native",b"--compiler",b"--output"):assert flag in r.stdout
 cli.append(dict(file=name,exit_code=0,stdout=pin(r.stdout),stderr=pin(r.stderr)))
result=dict(schema="heptatorch.root-adam3700-native-prepared-review.v1",status="PASS_FIFTEEN_SOURCE_CLOSURE_AND_FULL_CONTROLLER_INVERSES",closed_native_source_files=15,source_component_files=5,source=m["source"],controller_inverses=reports,original1200_phase_function_ast_identical=True,original3600_resource_limits_identical=True,whole_original_supervisor_and_resource_identical=True,complete_original3675_builder_block_identical=True,actual_cli=cli,actual_physical_source_verifier_executed_here=False,compiler_or_native_executed_here=False,full_pytorch_acceptance="HOLD")
(ROOT/"adam-successor-native-root-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
