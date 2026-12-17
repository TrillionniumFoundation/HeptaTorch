import base64,hashlib,json,lzma,os,re,stat,sys
from pathlib import Path
D=Path("/tmp/HeptaTorch-current-saved3125-paired-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"unchanged complete input");return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
def unique(items):
 out={}
 for k,v in items:need(k not in out,"unique JSON keys");out[k]=v
 return out
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated real bootstrap")
payload_raw=sys.stdin.buffer.read(1_048_577);need(len(payload_raw)<=1_048_576,"bounded whole stdin")
payload=json.loads(payload_raw,object_pairs_hook=unique)
need(set(payload)=={"xz_base64","controller"},"exact two complete input payloads")
packed=base64.b64decode(payload["xz_base64"],validate=True)
need(pin(packed)==dict(bytes=289000,sha256="afddbd711a3e6236f539b0458e85f2202450e3e8a8b1b511478b0abcd21aeb32"),"whole frozen transport")
dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=dec.decompress(packed,max_length=3505459)
need(dec.eof and not dec.unused_data and pin(raw)==dict(bytes=3505458,sha256="4c23013996a10d9b4dba5267f03a46667784fdff0a6205da33447ff1c677cd21"),"full XZ EOF and exact expanded bytes")
packet=json.loads(raw,object_pairs_hook=unique)
need(packet["schema"]=="heptatorch.current-saved3125.whole-function-lossless-transfer.v2","fixed transport schema")
base_path=Path("/tmp/HeptaTorch-unified3056-native-v1/build/aggregate.hepta");base=read(base_path)
need(packet["base"]["path"]==str(base_path) and pin(base)==dict(bytes=9998305,sha256="7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397"),"whole actual H3056 source")
pattern=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
rows=list(pattern.finditer(base));bm={m[1].decode():m[0] for m in rows}
need(len(bm)==len(rows)==len(re.findall(rb"^fn ",base,re.M))==3056,"unique complete H3056 census")
literals={}
for digest,value in packet["literals"].items():
 body=value["content"].encode();need(pin(body)=={k:value[k] for k in ("bytes","sha256")} and digest==value["sha256"],"whole literal bytes")
 literals[digest]=body
need(len(packet["files"])==38 and len(packet["targets"])==5 and len(literals)==247,"complete transport population")
controller=payload["controller"].encode()
need(pin(controller)=={"bytes":5833,"sha256":"434ad510f0c9a2f94f05ab039507b423f9a01e7acbdc889abde089d795d2398c"},"whole derived H controller")
compile(controller,str(D/"controller.py"),"exec")
D.mkdir(exist_ok=False)
save(D/"request-input.json",payload_raw);save(D/"whole-function-transfer.json.xz",packed)
files_seen=set()
for row in packet["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and row["path"] not in files_seen,"unique safe relative producer path")
 files_seen.add(row["path"]);body=row["content"].encode()
 need(pin(body)=={k:row[k] for k in ("bytes","sha256")},"whole producer bytes");save(D/"repository"/rel,body)
observed=[];seen=set()
for target in packet["targets"]:
 need(target["path"] in {"3112.hepta","3118.hepta","3061.hepta","2812.hepta","3125.hepta"} and target["path"] not in seen,"exact unique source path")
 seen.add(target["path"]);pieces=[]
 for s in target["segments"]:
  if "base_function" in s:
   need(set(s)=={"base_function","bytes","sha256"} and s["base_function"] in bm,"whole copied function")
   b=bm[s["base_function"]];need(pin(b)=={k:s[k] for k in ("bytes","sha256")},"whole copied function pin")
  else:
   need(set(s)=={"literal_sha256"} and s["literal_sha256"] in literals,"complete literal reference")
   b=literals[s["literal_sha256"]]
  pieces.append(b)
 body=b"".join(pieces)
 need(pin(body)=={k:target[k] for k in ("bytes","sha256")},"whole reconstructed exact source")
 fs=list(pattern.finditer(body))
 need(len(fs)==len({x[1] for x in fs})==len(re.findall(rb"^fn ",body,re.M))==target["functions"],"whole reconstructed census")
 save(D/"sources"/target["path"],body);observed.append(dict(path=target["path"],functions=len(fs),**pin(body)))
need(read(base_path)==base,"whole original H3056 unchanged")
save(D/"controller.py",controller)
report=dict(schema="heptatorch.current-saved3125.H-whole-transfer.v1",status="PASS_COMPLETE_LOSSLESS_RECONSTRUCTION_ONLY",
 base=pin(base),compressed=pin(packed),expanded=pin(raw),sources=observed,producers=len(files_seen),controller=pin(controller),
 native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
save(D/"transport-report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({"transport":report["status"],"sources":observed,"producers":len(files_seen)}),flush=True)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(D/"controller.py")])
