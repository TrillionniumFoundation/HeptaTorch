#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==8907 and hashlib.sha256(_RAW).hexdigest()=="db0675c076c427a10e77c618664349b821c86cea80849baf641226d67159077a"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

def transform_review(a,f):
 raw,_=read(a.repo/PREFIX/"PREPARE_CONTROLS.py");m=module(raw,a.repo/PREFIX/"PREPARE_CONTROLS.py","_pure_current_controller_transform")
 tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
 trial=next(n for n in main.body if isinstance(n,ast.Try))
 branch=next(n for n in trial.body if isinstance(n,ast.If)and isinstance(n.test,ast.Compare)and isinstance(n.test.left,ast.Attribute)and n.test.left.attr=="mode")
 namespace=dict(m.__dict__);namespace.update(f=f,package_path=Path("/fixed-ci-source/package"),toolroot=Path("/fixed-ci-toolchain"),native=Path("/fixed-ci-native/result"))
 exec(compile(ast.Module(body=branch.body,type_ignores=[]),"exact-native-bindings","exec",dont_inherit=True,optimize=0),namespace)
 native_after=namespace["after"];native_edits=namespace["edits"]
 n0=next(i for i,n in enumerate(branch.orelse)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="before"for t in n.targets))
 n1=next(i for i,n in enumerate(branch.orelse[n0:],n0)if isinstance(n,ast.For)and isinstance(n.target,ast.Name)and n.target.id=="n")
 # These explicit placeholder metadata pins test only the complete string/AST transformations.
 # No native report, source gate, or identity admission is executed using them.
 namespace.update(base=Path("/fixed-ci-restored-v6"),expected_counts={"functions":4588,"blocks":44768,"instructions":211656,"external_calls":1,"unit_count":64},nr=b"unexecuted-report-binding",br=b"unexecuted-build-binding",image=b"unexecuted-image-binding")
 exec(compile(ast.Module(body=branch.orelse[n0:n1],type_ignores=[]),"exact-machine-bindings","exec",dont_inherit=True,optimize=0),namespace)
 machine_after=namespace["after"];machine_edits=namespace["edits"]
 return{"native":{"before":pin(f["ORIGINAL_NATIVE65.py"]),"derived_template":pin(native_after.encode()),"complete_edits":native_edits},"machine":{"before":pin(f["ORIGINAL_LOCAL_MACHINE64.py"]),"derived_template":pin(machine_after.encode()),"complete_edits":machine_edits},"all_original_control_inverses_executed":True,"native_metadata_placeholder_used_only_for_pure_template_syntax":True,"native_or_machine_or_source_gate_executed":False}
def main():
 a=args();bounded(60,90,536870912);begin=time.monotonic();cpu=time.process_time()
 out=a.root/"control-preflight";out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.composed-alpha.full65-ci.control-preflight.v1","status":"FAIL","native_or_linker_or_HIA_VM_or_Torch_executed":False}
 try:
  manifest,mh=checkout(a);f={n:read(a.repo/PREFIX/"frozen"/n,w)[0]for n,w in FIXED.items()}
  source_delta=parse(f["COMPLETE113_DELTA.json"])
  need(source_delta["entry"]["after_text"].encode()==f["ENTRY.py"],"entire original candidate entry")
  need(source_delta["changes"][-1]["path"]=="PROFILE.json"and source_delta["changes"][-1]["after_text"].encode()==f["PROFILE.json"],"entire exact candidate profile")
  for side in("source_before","source_after"):need(len(source_delta[side])==113 and len({r["path"]for r in source_delta[side]})==113,"whole113 source roles")
  need(len(source_delta["changes"])==4 and len(source_delta["unchanged_public_client"])==15,"four exact alpha changes and original public client")
  for row in source_delta["changes"]:
   if row["kind"]=="replace_complete_function":
    before,after=row["old_body"].encode(),row["new_body"].encode()
    need(before.count(b"block complete(cs:mutbuf,ck:u64,cn:u64,cm:u64,co:u64)")==1 and after.count(b"block complete(complete_s:mutbuf,complete_key:u64,cn:u64,cm:u64,co:u64)")==1,"complete exact alpha function identities")
   else:need(row["kind"]=="replace_complete_file"and pin(row["before_text"].encode())==row["before"]and pin(row["after_text"].encode())==row["after"],"complete profile/manifest file relation")
  python=[]
  for row in manifest["files"]:
   if row["path"].endswith(".py"):
    b,_=read(relative(a.repo,row["path"]),row);ast.parse(b,filename=row["path"]);compile(b,row["path"],"exec",dont_inherit=True,optimize=0);python.append(row["path"])
  transformations=transform_review(a,f);put(out/"COMPLETE_TRANSFORM_TEMPLATE_REVIEW.json",transformations)
  tb,_=read(a.repo/PREFIX/"WORKFLOW_TEMPLATE.json");wb,_=read(a.repo/".github/workflows/heptatorch-composed-public-optimizers-alpha-full65-once-v1.yml")
  need(tb.replace(b"__MANIFEST_BYTES__",str(a.manifest_bytes).encode()).replace(b"__MANIFEST_SHA256__",a.manifest_sha256.encode())==wb,"complete workflow exactly fixed template plus manifest binding")
  workflow=parse(wb);same(workflow["on"],{"push":{"branches":["main"],"paths":[PREFIX+"/TRIGGER.json"]}},"exact one push only")
  same(workflow["permissions"],{"actions":"read","contents":"read"},"read-only whole repository permission")
  need(workflow["concurrency"]["cancel-in-progress"]is False and set(workflow["jobs"])=={"full65"},"one independent noncanceling job")
  job=workflow["jobs"]["full65"];need("github.run_attempt == 1"in job["if"]and job["runs-on"]=="ubuntu-24.04","one exact first push")
  shells=[]
  for step in job["steps"]:
   if "run"in step:
    b=step["run"].encode();p=subprocess.run(["/usr/bin/bash","-n"],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
    need(p.returncode==0 and not p.stdout and not p.stderr,"complete actual Bash syntax")
    shells.append({"name":step["name"],"source":pin(b),"exit_code":0,"stdout_EOF":True,"stderr_EOF":True})
  head=subprocess.run(["/usr/bin/git","-C",str(a.repo),"rev-parse","HEAD"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
  need(head.returncode==0 and not head.stderr and head.stdout.decode()==a.head+"\n","actual checked out exact commit")
  recheck();need(time.monotonic()-begin<=90 and time.process_time()-cpu<=60,"original control preflight budget")
  report.update(status="PASS_COMPLETE_INPUTS_PYTHON_BASH_AND_CONTROL_INVERSES",manifest=mh,head=a.head,python_sources=python,shells=shells,transforms=transformations,all_fixed_inputs_rechecked=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-begin,inputs=list(WATCH.values()))
 except BaseException as ex:report.update(error_type=type(ex).__name__,error=str(ex),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-begin)
 finally:put(out/"REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report))},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
