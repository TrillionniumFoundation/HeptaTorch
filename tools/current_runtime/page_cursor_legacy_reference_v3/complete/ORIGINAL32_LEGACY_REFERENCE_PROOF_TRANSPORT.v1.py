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

import base64,stat,zlib
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
OUTPUT=ROOT/"original32-legacy-reference-controls-v3-transport"
INPUT={"bytes":1391716,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-legacy-reference-controls-actual-v3/COMPLETE_CONTROLS.json.zlib","sha256":"af1bf8052fbaeb2fbb0c4f3760c3c82088742261b20250b27435ca45a0dc5da0"}
DECODED={"bytes":6881660,"sha256":"d623d2862cbcf1afce4ee3948cabb3f1124d37b1e6b91595b161a7a97c3194e3"}
REPORT={"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-legacy-reference-controls-actual-v3/REPORT.json","bytes":5664,"sha256":"2a4c94aa47e23b06e36ce37a34c6355bd471b11f156e580f8aaad69b2bca8edc"}
RESOURCE=dict(cpu_seconds=10,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
READS={}
READ_CALLS=0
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

def alarm_handler(_signum,_frame):raise TimeoutError("exact byte transport wall limit")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated exact transport")
 request_raw=sys.stdin.buffer.read(65537);need(len(request_raw)<=65536,"bounded request");q=parse(request_raw)
 need(set(q)=={"schema","ready","driver","input","decoded","report","output","resource"}
      and q["schema"]=="r47.original32.legacy-controls-exact-transport.v1"and q["ready"]is True,"exact ready transport request")
 need(q["input"]==INPUT and q["decoded"]==DECODED and q["report"]==REPORT
      and q["output"]==str(OUTPUT)and q["resource"]==RESOURCE,"fixed original complete artifact and budget")
 need(Path(__file__)==Path(q["driver"]["path"])and not OUTPUT.exists(),"same caller and fresh transport output")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 driver=stable_read(q["driver"]);raw=stable_read(INPUT);report_raw=stable_read(REPORT)
 need(parse(report_raw)["proof"]==dict(compressed=INPUT,decoded=DECODED),"original actual proof authority")
 d=zlib.decompressobj();decoded=d.decompress(raw,DECODED["bytes"]+1)
 need(pin(decoded)==DECODED and d.eof and not d.unused_data and not d.unconsumed_tail
      and d.flush()==b"","complete exact zlib decoded bytes and end markers")
 value=parse(decoded)
 archive_raw=enc(value["original_archive_method_controls"])
 need(pin(archive_raw)==dict(bytes=86548,sha256="c100015b431bb31df0d7a7c8e49a1ef8ca830685f582a46f8fd2db731ea11f60"),
      "entire previously verified original five-plus36 result remains identical")
 del value,decoded
 OUTPUT.mkdir(mode=0o700);parts=[]
 for offset in range(0,len(raw),48000):
  chunk=raw[offset:offset+48000];encoded=base64.b64encode(chunk)
  need(len(encoded)<=64000 and base64.b64decode(encoded,validate=True)==chunk,"whole exact transport slice")
  rr=put(OUTPUT/("part-"+str(len(parts)).zfill(4)+".base64.txt"),encoded)
  parts.append(dict(ordinal=len(parts),offset=offset,source_slice=pin(chunk),file=rr))
 restored=bytearray()
 for item in parts:
  encoded=stable_read(item["file"]);piece=base64.b64decode(encoded,validate=True)
  need(pin(piece)==item["source_slice"]and len(restored)==item["offset"],"complete ordered transport member")
  restored.extend(piece)
 need(bytes(restored)==raw and stable_read(INPUT)==raw and stable_read(REPORT)==report_raw
      and stable_read(q["driver"])==driver,"whole artifact transport and unchanged source inputs")
 index=dict(schema="r47.original32.legacy-controls-exact-transport-index.v1",input=INPUT,decoded=DECODED,report=REPORT,
  part_count=len(parts),parts=parts,whole_original_bytes_recovered=True,all_source_inputs_finally_reread=True,
  original_archive5_36_result_identity=pin(archive_raw),no_models_or_compiler_or_native_executed=True,full_SOURCE_admission=None)
 ir=put(OUTPUT/"INDEX.json",enc(index));rr=put(OUTPUT/"REPORT.json",enc(dict(schema="r47.original32.legacy-controls-exact-transport-actual.v1",
  status="PASS_EXACT_EXISTING_PROOF_TRANSPORT_ONLY",input=INPUT,decoded=DECODED,index=ir,part_count=len(parts),
  resource=RESOURCE,source_unchanged=True,full_SOURCE_admission=None)))
 signal.alarm(0);print(json.dumps(dict(status="PASS_EXACT_EXISTING_PROOF_TRANSPORT_ONLY",report=rr,index=ir,part_count=len(parts)),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
