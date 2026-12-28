import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(40)
q=json.loads(sys.argv[1]);root=Path(q["output"]);root.mkdir(exist_ok=False);start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def write(name,b):
 p=root/name;b=b if isinstance(b,bytes)else(json.dumps(b,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
write("SCRIPT.py",sys.argv[2].encode());write("REQUEST.json",sys.argv[1].encode())
packed=read(q["proof"]["file"]);d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q["proof"]["decoded"]
P=json.loads(raw)
assert len(P["full_HIA_equivalence"]["controls"])==558 and len(P["controls"])==28 and len(P["definition_pin_controls"])==3
observations=P["construction_comparison"]["observations"];assert len(observations)==2
for o in observations:
 assert len(o["strict_original_checks"])==39
 data=zlib.decompress(base64.b64decode(o["whole_memory"]["data"],validate=True))
 assert pin(data)=={k:o["whole_memory"][k]for k in("bytes","sha256")}
 assert all(x["actual"]==x["expected"]for x in o["strict_original_checks"])
text=base64.b64encode(packed);parts=[]
for i,a in enumerate(range(0,len(text),262144)):parts.append(write("proof-%03d.b64"%i,text[a:a+262144]+b"\n"))
assert base64.b64decode(b"".join(Path(e["path"]).read_bytes()[:-1]for e in parts),validate=True)==packed
manifest=write("PROOF_MANIFEST.json",dict(schema="r47.getter3-whole-proof-transport.v1",file=q["proof"]["file"],decoded=q["proof"]["decoded"],parts=parts,encoding="Strict base64 concatenated in listed order after removing exactly one terminal newline from each part; original zlib stream unchanged.",model_executed=False))
base=Path(q["work_root"])
locators=[]
for p in sorted(base.iterdir()):
 if p.is_file()and any(k in p.name for k in("INPUT","OWNER","RELEASE","LEXICAL")):
  locators.append(dict(path=str(p),bytes=p.stat().st_size))
for p in sorted(base.glob("**/*RELEASE*")):
 if p.is_file():locators.append(dict(path=str(p),bytes=p.stat().st_size))
locator=write("OWNER_INPUT_LOCATORS.json",locators)
R=dict(schema="r47.getter3-proof-archive-readback.v1",status="PASS_COMPLETE_RECORDED_PROOF_READBACK",host="desktop",proof=q["proof"],manifest=manifest,original28=28,definition_controls=3,full_HIA_controls=558,original39_per_construct=True,component_structural_negatives=len(P["component_structural_negatives"]),component_dynamic_negatives=len(P["full_HIA_equivalence"]["mutation_controls"]),original_intermediate_and_final_memory_equal=P["construction_comparison"]["full_intermediate_and_final_Owner_memory_equal"],counter_refinement=P["construction_comparison"]["explicit_counter_refinement"],locators=locator,elapsed_seconds=time.monotonic()-start,limits=dict(cpu=30,address_space=1073741824,alarm=40),model_executed=False,SOURCE_executed=False,native_executed=False)
rp=write("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,manifest=manifest,locators=locator),sort_keys=True),flush=True)
