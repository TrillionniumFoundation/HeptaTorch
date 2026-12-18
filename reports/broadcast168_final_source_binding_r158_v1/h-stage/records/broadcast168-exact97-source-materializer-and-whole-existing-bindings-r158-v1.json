#!/usr/bin/env python3
"""Materialize the exact frozen broadcast capsule and check source/data only."""
import argparse,ast,gzip,hashlib,json,stat,sys,time,traceback,zlib
from pathlib import Path
ROOT=Path("/data/heptatorch-ng6-broadcast168-native-r158-v1")
GZIP=Path(str(ROOT)+".packet.json.gz")
PACKET=dict(bytes=1776028,sha256="f60465f447aaeb65af8c386dbedcbb2305d840d11f9a5d5225daf8506156f2fd")
COMPRESSED=dict(bytes=381974,sha256="cbd6d469c4f7b8be6b606082b4a7a4c7cce08df8d7894ac2862bac42535b9399")
METADATA=Path("/data/heptatorch-ng6-broadcast3405-cold-complete-metadata-r158-v1/complete-metadata.json")
METADATA_PIN=dict(bytes=1864887,sha256="e7c6af27e65e2e0421ee96b21a110567ad00bacfa8b6e13300b8640e10526957")
BOUND={};AUDIT=dict(process_attempts=0,network_attempts=0)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want=None):
 path=Path(path);a=path.lstat()
 need(path.resolve()==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary whole input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")),"stable entire input")
 actual=pin(raw);need(want is None or actual==want,"entire bound input "+str(path))
 need(str(path) not in BOUND or BOUND[str(path)]==actual,"entire unchanged input");BOUND[str(path)]=actual;return raw
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,"whole create-only source readback");return pin(raw)
def inverse(before,after,row,name):
 need(pin(before)==row["original"] and pin(after)==row["effective"],"complete source endpoints "+name)
 result=before.decode()
 for e in row["edits"]:
  need(result.count(e["before"])==e["count"],"whole forward count "+name);result=result.replace(e["before"],e["after"])
 need(result.encode()==after,"whole forward "+name);result=after.decode()
 for e in reversed(row["edits"]):
  need(result.count(e["after"])==e["count"],"whole reverse count "+name);result=result.replace(e["after"],e["before"])
 need(result.encode()==before,"whole original inverse "+name)
 return dict(original=pin(before),effective=pin(after),edits=len(row["edits"]))
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source/data staging forbids child processes")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source/data staging forbids network")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated exact source staging")
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--self-bytes",type=int,required=True);parser.add_argument("--self-sha256",required=True);args=parser.parse_args()
 read(Path(__file__).absolute(),dict(bytes=args.self_bytes,sha256=args.self_sha256));sys.addaudithook(audit);start=time.monotonic()
 compressed=read(GZIP,COMPRESSED);decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(compressed,PACKET["bytes"]+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==PACKET,"single bounded complete gzip CRC EOF and exact packet")
 packet=json.loads(raw);need(packet["root"]==str(ROOT) and len(packet["files"])==97,"exact separate complete97 namespace")
 files={name:row["text"].encode() for name,row in packet["files"].items()};asts={}
 for name,data in files.items():
  p=Path(name);row=packet["files"][name]
  need(not p.is_absolute() and ".." not in p.parts and pin(data)=={k:row[k] for k in ("bytes","sha256")},"entire declared source member")
  if name.endswith(".py"):asts[name]=len(list(ast.walk(ast.parse(data,filename=name))))
 index=json.loads(files["probe/source-index.json"]);C=json.loads(files["probe/runtime-config.json"])
 need(pin(files["probe/source-index.json"])==packet["source_manifest"] and len(index["files"])==87,"entire87-source/config index")
 need(index["files"]=={name[6:]:pin(data) for name,data in files.items() if name.startswith("probe/") and name!="probe/source-index.json"},"every complete source/config indexed")
 proofs={}
 for ledger in ("whole-source-inverses.json","whole-immediate-inverses.json"):
  rows=json.loads(files["probe/"+ledger])["files"];need(len(rows)==9,"all nine original source chains")
  for name,row in rows.items():proofs[ledger+":"+name]=inverse(files["probe/"+row["basis"]],files["probe/"+name],row,ledger+":"+name)
 for current,basis,ledger in (("controller.py","original-singlemul80-controller.py","controller-inverse.json"),("original-singlemul80-controller.py","original-singlediv80-controller.py","basis-singlemul80-controller-inverse.json"),("original-singlediv80-controller.py","original-div48-controller.py","basis-singlediv80-controller-inverse.json"),("original-div48-controller.py","original-sub36-controller.py","basis-div48-controller-inverse.json")):
  proofs[ledger]=inverse(files[basis],files[current],json.loads(files[ledger]),ledger)
 cp=json.loads(files["probe/runtime-config-parent-inverse.json"]);restored=json.loads(files["probe/runtime-config.json"])
 need(cp["effective"]==pin(files["probe/runtime-config.json"]) and cp["original"]==pin(files["probe/basis-singlemul-runtime-config.json"]),"complete config inverse endpoints")
 for row in cp["changes"]:
  need(restored[row["key"]]==row["effective"],"complete changed config field");restored[row["key"]]=row["original"]
 need((json.dumps(restored,indent=2,allow_nan=False)+"\n").encode()==files["probe/basis-singlemul-runtime-config.json"],"whole original runtime config")
 metadata=json.loads(read(METADATA,METADATA_PIN));need(metadata["root"]==C["cold_root"] and metadata["all97_actual_products_and_modes_reread"] is True and len(metadata["files"])==37,"whole actual37 cold metadata")
 need(set(metadata["files"])==set(C["cold_files"]),"entire37 cold role census")
 for name,row in metadata["files"].items():
  need(pin(row["text"].encode())==row["pin"]==C["cold_files"][name],"entire actual recorded metadata")
  path=Path(C["cold_root"])/name;need(read(path,row["pin"])==row["text"].encode() and stat.S_IMODE(path.stat().st_mode)==row["mode"],"whole current original metadata bytes/modes")
 need(len(C["cold_source_files"])==len(C["cold_source_pins"])==116 and set(C["cold_source_files"])==set(C["cold_source_pins"]),"entire116 cold source census")
 for name,want in C["cold_source_pins"].items():read(Path(C["cold_root"])/name,want)
 read(Path(C["cold_root"])/"source-out/aggregate.hepta",C["source"]);read(Path(C["arguments"]["binary"]),C["native"]);read(Path(C["arguments"]["parent_source"]),C["parent"])
 reference=Path(C["reference_root"]);need(len(C["reference_files"])==11 and len(C["reference_source_files"])==47,"full original reference binding census")
 for name,want in C["reference_source_files"].items():read(reference/"source"/name,want)
 read(reference/"source/source-index.json",C["reference_source_manifest"])
 for name,want in C["reference_files"].items():read(reference/name,want)
 outer=json.loads(read(reference/"actual/report.json"))
 need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH168_F64_BROADCAST_AND_FULL_CUSTODY" and outer["cases"]==168 and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"],"whole successful original fixed reference")
 need(json.loads(read(reference/"actual/process/runner.json"))==outer["process"] and json.loads(read(reference/"actual/process/request-intent.json"))==outer["request_intent"],"whole original reference process/intent")
 for name,want in C["fixed215_source_files"].items():read(Path(name),want)
 read(Path(C["environment_path"]),C["environment"])
 original=json.loads(files["probe/original277-source-pins.json"]);need(len(original)==277 and pin(files["probe/original277-source-pins.json"])==C["original277_manifest"],"whole original277 helpers")
 for name,want in original.items():read(Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")/name,want)
 ROOT.mkdir(exist_ok=False)
 for name,data in files.items():put(ROOT/name,data)
 put(ROOT/"frozen-package.json",raw)
 for name,data in files.items():need(read(ROOT/name)==data,"entire97 source materialization reread")
 for name,want in list(BOUND.items()):read(Path(name),want)
 need(AUDIT==dict(process_attempts=0,network_attempts=0) and "torch" not in sys.modules,"only source/data preparation")
 report=dict(schema="heptatorch.broadcast168.complete97-source-data-materialization.r158.v1",status="PASS_COMPLETE97_SOURCE_AST_ALL_INVERSES_AND_EXISTING_COLD_REFERENCE_BINDINGS",root=str(ROOT),packet=PACKET,gzip=COMPRESSED,files=97,python_ASTs=asts,source_manifest=packet["source_manifest"],source=C["source"],native=C["native"],cold_source_files=116,cold_metadata_files=37,reference_source_files=47,reference_metadata_files=11,original_helpers=277,whole_source_and_controller_inverses=proofs,all_inputs_unchanged=True,input_count=len(BOUND),inputs=BOUND,native_executed=False,Torch_executed=False,observer_executed=False,current_private_installation_scan_executed=False,audit=AUDIT,elapsed_seconds=time.monotonic()-start)
 result=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();report_pin=put(ROOT/"stage-report.json",result);z=gzip.compress(result,compresslevel=9,mtime=0);need(gzip.decompress(z)==result,"whole stage report gzip roundtrip");gzip_pin=put(ROOT/"stage-report.json.gz",z)
 print(json.dumps(dict(status=report["status"],files=97,python_ASTs=len(asts),inputs=len(BOUND),report=report_pin,gzip=gzip_pin,native_executed=False,Torch_executed=False)),flush=True)
if __name__=="__main__":main()
