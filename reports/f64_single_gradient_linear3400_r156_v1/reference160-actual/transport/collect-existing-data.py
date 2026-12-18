#!/usr/bin/env python3
"""Read completed frozen build/reference data; execute no runtime or oracle."""
import base64,gzip,hashlib,importlib.util,json,os,stat,sys,traceback,zlib
from pathlib import Path
D=json.loads("{\"schema\":\"heptatorch.singlelinear160-existing-data-transport.r156.v1\",\"output\":\"/data/heptatorch-ng6-singlelinear160-existing-data-r156-v1\",\"cold_root\":\"/data/heptatorch-ng6-singlelinear3400-h-cold-r156-v1\",\"cold_outer\":{\"bytes\":27601,\"sha256\":\"b13b8cc40738c489320997af0b53350daa6873dc04ab0814efa938bb2bcf3b5b\"},\"cold_reader\":{\"bytes\":17040,\"sha256\":\"363f50bc6eb9cee63114f09e30a0dbefa56626fa37c2b44e7b2da8c36568f966\"},\"cold_metadata\":[\"cold-config-inverse.json\",\"cold/config.json\",\"paired/inputs.json\",\"paired/native-first-products.json\",\"paired/native-first/build.json\",\"paired/native-second-products.json\",\"paired/native-second/build.json\",\"paired/partition/manifest.json\",\"paired/partition/partition.json\",\"paired/processes/native-first/request.json\",\"paired/processes/native-first/runner.stderr\",\"paired/processes/native-first/runner.stdout\",\"paired/processes/native-first/terminal.json\",\"paired/processes/native-second/request.json\",\"paired/processes/native-second/runner.stderr\",\"paired/processes/native-second/runner.stdout\",\"paired/processes/native-second/terminal.json\",\"paired/processes/partition/request.json\",\"paired/processes/partition/runner.stderr\",\"paired/processes/partition/runner.stdout\",\"paired/processes/partition/terminal.json\",\"paired/report.json\",\"processes/paired-cold/receipt.json\",\"processes/paired-cold/request.json\",\"processes/paired-cold/runner.stderr\",\"processes/paired-cold/runner.stdout\",\"processes/source/receipt.json\",\"processes/source/request.json\",\"processes/source/runner.stderr\",\"processes/source/runner.stdout\",\"report.json\",\"source-config-inverse.json\",\"source-out/source-admission.json\",\"source/config.json\",\"upload-binding.json\",\"source-out/whole-function-inverses.json\",\"source-out/function-provenance.json\"],\"source\":{\"bytes\":11157158,\"sha256\":\"b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e\"},\"native\":{\"bytes\":12558336,\"sha256\":\"65137821c392096a084912089177388a11b5103acdee2e15554d6dbb6820fa43\"},\"reference_root\":\"/data/heptatorch-ng6-singlelinear160-fixed-reference-r156-v1\",\"reference_outer\":{\"bytes\":37135,\"sha256\":\"3b930d0eb4bc840b01161ccc24033b1d5ded79dbd7ae5bca22a10c95e1c3ec2b\"},\"reference_numeric\":{\"bytes\":9051342,\"sha256\":\"bdba61d45d78951e633f8d94f82a7d313a1adb327cb8d06ee9d39f1173e7a7ab\"},\"custody\":{\"bytes\":12636109,\"sha256\":\"0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92\"},\"reference_source_manifest\":{\"bytes\":6624,\"sha256\":\"f261d98c8f82388228787b7792efc543c129d8508380e33c6961c16bc7163a3b\"},\"reference_source_files\":{\"README.md\":{\"bytes\":1490,\"sha256\":\"ca0956e80c2a28ea06642db6fc6041b35f6cae9d80c24cb1da661dfb1a2da061\"},\"basis-cases96.json\":{\"bytes\":86945,\"sha256\":\"3429ff602aaab8279ace3adfa1906f80ddb5e5ba35a1cc632d18c2eea1a6a25d\"},\"basis-cases96.py\":{\"bytes\":2383,\"sha256\":\"a9f354118950fe62b3c4a46b5e302b602e0de1f7861ec43c3a669592ddc19a15\"},\"basis-div48-cases.json\":{\"bytes\":43245,\"sha256\":\"4a0ce85dbb3aa90a913126649ed201bec62ea62ced4c6f852292f59a7dbf77a5\"},\"basis-div48-cases.py\":{\"bytes\":2380,\"sha256\":\"b119d0dbd5729b5793786780303fadb062e8647fa122ce765bcdd4990e1ac51f\"},\"basis-div48-driver.py\":{\"bytes\":2626,\"sha256\":\"3a6edb325c792d38d55805ccdbce65790869fe1726e523f23f17e9e9471dc95e\"},\"basis-div48-population-origin.json\":{\"bytes\":1217,\"sha256\":\"390a2f52d124fe8cada831f00317af1d76937d8f52a9e56d04103ccf68746217\"},\"basis-div48-run.py\":{\"bytes\":11826,\"sha256\":\"a47aee8a39e1ece124f8b45e46d06b3165162a9a4313d36dae98a635708de6fd\"},\"basis-div48-source-parent-inverses.json\":{\"bytes\":13669,\"sha256\":\"8bcc0e7b42bed64651f3901619f079a629992ebd83e9acf63d25da2e748466a5\"},\"basis-div48-source-proof.py\":{\"bytes\":6117,\"sha256\":\"4118785a0aaa5b26bedb468de6c734378f0c8841f673ba6f5b121f63c3e663a7\"},\"basis-div48-whole-source-inverses.json\":{\"bytes\":27701,\"sha256\":\"28cba58d06ef778bde5275988de1057442d5f03b6b198201ce9ba05342587c67\"},\"basis-div48-worker.py\":{\"bytes\":9277,\"sha256\":\"7e150816dca6aff965d77a45c9d30ad4745f8352d3efebe0e2f9968dc687e505\"},\"basis-f64-reference.py\":{\"bytes\":9668,\"sha256\":\"5b23a0ebb40d80ac8639bb73b55239b2684d5a18d474c0cbd51ba77c57af8f13\"},\"basis-fixed215-run.py\":{\"bytes\":11388,\"sha256\":\"3524fed9bb8cbac11e39d17756fba9f1b00bed10762d04fb1dd0473dad692504\"},\"basis-fixed215-worker.py\":{\"bytes\":8594,\"sha256\":\"a28e12cef67f1efe0538487d00d982c2ce86f3f8318d4cabae85f3b1785f00d6\"},\"basis-singlediv80-README.md\":{\"bytes\":1151,\"sha256\":\"661c371b8f388b8cde227d13c6506d9a1aed79a9d653ffb40d56fdf8a884f68f\"},\"basis-singlediv80-cases.json\":{\"bytes\":72957,\"sha256\":\"02560f85bde988faa8785e1f9c96d63eea7a41a077d238488cbde025dc363ed1\"},\"basis-singlediv80-cases.py\":{\"bytes\":2636,\"sha256\":\"fd4db43a83ada083cc756629c0db10a2834e0a009345a7fc8023633ea699cc50\"},\"basis-singlediv80-driver.py\":{\"bytes\":2907,\"sha256\":\"69f9c89438e1a1714fa32d5853d33c840dba45f070a32d2e0a5d4e7b0b954605\"},\"basis-singlediv80-population-origin.json\":{\"bytes\":11529,\"sha256\":\"163d6a806a129f44a9d588d2de5cf4dc7c922f144e7fa6914f7e89a4d285e06e\"},\"basis-singlediv80-run.py\":{\"bytes\":11905,\"sha256\":\"c3e74d973e555392b37bf0d4645a8956b11f91d7d413747f6dd3e523f66f9e62\"},\"basis-singlediv80-source-index.json\":{\"bytes\":4779,\"sha256\":\"24e1b17401f50920fbcd235bfec6ba086d47839242dbf1e59c45a0df4bb044cb\"},\"basis-singlediv80-source-parent-inverses.json\":{\"bytes\":15274,\"sha256\":\"16974d641008dd51c22cfb41b09cca06978b0ec7ae7ac7cf237a1c3b92f0bacc\"},\"basis-singlediv80-source-proof.py\":{\"bytes\":8904,\"sha256\":\"1f3a89aad89eee23f668f747db768306cd343ddffb59795c7348fc9d8eb6f230\"},\"basis-singlediv80-whole-source-inverses.json\":{\"bytes\":33778,\"sha256\":\"78f4f223d729d07f845de63384c4f72de0c308bdcf06ce1276a9b4fc079ef0f3\"},\"basis-singlediv80-worker.py\":{\"bytes\":9348,\"sha256\":\"b35a82314dfe29d31bd7ea92ddd8c06923078655e4c9bfde7c144199a04b0b07\"},\"basis-sub36-cases.py\":{\"bytes\":2382,\"sha256\":\"82d0ecfecfda5660b240df742725aef54a8afe9aeaa2b0ca261f6a3e363e96f0\"},\"basis-sub36-driver.py\":{\"bytes\":2595,\"sha256\":\"b65333f88553d65bc0a7357005b5390485b2aece9b587cefb84ace8d14167f54\"},\"basis-sub36-run.py\":{\"bytes\":11547,\"sha256\":\"eda949118d2657ae3f5682106d337f2779543263f47cbaeb5b9ef614170bde6b\"},\"basis-sub36-source-proof.py\":{\"bytes\":5344,\"sha256\":\"f694e1b6e430ab1df3a41ff84bfd4f928633d824d78e564a3e051fdc02554bc5\"},\"basis-sub36-whole-source-inverses.json\":{\"bytes\":20230,\"sha256\":\"d3d8fd945a41e8b9cc0e68c31de9998531cd09e762c2e10e258a23239f42c84e\"},\"basis-sub36-worker.py\":{\"bytes\":9087,\"sha256\":\"3b345ee1bdc03b976f776adcedc5a9f0f80c974eaeddbd0fdde5c8e91ab2f84d\"},\"cases.json\":{\"bytes\":146061,\"sha256\":\"e7591e748509ded3ace32b16d9a52cdeaa721ddbe777a97a24fda553fa5716dd\"},\"cases.py\":{\"bytes\":2650,\"sha256\":\"3a01a3cd9a1c30f8134395f1cc44803f79474268eea9d85285afce8ae8fe0447\"},\"driver.py\":{\"bytes\":2988,\"sha256\":\"1b35f9a95ba81872dee0ad19f8d79c3488a6c98fc674259ee7129ef1bcad4386\"},\"original-identity.py\":{\"bytes\":5172,\"sha256\":\"cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4\"},\"original-snapshot.py\":{\"bytes\":10635,\"sha256\":\"db6498310fad9bb61468efd279a4c25829934007dfd468eb7cadb6945daf97ce\"},\"parent-source-census.json\":{\"bytes\":7555,\"sha256\":\"1188258b3c5b5dbf7eb014d7ffbaffd41d7c35eea2dcc189605ae27b452f1a43\"},\"population-origin.json\":{\"bytes\":101503,\"sha256\":\"993f753d43f0bdf71df4c8a42e8e89d2e75bd0a24fc4d890ad772b5240e60b80\"},\"run.py\":{\"bytes\":11928,\"sha256\":\"1f9b12ba3c67da033574473d6807f3b9c1908edb64a963cfdb8ec61b2d7943ac\"},\"runtime-profile.py\":{\"bytes\":2192,\"sha256\":\"1a31656f18440fc4e434421ceba4b1368b32276e61de02c062a413100954cbff\"},\"source-index.json\":{\"bytes\":6624,\"sha256\":\"f261d98c8f82388228787b7792efc543c129d8508380e33c6961c16bc7163a3b\"},\"source-parent-inverses.json\":{\"bytes\":17275,\"sha256\":\"e003cb45dbf1b377e270c951444f0ec759ca604387cb62ebe09292ee0a5908b9\"},\"source-proof.py\":{\"bytes\":14209,\"sha256\":\"d7f4ad845a30c24cb62da03f1436c860ed2533e2134fc931162ba8524c5a7ded\"},\"whole-source-inverses.json\":{\"bytes\":39390,\"sha256\":\"e5e7493b3cdac9a120882e4da3cee8a91376fc7767fb39e77a71001ff7070b3c\"},\"worker.py\":{\"bytes\":9371,\"sha256\":\"2f7be0ebdc8b6fe2262116612bbdcd0dade1cce5556e4ad51fe5ddcc4a539545\"}}}")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def key(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def stable(p,limit=67108864):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size<=limit,"bounded regular input "+str(p))
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  b=os.fstat(fd);need(key(a)==key(b),"open identity "+str(p));parts=[];total=0
  while True:
   q=os.read(fd,min(1048576,limit+1-total))
   if not q:break
   parts.append(q);total+=len(q);need(total<=limit,"whole read bound")
  raw=b"".join(parts);c=os.fstat(fd)
 finally:os.close(fd)
 need(key(a)==key(c)==key(p.lstat()) and len(raw)==a.st_size,"whole stable read "+str(p))
 return raw,dict(**pin(raw),mode=stat.S_IMODE(a.st_mode),identity=list(key(a)))
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(stable(p)[0]==b,"create-only output full readback");return pin(b)
def encode(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,o):return write(p,encode(o))
def compress(p,b):
 q=gzip.compress(b,compresslevel=9,mtime=0);d=zlib.decompressobj(31);r=d.decompress(q,len(b)+1)+d.flush()
 need(r==b and d.eof and not d.unused_data and not d.unconsumed_tail,"gzip whole single-stream roundtrip")
 return dict(raw=pin(b),gzip=write(p,q),path=str(p))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated reader")
 O=Path(D["output"]);O.mkdir(parents=True,exist_ok=False);save(O/"config.json",D)
 C=Path(D["cold_root"]);R=Path(D["reference_root"]);all_inputs={}
 def read(p,want=None):
  b,row=stable(p)
  if want is not None:need(pin(b)==want,"complete frozen pin "+str(p))
  all_inputs[str(p)]=row
  return b
 b=read(C/"cold/original-cold.py",D["cold_reader"]);spec=importlib.util.spec_from_file_location("original_complete_cold_reader",C/"cold/original-cold.py")
 original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
 audit=dict(process_events=0,network_events=0)
 def hook(event,args):
  if event.startswith(("subprocess.","os.exec","os.spawn","os.fork","os.posix_spawn","pty.spawn")) or event=="os.system":audit["process_events"]+=1;raise RuntimeError("data-only process boundary")
  if event.startswith(("socket.","http.client","urllib.")):audit["network_events"]+=1;raise RuntimeError("data-only network boundary")
 sys.addaudithook(hook)
 cold_outer=json.loads(read(C/"report.json",D["cold_outer"]))
 need(cold_outer["status"]=="PASS_IDENTICAL_SINGLELINEAR3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS" and cold_outer["source"]==D["source"] and cold_outer["native"]==D["native"],"exact completed cold identity")
 read(C/"source-out/aggregate.hepta",D["source"]);read(C/"paired/native-first/heptatorch",D["native"]);read(C/"paired/native-second/heptatorch",D["native"])
 for path,want in cold_outer["inputs"].items():read(path,want)
 expected=json.loads(read(C/"expected-local-products.json"));need(len(expected)==94,"original complete product population")
 for label in ("native-first","native-second"):
  actual=original.inventory(C/"paired"/label);recorded=json.loads(read(C/"paired"/(label+"-products.json")))
  need(actual==expected==recorded,"whole original inventory bytes/modes "+label)
 cold_files={}
 for name in D["cold_metadata"]:
  b=read(C/name);cold_files[name]=dict(pin=pin(b),mode=all_inputs[str(C/name)]["mode"],text=b.decode("utf-8"))
 cold_bundle=dict(schema="heptatorch.singlelinear3400.complete-cold-metadata.r156.v1",root=str(C),files=cold_files,all94_actual_products_and_modes_reread=True)
 cold_transport=compress(O/"complete-cold-metadata.json.gz",encode(cold_bundle))
 reference_outer=json.loads(read(R/"actual/report.json",D["reference_outer"]))
 need(reference_outer["status"]=="PASS_COMPLETE_FIXED_TORCH160_F64_ADD_SUB_AND_FULL_CUSTODY" and reference_outer["error"] is None,"exact completed reference status")
 need(reference_outer["actual_native_reference"]==D["reference_numeric"],"complete numeric report identity")
 for name,want in D["reference_source_files"].items():read(R/"source"/name,want)
 read(R/"source/source-index.json",D["reference_source_manifest"])
 paths=[]
 for base,dirs,files in os.walk(R,followlinks=False):
  for name in dirs:need(not (Path(base)/name).is_symlink(),"reference directory no symlink")
  for name in files:paths.append(Path(base)/name)
 paths.sort();need(len(paths)<=128 and len(paths)==len(set(paths)),"bounded full reference census")
 manifest={};small={};numeric=None
 special={"actual/actual-provenance/native-reference.json":D["reference_numeric"],"actual/complete-private-before.json":D["custody"],"actual/complete-private-after.json":D["custody"]}
 for p in paths:
  name=p.relative_to(R).as_posix();b=read(p,special.get(name));row=all_inputs[str(p)].copy();manifest[name]=row
  if name=="actual/actual-provenance/native-reference.json":numeric=b;row["payload"]="reference-numeric.json.gz"
  elif name in special:row["payload"]="identical-whole-historical-custody"
  else:
   need(len(b)<=4194304,"bounded complete small reference input")
   try:small[name]=dict(pin=pin(b),mode=row["mode"],encoding="utf-8",content=b.decode("utf-8"))
   except UnicodeDecodeError:small[name]=dict(pin=pin(b),mode=row["mode"],encoding="base64",content=base64.b64encode(b).decode())
   row["payload"]="complete-reference-small-files.json.gz"
 need(numeric is not None and all(name in manifest for name in special),"all full large reference files present")
 numeric_transport=compress(O/"reference-numeric.json.gz",numeric)
 small_transport=compress(O/"complete-reference-small-files.json.gz",encode(dict(schema="heptatorch.singlelinear160.complete-small-reference-files.r156.v1",root=str(R),files=small)))
 manifest_pin=save(O/"complete-reference-manifest.json",dict(schema="heptatorch.singlelinear160.complete-reference-manifest.r156.v1",root=str(R),files=manifest))
 for p,row in all_inputs.items():need(stable(p)[1]==row,"complete input bytes and identity reread "+p)
 need(audit==dict(process_events=0,network_events=0),"data-only boundaries")
 result=dict(schema=D["schema"],status="PASS_COMPLETE_EXISTING_COLD_AND_REFERENCE_DATA_READBACK",source=D["source"],native=D["native"],cold_outer=D["cold_outer"],reference_outer=D["reference_outer"],cold_metadata_files=len(cold_files),reference_files=len(paths),reference_total_bytes=sum(x["bytes"] for x in manifest.values()),reference_numeric=D["reference_numeric"],custody=D["custody"],cold_metadata=cold_transport,reference_small_files=small_transport,reference_numeric_transport=numeric_transport,reference_manifest=manifest_pin,complete_inputs=all_inputs,all_inputs_whole_reread=True,all94_original_product_bytes_and_modes_reread=True,Torch_executed=False,native_executed=False,audit=audit)
 report=save(O/"report.json",result);print(json.dumps(dict(status=result["status"],report=report,cold_metadata=cold_transport,reference_small_files=small_transport,reference_numeric=numeric_transport,reference_manifest=manifest_pin,reference_files=len(paths),reference_total_bytes=result["reference_total_bytes"]),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
