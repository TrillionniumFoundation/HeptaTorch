"""Encode completed structure evidence losslessly; no source, compiler or model rerun."""
import base64,codecs,zlib,collections,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def audit(event,args):
 if event in("exec","subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("population preparation cannot launch a process or network")
sys.addaudithook(audit)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
WATCH={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def decoded_pin(raw):
 d=zlib.decompressobj();h=hashlib.sha256();size=0;u=codecs.getincrementaldecoder("utf-8")()
 for start in range(0,len(raw),65536):
  b=d.decompress(raw[start:start+65536]);h.update(b);size+=len(b);u.decode(b)
 b=d.flush();h.update(b);size+=len(b);u.decode(b,final=True)
 assert d.eof and not d.unused_data and not d.unconsumed_tail
 return dict(bytes=size,sha256=h.hexdigest())
def git_blob(p,size):
 h=hashlib.sha1();h.update(("blob "+str(size)+"\x00").encode())
 with p.open("rb")as f:
  while True:
   b=f.read(65536)
   if not b:break
   h.update(b)
 return h.hexdigest()
q=parse(sys.stdin.buffer.read());started=time.monotonic();controller=read(q["controller"])
r=parse(read(q["files"]["REPORT.json"]));i=parse(read(q["files"]["STATIC_SOURCE_INDEX.json"]));handoff=parse(read(q["files"]["HANDOFF.json"]))
assert r["status"]==handoff["status"]=="PASS_HIGHCOMPLEX196_FORWARD9_COMBINED47_COMPLETE110_ORIGINAL64_14_STRUCTURE_ONLY"
assert r["source_index"]==handoff["source_index"]==q["files"]["STATIC_SOURCE_INDEX.json"]
assert handoff["report"]==q["files"]["REPORT.json"]
assert len(r["changed_members"])==23 and r["unchanged_members"]==87 and len(r["changed_native_functions"])==47
assert len(r["changed_physical_owners"])==19 and len(r["selected_client_changes"])==2 and r["unchanged_selected_group_clients"]==26
assert r["all28_clients_unchanged"]is False and r["source82_historical_rankn_client_unchanged"]is True
assert r["all64_units"]==64 and len(r["original14limits"])==14 and r["counts"]==dict(functions=4461,blocks=44269,instructions=211637)
assert r["compiler_executed"]is False and r["native_executed"]is False
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);files=[];envelopes=[]
def remember(name,p):
 p=dict(p);p["file"]=name;p["expected_git_blob"]=git_blob(Path(p["path"]),p["bytes"]);p["full_readback"]=True;files.append(p);return p
remember("REQUEST.json",put(O/"REQUEST.json",q));remember("CONTROLLER.py",put(O/"CONTROLLER.py",controller))
for name,e in q["files"].items():remember(name,put(O/name,read(e)))
for name,record in(("COMPLETE_SOURCE82_CLIENT28_INVERSE",handoff["full_source_inverse"]),("COMPLETE_ORIGINAL_STRUCTURE_PROOF",handoff["structure_proof"])):
 raw=read(record["compressed"]);assert decoded_pin(raw)==record["decoded"]
 envelope=dict(schema="r47.complete-existing-zlib-utf8-envelope.v1",encoding="zlib+base64",
  original_compressed=record["compressed"],decoded_utf8=record["decoded"],exact_compressed_bytes_preserved=True,
  payload_base64=base64.b64encode(raw).decode(),qualification_scope="STRUCTURE_ONLY",compiler_executed=False,native_executed=False)
 file=name+".json.zlib.base64.json";p=put(O/file,envelope);decoded=parse(Path(p["path"]).read_bytes())
 back=base64.b64decode(decoded["payload_base64"],validate=True)
 assert back==raw and pin(back)=={k:record["compressed"][k]for k in("bytes","sha256")}and decoded_pin(back)==record["decoded"]
 member=remember(file,p);envelopes.append(dict(envelope=member,original_compressed=record["compressed"],decoded_utf8=record["decoded"],complete_original_bytes_roundtrip=True))
 del raw,back,envelope,decoded
for e in list(WATCH.values()):read(e)
ledger=dict(schema="r47.highcomplex196-forward9-combined47.structure-publication-ledger.v1",
 status="PASS_EXISTING_STRUCTURE_EVIDENCE_TEXT_ROUNDTRIP_ONLY",files=files,file_count=len(files),total_bytes=sum(x["bytes"]for x in files),
 exact_envelopes=envelopes,actual_structure_report=q["files"]["REPORT.json"],actual_source_index=q["files"]["STATIC_SOURCE_INDEX.json"],
 actual_handoff=q["files"]["HANDOFF.json"],actual_structure_job="1a2c005e5fd-49c7-11256",
 source_counts=r["counts"],all110=True,all64=True,all14=True,changed_members=23,unchanged_members=87,
 changed_functions=47,changed_owners=19,changed_selected_clients=2,unchanged_selected_clients=26,
 source82_historical_rankn_client_unchanged=True,structure_execution_rerun=False,controller_only_encodes_existing_evidence=True,
 compiler_executed=False,native_executed=False,Torch_executed=False,model_executed=False,
 actual_image_bytes=None,actual_stack=None,Owner=None,original196=None,full_SOURCE_admission=None,
 git_refs_changed=False,expected_git_blob_is_deterministic_content_address_only=True,
 elapsed_seconds=time.monotonic()-started,budget=dict(cpu_seconds=15,wall_seconds=30,address_space_bytes=536870912))
lp=put(O/"LEDGER.json",ledger);print(json.dumps(dict(ledger=lp,file_count=len(files),total_bytes=ledger["total_bytes"],envelopes=[{k:v for k,v in x["envelope"].items()if k!="full_readback"}for x in envelopes]),sort_keys=True),flush=True)
