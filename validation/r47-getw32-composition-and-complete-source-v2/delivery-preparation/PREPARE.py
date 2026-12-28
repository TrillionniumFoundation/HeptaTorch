import sys,json,pathlib,hashlib,os,time,resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path;q=json.loads(sys.argv[1]);O=P(q["output"]);O.mkdir(exist_ok=False);S=P(q["original_root"]);start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p,e):
 assert not p.is_symlink();raw=p.read_bytes();assert pin(raw)==ident(e);return raw
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put("PREPARE_DELIVERY.py",sys.argv[-1].encode());put("PREPARE_DELIVERY_INPUTS.json",sys.argv[1].encode())
mr=read(S/"ARCHIVE_MANIFEST.json",q["original_manifest"]);M=json.loads(mr);parts=[]
for e in M["archive"]["parts"]:parts.append(read(P(e["path"]),e))
raw=b"".join(parts);assert pin(raw)==M["archive"]["transport"]
T=json.loads(q["parts"]["whole_utf8"]);assert pin(q["parts"]["whole_utf8"].encode())==ident(q["parts"]);assert T["transport"]==pin(raw)
written={}
for e in T["parts"]:
 part=raw[e["offset"]:e["offset"]+e["bytes"]];assert pin(part)==ident(e);written[e["name"]]=put(e["name"],part)
written["ARCHIVE_MANIFEST.json"]=put("ARCHIVE_MANIFEST.json",mr);written["DELIVERY_PARTS.json"]=put("DELIVERY_PARTS.json",q["parts"]["whole_utf8"].encode())
proof=M["whole_seven_owner_inverse"]["file"];written["COMPLETE_OWNER_INVERSE.json.zlib.b64"]=put("COMPLETE_OWNER_INVERSE.json.zlib.b64",read(P(proof["path"]),proof))
rr=q["reader"]["whole_utf8"].encode();assert pin(rr)==ident(q["reader"]);written["VERIFY.py"]=put("VERIFY.py",rr)
R=dict(schema="r47.getw32.delivery-repartition-actual.v1",status="PASS_EXACT_TRANSPORT_REPARTITION_ONLY",written=written,complete_transport=pin(raw),original_fragment_count=66,delivery_fragment_count=4,all_original_files_unchanged=True,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-start)
r=put("PREPARE_DELIVERY_ACTUAL.json",(json.dumps(R,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(dict(report=r,elapsed_seconds=R["elapsed_seconds"],files=len(written)),sort_keys=True),flush=True)
