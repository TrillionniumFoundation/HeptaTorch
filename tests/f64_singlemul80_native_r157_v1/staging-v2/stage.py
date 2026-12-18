#!/usr/bin/env python3
"""Materialize and read back the complete multiplication80 capsule without executing its modules."""
import ast,hashlib,json,os,stat,sys,zlib
from pathlib import Path
INPUT=Path("/data/heptatorch-ng6-singlemul80-native-input-r157-v1.json.gz")
ROOT=Path("/data/heptatorch-ng6-singlemul80-native-r157-v1")
PACKET=dict(bytes=1051017,sha256="a065a29a4b429fbd6b3c483b3c39754f52c15c5824342528e0be3b5aaf0f0207")
HELPERS=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
AUDIT=dict(process_attempts=0,torch_import_attempts=0,network_attempts=0)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(p.is_absolute() and p.resolve()==p and stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete input "+str(p))
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input "+str(p));return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 os.chmod(p,0o644);need(read(p)==b,"whole output readback")
def save_json(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def transform(before,row,label):
 need(pin(before)==row["original"],"whole original endpoint "+label);text=before.decode()
 for e in row["edits"]:
  a,b,n=e["before"],e["after"],e["count"];need(text.count(a)==n and b not in text,"original strict forward cardinality "+label);text=text.replace(a,b)
 need(pin(text.encode())==row["effective"],"whole effective endpoint "+label);inverse=text
 for e in reversed(row["edits"]):
  need(inverse.count(e["after"])==e["count"],"original strict inverse cardinality "+label);inverse=inverse.replace(e["after"],e["before"])
 need(inverse.encode()==before,"whole original bytes restored "+label);return text.encode()
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("staging forbids processes")
 if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
  AUDIT["torch_import_attempts"]+=1;raise RuntimeError("staging forbids Torch")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("staging forbids network")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated staging")
 own=read(Path(__file__).resolve());need(hashlib.sha256(own).hexdigest()==sys.argv[1],"entire frozen staging code");sys.addaudithook(audit)
 compressed=read(INPUT);need(pin(compressed)==dict(bytes=206940,sha256="e09bb7e1b79d83c27fb5f9e186a300ff29f81b6fb7638a654f3563ce3ddef429"),"whole frozen gzip")
 z=zlib.decompressobj(31);raw=z.decompress(compressed,PACKET["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"","exact gzip CRC/EOF/bounded output")
 need(pin(raw)==PACKET,"entire uploaded package");P=json.loads(raw);need(P["schema"]=="heptatorch.singlemul80.complete-native-capsule.r157.v1" and P["root"]==str(ROOT) and len(P["files"])==77,"whole declared package")
 ROOT.mkdir(parents=True,exist_ok=False);save(ROOT/"frozen-package.json",raw);asts=0
 for name,row in P["files"].items():
  n=Path(name);need(not n.is_absolute() and ".." not in n.parts and str(n)==name and set(row)=={"text","bytes","sha256"},"exact ordinary source member")
  b=row["text"].encode();need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"whole source bytes");save(ROOT/n,b)
  if name.endswith(".py"):ast.parse(b,filename=str(ROOT/n));compile(b,str(ROOT/n),"exec",dont_inherit=True,optimize=0);asts+=1
 H=ROOT/"probe";I=json.loads(read(H/"source-index.json"));need(pin(read(H/"source-index.json"))==P["source_manifest"] and I["schema"]=="heptatorch.f64-singlemul80.native-source.r157.v1" and len(I["files"])==69,"entire new source manifest")
 need(set(p.name for p in H.iterdir())==set(I["files"])|{"source-index.json"},"complete physical source census")
 for n,want in I["files"].items():need(pin(read(H/n))==want,"every complete source-index member")
 whole=json.loads(read(H/"whole-source-inverses.json"));immediate=json.loads(read(H/"whole-immediate-inverses.json"))
 need(len(whole["files"])==9 and len(immediate["files"])==8,"all historical and immediate inverse populations")
 for label,proof in (("historical",whole),("immediate",immediate)):
  for name,row in proof["files"].items():need(transform(read(H/row["basis"]),row,label+" "+name)==read(H/name),"complete module forward and inverse")
 for name,want in {"engine.py":dict(bytes=14086,sha256="500ab9be9a60333a1670bfdda2dff0eaf98d6687c0a839851a68bffd4e0e28bf"),"model.py":dict(bytes=2040,sha256="dd403d47104a8b02b11418bbb9a00fed5fba727866fdf2e549516c152db567da"),"model-derivation.json":dict(bytes=5819,sha256="4fac261901e3bf05115108b2d789cd5387af573e8627c1f9ca3912db0f3cd019")}.items():need(pin(read(H/name))==want,"whole original80 engine/model")
 for name,basis,ledger in (("controller.py","original-singlediv80-controller.py","controller-inverse.json"),("original-singlediv80-controller.py","original-div48-controller.py","basis-singlediv80-controller-inverse.json"),("original-div48-controller.py","original-sub36-controller.py","basis-div48-controller-inverse.json")):
  row=json.loads(read(ROOT/ledger));need(transform(read(ROOT/basis),row,"controller "+name)==read(ROOT/name),"three complete original controller generations")
 C=json.loads(read(H/"runtime-config.json"));bound={}
 def bind(path,want):
  path=str(path);need(path not in bound or bound[path]==want,"one complete identity per input");need(pin(read(path))==want,"entire physical original input "+path);bound[path]=want
 original=json.loads(read(H/"original277-source-pins.json"));need(len(original)==277 and pin(read(H/"original277-source-pins.json"))==C["original277_manifest"],"complete original277 manifest")
 for name,want in original.items():bind(HELPERS/name,want)
 need(len(C["cold_source_files"])==82 and set(C["cold_source_files"])==set(C["cold_source_pins"]) and len(C["cold_files"])==37,"all complete cold inputs and metadata")
 for name,want in C["cold_source_pins"].items():bind(Path(C["cold_root"])/name,want)
 for name,want in C["cold_files"].items():bind(Path(C["cold_root"])/name,want)
 ref=Path(C["reference_root"]);need(len(C["reference_source_files"])==45 and len(C["reference_files"])==11,"all reference source and result inputs")
 for name,want in C["reference_source_files"].items():bind(ref/"source"/name,want)
 bind(ref/"source/source-index.json",C["reference_source_manifest"])
 for name,want in C["reference_files"].items():bind(ref/name,want)
 need(read(H/"cases.json")==read(ref/"source/cases.json") and read(H/"cases.py")==read(ref/"source/cases.py"),"entire actual literal cases unchanged")
 for name,want in C["fixed215_source_files"].items():bind(name,want)
 bind(C["environment_path"],C["environment"]);bind(C["arguments"]["binary"],C["native"]);bind(C["arguments"]["parent_source"],C["parent"]);bind(Path(C["cold_root"])/"source-out/aggregate.hepta",C["source"])
 for path,want in bound.items():need(pin(read(path))==want,"all full bound inputs reread")
 for name,row in P["files"].items():need(read(ROOT/name)==row["text"].encode(),"all capsule bytes reread")
 need(read(INPUT)==compressed and read(ROOT/"frozen-package.json")==raw and AUDIT==dict(process_attempts=0,torch_import_attempts=0,network_attempts=0),"unchanged source and zero execution")
 report=dict(schema="heptatorch.singlemul80.complete-staging.r157.v1",status="PASS_COMPLETE77_AST_ALL_INVERSES_AND_ALL_ACTUAL_BINDINGS",packet=PACKET,source_manifest=P["source_manifest"],files=77,Python_AST_files=asts,historical_inverse_modules=9,immediate_inverse_modules=8,controller_inverse_generations=3,original_helpers=277,bound_inputs=bound,complete_bound_inputs=len(bound),original80_engine_and_model_byte_identical=True,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,Python_candidate_modules_executed=False,current_private_installation_rescanned=False,audit=AUDIT,stage_code=pin(own))
 save_json(ROOT/"stage-report.json",report);print(json.dumps({k:report[k] for k in ("status","files","Python_AST_files","historical_inverse_modules","immediate_inverse_modules","complete_bound_inputs")}),flush=True)
if __name__=="__main__":main()
