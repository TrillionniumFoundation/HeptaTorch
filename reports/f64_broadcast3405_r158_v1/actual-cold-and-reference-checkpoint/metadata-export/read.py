#!/usr/bin/env python3
"""Read existing complete cold metadata and product bytes; never build or execute tensor code."""
import gzip,hashlib,importlib.util,json,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-ng6-broadcast3405-h-cold-r158-v2")
OUT=Path("/data/heptatorch-ng6-broadcast3405-cold-complete-metadata-r158-v1")
FILES=["cold-config-inverse.json","cold/config.json","paired/inputs.json","paired/native-first-products.json","paired/native-first/build.json","paired/native-second-products.json","paired/native-second/build.json","paired/partition/manifest.json","paired/partition/partition.json","paired/processes/native-first/request.json","paired/processes/native-first/runner.stderr","paired/processes/native-first/runner.stdout","paired/processes/native-first/terminal.json","paired/processes/native-second/request.json","paired/processes/native-second/runner.stderr","paired/processes/native-second/runner.stdout","paired/processes/native-second/terminal.json","paired/processes/partition/request.json","paired/processes/partition/runner.stderr","paired/processes/partition/runner.stdout","paired/processes/partition/terminal.json","paired/report.json","processes/paired-cold/receipt.json","processes/paired-cold/request.json","processes/paired-cold/runner.stderr","processes/paired-cold/runner.stdout","processes/source/receipt.json","processes/source/request.json","processes/source/runner.stderr","processes/source/runner.stdout","report.json","source-config-inverse.json","source-out/function-provenance.json","source-out/source-admission.json","source-out/whole-function-inverses.json","source/config.json","stage-report.json"]
SOURCE=dict(bytes=11177345,sha256="bb7ad3f6e78bdead333f53bef749f8abd8cc87353f47271b5989eeecb8822885")
NATIVE=dict(bytes=12574720,sha256="a391ccf2a98eabf9d8b03422c1eadeff2ab6b06eed88825d65435e1648a99af6")
OUTER=dict(bytes=38107,sha256="20f0348b57415346933e83b0054ec89c4e64e3e885bec39021830a71eb009512")
PACKET=dict(bytes=3117564,sha256="36e9333da88b9dc9a2dbddc5ef10d6c1b284a891c7991395e0baa39677775b06")
AUDIT=dict(process_attempts=0,network_attempts=0);BOUND={}
def need(ok,m):
 if not ok:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want=None):
 p=Path(p);a=p.lstat()
 need(p.resolve()==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary whole existing file")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable entire existing file")
 q=pin(raw);need(want is None or want==q,"whole bound source");need(str(p) not in BOUND or BOUND[str(p)]==q,"whole source unchanged")
 BOUND[str(p)]=q;return raw
def put(p,raw):
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw,"whole data output readback");return pin(raw)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("cold metadata reader forbids child processes")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("cold metadata reader forbids network")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete data reader")
sys.addaudithook(audit)
packet=json.loads(read(ROOT/"frozen-package.json",PACKET))
need(len(packet["files"])==112 and packet["expected_source"]==SOURCE and packet["expected_native"]==NATIVE,"whole new source packet")
for name,row in packet["files"].items():need(read(ROOT/name,row["pin"])==row["text"].encode(),"all112 whole source members")
for name,want in packet["external_inputs"].items():read(Path(name),want)
outer_raw=read(ROOT/"report.json",OUTER);outer=json.loads(outer_raw)
need(outer["status"]=="PASS_IDENTICAL_BROADCAST3405_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS"
 and outer["source"]==SOURCE and outer["native"]==NATIVE and outer["all_inputs_unchanged"] and outer["complete_products_and_modes_match_both_local_builds"],"whole successful original outer cold result")
for name,want in outer["inputs"].items():read(Path(name),want)
original_path=ROOT/"cold/original-cold.py";original_raw=read(original_path,packet["files"]["cold/original-cold.py"]["pin"])
spec=importlib.util.spec_from_file_location("complete_original_cold_inventory",original_path)
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
need(read(original_path)==original_raw,"whole original inventory code unchanged")
expected=json.loads(read(ROOT/"expected-local-products.json"))
need(len(expected)==97,"whole original97 products")
inventories={}
for label in ("native-first","native-second"):
 inventory=original.inventory(ROOT/"paired"/label)
 need(inventory==expected==json.loads(read(ROOT/"paired"/(label+"-products.json"))),"all97 actual bytes and modes equal both local builds")
 inventories[label]=inventory
 read(ROOT/"paired"/label/"heptatorch",NATIVE)
read(ROOT/"source-out/aggregate.hepta",SOURCE)
rows={}
for name in FILES:
 raw=read(ROOT/name)
 rows[name]=dict(pin=pin(raw),mode=stat.S_IMODE((ROOT/name).stat().st_mode),text=raw.decode())
need(len(rows)==37,"whole36 original metadata roles plus complete new staging role")
payload=dict(schema="heptatorch.broadcast3405.complete-actual-cold-metadata.r158.v1",root=str(ROOT),all97_actual_products_and_modes_reread=True,files=rows)
raw=(json.dumps(payload,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
gz=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(gz)==raw,"whole gzip CRC EOF roundtrip")
OUT.mkdir(exist_ok=False)
payload_pin=put(OUT/"complete-metadata.json",raw);gzip_pin=put(OUT/"complete-metadata.json.gz",gz)
for name,row in rows.items():need(read(ROOT/name)==row["text"].encode() and stat.S_IMODE((ROOT/name).stat().st_mode)==row["mode"],"entire metadata bytes and modes after archive")
for label in inventories:need(original.inventory(ROOT/"paired"/label)==inventories[label],"all194 actual products fully reread after archive")
for name,want in list(BOUND.items()):read(Path(name),want)
need(AUDIT==dict(process_attempts=0,network_attempts=0),"data-only process")
report=dict(schema="heptatorch.broadcast3405.complete-cold-readback-transport.r158.v1",status="PASS_ALL37_WHOLE_METADATA_AND194_ORIGINAL_PRODUCT_BYTES_AND_MODES",root=str(ROOT),files={name:{k:row[k] for k in ("pin","mode")} for name,row in rows.items()},payload=payload_pin,gzip=gzip_pin,source=SOURCE,native=NATIVE,products_per_build=97,all_inputs_unchanged=True,input_count=len(BOUND),inputs=BOUND,audit=AUDIT,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False)
put(OUT/"report.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
print(json.dumps({k:report[k] for k in ("status","payload","gzip","products_per_build","input_count")}),flush=True)
