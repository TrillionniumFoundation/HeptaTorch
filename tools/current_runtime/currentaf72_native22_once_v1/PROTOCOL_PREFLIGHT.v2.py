#!/usr/bin/env python3
"""Actual small protocol fixtures. Synthetic cgroup metadata is never a resource qualification."""
import argparse,ast,copy,ctypes,hashlib,json,os,resource,selectors,shutil,signal,subprocess,sys,time,traceback,types
from pathlib import Path
FIXED={"AF72_CI_COMMON.py":{"bytes":11433,"sha256":"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"},"DERIVE_FORMAL_CONTROLS.v2.py":{"bytes":8960,"sha256":"523ba2e1cbe58c0dffcb6e858351307557ed1e5fd6c73a7908f7e72fdb4b4768"},"PREPARE_NATIVE22_CI.v2.py":{"bytes":10853,"sha256":"d6703cbe9c1eb87a925e47511fe4b38c357460799967c0aa45cf64c982441a7c"},"AUDIT_NATIVE22_OUTPUT.v2.py":{"bytes":11440,"sha256":"2fe234827918119c46c2d9863bfafefe5644454c64d07954bd7daba24bce21d0"},"RUN_NATIVE22_STAGE.v2.py":{"bytes":12563,"sha256":"5291fb82c1f5b744de4a67eec2cd5bad19c7e1aa84aba85bfb2e8825ee8f960b"},"RUN_NATIVE22.template.py":{"bytes":28726,"sha256":"cc7863996ef088abb7a693efe08f5f3a89c045335e8c40cf0f99fd5c9fac566b"},"NATIVE_IO_CAPTURE.py":{"bytes":7836,"sha256":"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"},"ENTRY.py":{"bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"},"SUPERVISED65.py":{"bytes":21943,"sha256":"8d41793fcc77ab5a46cf456c02705509b62242b9975219ed4ee96b44d10aa752"},"MACHINE64.py":{"bytes":42183,"sha256":"f34dedd93d664c597364539ec9c86e801167c58e60170641b352c7aae1970afa"},"CI.py":{"bytes":66255,"sha256":"1e5b104cb64f9fb77bb61ce5d0857bef3eac4dfe355d6fefc864aba8e07013ea"},"CHECK_COMPLETE_ORIGINAL_HEADER.py":{"bytes":24974,"sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"},"dependencies/LOCAL_AF72_PROFILE.json":{"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"},"dependencies/LOCAL_C9A_PROFILE.json":{"bytes":41657,"sha256":"e935c9ffcc9f0680a0e271c490641638d90f16eca61ed6bf880210cde6bc4e8b"}}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole fixture output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole fixture readback")
def module(name,p):
 b=p.read_bytes();ast.parse(b);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("controls","package","parent","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),"fresh fixture root");a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("original small15-second fixture alarm")));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();report={"status":"FAIL","source_VM_executed":False,"native_HIA_image_executed":False,"Torch_executed":False,"resource_qualification":False,"fixture_cgroup_metadata_synthetic":True,"new_actual_small_Python_processes":True}
 try:
  inputs={}
  for name,w in FIXED.items():
   b=(a.controls/name).read_bytes();need(pin(b)==w,"whole frozen fixture input "+name);inputs[name]=w
   if name.endswith(".py"):ast.parse(b,filename=name)
  C=module("_af72_preflight_common",a.controls/"AF72_CI_COMMON.py")
  F=module("_af72_preflight_formal",a.controls/"DERIVE_FORMAL_CONTROLS.v2.py")
  # A local unreferenced commit validates actual Git-body binding without changing any ref.
  repo=a.output/"unreferenced-fixture-repository";repo.mkdir()
  def git(argv,data=None):
   p=subprocess.run(["/usr/bin/git","-C",str(repo),*argv],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=3,env={"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_AUTHOR_NAME":"HeptaTorch protocol fixture","GIT_AUTHOR_EMAIL":"fixture@example.invalid","GIT_COMMITTER_NAME":"HeptaTorch protocol fixture","GIT_COMMITTER_EMAIL":"fixture@example.invalid","GIT_AUTHOR_DATE":"2000-01-01T00:00:00Z","GIT_COMMITTER_DATE":"2000-01-01T00:00:00Z"})
   need(p.returncode==0,"local fixture Git process");return p.stdout
  git(["init","-q"])
  for name in FIXED:write(repo/C.PREFIX/name,(a.controls/name).read_bytes())
  def tree(directory):
   rows=[]
   for p in sorted(directory.iterdir(),key=lambda q:q.name):
    if p.name==".git":continue
    if p.is_dir():sha=tree(p);rows.append("040000 tree "+sha+"\t"+p.name+"\n")
    else:sha=git(["hash-object","-w","--stdin"],p.read_bytes()).decode().strip();rows.append("100644 blob "+sha+"\t"+p.name+"\n")
   return git(["mktree"],"".join(rows).encode()).decode().strip()
  head=git(["commit-tree",tree(repo)],b"Independent complete-control fixture; no ref update.\n").decode().strip()
  need(git(["for-each-ref"])==b"","no local or remote ref written")
  package=a.output/"fixed-af72-fixture-package";shutil.copytree(a.package,package)
  parent=a.output/"fixed-c9a-fixture-parent";parent.mkdir()
  write(parent/"PROFILE.json",(a.parent/"PROFILE.json").read_bytes())
  runtime="source82/tools/current_runtime/source/runtime.hepta"
  write(parent/runtime,(a.parent/runtime).read_bytes())
  original=(package/"PROFILE.json").read_bytes();parent_original=(parent/"PROFILE.json").read_bytes()
  baseline=json.loads(original);parent_baseline=json.loads(parent_original);rows=[]
  def profile_fixture(label,p,pp,accept):
   (package/"PROFILE.json").write_bytes(enc(p));(parent/"PROFILE.json").write_bytes(enc(pp))
   error=None;good=False
   try:
    outputs,relation=F.generate(repo,head,package,a.output/"formal-fixture",parent)
    for name,b in outputs.items():ast.parse(b,filename=name)
    good=True
   except (ValueError,AssertionError,KeyError,TypeError)as e:error=type(e).__name__+": "+str(e)
   need(good==accept,"complete formal profile fixture "+label)
   row={"label":label,"accepted":good,"expected_accept":accept,"error":error,"complete_candidate_profile":p,"complete_parent_profile":pp}
   if good:row["controls"]={k:pin(v)for k,v in outputs.items()};row["relation"]=relation
   rows.append(row)
  profile_fixture("full-fixed-real-baseline",baseline,parent_baseline,True)
  changed_parent=copy.deepcopy(parent_baseline)
  changed_parent["source_derivation"]["generator"]={"fixture":"new physical source generator, not executed"}
  changed_parent["source_derivation"]["complete_source_relation"]={"fixture":"new transport identity, not proof"}
  changed=copy.deepcopy(baseline);pr=enc(changed_parent)
  changed["source_derivation"]["parent_profile"]={**pin(pr),"git_blob_sha":C.git(pr)}
  changed["source_derivation"]["parent_source_derivation"]=changed_parent["source_derivation"]
  profile_fixture("explicit-two-parent-provenance-fields",changed,changed_parent,True)
  mutations=[]
  for label,change in [
   ("false-versus-zero",lambda x:x.__setitem__("runtime_qualified",0)),
   ("image-cap",lambda x:x["original14_limits"].__setitem__("image_bytes",16777217)),
   ("population",lambda x:x["source_counts"].__setitem__("functions",4525)),
   ("fixed-file-pin",lambda x:x["files"][sorted(x["files"])[0]].__setitem__("sha256","0"*64)),
   ("unknown-top-field",lambda x:x.__setitem__("new_unknown",False)),
   ("native-qualification",lambda x:x["source_derivation"].__setitem__("native_qualification",True)),
   ("false-versus-zero-source",lambda x:x["source_derivation"].__setitem__("Core_gate_grant_issued",0)),
   ("changed-function-population",lambda x:x["source_derivation"]["changed_original_function_names"].append("unexpected")),
   ("wrong-parent-profile",lambda x:x["source_derivation"]["parent_profile"].__setitem__("sha256","0"*64)),
   ("wrong-parent-source",lambda x:x["source_derivation"]["parent_runtime"].__setitem__("sha256","0"*64)),
   ("original-proof-change",lambda x:x["source_derivation"]["source_proofs"].__setitem__("source_only",False))]:
   x=copy.deepcopy(baseline);change(x);mutations.append((label,x,parent_baseline))
  for label,change in[
   ("parent-false-zero",lambda x:x.__setitem__("runtime_qualified",0)),
   ("parent-removal-population",lambda x:x["source_derivation"].__setitem__("removed_total_dead_scalar_operations",264)),
   ("parent-extra-provenance",lambda x:x["source_derivation"].__setitem__("unexpected",True))]:
   pp=copy.deepcopy(parent_baseline);change(pp);x=copy.deepcopy(baseline);pr=enc(pp);x["source_derivation"]["parent_profile"]={**pin(pr),"git_blob_sha":C.git(pr)};x["source_derivation"]["parent_source_derivation"]=pp["source_derivation"];mutations.append((label,x,pp))
  for label,x,pp in mutations:profile_fixture(label,x,pp,False)
  write(a.output/"COMPLETE_PROFILE_FIXTURES.json",enc(rows))
  # Only this complete frozen function is called, with an explicit synthetic cgroup adapter.
  raw=(a.controls/"RUN_NATIVE22_STAGE.v2.py").read_bytes();tree=ast.parse(raw)
  nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="supervise"];need(len(nodes)==1,"one whole actual supervise function")
  fragment=ast.get_source_segment(raw.decode(),nodes[0]);pipe_rows=[]
  for label,program,accept,seconds,event_change in[
   ("complete-large-stdout","import os;os.write(1,b'A'*131073)",True,3,False),
   ("partial-write-then-clean-EOF","import os,time;os.write(1,b'begin');time.sleep(.02);os.write(1,b'end')",True,3,False),
   ("actual-nonzero-exit","import os;os.write(1,b'partial');os._exit(3)",False,3,False),
   ("actual-nonempty-stderr","import os;os.write(2,b'E'*98305)",False,3,False),
   ("actual-timeout-kill-wait-drain","import os,time;os.write(1,b'prefix');time.sleep(5)",False,.15,False),
   ("actual-resource-refusal-kill-drain","import os,time;os.write(1,b'prefix');time.sleep(5)",False,3,True)]:
   out=a.output/"pipe-fixtures"/label;out.mkdir(parents=True);state={"p":None}
   group=out/"synthetic-group"
   def current():
    p=state["p"];return [os.getpid()]+([p.pid]if p is not None and p.poll()is None else[])
   class MetadataPath:
    def __init__(self,p):self.p=Path(p)
    def __fspath__(self):return os.fspath(self.p)
    def joinpath(self,*ps):return MetadataPath(self.p.joinpath(*ps))
    def read_text(self):
     if self.p==group/"cgroup.procs":return "".join(str(x)+"\n"for x in current())
     if self.p==Path("/proc/self/task")/str(os.getpid())/"children":return " ".join(str(x)for x in current()if x!=os.getpid())
     return self.p.read_text()
   baseline={"proc_cgroup":"0::/synthetic-fixture\n","cgroup":"/synthetic-fixture","cgroup_path":str(group),"cgroup_dev":0,"cgroup_inode":0,"pid":os.getpid(),"nice":19,"RLIMIT_CPU":[-1,-1],"RLIMIT_AS":[-1,-1],"memory.max":"4294967296\n","cpu.max":"max 100000\n","child_cgroups":[],"memory.events":"max 0\noom 0\noom_kill 0\noom_group_kill 0\n","cgroup.procs":str(os.getpid())+"\n"}
   def resources():
    d=copy.deepcopy(baseline);d["cgroup.procs"]="".join(str(x)+"\n"for x in current())
    if event_change and state["p"]is not None:d["memory.events"]=d["memory.events"].replace("max 0","max 1")
    return d
   def cleanup(before,base,actions,until):
    p=state["p"]
    if p is not None and p.poll()is None:
     os.killpg(p.pid,signal.SIGKILL);actions.append({"pid":p.pid,"signal":int(signal.SIGKILL),"actual_controlled_fixture_group":True})
     pid,status=os.waitpid(p.pid,0);actions.append({"reaped_pid":pid,"wait_status":status,"exit_code":os.waitstatus_to_exitcode(status)})
     p.returncode=os.waitstatus_to_exitcode(status)
   def popen(*args,**kw):
    p=subprocess.Popen(*args,**kw);state["p"]=p;return p
   N=types.SimpleNamespace(resources=resources,ints=C.events,cleanup_owned=cleanup)
   S=types.SimpleNamespace(Popen=popen,DEVNULL=subprocess.DEVNULL,PIPE=subprocess.PIPE)
   ns={"C":C,"Path":MetadataPath,"os":os,"ctypes":ctypes,"selectors":selectors,"subprocess":S,"time":time,"traceback":traceback}
   exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a.controls/"RUN_NATIVE22_STAGE.v2.py"),"exec"),ns)
   error=None;ok=False
   try:result=ns["supervise"]([sys.executable,"-I","-S","-B","-c",program],Path("/"),out,N,baseline,time.monotonic()+seconds);ok=True
   except (ValueError,AssertionError)as e:error=type(e).__name__+": "+str(e)
   need(ok==accept,"actual pipe fixture "+label)
   actual=json.loads((out/"WORKER_PROCESS.json").read_bytes())
   need(actual["stdout_EOF"]and actual["stderr_EOF"]and state["p"].returncode is not None,"every actual controlled fixture wait and dual EOF")
   if label=="complete-large-stdout":need((out/"stdout.bin").read_bytes()==b"A"*131073,"all bytes beyond pipe and65KiB boundary")
   if label=="actual-nonempty-stderr":need((out/"stderr.bin").read_bytes()==b"E"*98305,"all stderr beyond65KiB")
   if "kill" in label:need(actual["exit_code"]==-signal.SIGKILL,"actual signal exit preserved")
   pipe_rows.append({"label":label,"accepted":ok,"expected_accept":accept,"error":error,"actual_terminal":actual,"synthetic_metadata_only":True})
  write(a.output/"COMPLETE_PIPE_FIXTURES.json",enc({"complete_function_utf8":fragment,"complete_function_pin":pin(fragment.encode()),"cases":pipe_rows}))
  pure=[]
  for label,b in[("duplicate-json",b'{"x":1,"x":2}'),("nonfinite-json",b'{"x":NaN}')]:
   try:C.parse(b)
   except ValueError as e:pure.append({"label":label,"rejected":True,"error":str(e)})
   else:raise AssertionError("bad JSON accepted")
  report.update(status="PASS_SMALL_REAL_PIPE_AND_COMPLETE_FORMAL_PROFILE_CONTROLS",input_pins=inputs,AST_files=sum(x.endswith(".py")for x in inputs),unreferenced_fixture_commit=head,no_ref_update=True,profile_cases=len(rows),profile_accepted=sum(x["accepted"]for x in rows),profile_refused=sum(not x["accepted"]for x in rows),actual_pipe_cases=len(pipe_rows),actual_pipe_accepted=sum(x["accepted"]for x in pipe_rows),pure_refusals=pure,unchanged_supervise_function=pin(fragment.encode()))
 except BaseException:report["error"]=traceback.format_exc()
 finally:
  signal.alarm(0);report["elapsed_seconds"]=time.monotonic()-start;report["CPU_seconds"]=time.process_time()-cpu
  report["actual_RLIMIT_CPU"]=list(resource.getrlimit(resource.RLIMIT_CPU));report["actual_RLIMIT_AS"]=list(resource.getrlimit(resource.RLIMIT_AS))
  if report["elapsed_seconds"]>15 or report["CPU_seconds"]>10:report["status"]="FAIL_OBSERVED_SMALL_FIXTURE_RESOURCE_BOUND"
  write(a.output/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":pin(enc(report)),"error":report.get("error")},sort_keys=True),flush=True)
 return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
