#!/usr/bin/env python3
"""Complete read-only cumprod156 producer and actual SOURCE review handoff."""
from pathlib import Path
import base64,hashlib,json,stat,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumprod_qualification_v1");S=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-source-v1");O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/cumprod156-producer-complete-source-review-handoff-v1")
P=Q.with_name("rankn_i64_cumsum_qualification_v1")
SPECS=json.loads(r'''[{"logical":"controllers/prepare-runtime-cumprod156-qualification-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumprod156-qualification-v1.py","sha256":"00a1c9c388ad1b2b3eaa5ada925b4c4a1556523829ebd35f290145d94fc57724"},{"logical":"controllers/prepare-runtime-cumprod156-qualification-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumprod156-qualification-v1-derivation.json","sha256":"04239c3b97bb175ce96ba11e7c788dbb513613e5bae7e718df6ab0bbf547d78b"},{"logical":"controllers/runtime-cumprod156-qualification-inputs-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod156-qualification-inputs-v1.json","sha256":"e04df7979aef6d419bd490889d360f24db755946e090acd254a8f3cccec7e50d"},{"logical":"controllers/run-runtime-cumprod156-full-source-controls-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod156-full-source-controls-v1.py","sha256":"6d345c0ffc8d453f515c04e18db8469c5b3273e700fd18bda026d3df2df7c99d"},{"logical":"controllers/run-runtime-cumprod156-full-source-controls-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod156-full-source-controls-v1-derivation.json","sha256":"124d053d708f9e9d1c6bbb5a80940c667515c2f17056f6338bc1bcce61cdd3e2"},{"logical":"controllers/runtime-cumprod1437-full21422-native-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod1437-full21422-native-intent-v1.json","sha256":"3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd"},{"logical":"controllers/runtime-cumprod1437-own-cold-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod1437-own-cold-intent-v1.json","sha256":"e6c62f423148dd65a956a7a969bd04db5590c738f5c327d96eee2134f59d25ec"},{"logical":"controllers/run-runtime-cumprod1437-own-cold-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod1437-own-cold-v1.py","sha256":"22f3327dc7789f5c53fe8eb0a81ef43392d6f08234a8cb1d91bcc449f3dd8fa3"},{"logical":"controllers/run-runtime-cumprod1437-own-cold-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod1437-own-cold-v1-derivation.json","sha256":"a2c2e2ce22910054704411731c80a2837a355f241c2127a4f780f383646d9415"},{"logical":"parent-controllers/prepare-scope-cumsum155-qualification-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-cumsum155-qualification-v1.py","sha256":"b20815b60fcb01ab277bc13e6fe7a568f607c1711fe3c912de124ac6e2a340ed"},{"logical":"parent-controllers/run-scope-cumsum155-full-source-controls-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-cumsum155-full-source-controls-v1.py","sha256":"a85393aea997ba59477ff17f3fae334c7d910519c535c7ccd0d9a595ac84cc4d"},{"logical":"parent-controllers/scope-cumsum1431-full21422-native-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-cumsum1431-full21422-native-intent-v1.json","sha256":"d19097da55553538af280f9ec500ebc5c47d81226c3de5773ae7b7d3bb0fc2e7"},{"logical":"preparation/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-preparation-v1/report.json","sha256":null},{"logical":"preparation/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-preparation-v1/actual-authority-raw-v1.json","sha256":null},{"logical":"preparation/source-manifest.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-preparation-v1/source-manifest.json","sha256":null},{"logical":"preparation/input-inventory.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-preparation-v1/input-inventory.json","sha256":null},{"logical":"preparation/prepare.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-preparation-v1/prepare.py","sha256":null},{"logical":"preparation/prepare-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-qualification-preparation-v1/prepare-derivation.json","sha256":null},{"logical":"own-cold-metadata/build.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/native-build-v1/build.json","sha256":null},{"logical":"own-cold-metadata/own-controller-report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/native-build-v1/own-controller-report.json","sha256":null},{"logical":"own-cold-metadata/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/native-build-v1/actual-authority-raw-v1.json","sha256":null},{"logical":"own-cold-metadata/controller-input-inventory.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/native-build-v1/controller-input-inventory.json","sha256":null},{"logical":"own-cold-metadata/own-cold-controller.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/native-build-v1/own-cold-controller.py","sha256":null},{"logical":"root-cold-review.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-cumprod1437-own-cold-v1.json","sha256":"2343c8dd7f33e05224536b7846ff62a3b020e84a25113391839cabd0e7b0139a"},{"logical":"fixed-reference/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-fixed-reference-v1/report.json","sha256":"af01fb78f355541be056a3ec58f4413ec60d3e124698d9fd8dc7823beea3218d"},{"logical":"fixed-reference/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-fixed-reference-v1/actual-authority-raw-v1.json","sha256":"4bce3b6ddca78b51658a8ab0e80a83b44e8354a54d27275ea414c5ff28f1ba9f"},{"logical":"handoff-controller.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumprod156-producer-complete-source-review-handoff-v1.py","sha256":null},{"logical":"handoff-controller-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumprod156-producer-complete-source-review-handoff-v1-derivation.json","sha256":null}]''')
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link source")
 data=p.read_bytes();b=p.lstat();ident=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
 need(ident(a)==ident(b)and len(data)==a.st_size and(h is None or sha(data)==h),"complete stable source "+str(p))
 row=(data,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged whole source");WATCH[str(p)]=row
 return data
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only output")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"pure isolated handoff")
 need(not O.exists(),"independent create-only review handoff")
 contract_raw=read(Q/"source-contract.json","e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d");contract=json.loads(contract_raw)
 need(len(contract["local_inputs"])+1==147 and {p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"all147 exact production sources")
 source_files=sorted(p for p in S.rglob("*")if p.is_file())
 spec=list(SPECS)+[dict(logical="production/"+n,path=str(Q/n),sha256=r["sha256"])for n,r in contract["local_inputs"].items()]
 spec.append(dict(logical="production/source-contract.json",path=str(Q/"source-contract.json"),sha256=sha(contract_raw)))
 spec.extend(dict(logical="qualification-source/"+p.relative_to(S).as_posix(),path=str(p),sha256=None)for p in source_files)
 need(len({x["logical"]for x in spec})==len(spec),"unique review leaves")
 rows=[]
 for item in spec:
  raw=read(item["path"],item["sha256"]);text=raw.decode("utf-8");need(text.encode()==raw,"complete UTF8 byte inverse")
  rows.append(dict(logical_path=item["logical"],physical_path=item["path"],bytes=len(raw),sha256=sha(raw),mode=WATCH[item["path"]][1],text=text))
 records={x["logical_path"]:x for x in rows}
 report=json.loads(read(S/"report.json","7205ad47b86745ec25361b596741a33acd94f1ebbce57c000de2f4a6f0624d49"))
 need(report["status"]=="PASS_COMPLETE_CUMPROD156_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY"
  and report["source_files"]==147 and report["source_rejections"]==73 and report["arena_rejections"]==45
  and report["growth_rejections"]==39 and report["growth_positives"]==3 and report["recorded_owner_observations"]==135
  and report["reference_cases"]==21422 and report["geometries"]==1666
  and report["contract_sha256"]==sha(contract_raw) and not report["native_executed"]and not report["Torch_executed"],"entire actual source result")
 authority=json.loads(read(S/"actual-authority-raw-v1.json","2b99178347302d71f3e56c9e7e8ca12ff84c73bfe8e930f20353e87263d831fe"))
 t=json.loads(authority["terminal_raw"]);l=json.loads(authority["launch_raw"]);pages=[json.loads(x)for x in authority["output_pages_raw"]]
 need(t["job_id"]==authority["job_id"]==l["job"]["id"]=="1a26a306ecb-10ced-ec06"and t["state"]=="succeeded"and t["exit_code"]==0
  and t["output_complete"]and t["output_durable"]and t["terminal_publication_confirmed"]and not t["timed_out"]and not t["cancelled"]and len(pages)==1,"actual complete successful SOURCE authority")
 page=pages[0];need(page["job_id"]==t["job_id"],"same original output job")
 for kind,count in(("stdout",3450),("stderr",0)):
  stream=page[kind];raw=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)==count and stream["eof"]and raw==bytes.fromhex(stream["bytes_hex"])
   and t["log_bytes"][kind]==dict(seen=count,stored=count)and t["log_synced"][kind]and not t["log_truncated"][kind]and t["log_errors"][kind]is None,"entire raw SOURCE stream and EOF")
 need(json.loads(page["stdout"]["text"].splitlines()[-1])==report,"entire emitted report")
 for process in report["processes"]:
  name=process["name"];stdout=read(S/(name+".stdout"),process["stdout_sha256"]);stderr=read(S/(name+".stderr"),process["stderr_sha256"])
  need(process["exit_code"]==0 and process["timeout_seconds"]==7200 and not stderr and len(stdout)==process["stdout_bytes"]
   and json.loads(stdout.splitlines()[-1])==json.loads(read(S/name/"report.json")),"whole source child report/stdout/stderr")
 previous_raw=read(P/"source-contract.json","1a059a84f6105a6a6861cc7a428ebb23286c92b274e783a592d574b8612dff25");previous=json.loads(previous_raw)
 need(previous_raw==read(Q/"before-156/source-contract.json",sha(previous_raw)),"entire133 predecessor contract")
 d=json.loads(read(Q/"cumprod-successor-derivation.json",contract["local_inputs"]["cumprod-successor-derivation.json"]["sha256"]))
 need(d["previous_complete_files"]==133 and d["previous_contract_sha256"]==sha(previous_raw)and len(d["files"])==11,"all actual complete source changes")
 for name,row in d["files"].items():
  after=read(Q/name,row["derived_sha256"]).decode();before=read(Q/row["origin"],row["original_sha256"]);value=after
  for edit in reversed(row["edits"]):
   need(value.count(edit["after"])==edit["count"],"whole producer inverse occurrence");value=value.replace(edit["after"],edit["before"])
  need(value.encode()==before,"entire previous producer file")
  value=before.decode()
  for edit in row["edits"]:
   need(value.count(edit["before"])==edit["count"],"whole producer forward occurrence");value=value.replace(edit["before"],edit["after"])
  need(value==after,"entire derived producer file")
 for name,pin in previous["local_inputs"].items():
  chosen=d["files"][name]["origin"]if name in d["files"]else name
  raw=read(Q/chosen,pin["sha256"]);need(len(raw)==pin["bytes"]and raw==read(P/name,pin["sha256"])
   and WATCH[str(Q/chosen)][1]==WATCH[str(P/name)][1]==d["previous_modes"][name],"all133 original bytes and modes")
 intent=json.loads(read(C/"runtime-cumprod1437-full21422-native-intent-v1.json","3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd"))
 old=json.loads(read(C/"scope-cumsum1431-full21422-native-intent-v1.json","d19097da55553538af280f9ec500ebc5c47d81226c3de5773ae7b7d3bb0fc2e7"))
 restored=json.loads(json.dumps(intent["request"]))
 for edit in reversed(intent["complete_request_inverse"]):
  field=edit["field"]
  if "index"in edit:
   index=edit["index"];need(restored[field][index]==edit["after"],"actual changed request argument");restored[field][index]=edit["before"]
  else:need(restored[field]==edit["after"],"actual changed request field");restored[field]=edit["before"]
 need(restored==old["request"]==intent["whole_previous_request"]and len(intent["complete_request_inverse"])==5,"whole previous native request; only exact identities differ")
 for ownname,dername,priorname,pin in(
  ("prepare-runtime-cumprod156-qualification-v1.py","prepare-runtime-cumprod156-qualification-v1-derivation.json","prepare-scope-cumsum155-qualification-v1.py","b20815b60fcb01ab277bc13e6fe7a568f607c1711fe3c912de124ac6e2a340ed"),
  ("run-runtime-cumprod156-full-source-controls-v1.py","run-runtime-cumprod156-full-source-controls-v1-derivation.json","run-scope-cumsum155-full-source-controls-v1.py","a85393aea997ba59477ff17f3fae334c7d910519c535c7ccd0d9a595ac84cc4d")):
  own=read(C/ownname);inverse=json.loads(read(C/dername));text=own.decode()
  need(sha(own)==inverse["derived_sha256"],"complete current controller SHA")
  for edit in reversed(inverse["edits"]):
   need(text.count(edit["after"])==edit["count"],"whole controller inverse occurrence");text=text.replace(edit["after"],edit["before"])
  need(text.encode()==read(C/priorname,pin),"entire original controller recovered")
  compile(own,str(C/ownname),"exec",dont_inherit=True,optimize=0)
 value=dict(schema="heptatorch.cumprod156.complete-producer-source-review-handoff.v1",status="SOURCE_PASS_NATIVE_REQUEST_PENDING_REVIEW",files=rows,
  production_files=147,source_job="1a26a306ecb-10ced-ec06",source_sha256=report["source_sha256"],source_contract_sha256=sha(contract_raw),
  scope="Complete147 producer sources and133-file inverse, complete actual SOURCE directory, preparation/source controllers and inverses, own cold metadata, fixed-reference summaries and exact proposed native request.",
  external_bound_inputs="Full124717557 reference observations, original135 Owner captures, complete1437 aggregate/transitive source inputs, compiler/linker/ELF/27 object bytes remain external at their exact contract/source-proof/build pins. No full offline-history claim.",
  compiler_executed_here=False,native_executed_here=False,Torch_executed_here=False,HIA_interpreted_here=False)
 packed_raw=js(value);need(len(packed_raw)<16*(1<<20),"root bounded complete UTF8 handoff")
 compressed=zlib.compress(packed_raw,9);need(zlib.decompress(compressed)==packed_raw,"whole zlib inverse")
 rebuilt=json.loads(zlib.decompress(compressed))
 need(rebuilt==value,"whole JSON roundtrip")
 for row in rebuilt["files"]:
  raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and raw==read(row["physical_path"],row["sha256"])and WATCH[row["physical_path"]][1]==row["mode"],"all file bytes/modes after inverse")
 O.mkdir();write(O/"handoff.json",packed_raw);write(O/"handoff.zlib",compressed)
 manifest=dict(schema="heptatorch.cumprod156.producer-review-manifest.v1",files=[{k:v for k,v in x.items()if k!="text"}for x in rows],production_files=147,handoff=dict(bytes=len(packed_raw),sha256=sha(packed_raw)),compressed=dict(bytes=len(compressed),sha256=sha(compressed)))
 write(O/"manifest.json",js(manifest));chunks=[]
 for i,offset in enumerate(range(0,len(compressed),45000)):
  part=compressed[offset:offset+45000];encoded=base64.b64encode(part);name="chunk-%04d.b64"%i;write(O/"transport"/name,encoded)
  chunks.append(dict(index=i,path=str(O/"transport"/name),offset=offset,raw_bytes=len(part),raw_sha256=sha(part),text_bytes=len(encoded),text_sha256=sha(encoded)))
 index=dict(schema="heptatorch.zlib-base64-review-transport.v1",complete=dict(path=str(O/"handoff.json"),bytes=len(packed_raw),sha256=sha(packed_raw)),compressed=dict(path=str(O/"handoff.zlib"),bytes=len(compressed),sha256=sha(compressed)),chunk_raw_bytes=45000,chunks=chunks)
 write(O/"transport/index.json",js(index))
 for p,(raw,mode)in WATCH.items():need(read(p,sha(raw))==raw and WATCH[p][1]==mode,"all input bytes/modes unchanged")
 result=dict(status="PASS_COMPLETE_SOURCE_REVIEW_HANDOFF_AND_FULL_BYTE_INVERSES_ONLY",files=len(rows),production_files=147,source_sha256=report["source_sha256"],source_job="1a26a306ecb-10ced-ec06",whole133_producer_inverse=True,whole_preparation_and_source_controller_inverses=True,whole_original_native_request_inverse=True,all_input_bytes_modes_unchanged=True,complete_in_memory_restore=True,no_filesystem_restore_claim=True,compiler_executed=False,native_executed=False,Torch_executed=False,
  manifest=dict(path=str(O/"manifest.json"),bytes=len(js(manifest)),sha256=sha(js(manifest))),handoff=manifest["handoff"],compressed=manifest["compressed"],transport=dict(path=str(O/"transport/index.json"),bytes=len(js(index)),sha256=sha(js(index)),chunks=len(chunks)))
 write(O/"report.json",js(result));write(O/"prepare.py",read(Path(__file__)));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
