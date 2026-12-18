#!/usr/bin/env python3
"""Data-only final source/configuration preparation; no imported observers or runtime execution."""
import ast,base64,gzip,hashlib,json,sys,textwrap
from pathlib import Path
R=Path("/dev/shm/heptatorch-ng6-div48-native-r154-recovery-v1")
AUDIT={"process_attempts":0,"network_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("data-only preparation")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("data-only preparation")
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole created file")
def apply(before,edits):
 s=before
 for e in edits:
  need(s.count(e["before"])==e["count"],"complete forward edit count")
  s=s.replace(e["before"],e["after"])
 back=s
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"complete inverse edit count")
  back=back.replace(e["after"],e["before"])
 need(back==before,"whole restored original")
 return s
packet_raw=(R/"packet.json").read_bytes()
need(pin(packet_raw)=={"bytes":453443,"sha256":"3dab80c50d9e81ff316ea99679fdc8a76f694a37994a8ffef6dd9eca4de82364"},"complete frozen final packet")
packet=json.loads(packet_raw);files=packet["files"]
need(len(files)==45 and packet["root"]=="/data/heptatorch-ng6-div48-native-r154-v1","complete final population")
prepared=R/"prepared";prepared.mkdir(exist_ok=False)
syntax={}
for name,row in files.items():
 b=row["text"].encode();need(pin(b)=={"bytes":row["bytes"],"sha256":row["sha256"]},"whole packet member")
 p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"relative output")
 save(prepared/name,b)
 if name.endswith(".py"):
  tree=ast.parse(b,filename=name);compile(tree,name,"exec",dont_inherit=True,optimize=0);syntax[name]=pin(b)
probe={n[len("probe/"):]:r["text"] for n,r in files.items() if n.startswith("probe/")}
index=json.loads(probe["source-index.json"]);need(len(probe)==42 and len(index["files"])==41 and index["schema"]=="heptatorch.f64-div48.native-source.r154.v1","whole final observer index")
need(pin(probe["source-index.json"].encode())==packet["source_manifest"],"entire source index")
for name,want in index["files"].items():need(pin(probe[name].encode())==want,"complete source index member")
proof=json.loads(probe["whole-source-inverses.json"]);need(len(proof["files"])==9,"all nine whole observer inverses")
inverses={}
for name,row in proof["files"].items():
 old=probe[row["basis"]];new=probe[name]
 need(pin(old.encode())==row["original"] and pin(new.encode())==row["effective"],"complete source inverse endpoints")
 need(apply(old,row["edits"])==new,"whole derived observer")
 inverses[name]={"original":row["original"],"effective":row["effective"],"edits":len(row["edits"])}
ci=json.loads(files["controller-inverse.json"]["text"]);old=files["original-sub36-controller.py"]["text"];new=files["controller.py"]["text"]
need(old==ci["original_source"] and pin(old.encode())==ci["original"] and pin(new.encode())==ci["effective"] and apply(old,ci["edits"])==new,"whole original controller inverse")
base=probe["basis-model105.py"]
models=[]
for name in ("basis-model-derivation96.json","basis-sub36-model-derivation.json","model-derivation.json"):
 p=json.loads(probe[name]);need(pin(base.encode())==p["original"],"original model")
 effective=apply(base,p["edits"]);need(pin(effective.encode())==p["effective"],"whole effective model")
 models.append(p)
need(models[0]["edits"]==models[1]["edits"][:-2] and models[1]["edits"]==models[2]["edits"][:-3],"only declared operation classifications after full old models")
fixed=json.loads(probe["fixed215-validation-derivation.json"]);basis=probe["basis-fixed215-div48-run.py"]
need(pin(basis.encode())==fixed["whole_original"],"whole current fixed215 validation origin")
start=basis.index(fixed["start_marker"]);end=basis.index(fixed["end_marker"],start)
block=textwrap.dedent(basis[start:end])+"\n"
need(block==probe["fixed215-validation-block.py"] and pin(block.encode())==fixed["block"],"whole current fixed215 custody and process predicates")
stage_raw=(R/"final-stage.json").read_bytes();need(pin(stage_raw)=={"bytes":2381764,"sha256":"05d18189c1646aa31e694b8e045d39baafd45f2a6c7598fe72dcb712aa3082c9"},"complete retained metadata staging input")
stage=json.loads(stage_raw);C=json.loads(probe["runtime-config.json"])
need("cold_files_pending_actual_readback" not in C and len(C["cold_files"])==35,"no pending actual cold binding")
need(C["source"]=={"bytes":11141987,"sha256":"41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c"} and C["native"]=={"bytes":12550144,"sha256":"262adf3c7f3a2e68fd1bc0fa5b9960809470dfd1a2068528c8b8ce9e79ea40d3"},"new actual source and native identity")
metadata=stage["actual_cold_metadata"]["files"]
need(set(metadata)==set(C["cold_files"]),"entire 35-file actual cold closure")
for name,row in metadata.items():need(pin(row["text"].encode())==row["pin"]==C["cold_files"][name],"complete actual cold file identity")
outer=json.loads(metadata["report.json"]["text"]);paired=json.loads(metadata["paired/report.json"]["text"])
need(outer["status"]=="PASS_IDENTICAL_DIV3399_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS" and paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD","both actual cold status values")
need(outer["source"]==paired["source"]==C["source"] and outer["native"]==paired["native"]==C["native"],"whole actual cold source/native")
need(paired["partition_units"]==29 and paired["product_count"]==94 and paired["all_inputs_unchanged"] and outer["all_inputs_unchanged"] and outer["complete_products_and_modes_match_both_local_builds"],"complete actual cold predicates")
sources=set(stage["cold_source_packet"]["files"])|{"cold/config.json","source/config.json","cold-config-inverse.json","source-config-inverse.json"}
need(sources==set(C["cold_source_files"]),"whole staged and derived cold source capture")
reference=stage["reference_source_files"]
need(probe["cases.json"]==reference["cases.json"] and probe["population-origin.json"]==reference["population-origin.json"],"identical actual reference inputs and operation population")
for name,want in C["reference_source_files"].items():need(pin(reference[name].encode())==want,"whole fixed reference source capture")
need(pin(reference["source-index.json"].encode())==C["reference_source_manifest"],"whole reference source index")
need(C["reference_files"]["actual/actual-provenance/native-reference.json"]=={"bytes":3272089,"sha256":"4b5bc695bb2d3fdf0cdb35fb78a933d523d02b64f70eb47122c1b7a28c2e1a35"},"complete actual fixed reference identity")
rows=json.loads(probe["cases.json"]);need(len(rows)==48 and all(x["operation"]=="div" and x["scope"]=="both_grad_same_shape" for x in rows),"declared division scope")
need(sum(len(x["actions"]) for x in rows)==144 and sum(a.startswith("backward") for x in rows for a in x["actions"])==126 and sum(x["error_events"] for x in rows)==12,"original exact action population")
need(len(json.loads(probe["original277-source-pins.json"]))==277,"all original helper sources")
need(AUDIT=={"process_attempts":0,"network_attempts":0},"no execution or network")
g=gzip.compress(packet_raw,compresslevel=9,mtime=0);need(gzip.decompress(g)==packet_raw,"whole compression round trip")
save(R/"packet.json.gz",g)
report={"schema":"heptatorch.div48.final-static-packet-admission.r154.v1","status":"PASS_COMPLETE_FINAL_SOURCE_CONFIG_INVERSES_AND_ACTUAL_IDENTITY_BINDINGS",
 "packet":pin(packet_raw),"gzip":pin(g),"source_manifest":packet["source_manifest"],"packet_files":len(files),"probe_files":len(probe),"python_AST_files":len(syntax),"nine_whole_observer_inverses":inverses,
 "whole_controller_inverse":ci["effective"],"entire_model_chain_verified":True,"complete_current_fixed215_validation_unchanged":True,"actual_cold_reports":35,"original_helpers":277,"cases":48,"events":144,"backwards":126,"genuine_saved_errors":12,
 "source":C["source"],"native":C["native"],"audit":AUDIT,"native_executed":False,"Torch_executed":False,"H_preflight_execution_pending":True}
save(R/"final-static-admission.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
transport={"schema":"heptatorch.div48.final-native-capsule-transport.r154.v1","packet":pin(packet_raw),"gzip":pin(g),"data_base64":base64.b64encode(g).decode()}
save(R/"transport.json",(json.dumps(transport,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({k:report[k] for k in ("status","packet","gzip","packet_files","python_AST_files","actual_cold_reports","cases","backwards")}),flush=True)
