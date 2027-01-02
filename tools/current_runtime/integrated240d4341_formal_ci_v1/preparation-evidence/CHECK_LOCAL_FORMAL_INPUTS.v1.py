#!/usr/bin/env python3
"""Exercise the complete original preflight prefix on exact local inputs, without fabricating a Git commit."""
import ast,hashlib,json,resource,signal,time,types,sys
from pathlib import Path
HERE=Path("/workspace/library-files/heptatorch-execution-cp175/source/integrated240d4341-formal-ci-v1")
REPO=Path("/tmp/heptatorch-integrated240d4341-formal-ci-v1/control-prepared-v2/checkout")
PREFIX="tools/current_runtime/integrated240d4341_formal_ci_v1"
ROOT=Path("/tmp/heptatorch-integrated240d4341-formal-ci-v1/local-precheck-v1")
MANIFEST={"bytes":15436,"sha256":"ad9c05b1b8cbc61dd83c8b11508fe2a786ed243e43468cfd3b5d348aa06207a2"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def create(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"whole written readback");return pin(b)
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912),"original60CPU512MiB independent check")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("original90wall")));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();out=ROOT/"pure-preflight";out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.integrated240d4341.local-original-preflight-prefix.v1","status":"FAIL","native_or_linker_or_VM_started":False,"production_git_commit_gate_executed":False,"production_systemd_or_cgroup_qualification":False}
 try:
  mf=(REPO/PREFIX/"CHECKOUT_INPUTS.json").read_bytes();need({k:pin(mf)[k]for k in MANIFEST}==MANIFEST,"entire fixed manifest")
  manifest=json.loads(mf);rows={r["path"]:r for r in manifest["files"]};need(len(rows)==manifest["file_count"]==54,"full unique checkout roles")
  raw=(REPO/PREFIX/"CHECK_PREFLIGHT.py").read_bytes();need(pin(raw)=={k:rows[PREFIX+"/CHECK_PREFLIGHT.py"][k]for k in pin(raw)},"full pinned production checker")
  m=types.ModuleType("_exact_current_preflight_prefix");m.__file__=str(REPO/PREFIX/"CHECK_PREFLIGHT.py");sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
  tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main");trial=next(n for n in main.body if isinstance(n,ast.Try))
  i=next(i for i,n in enumerate(trial.body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="head"for t in n.targets))
  tail=ast.get_source_segment(raw.decode(),trial.body[i]);need('"/usr/bin/git"'in tail and '"rev-parse"'in tail and '"HEAD"'in tail,"original real Git-head gate remains in full production code")
  a=types.SimpleNamespace(repo=REPO,root=ROOT,manifest_bytes=MANIFEST["bytes"],manifest_sha256=MANIFEST["sha256"])
  ns=dict(m.__dict__);ns.update(a=a,out=out)
  exec(compile(ast.Module(body=trial.body[:i],type_ignores=[]),"complete-production-preflight-before-real-HEAD","exec",dont_inherit=True,optimize=0),ns)
  m.recheck()
  rel=json.loads((HERE/"COMPLETE_FORMAL_CONTROL_RELATIONS.v2.json").read_bytes());relations=[]
  for r in rel["controller_relations"]:
   if "edits"in r:
    text=r["before"]["text"]
    for e in r["edits"]:
     j=e["offset"];need(text[j:j+len(e["before"])]==e["before"],"whole exact forward offset");text=text[:j]+e["after"]+text[j+len(e["before"]):]
    need(text==r["after"]["text"],"entire forward source equality")
    for e in reversed(r["edits"]):
     j=e["offset"];need(text[j:j+len(e["after"])]==e["after"],"whole exact inverse offset");text=text[:j]+e["before"]+text[j+len(e["after"]):]
    need(text==r["before"]["text"],"entire original source inverse")
    need(pin(r["after"]["text"].encode())==r["after"]["content"],"whole controller proof pin")
    relations.append({"name":r["name"],"before":r["before"]["content"],"after":r["after"]["content"],"edits":len(r["edits"]),"whole_forward_and_inverse":True})
  need(len(relations)==7,"all seven complete controller derivations")
  env=ns["transformations"];need(env["all_original_control_inverses_executed"]and env["native_or_machine_or_source_gate_executed"]is False,"original exact binding prefixes scope")
  # Independent full frozen population bindings; never invoke native main.
  frozen=REPO/PREFIX/"frozen";constants={}
  for name,wanted in (("ORIGINAL_NATIVE65.py",("EXPECTED_PROFILE","SOURCE")),("ORIGINAL_LOCAL_MACHINE64.py",("EXPECTED_PROFILE","EXPECTED_ENTRY","EXPECTED_IMAGE","EXPECTED_COUNTS"))):
   text=(frozen/name).read_text();t=ast.parse(text);d={n.targets[0].id:ast.literal_eval(n.value)for n in t.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in wanted};need(set(d)==set(wanted),"complete fixed binding literals")
   constants[name]=d
  need(constants["ORIGINAL_NATIVE65.py"]["SOURCE"]==m.SOURCE and constants["ORIGINAL_NATIVE65.py"]["EXPECTED_PROFILE"]==m.PROFILE,"native current source/profile")
  mc=constants["ORIGINAL_LOCAL_MACHINE64.py"]
  need(mc["EXPECTED_PROFILE"]==m.PROFILE and mc["EXPECTED_IMAGE"]==m.EXPECTED_IMAGE and mc["EXPECTED_ENTRY"]==m.short(m.FIXED["ENTRY.py"]),"machine complete current identity")
  need(mc["EXPECTED_COUNTS"]=={"functions":4671,"blocks":45335,"instructions":215204,"external_calls":27476,"unit_count":64},"all exact current machine counts")
  used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=60 and elapsed<=90,"actual prefix check original resource budget")
  proof={"whole_manifest":pin(mf),"original_preflight":pin(raw),"executed_try_statements":i,"unexecuted_real_Git_head_statement":tail,"python_sources":ns["python"],"shells":ns["shells"],"whole_transformations":env,"controller_relations":relations,"frozen_current_constants":constants,"inputs":list(m.WATCH.values())}
  pp=create(out/"COMPLETE_PROOF.json",enc(proof))
  report.update(status="PASS_COMPLETE_LOCAL_INPUT_CONTROL_AND_SOURCE_BINDING_PREFLIGHT_ONLY",proof=pp,manifest=pin(mf),whole_file_count=54,python_sources=len(ns["python"]),bash_sources=len(ns["shells"]),controller_relations=7,CPU_seconds=used,wall_seconds=elapsed)
 except BaseException as ex:report.update(error_type=type(ex).__name__,error=str(ex),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 finally:
  r=create(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":r},sort_keys=True))
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
