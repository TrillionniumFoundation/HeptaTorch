import gzip,hashlib,json,os,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary immutable input");b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return b
R=Path("/data/heptatorch-ng6-singlediv3400-h-cold-r155-v2");O=Path("/data/heptatorch-ng6-singlediv3400-cold-complete-read-r155-v2");N=["cold-config-inverse.json","cold/config.json","paired/inputs.json","paired/native-first-products.json","paired/native-first/build.json","paired/native-second-products.json","paired/native-second/build.json","paired/partition/manifest.json","paired/partition/partition.json","paired/processes/native-first/request.json","paired/processes/native-first/runner.stderr","paired/processes/native-first/runner.stdout","paired/processes/native-first/terminal.json","paired/processes/native-second/request.json","paired/processes/native-second/runner.stderr","paired/processes/native-second/runner.stdout","paired/processes/native-second/terminal.json","paired/processes/partition/request.json","paired/processes/partition/runner.stderr","paired/processes/partition/runner.stdout","paired/processes/partition/terminal.json","paired/report.json","processes/paired-cold/receipt.json","processes/paired-cold/request.json","processes/paired-cold/runner.stderr","processes/paired-cold/runner.stdout","processes/source/receipt.json","processes/source/request.json","processes/source/runner.stderr","processes/source/runner.stdout","report.json","source-config-inverse.json","source-out/source-admission.json","source/config.json","upload-binding.json"]
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data-only read")
O.mkdir(parents=True,exist_ok=False);rows={}
for name in N:
 b=read(R/name);text=b.decode();need(read(R/name)==b,"whole metadata reread");rows[name]=dict(raw=pin(b),text=text)
outer=json.loads(rows["report.json"]["text"]);paired=json.loads(rows["paired/report.json"]["text"])
need(outer["status"]=="PASS_IDENTICAL_SINGLEDIV3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS" and paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD","actual completed paired controls")
need(outer["source"]==paired["source"]=={"bytes":11152676,"sha256":"fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4"} and outer["native"]==paired["native"]=={"bytes":12558336,"sha256":"eca371c362a098ce6bbb71417f1e5de891aab00d17cc4c2e8b8a20cde4561325"},"whole expected source and image")
expected=json.loads(read(R/"expected-local-products.json"));need(len(expected)==94,"complete original product census")
inventories={}
for label in ("native-first","native-second"):
 inventory={}
 for name,wanted in expected.items():
  q=R/"paired"/label/name;b=read(q);row=pin(b);row["mode"]=stat.S_IMODE(q.stat().st_mode);need(row==wanted,"complete actual product "+label+"/"+name);inventory[name]=row
 need(inventory==json.loads(rows["paired/"+label+"-products.json"]["text"]),"complete recorded product inventory");inventories[label]=inventory
need(inventories["native-first"]==inventories["native-second"],"all188 exact bytes and modes")
need(pin(read(R/"source-out/aggregate.hepta"))==outer["source"],"complete actual source")
for name,row in rows.items():need(pin(read(R/name))==row["raw"],"all35 metadata reread unchanged")
packet=(json.dumps(dict(schema="heptatorch.singlediv3400.complete-metadata-packet.r155.v2",files=rows),sort_keys=True,indent=2,allow_nan=False)+"\n").encode();z=gzip.compress(packet,mtime=0);need(gzip.decompress(z)==packet,"lossless complete packet")
for name,b in (("metadata.json",packet),("metadata.json.gz",z)):
 with (O/name).open("xb") as f:f.write(b)
 need(read(O/name)==b,"whole output readback")
report=dict(status="PASS_ALL35_METADATA_AND_188_PHYSICAL_PRODUCTS",source=outer["source"],native=outer["native"],metadata=pin(packet),gzip=pin(z),files={n:r["raw"] for n,r in rows.items()},products_per_build=94,builds=2,all_inputs_reread=True,native_compiler_or_Torch_executed=False)
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (O/"readback-report.json").open("xb") as f:f.write(raw)
print(json.dumps(dict(status=report["status"],root=str(O),metadata=pin(packet),gzip=pin(z),report=pin(raw))),flush=True)
