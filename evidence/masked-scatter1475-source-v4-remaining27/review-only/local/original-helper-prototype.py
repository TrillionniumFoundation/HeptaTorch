"""Bounded canonical SOURCE evidence I/O. No HIA/compiler/Tensor execution."""
from pathlib import Path
import gc,hashlib,json,os,stat,time

CHUNK=65536
READS=None
ROOT=None
PHASES=[]
CLOCK=None
WRITTEN={}
COUNTS={"canonical_dumps":0,"canonical_composites":0,"exact_report_copies":0,"verified_encoded_bytes":0,"maximum_buffer_bytes":0}

def need(value,message):
 if not value:raise AssertionError(message)

def configure(root,reads):
 global READS,ROOT,CLOCK
 need(READS is None and type(reads)is dict,"configure bounded evidence once")
 ROOT=Path(root);READS=reads;CLOCK=time.monotonic()
 need(ROOT.is_dir(),"existing exact SOURCE output directory")

def _stamp(s):
 return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)

def _regular(path):
 s=Path(path).lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link evidence")
 return s

def _remember(path,size,digest,mode):
 row=dict(bytes=size,sha256=digest,mode=mode);key=str(Path(path))
 need(READS is not None and(key not in READS or READS[key]==row),"stable original input bytes/hash/mode")
 READS[key]=row
 return row

def _coalesce(source):
 pending=bytearray()
 for part in source:
  need(type(part)is bytes,"canonical encoder byte chunks")
  for i in range(0,len(part),CHUNK):
   piece=part[i:i+CHUNK]
   room=CHUNK-len(pending)
   pending.extend(piece[:room])
   if len(pending)==CHUNK:
    COUNTS["maximum_buffer_bytes"]=max(COUNTS["maximum_buffer_bytes"],len(pending))
    yield bytes(pending);pending.clear()
   pending.extend(piece[room:])
 if pending:
  COUNTS["maximum_buffer_bytes"]=max(COUNTS["maximum_buffer_bytes"],len(pending))
  yield bytes(pending)

def _json_chunks(value,newline=True):
 encoder=json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False)
 def parts():
  for token in encoder.iterencode(value):
   need(type(token)is str and token.isascii(),"original ASCII JSON encoding")
   for i in range(0,len(token),CHUNK):yield token[i:i+CHUNK].encode("ascii")
  if newline:yield b"\n"
 yield from _coalesce(parts())

def scan(path,pin=None):
 path=Path(path);before=_regular(path);digest=hashlib.sha256();size=0
 with path.open("rb")as f:
  need(_stamp(os.fstat(f.fileno()))==_stamp(before),"pinned whole streaming input")
  while True:
   data=f.read(CHUNK)
   if not data:break
   size+=len(data);digest.update(data)
  after_fd=os.fstat(f.fileno())
 after=_regular(path);hex_digest=digest.hexdigest()
 need(_stamp(before)==_stamp(after_fd)==_stamp(after)and size==before.st_size,"whole stable streaming input")
 need(pin is None or hex_digest==pin,"whole streaming input SHA")
 return _remember(path,size,hex_digest,stat.S_IMODE(before.st_mode))

def digest(path):
 return scan(path)["sha256"]

def recheck(path,row):
 need(scan(path,row["sha256"])==row,"whole streamed recheck retains original bytes/hash/mode")

def _publish(path,factory):
 path=Path(path)
 # Preserve pre-open JSON validation without one whole Unicode/UTF-8 copy.
 wanted=hashlib.sha256();total=0
 for data in factory():wanted.update(data);total+=len(data)
 expected=wanted.hexdigest()
 path.parent.mkdir(parents=True,exist_ok=True)
 emitted=hashlib.sha256();written=0
 with path.open("xb")as out:
  for data in factory():
   need(type(data)is bytes and len(data)<=CHUNK,"bounded publication chunk")
   need(out.write(data)==len(data),"complete streamed write")
   emitted.update(data);written+=len(data)
  out.flush();os.fsync(out.fileno())
 need(written==total and emitted.hexdigest()==expected,"same complete preflight and published JSON stream")
 path.chmod(0o644)
 before=_regular(path);seen=0;verified=hashlib.sha256()
 with path.open("rb")as actual:
  need(_stamp(os.fstat(actual.fileno()))==_stamp(before),"published inode pinned")
  for expected_piece in factory():
   actual_piece=actual.read(len(expected_piece))
   need(actual_piece==expected_piece,"complete canonical publication bytes")
   seen+=len(actual_piece);verified.update(actual_piece)
  need(actual.read(1)==b"","no extra publication bytes")
  after_fd=os.fstat(actual.fileno())
 after=_regular(path)
 need(_stamp(before)==_stamp(after_fd)==_stamp(after)and seen==total==before.st_size and verified.hexdigest()==expected and stat.S_IMODE(after.st_mode)==0o644,"whole publication stability/hash/size/explicit mode")
 row=_remember(path,total,expected,0o644)
 WRITTEN[str(path)]=row
 COUNTS["verified_encoded_bytes"]+=total
 return row

def dump(path,value):
 _publish(path,lambda:_json_chunks(value))
 COUNTS["canonical_dumps"]+=1
 return None

class FrozenJSON:
 __slots__=("path","row")
 def __init__(self,path,row):
  self.path=Path(path);self.row=dict(row)

def frozen(path):
 key=str(Path(path));need(key in WRITTEN,"only a completely byte-verified canonical report may be frozen")
 row=WRITTEN[key];need(scan(path,row["sha256"])==row,"full frozen report custody")
 return FrozenJSON(path,row)

def _frozen_chunks(item,strip_last_newline=False):
 need(type(item)is FrozenJSON,"exact frozen JSON fragment")
 path=item.path;row=item.row;before=_regular(path)
 need(before.st_size==row["bytes"]and stat.S_IMODE(before.st_mode)==row["mode"],"frozen report whole extent/mode")
 size=0;digest=hashlib.sha256()
 with path.open("rb")as f:
  need(_stamp(os.fstat(f.fileno()))==_stamp(before),"frozen report inode")
  while True:
   part=f.read(CHUNK)
   if not part:break
   size+=len(part);need(size<=row["bytes"],"no extra frozen report bytes");digest.update(part)
   if strip_last_newline and size==row["bytes"]:
    need(part.endswith(b"\n"),"one original trailing canonical newline")
    part=part[:-1]
   if part:yield part
  after_fd=os.fstat(f.fileno())
 after=_regular(path)
 need(_stamp(before)==_stamp(after_fd)==_stamp(after)and size==row["bytes"]and digest.hexdigest()==row["sha256"],"every complete frozen report byte and stable identity")
 need(scan(path,row["sha256"])==row,"whole frozen report final custody")

def copy_report(destination,source):
 # run() wrote this canonical report and returned the same dictionary.
 # All intervening caller predicates are read-only; copy every byte.
 item=frozen(source)
 _publish(destination,lambda:_coalesce(_frozen_chunks(item)))
 COUNTS["exact_report_copies"]+=1
 return frozen(destination)

def _object_chunks(members):
 need(type(members)is dict and all(type(key)is str for key in members),"exact report composite object")
 if not members:
  yield b"{}\n";return
 keys=sorted(members)
 def parts():
  yield b"{\n"
  for index,key in enumerate(keys):
   yield("  "+json.dumps(key,allow_nan=False)+": ").encode("ascii")
   value=members[key]
   raw=_frozen_chunks(value,True)if type(value)is FrozenJSON else _json_chunks(value,False)
   for part in raw:
    yield part.replace(b"\n",b"\n  ")
   yield b",\n"if index+1<len(keys)else b"\n"
  yield b"}\n"
 yield from _coalesce(parts())

def dump_object(path,members):
 _publish(path,lambda:_object_chunks(members))
 COUNTS["canonical_composites"]+=1
 return None

def _observe():
 out={"linux_self_status":{},"self_cgroup":None,"cgroup_files":{},"observation_errors":[]}
 try:
  lines=Path("/proc/self/status").read_text().splitlines()
  for line in lines:
   key,sep,value=line.partition(":")
   if sep and key in("VmPeak","VmSize","VmHWM","VmRSS","RssAnon","RssFile","RssShmem"):
    out["linux_self_status"][key]=value.strip()
 except Exception as e:out["observation_errors"].append("self_status: "+type(e).__name__+": "+str(e)[:512])
 try:
  entries=Path("/proc/self/cgroup").read_text().splitlines()
  unified=[x[3:]for x in entries if x.startswith("0::")]
  need(len(unified)==1,"one own cgroup-v2 membership")
  suffix=Path(unified[0])
  need(suffix.is_absolute()and".."not in suffix.parts,"exact own cgroup path")
  out["self_cgroup"]=unified[0]
  base=Path("/sys/fs/cgroup")/str(suffix).lstrip("/")
  for name in("memory.current","memory.peak","memory.max","memory.events","memory.events.local","cpu.max"):
   try:
    raw=(base/name).read_bytes()
    need(len(raw)<=65536,"bounded own cgroup observation")
    out["cgroup_files"][name]=raw.decode()
   except Exception as e:out["observation_errors"].append(name+": "+type(e).__name__+": "+str(e)[:512])
 except Exception as e:out["observation_errors"].append("self_cgroup: "+type(e).__name__+": "+str(e)[:512])
 return out

def phase(name,release=False):
 need(READS is not None and type(name)is str and name and all(c.isalnum()or c in"-_"for c in name),"safe exact phase identity")
 collected=gc.collect()if release else None
 row=dict(schema="heptatorch.source-stage-resource-observation.v1",ordinal=len(PHASES),name=name,elapsed_seconds=time.monotonic()-CLOCK,resources=_observe(),gc_collected=collected,bounded_evidence=dict(COUNTS),qualification_observation_only=True,resource_limits_changed=False)
 raw=(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 need(len(raw)<65536,"bounded phase evidence")
 directory=ROOT/"stage-progress";directory.mkdir(parents=True,exist_ok=True)
 target=directory/("%03d-%s.json"%(len(PHASES),name))
 with target.open("xb")as f:
  need(f.write(raw)==len(raw),"complete phase bytes");f.flush();os.fsync(f.fileno())
 target.chmod(0o644)
 fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 need(target.read_bytes()==raw and stat.S_IMODE(target.lstat().st_mode)==0o644,"whole durable phase evidence")
 PHASES.append(dict(path=str(target),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=0o644))
 return row

def evidence_summary():
 return dict(schema="heptatorch.bounded-source-evidence-summary.v1",chunk_bytes=CHUNK,canonical_json_parameters=dict(sort_keys=True,indent=2,allow_nan=False,ensure_ascii=True),counts=dict(COUNTS),stage_files=list(PHASES),full_report_fields_preserved=True,whole_byte_readback=True,resource_limits_changed=False)
