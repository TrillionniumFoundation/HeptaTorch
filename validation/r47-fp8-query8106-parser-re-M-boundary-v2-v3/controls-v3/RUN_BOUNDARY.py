"""Independent parser-memo dependency boundary; no SOURCE/HIA/model/native execution."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input pin");return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output readback");return dict(path=str(p),**pin(b))
def mod(name,b,path):
 ast.parse(b,path);m=types.ModuleType(name);m.__file__=path;sys.modules[name]=m;exec(compile(b,path,"exec"),m.__dict__);return m
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("boundary cannot execute children")
sys.addaudithook(audit)
qr=Path(sys.argv[1]).read_bytes();q=json.loads(qr);out=Path(q["output"]);out.mkdir(parents=False,exist_ok=False)
put(out/"SOURCE.py",Path(__file__).read_bytes());put(out/"INPUTS.json",qr)
start=time.time_ns();cpu=time.process_time_ns();R=dict(schema="r47.fp8-query8106.parser-memo-re-M-boundary.actual.v2",status="FAIL_BOUNDARY",SOURCE_executed=False,HIA_executed=False,compiler_executed=False,native_executed=False)
try:
 source=read(q["builder"]);index=json.loads(read(q["source_index"]));need(index["source82"]["tools/current_runtime/build.py"]==q["builder"],"exact current builder locator")
 newraw=read(q["memo"]);ir=read(q["inverse"]);I=json.loads(ir);a=I["whole_before_utf8"].encode();b=I["whole_after_utf8"].encode()
 need(pin(a)==I["before"]and pin(b)==I["after"]and b==newraw and len(I["edits"])==4,"complete four-edit endpoints")
 x=a
 for e in I["edits"]:
  before=e["before_utf8"].encode();after=e["after_utf8"].encode()
  need(pin(x)==e["whole_before"]and x.count(before)==e["count"]==1 and e["all_occurrences"]is False,"exact forward")
  x=x.replace(before,after,1);need(pin(x)==e["whole_after"],"intermediate whole forward")
 need(x==b,"entire forward")
 for e in reversed(I["edits"]):
  before=e["before_utf8"].encode();after=e["after_utf8"].encode();need(x.count(after)==1,"unique reverse");x=x.replace(after,before,1)
 need(x==a,"entire reverse")
 M=mod("_fp8_parser_original_builder",source,q["builder"]["path"]);original=M.parse_source;original_code=original.__code__;original_multiline=M.re.M
 Old=mod("_fp8_parser_memo_original16",a,"<entire_original_memo>");New=mod("_fp8_parser_memo_re_M17",b,q["memo"]["path"])
 old=Old.boundary(M,source);need(M.parse_source is original and M.re.M is original_multiline,"old original callable and flag restored")
 new=New.boundary(M,source);need(M.parse_source is original and M.parse_source.__code__ is original_code and M.re.M is original_multiline,"new original callable, code and flag restored")
 need(old["actual_controls"]==16 and new["actual_controls"]==17,"all original16 plus one")
 New.equal(old["controls"],new["controls"][:16])
 added=new["controls"][16];need(added==dict(name="warm_key_changed_re_M_uses_original_error",kind="error",complete_types_values_error_equal=True,original_parser_bypass=True),"exact new dependency negative")
 need(old["memo"]["original_callable_restored"]and new["memo"]["original_callable_restored"]and old["memo"]["failures_not_cached"]and new["memo"]["failures_not_cached"],"original close predicates")
 need(old["memo"]["complete_original_rows"]==new["memo"]["complete_original_rows"]and all(x["complete_original_reparse"]for x in new["memo"]["complete_original_rows"]),"same complete original keys fully reparsed")
 need(new["memo"]["bypasses"]==old["memo"]["bypasses"]+1,"one additional strict dependency bypass")
 proof=dict(schema="r47.fp8-query8106.parser-memo-re-M-boundary-proof.v2",builder=q["builder"],source_index=q["source_index"],original_memo=I["before"],current_memo=I["after"],inverse=q["inverse"],original16=old,current17=new,all_original16_exactly_retained=True,complete_original_parser_restored=True,re_M_type_and_value_guarded=True,full_inverse_pass=True,SOURCE_executed=False,HIA_executed=False)
 pp=put(out/"COMPLETE_PROOF.json",enc(proof))
 R.update(status="PASS_ORIGINAL16_PLUS_RE_M17_PARSER_BOUNDARY_ONLY",original_controls=16,current_controls=17,complete_proof=pp,builder=q["builder"],memo=q["memo"],inverse=q["inverse"],original_parser_restored=True,re_M_restored=True,source_index=q["source_index"])
except BaseException as e:R.update(error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R.update(started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=90))
rp=put(out/"REPORT.json",enc(R));hp=put(out/"HANDOFF.json",enc(dict(status=R["status"],report=rp,SOURCE_executed=False,HIA_executed=False,compiler_executed=False,native_executed=False)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
