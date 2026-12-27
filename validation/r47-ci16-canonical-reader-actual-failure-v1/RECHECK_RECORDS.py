"""Recheck the failed CI16 records with one corrected canonical-copy assertion.
This does not rerun or relabel the original GitHub job.
"""
import hashlib,json,os,pathlib,resource,signal,sys,time,traceback,types
P=pathlib.Path;root=P(sys.argv[1]);resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);started=time.monotonic()
VOUT=P("/home/runner/work/_temp/cast-half-saved-query-release-ssa-source-52177657811-1")
VREPO=P("/home/runner/work/HeptaTorch/HeptaTorch")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(n,path):
 m=types.ModuleType(n);m.__file__=str(path);sys.modules[n]=m;exec(compile(path.read_bytes(),str(path),"exec"),m.__dict__);return m
A=module("_ci16_records_original",root/"controls/ORIGINAL_CI16.py");B=module("_ci16_records_corrected",root/"controls/CORRECTED_CI16.py");U=module("_ci16_records_parent15",root/"controls/ORIGINAL_CI15.py")
raw_reader=U.read;raw_members=U.members;access={}
def translate(p):
 p=P(p)
 if p==VOUT or VOUT in p.parents:return root/"artifacts"/p.relative_to(VOUT)
 if p==VREPO or VREPO in p.parents:return root/"repository"/p.relative_to(VREPO)
 raise ValueError("undeclared original path "+str(p))
def read(p,expected=None):
 p=P(p);target=translate(p);b=raw_reader(target,expected);row=dict(logical=str(p),physical=str(target),**pin(b))
 need(str(p)not in access or access[str(p)]==row,"stable physical source binding");access[str(p)]=row;return b
def members(p):return raw_members(translate(p))
for m in(A,B,U):m.read=read;m.members=members
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("records-only checker forbids processes and network")
sys.addaudithook(audit)
cfg=json.loads((root/"controls/INPUTS16.json").read_bytes());files={n:raw_reader(root/"repository"/cfg["census"]["namespace"]/n,e)for n,e in cfg["census"]["files"].items()}
R=dict(schema="r47.ci16.actual-records-canonical-reader-recheck.v1",status="STARTING",source_executed=False,compiler_executed=False,native_executed=False,new_GitHub_execution=False,original_job_status="FAIL_UNCHANGED",host_uid=os.getuid(),host_gid=os.getgid())
try:
 original_report=json.loads(read(VOUT/"ci16/FINAL_REPORT.json"));stage=original_report["stages"][-1]
 need(original_report["status"]=="FAIL_NEW_CI_ORIGINAL15_OR_TYPED_HALF_LEAF_CENSUS"and stage["status"]=="FAIL"and stage["exit_code"]==0 and stage["error"]["text"]=="whole copied HIA spec","exact original failure")
 identity=original_report["identity"];need(identity["run_id"]=="52177657811"and identity["repository"]=="TrillionniumFoundation/HeptaTorch","original GitHub identity")
 receipt=json.loads(U.local_pin(VOUT/"ci16",stage["receipt"]));observed=json.loads(U.local_pin(VOUT/"ci16",receipt["observed_cgroup"]));request=json.loads(read(P(stage["receipt"]["path"]).parent/"REQUEST.json",observed["request"]))
 need(receipt["exit_code"]==0 and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None,"original source actual full0")
 need(receipt["timeout_seconds"]==request["timeout_seconds"]==observed["runtime_max_seconds"]==180 and receipt["memory_max_bytes"]==request["memory_max_bytes"]==2147483648 and observed["memory_max"]=="2147483648","original actual budgets")
 need(receipt["identity"]==identity and receipt["command"]==request["command"]==observed["actual_command"]and receipt["cwd"]==request["cwd"]==observed["cwd"]==str(VREPO),"original command and identity")
 need(observed["uid"]==request["uid"]and observed["gid"]==request["gid"],"original runner account consistency")
 for key in("launch","observed_cgroup","stdout","stderr"):U.local_pin(VOUT/"ci16",receipt[key])
 prior=json.loads(read(VOUT/"ci16/ci15/FINAL_REPORT.json"));need(prior["status"]=="PASS_NEW_CI_ORIGINAL13_AND_LEAF_CAPACITY_SOURCE_ONLY"and len(prior["stages"])==15 and all(x["status"]=="PASS"for x in prior["stages"]),"original15 stage dispositions")
 try:A.verify_census(U,VREPO,VOUT/"ci16",cfg,files)
 except ValueError as e:need(str(e)=="whole copied HIA spec","specific reproduced original failure");old_error=str(e)
 else:raise ValueError("original rejection no longer reproduced")
 integration=B.verify_census(U,VREPO,VOUT/"ci16",cfg,files)
 need(integration["all110_inverse_replayed"]and integration["all28_clients_unchanged"]and integration["all4453_function_ABIs_unchanged"]and integration["model_controls"]==191 and integration["model_rejections"]==174,"complete remaining census validation")
 R.update(status="PASS_CORRECTED_CI16_RECORD_VALIDATION_ONLY",original_rejection=old_error,corrected_integration=integration,original_source_receipt=stage["receipt"],original_uid=request["uid"],original_gid=request["gid"],logical_physical_reads=len(access),all_source_and_model_bytes_unchanged=True,original_13_and15_reports_preserved=True)
except BaseException as error:R.update(status="FAIL_RECORD_RECHECK",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-started;R["reads"]=[access[k]for k in sorted(access)]
out=root/"RECHECK_REPORT.json";b=enc(R)
with out.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
need(out.read_bytes()==b,"complete report")
print(json.dumps(dict(status=R["status"],error=R.get("error"),reads=len(access),elapsed_seconds=R["elapsed_seconds"],report=dict(path=str(out),**pin(b))),sort_keys=True))
raise SystemExit(0 if R["status"]=="PASS_CORRECTED_CI16_RECORD_VALIDATION_ONLY"else 1)
