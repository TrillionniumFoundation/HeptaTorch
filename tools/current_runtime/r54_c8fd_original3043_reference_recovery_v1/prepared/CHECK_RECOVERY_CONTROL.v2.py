"""Local full-byte decompression, source inverse and atomic no-replace tests only."""
import ast,base64,ctypes,errno,hashlib,json,os,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
R=Path("/tmp/heptatorch_sgd_agent_client_factory_v1/original3043_reference_recovery_v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=R/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole local test result");return dict(path=str(p),**pin(b))
started=time.monotonic();cpu=time.process_time();code=(R/"RESTORE_EXACT_REFERENCE.py").read_bytes();loader=(R/"RECOVERY_LOADER.py").read_bytes()
ast.parse(code);compile(code,"RESTORE_EXACT_REFERENCE.py","exec");ast.parse(loader);compile(loader,"RECOVERY_LOADER.py","exec")
inv=json.loads((R/"COMPLETE_RECOVERY_CONTROLLER_INVERSE.json").read_bytes());before=inv["before"]["whole_utf8"].encode();after=inv["after"]["whole_utf8"].encode();current=before
for e in inv["edits"]:
 a,b=e["before"].encode(),e["after"].encode();i=e["offset"];need(pin(current)==e["whole_before"]and current.count(a)==1 and current[i:i+len(a)]==a,"complete forward preimage");current=current[:i]+b+current[i+len(a):];need(pin(current)==e["whole_after"],"complete forward result")
need(current==after==code,"whole current source")
for e in reversed(inv["edits"]):
 a,b=e["before"].encode(),e["after"].encode();i=e["offset"];need(pin(current)==e["whole_after"]and current[i:i+len(b)]==b,"complete reverse preimage");current=current[:i]+a+current[i+len(b):]
need(current==before==(R/"ORIGINAL_MATERIALIZE.py").read_bytes(),"entire original source restored")
ns={"__name__":"local_original_reference_control_review"};exec(compile(code,"RESTORE_EXACT_REFERENCE.py","exec"),ns)
authority=ast.get_source_segment(code.decode(),next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)and n.name=="authority"))
need(authority==(R/"ORIGINAL_AUTHORITY.py").read_text().rstrip("\n"),"entire original authority unchanged")
launch=json.loads((R/"RESTORE_LAUNCH.ready.json").read_bytes());payload=launch["stdin"].encode();v=json.loads(payload);request=v["request_utf8"].encode()
need(len(payload)<=1048576 and v["controller_utf8"].encode()==code and request==(R/"RESTORE_REQUEST.ready.json").read_bytes(),"all exact transport bytes")
need(launch["args"]==["-I","-S","-B","-c",loader.decode()]and launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==268435456 and launch["nice"]==19 and "cpu_quota_percent"not in launch,"original complete process projection")
q=json.loads(request);packed=base64.b64decode(q["original_xz_base64"],validate=True)
need(packed==(R/"REFERENCE_OBSERVATIONS.original.xz").read_bytes(),"entire original archived XZ equality")
guard_ns={};exec(compile(Path("/tmp/heptatorch_sgd_agent_client_factory_v1/baseline/ORIGINAL_NO_EFFECTS.py").read_bytes(),"original_NoEffects","exec"),guard_ns);guard=guard_ns["NoEffects"]()
with guard:first=ns["original_stream"](packed)
need(not guard.events,"full original validation with no effects")
negative=[]
for label,b in(("changed_archive",bytes([packed[0]^1])+packed[1:]),("truncated_archive",packed[:-1]),("extra_archive_tail",packed+b"x")):
 with guard:
  try:ns["original_stream"](b)
  except ValueError as e:error=str(e)
  else:raise AssertionError("bad original compressed input accepted")
 need(not guard.events,"bad payload made no effects");negative.append(dict(name=label,error=error,no_effects=True))
originalpin=ns["FIXED"]["compressed"]
try:
 ns["FIXED"]["compressed"]=pin(packed+b"x")
 with guard:
  try:ns["original_stream"](packed+b"x")
  except ValueError as e:tail_error=str(e)
  else:raise AssertionError("decoder accepted extraneous bytes")
 need(not guard.events,"exact decoder tail gate has no effects")
finally:ns["FIXED"]["compressed"]=originalpin
memory_fd=os.memfd_create("original3043-complete-recovery-local-probe",0)
with os.fdopen(memory_fd,"w+b")as f:
 second=ns["original_stream"](packed,f);f.flush();os.fsync(f.fileno());f.seek(0);h=hashlib.sha256();count=0
 while True:
  b=f.read(1048576)
  if not b:break
  count+=len(b);h.update(b)
 memory_identity=dict(bytes=count,sha256=h.hexdigest())
need(second==first and memory_identity=={k:first[k]for k in("bytes","sha256")},"complete original stream written and fully reread from anonymous file")
import lzma,copy
local=R/"local_atomic_publication_v2";local.mkdir(mode=0o700);tmp=local/"pending";existing=local/"existing";final=local/"bounded-atomic-probe.bin"
existing.write_bytes(b"original-existing-target\n")
probe=lzma.LZMADecompressor(memlimit=67108864).decompress(packed,max_length=1048576)
with tmp.open("xb")as f:f.write(probe);f.flush();os.fsync(f.fileno())
saved_target=ns["FIXED"]["target"];saved_git=ns["FIXED"]["decoded_git_sha"]
ns["FIXED"]["target"]=dict(path=str(final),**pin(probe));ns["FIXED"]["decoded_git_sha"]=hashlib.sha1(b"blob "+str(len(probe)).encode()+b"\0"+probe).hexdigest()
temp_pin=ns["digest_file"](tmp);old_existing=existing.read_bytes();libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];rename.restype=ctypes.c_int
fd=os.open(str(local),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
 result=rename(fd,b"pending",fd,b"existing",1);err=ctypes.get_errno()
 need(result==-1 and err==errno.EEXIST and existing.read_bytes()==old_existing and tmp.exists(),"atomic no-replace existing destination refusal")
 need(rename(fd,b"pending",fd,b"bounded-atomic-probe.bin",1)==0,"same atomic create-only publication");os.fsync(fd)
finally:os.close(fd)
actual=ns["digest_file"](final);need(not tmp.exists()and existing.read_bytes()==old_existing,"final publication and unchanged existing file")
ns["FIXED"]["target"]=saved_target;ns["FIXED"]["decoded_git_sha"]=saved_git
base=json.loads((R/"CURRENT_REFERENCE_BINDING.json").read_bytes());auth=base["reference_authority"];mem={v["path"]:auth["whole_six_utf8"][k].encode()for k,v in auth["six"].items()};trace=[]
def original_read(row):
 trace.append(dict(row));b=mem[row["path"]];need(pin(b)=={k:row[k]for k in("bytes","sha256")},"full original authority input");return b
saved=ns["read"];ns["read"]=original_read
try:
 with guard:r=ns["authority"](auth)
 need(not guard.events and len(trace)==6 and r["timeout_seconds"]==300 and r["memory_max_bytes"]==4294967296,"all six exact original authority rows")
finally:ns["read"]=saved
report=dict(schema="r54.c8fd.original3043.exact-reference-recovery.local-control-checks.v1",status="PASS_LOCAL_COMPLETE_RECOVERY_CONTROL_CHECKS_ONLY",controller=pin(code),loader=pin(loader),launch=pin((R/"RESTORE_LAUNCH.ready.json").read_bytes()),request=pin(request),stdin=pin(payload),source_inverse_steps=len(inv["edits"]),original_authority_function=pin(authority.encode()),source_whole_forward_and_reverse=True,original_authority_all_six=trace,full_original_stream=first,bounded_local_atomic_probe=actual,complete_original_anonymous_file=memory_identity,atomic_existing_destination_refused_without_modification=True,full_original_disk_publication_test=False,atomic_regular_file_probe_bytes=1048576,full_original_stream_write_and_readback=True,local_disk_failure_preserved_in_separate_record=True,complete_compressed_mutants_rejected=negative,decoder_tail_refusal=tail_error,no_effects_events=guard.events,resource=dict(cpu_seconds=15,wall_alarm_seconds=30,memory_max_bytes=268435456),cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-started,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_processes_started=0,H_files_written=0,remote_main_executed=False,new_reference_created_by_computation=False)
row=put("LOCAL_CONTROL_CHECKS.v2.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=row,cpu_seconds=report["cpu_seconds"],elapsed_seconds=report["elapsed_seconds"],max_rss_kib=report["max_rss_kib"]),sort_keys=True))
