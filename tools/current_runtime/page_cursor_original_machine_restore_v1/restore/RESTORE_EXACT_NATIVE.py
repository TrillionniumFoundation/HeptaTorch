import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import re,stat,traceback,zlib,base64,subprocess,ctypes
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
BUDGET=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912,linker_timeout_seconds=20)
READS={}
READ_CALLS=0
FACT={"bytes":236395,"sha256":"3c0b2f9ba9106bd99b58ab7df3515d6bd49b928646c40fac101d5f835c26a6d2"}
ALIASES={"bytes":871023,"sha256":"1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442"}
PREVIOUS={"bytes":6331,"sha256":"5646b0c083986324dce3adb8ba1dc233b50dda52871f8eee80f7751be0075702"}
CUSTODY={"bytes":1082123,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-machine455-closure-census-v1/COMPLETE455_INPUT_CUSTODY.json","sha256":"9a22a423380143f441f7cd1ea6d76fd8c603e7dcdeb0294dad52305063485b6e"}
RESTORE_BYTES={"bytes":577160,"sha256":"2a56c160865dac3886c47fd0dd1c01055e63a76977180054065f1d63532a8f8b"}
LINK_REQUEST={"bytes":20739668,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/cold/link.request.bin","sha256":"300590da82d9fab1e9e7d319c7455c9187eb69e6416f8fc1c8aae6d6fbe5827f"}
LINKER={"bytes":450560,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/cold/toolchain/stack-linker-session","sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
NATIVE={"bytes":16769024,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/cold/heptatorch","sha256":"7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505"}
BUILD={"bytes":108669,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/cold/build.json","sha256":"54c566fae519274447ce310d845c14d018a00ac4953c09d39be0e6948a2c6901"}
BINDER={"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_SOURCE_COLD_BINDING.ai-v5-seven-copy-v3.py","bytes":53906,"sha256":"3be622ef405022b2eb9425e64fa89a0adf8c61c62a989e84c88eac936f5e6309"}
MACHINE={"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_READONLY_MACHINE_BINDING.py","bytes":9546,"sha256":"45ffaf2d797df9f2423f09b643ddc2225500cec2a4401a7fbaabe7057ff45bd2"}
def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
STAMP_FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink","st_mode","st_uid","st_gid")
def snapshot(path):
 p=Path(path);need(p.is_absolute()and str(p)==path and ".."not in p.parts,"canonical snapshot path")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  value=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
  need(stat.S_ISREG(value.st_mode)and value.st_nlink==1,"ordinary single-link snapshot")
  return {k:getattr(value,k)for k in STAMP_FIELDS}
 finally:os.close(parent)
def exact_observation(row):
 before=snapshot(row["path"]);data=stable_read(row);after=snapshot(row["path"])
 need(before==after,"original complete read enclosed in unchanged nine-field identity")
 return data,dict(status="PRESENT_AND_EXACT",actual_pin=pin(data),stat_before=before,stat_after=after)
def absent(path):
 try:snapshot(path)
 except FileNotFoundError:return True
 return False
def open_directory(path):
 p=Path(path);need(p.is_absolute()and str(p)==path and ".."not in p.parts,"absolute original directory")
 fd=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);os.close(fd);fd=child
  return fd
 except BaseException:os.close(fd);raise
def publish_no_replace(staged,destination):
 parent=open_directory(str(Path(destination).parent));srcparent=open_directory(str(staged.parent))
 try:
  libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
  rename.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);rename.restype=ctypes.c_int
  result=rename(srcparent,os.fsencode(staged.name),parent,os.fsencode(Path(destination).name),1)
  need(result==0,"Linux atomic RENAME_NOREPLACE failed errno="+str(ctypes.get_errno()))
  os.fsync(parent);os.fsync(srcparent)
 finally:os.close(srcparent);os.close(parent)
def archive(out,inputs):
 data=b"";members=[]
 for name,raw in inputs:
  members.append(dict(name=name,offset=len(data),**pin(raw)));data+=raw
 packed=zlib.compress(data,9);d=zlib.decompressobj();restored=d.decompress(packed,len(data)+1)
 need(restored==data and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","complete original-byte archive inverse")
 compressed=put(out/"RESTORATION_AND_CENSUS.exact.bin.zlib",packed);pages=[]
 for i,at in enumerate(range(0,len(packed),48000)):
  part=packed[at:at+48000];text=base64.b64encode(part)
  need(base64.b64decode(text,validate=True)==part,"complete archive page inverse")
  pages.append(dict(ordinal=i,offset=at,source_slice=pin(part),file=put(out/("part-%04d.base64.txt"%i),text)))
 idx=dict(schema="r47.original32.machine455-exact-restoration-archive.v1",decoded=pin(data),compressed=compressed,members=members,parts=pages,original_raw_integer_lexemes_preserved=True,whole_original_bytes_recovered=True,full_SOURCE_admission=None)
 return put(out/"ARCHIVE_INDEX.json",enc(idx))
def alarm_handler(_signum,_frame):raise TimeoutError("original artifact reproduction finite wall budget")
def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original-artifact reproduction")
 request_raw=sys.stdin.buffer.read(65537);need(len(request_raw)<=65536,"bounded complete request");q=parse(request_raw)
 fields=("driver","original_caller","fact","aliases","previous_report","previous_custody","original_report_bytes","binder","machine","build","linker","link_request")
 need(set(q)==set(fields)|{"schema","ready","native","output","resource"}and q["schema"]=="r47.original32.exact-old-linker-artifact-restoration.v1"and q["ready"]is True,"closed actual restoration request")
 need(q["resource"]==BUDGET and q["native"]==NATIVE and q["linker"]==LINKER and q["link_request"]==LINK_REQUEST and q["build"]==BUILD and q["binder"]==BINDER and q["machine"]==MACHINE,"fixed artifact and original tool identities")
 need(Path(__file__)==Path(q["driver"]["path"])and Path(q["driver"]["path"]).parent==ROOT and q["output"]==str(ROOT/"original32-machine455-exact-artifact-restoration-v1"),"exact new isolated controller/output")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 fixed={k:stable_read(q[k])for k in fields}
 need(pin(fixed["fact"])==FACT and pin(fixed["aliases"])==ALIASES and pin(fixed["previous_report"])==PREVIOUS and pin(fixed["previous_custody"])==ident(CUSTODY)and pin(fixed["original_report_bytes"])==RESTORE_BYTES,"complete historical closure and raw recovery source bytes")
 original=fixed["original_caller"];current=fixed["driver"]
 need(original[:original.index(b"\nimport re,stat,traceback,zlib")]==current[:current.index(b"\nimport re,stat,traceback,zlib")],"entire original helpers byte-identical")
 need(original[original.index(b"def stable_read(r):"):original.index(b"def alarm_handler")]==current[current.index(b"def stable_read(r):"):current.index(b"STAMP_FIELDS=")],"entire original nine-field reader byte-identical")
 fact,aliases,prior,old,restored_reports,build=(parse(fixed[k])for k in("fact","aliases","previous_report","previous_custody","original_report_bytes","build"))
 need(prior["custody"]==q["previous_custody"]and prior["counts"]==dict(PRESENT_AND_EXACT=450,MISSING=5,CONFLICT=0)and len(old["all455"])==455,"exact observed missing-state population")
 need(len(fact["watched_inputs"])==455 and sum(r["bytes"]for r in fact["watched_inputs"].values())==160757645,"original455 extent")
 need(len(aliases["aliases"])==1046 and sum(r["logical"]["bytes"]for r in aliases["aliases"])==249582537,"original1046 alias extent")
 amap={x["logical"]["path"]:x for x in aliases["aliases"]};need(len(amap)==1046,"unique exact alias map")
 plans=[]
 for path,row in fact["watched_inputs"].items():
  selected=amap.get(path)
  if selected is not None:need(row==selected["logical"],"whole logical expected identity precedes actual file selection")
  plans.append(dict(original=row,delegated=selected["actual"]if selected else row,authenticated_alias=selected))
 need(len(plans)==455 and sum(x["authenticated_alias"]is not None for x in plans)==2,"exact full original delegation")
 report_rows={}
 for m in restored_reports["original_reports"]:
  raw=m["whole_utf8"].encode();r=m["original"]
  need(pin(raw)==ident(r)and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==m["source_git_blob"]and r["path"]not in report_rows,"whole original Git report bytes")
  need(stable_read(r)==raw,"entire restored original report equals original Git bytes")
  report_rows[r["path"]]=r
 need(len(report_rows)==4 and sum(r["bytes"]for r in report_rows.values())==545773 and restored_reports["unrestored_native"]==NATIVE,"exact four restored reports and remaining missing original image")
 need(absent(NATIVE["path"]),"native destination must remain absent before replay")
 before=[]
 for n,(plan,prev)in enumerate(zip(plans,old["all455"])):
  need(prev["ordinal"]==n and all(plan[k]==prev[k]for k in("original","delegated","authenticated_alias")),"whole original455 ordered plan preserved")
  if plan["original"]==NATIVE:
   need(prev["first"]["status"]=="MISSING","original native genuinely missing")
   before.append(dict(ordinal=n,**plan,observation=dict(status="MISSING")));continue
  _,obs=exact_observation(plan["delegated"])
  if prev["first"]["status"]=="PRESENT_AND_EXACT":need(obs==prev["first"],"all prior450 complete bytes and nine-field entities unchanged")
  else:need(plan["original"]["path"]in report_rows and prev["first"]["status"]=="MISSING","only four authenticated original reports newly restored")
  before.append(dict(ordinal=n,**plan,observation=obs))
 need(len(build["processes"])==65 and build["processes"][-1]["name"]=="link","original65 record retained")
 original_link=build["processes"][-1]
 need(ident(LINK_REQUEST)=={"bytes":original_link["input_bytes"],"sha256":original_link["input_sha256"]}and ident(NATIVE)=={"bytes":original_link["stdout_bytes"],"sha256":original_link["stdout_sha256"]}and original_link["stderr_bytes"]==0 and original_link["exit_code"]==0,"exact recorded original link input/output contract")
 need(fixed["link_request"][:8]==b"HIACGS01"and len(fixed["link_request"])<=33554432 and NATIVE["bytes"]<=16777216,"unchanged original link/image limits")
 out=Path(q["output"]);need(not out.exists()and not out.is_symlink(),"fresh artifact reproduction output");out.mkdir()
 tool_before=snapshot(LINKER["path"]);payload_before=snapshot(LINK_REQUEST["path"])
 argv=[LINKER["path"]];cwd=str(Path(NATIVE["path"]).parent);environment={"PATH":""}
 link_start=time.monotonic();proc=subprocess.Popen(argv,executable=LINKER["path"],cwd=cwd,env=environment,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:stdout,stderr=proc.communicate(fixed["link_request"],timeout=20)
 except BaseException as error:
  proc.kill();stdout,stderr=proc.communicate()
  put(out/"LINK_STDOUT.partial.bin",stdout);put(out/"LINK_STDERR.partial.bin",stderr)
  put(out/"LINK_FAILURE.json",enc(dict(argv=argv,cwd=cwd,environment=environment,returncode=proc.returncode,timed_out=isinstance(error,(subprocess.TimeoutExpired,TimeoutError)),error_type=type(error).__name__,stdout=pin(stdout),stderr=pin(stderr),traceback=traceback.format_exc())))
  raise
 stdout_row=put(out/"LINK_STDOUT.bin",stdout);stderr_row=put(out/"LINK_STDERR.bin",stderr)
 record=dict(schema="r47.original32.new-exact-artifact-link-replay.v1",argv=argv,executable=LINKER["path"],cwd=cwd,environment=environment,tool=LINKER,input=LINK_REQUEST,stdout=stdout_row,stderr=stderr_row,returncode=proc.returncode,timed_out=False,elapsed_seconds=time.monotonic()-link_start,original_record=original_link,original65_reexecuted=False,new_linker_child_count=1,compiler_children=0,native_executed=False)
 record_raw=enc(record);record_row=put(out/"LINK_REPLAY_RECEIPT.json",record_raw)
 need(proc.returncode==0 and stderr==b""and pin(stdout)==ident(NATIVE),"new independent linker stdout must equal exact original native bytes before any restoration")
 need(tool_before==snapshot(LINKER["path"])and payload_before==snapshot(LINK_REQUEST["path"]),"original tool/payload nine-field identities unchanged through replay")
 for key,raw in fixed.items():need(stable_read(q[key])==raw,"all fixed complete inputs unchanged after replay "+key)
 for item in before:
  if item["original"]==NATIVE:continue
  _,now=exact_observation(item["delegated"]);need(now==item["observation"],"all454 complete bytes/entities unchanged before publish")
 need(absent(NATIVE["path"]),"native destination still absent after replay")
 staged=out/"NATIVE.create-only.pending"
 with staged.open("xb")as f:f.write(stdout);f.flush();os.fchmod(f.fileno(),0o500);os.fsync(f.fileno())
 need(staged.read_bytes()==stdout,"entire staged original image readback")
 publish_no_replace(staged,NATIVE["path"])
 native_raw,native_obs=exact_observation(NATIVE);need(native_raw==stdout,"entire newly restored original image equals replay stdout")
 final=[]
 for item in before:
  data,obs=exact_observation(item["delegated"])
  if item["original"]==NATIVE:need(obs==native_obs and data==stdout,"whole restored native final read")
  else:need(obs==item["observation"],"all454 original complete bytes/entities unchanged at final read")
  final.append(dict(**item,final=obs))
 custody_raw=enc(dict(schema="r47.original32.machine455-restored-complete-custody.v1",all455=final,prior_census=q["previous_report"],prior_custody=q["previous_custody"],restored_reports=[{k:v for k,v in m.items()if k!="whole_utf8"}for m in restored_reports["original_reports"]],new_native_stat=native_obs,all455_finally_present=True,all_previous450_nine_field_entities_and_bytes_unchanged=True,original65_reports_changed=False,original32_executed=False,full_SOURCE_admission=None))
 custody=put(out/"COMPLETE455_RESTORED_CUSTODY.json",custody_raw)
 report=dict(schema="r47.original32.original-machine-artifact-restoration-report.v1",status="PASS_EXACT_ORIGINAL_NATIVE_REPRODUCED_AND455_INPUTS_PRESENT",original_native=NATIVE,new_native_stat=native_obs,original_binder=BINDER,original_machine=MACHINE,original_caller=q["original_caller"],original_fact=q["fact"],original_report_source=q["original_report_bytes"],previous_census=q["previous_report"],full455_custody=custody,link_replay=record_row,new_linker_children=1,compiler_children=0,original65_reexecuted=False,native_executed=False,SOURCE_executed=False,original32_executed=False,all455_finally_present=True,all_previous450_entities_and_bytes_unchanged=True,original_reports_byte_identical=True,full_SOURCE_admission=None,resource=BUDGET,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
 report_raw=enc(report);rp=put(out/"REPORT.json",report_raw)
 native_packed=zlib.compress(stdout,9);need(zlib.decompress(native_packed)==stdout,"exact native archive inverse")
 native_archive=put(out/"ORIGINAL_NATIVE.exact.zlib",native_packed)
 index=archive(out,[("PREVIOUS_CENSUS_REPORT.json",fixed["previous_report"]),("PREVIOUS455_CUSTODY.json",fixed["previous_custody"]),("COMPLETE455_RESTORED_CUSTODY.json",custody_raw),("REPORT.json",report_raw),("LINK_REPLAY_RECEIPT.json",record_raw),("ORIGINAL_NATIVE.exact.zlib",native_packed)])
 signal.alarm(0);print(json.dumps(dict(status=report["status"],report=rp,archive_index=index,native_archive=native_archive),sort_keys=True))
if __name__=="__main__":main()
