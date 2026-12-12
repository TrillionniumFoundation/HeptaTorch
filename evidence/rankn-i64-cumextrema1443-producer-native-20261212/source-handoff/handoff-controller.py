#!/usr/bin/env python3
"""Complete read-only cumextrema157 paired producer and actual SOURCE review handoff."""
from pathlib import Path
import base64,hashlib,json,stat,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2");S=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-source-v1");O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/cumextrema157-producer-complete-source-review-handoff-v2")
P=Q.with_name("rankn_i64_cumprod_qualification_v1")
SPECS=json.loads(r'''[{"logical":"controllers/prepare-runtime-cumextrema157-qualification-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumextrema157-qualification-v1.py","sha256":"beef61561343820dc386f5ad6a9151ef122d147cc7b6c870b8d03aa725131a7a"},{"logical":"controllers/prepare-runtime-cumextrema157-qualification-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumextrema157-qualification-v1-derivation.json","sha256":"44805741df41abf38ae013ca2a15a76bfd538b7068b77e1af9b8f4110d6fa367"},{"logical":"controllers/runtime-cumextrema157-qualification-inputs-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema157-qualification-inputs-v1.json","sha256":"bfcbc4e51c904a6bfbb97cd6f2b138890960a74752bbff67e4b56cb0ae27f13c"},{"logical":"controllers/prepare-runtime-cumextrema157-qualification-v2.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumextrema157-qualification-v2.py","sha256":"d2f058d799594046669d104bff215d0803793da0e4f603efbe86f0b271532a04"},{"logical":"controllers/prepare-runtime-cumextrema157-qualification-v2-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumextrema157-qualification-v2-derivation.json","sha256":"cfca4b65064644f6aabd77b57a5d106026f1f2e73728afddece270d8094ccc9f"},{"logical":"controllers/runtime-cumextrema157-qualification-inputs-v2.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema157-qualification-inputs-v2.json","sha256":"74fd06a026e40120f6400787e28f61ba3902ff58dab3fdbe13d6067cd4034ee9"},{"logical":"controllers/run-runtime-cumextrema157-full-source-controls-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumextrema157-full-source-controls-v1.py","sha256":"86f2c44598d8fe94209efd0eaa477217b3865f1420fbe3525d005349952cfbd2"},{"logical":"controllers/run-runtime-cumextrema157-full-source-controls-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumextrema157-full-source-controls-v1-derivation.json","sha256":"f3b39bba7664e839e7fbf50a561705681133513c8de3d1c92f4b66061babdbed"},{"logical":"controllers/runtime-cumextrema157-full-source-controls-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema157-full-source-controls-intent-v1.json","sha256":"4e7cdf498d239ab140b178ff908ca06f3fa05a436cb3da8bf95b719712e06e83"},{"logical":"controllers/runtime-cumextrema157-qualification-preparation-intent-v2.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema157-qualification-preparation-intent-v2.json","sha256":null},{"logical":"controllers/cumextrema157-preparation-native-edit-shape-review-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/cumextrema157-preparation-native-edit-shape-review-v1.json","sha256":"bfbacd3381d99a0455df7fdafd65287d4ddf009f135837f18290905d1f1da6d9"},{"logical":"controllers/runtime-cumextrema1443-full43264-native-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema1443-full43264-native-intent-v1.json","sha256":"cdfc94ae077c9af0dc6c5e99aea1efd241334d397173436486d283842c89beb5"},{"logical":"parent-controllers/prepare-runtime-cumprod156-qualification-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumprod156-qualification-v1.py","sha256":"00a1c9c388ad1b2b3eaa5ada925b4c4a1556523829ebd35f290145d94fc57724"},{"logical":"parent-controllers/prepare-runtime-cumprod156-qualification-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumprod156-qualification-v1-derivation.json","sha256":null},{"logical":"parent-controllers/run-runtime-cumprod156-full-source-controls-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod156-full-source-controls-v1.py","sha256":"6d345c0ffc8d453f515c04e18db8469c5b3273e700fd18bda026d3df2df7c99d"},{"logical":"parent-controllers/run-runtime-cumprod156-full-source-controls-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod156-full-source-controls-v1-derivation.json","sha256":null},{"logical":"parent-controllers/runtime-cumprod1437-full21422-native-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod1437-full21422-native-intent-v1.json","sha256":"3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd"},{"logical":"parent-controllers/prepare-cumprod156-producer-complete-source-review-handoff-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumprod156-producer-complete-source-review-handoff-v1.py","sha256":"279d8985e8715f2e94169b3fe34091ad19b1c22d725692a9da3a5b321db7e883"},{"logical":"parent-controllers/prepare-cumprod156-producer-complete-source-review-handoff-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumprod156-producer-complete-source-review-handoff-v1-derivation.json","sha256":null},{"logical":"preparation-v1/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v1/report.json","sha256":null},{"logical":"preparation-v1/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v1/actual-authority-raw-v1.json","sha256":"43622a38abe6cb7ac7c4d9211c9acfa4f62682829ef0860715da12acff1328b0"},{"logical":"preparation-v1/source-manifest.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v1/source-manifest.json","sha256":null},{"logical":"preparation-v1/input-inventory.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v1/input-inventory.json","sha256":null},{"logical":"preparation-v1/prepare.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v1/prepare.py","sha256":null},{"logical":"preparation-v1/prepare-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v1/prepare-derivation.json","sha256":null},{"logical":"preparation-v2/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v2/report.json","sha256":"5e54d202562ee84d9c93d5d5deb3445e8a967916d7874f41018b8425aad95cac"},{"logical":"preparation-v2/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v2/actual-authority-raw-v1.json","sha256":"d735f374c3461b0d767b9def27c65abc978bd2b8cbd160e8e5818ec69e3ae2ec"},{"logical":"preparation-v2/source-manifest.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v2/source-manifest.json","sha256":null},{"logical":"preparation-v2/input-inventory.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v2/input-inventory.json","sha256":null},{"logical":"preparation-v2/prepare.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v2/prepare.py","sha256":null},{"logical":"preparation-v2/prepare-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-preparation-v2/prepare-derivation.json","sha256":null},{"logical":"own-cold-metadata/build.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema-draft-v1/native-build-v2/build.json","sha256":"d7d6385f224b960bc688590f0c4f29fb0cb3f7b5c4ee790bcf35a385f4a29476"},{"logical":"own-cold-metadata/own-controller-report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema-draft-v1/native-build-v2/own-controller-report.json","sha256":"75b1cc58d7ebb083ed4ba6f705190f987f68500b9a8e63794f658aaa0aedc4f7"},{"logical":"own-cold-metadata/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema-draft-v1/native-build-v2/actual-authority-raw-v1.json","sha256":"3226929bb99a96f8c34888596356c98d4f3b6f5bdf4c4a63828ca08866c41de0"},{"logical":"own-cold-controllers/run-scope-cumextrema1443-own-cold-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-cumextrema1443-own-cold-v1.py","sha256":"59a5cae0c245cc024d24266b200968ad17eb387635bc12963b3f08ed1d8808f3"},{"logical":"own-cold-controllers/run-scope-cumextrema1443-own-cold-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-cumextrema1443-own-cold-v1-derivation.json","sha256":"67a3f68af669fe412939507d49c103011bbae55c5a9e32f77d7e7445cce68ed5"},{"logical":"own-cold-controllers/root-reviewed-cumextrema1443-own-cold-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-cumextrema1443-own-cold-v1.json","sha256":"216e878903dc7261678ae372f6282dde6615e7937d90e458fc2e11873f71c35b"},{"logical":"fixed-reference/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema-fixed-reference-v1/report.json","sha256":"46dfb0d7bd924d800b50738fe46a0bec9c7d60df39d4232383f368424dd6611e"},{"logical":"fixed-reference/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema-fixed-reference-v1/actual-authority-raw-v1.json","sha256":"047a9c8440f1106b34791c7e5349bc5481c44d1a3eb8183f3f37ed6ecba250c3"},{"logical":"fixed-reference/census.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-cumextrema157-observation-census-v1/report.json","sha256":"ddf6e2dcf5259a03260e6f92b01732989da68f414c38f474cb988ac2f6ce6f5d"},{"logical":"parent-native-actual-authority.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-native-authority-v1/actual-authority-raw-v1.json","sha256":"b6325609fe90839043bbcba0e5b24286fa74f40ac3473bb32d038f78951adc18"},{"logical":"handoff-controller.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumextrema157-producer-complete-source-review-handoff-v2.py","sha256":null},{"logical":"handoff-controller-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumextrema157-producer-complete-source-review-handoff-v2-derivation.json","sha256":null},{"logical":"prior-handoff/controller-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumextrema157-producer-complete-source-review-handoff-v1.py","sha256":"0159d58772645a4c0313b4a355ac4097134c7b7fd1180fa104eb1750445abd62"},{"logical":"prior-handoff/controller-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-cumextrema157-producer-complete-source-review-handoff-v1-derivation.json","sha256":"c05d5294db6c6568b0964a8465e45f66b3306e90b81f61d7890f9bef49b1508c"},{"logical":"prior-handoff/actual-v1-FAIL.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/cumextrema157-review-handoff-v1-actual-authority.json","sha256":"1a34f80debd55fecda407aff3607f28d6e6af825b390a1bafa917f8a9a64ca7e"}]''')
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
 contract_raw=read(Q/"source-contract.json","c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b");contract=json.loads(contract_raw)
 need(len(contract["local_inputs"])+1==161 and {p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"all161 exact production sources")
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
 report=json.loads(read(S/"report.json","1ca750a2e0c4b0f3127a21e5378b47794d02c4c9348a77153471c3750cab4e87"))
 need(report["status"]=="PASS_COMPLETE_CUMEXTREMA157_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY"
  and report["source_files"]==161 and report["source_rejections"]==73 and report["arena_rejections"]==45
  and report["growth_rejections"]==39 and report["growth_positives"]==3 and report["recorded_owner_observations"]==135
  and report["reference_cases"]==43264 and report["geometries"]==1691
  and report["paired_source_rejections"]==40 and report["paired_source_positives"]==5 and report["successful_paired_batches"]==3093
  and report["planned_protocol_rejections"]==139 and report["planned_late_failure_transactions"]==8
  and report["contract_sha256"]==sha(contract_raw) and not report["native_executed"]and not report["Torch_executed"],"entire actual source result")
 authority=json.loads(read(S/"actual-authority-raw-v1.json","2dfbca2a4e3fccff4ec9cbde840eaa1560e00677f82d9a05049399e7c3020fcc"))
 t=json.loads(authority["terminal_raw"]);l=json.loads(authority["launch_raw"]);pages=[json.loads(x)for x in authority["output_pages_raw"]]
 need(t["job_id"]==authority["job_id"]==l["job"]["id"]=="1a26a90731e-10ced-f245"and t["state"]=="succeeded"and t["exit_code"]==0
  and t["output_complete"]and t["output_durable"]and t["terminal_publication_confirmed"]and not t["timed_out"]and not t["cancelled"]and len(pages)==1,"actual complete successful SOURCE authority")
 page=pages[0];need(page["job_id"]==t["job_id"],"same original output job")
 for kind,count in(("stdout",3569),("stderr",0)):
  stream=page[kind];raw=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)==count and stream["eof"]and raw==bytes.fromhex(stream["bytes_hex"])
   and t["log_bytes"][kind]==dict(seen=count,stored=count)and t["log_synced"][kind]and not t["log_truncated"][kind]and t["log_errors"][kind]is None,"entire raw SOURCE stream and EOF")
 need(json.loads(page["stdout"]["text"].splitlines()[-1])==report,"entire emitted report")
 for process in report["processes"]:
  name=process["name"];stdout=read(S/(name+".stdout"),process["stdout_sha256"]);stderr=read(S/(name+".stderr"),process["stderr_sha256"])
  need(process["exit_code"]==0 and process["timeout_seconds"]==7200 and not stderr and len(stdout)==process["stdout_bytes"]
   and json.loads(stdout.splitlines()[-1])==json.loads(read(S/name/"report.json")),"whole source child report/stdout/stderr")
 previous_raw=read(P/"source-contract.json","e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d");previous=json.loads(previous_raw)
 need(previous_raw==read(Q/"before-157/source-contract.json",sha(previous_raw)),"entire147 predecessor contract")
 d=json.loads(read(Q/"cumextrema-successor-derivation.json",contract["local_inputs"]["cumextrema-successor-derivation.json"]["sha256"]))
 need(d["previous_complete_files"]==147 and d["previous_contract_sha256"]==sha(previous_raw)and len(d["files"])==11,"all actual complete source changes")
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
   and WATCH[str(Q/chosen)][1]==WATCH[str(P/name)][1]==d["previous_modes"][name],"all147 original bytes and modes")
 intent=json.loads(read(C/"runtime-cumextrema1443-full43264-native-intent-v1.json","cdfc94ae077c9af0dc6c5e99aea1efd241334d397173436486d283842c89beb5"))
 old=json.loads(read(C/"runtime-cumprod1437-full21422-native-intent-v1.json","3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd"))
 actual_old=json.loads(read(B/"rankn-i64-cumprod1437-native-authority-v1/actual-authority-raw-v1.json","b6325609fe90839043bbcba0e5b24286fa74f40ac3473bb32d038f78951adc18"))
 need(old["request"]==actual_old["request"],"previous intent equals actual complete native request")
 restored=json.loads(json.dumps(intent["request"]))
 for edit in reversed(intent["complete_request_inverse"]):
  field=edit["field"]
  if "index"in edit:
   index=edit["index"];need(restored[field][index]==edit["after"],"actual changed request argument");restored[field][index]=edit["before"]
  else:need(restored[field]==edit["after"],"actual changed request field");restored[field]=edit["before"]
 need(restored==old["request"]==intent["whole_previous_request"]and len(intent["complete_request_inverse"])==5,"whole previous native request; only exact identities differ")
 for ownname,dername,priorname,pin in(
  ("prepare-runtime-cumextrema157-qualification-v2.py","prepare-runtime-cumextrema157-qualification-v2-derivation.json","prepare-runtime-cumprod156-qualification-v1.py","00a1c9c388ad1b2b3eaa5ada925b4c4a1556523829ebd35f290145d94fc57724"),
  ("run-runtime-cumextrema157-full-source-controls-v1.py","run-runtime-cumextrema157-full-source-controls-v1-derivation.json","run-runtime-cumprod156-full-source-controls-v1.py","6d345c0ffc8d453f515c04e18db8469c5b3273e700fd18bda026d3df2df7c99d")):
  own=read(C/ownname);inverse=json.loads(read(C/dername));text=own.decode()
  need(sha(own)==inverse["derived_sha256"],"complete current controller SHA")
  for edit in reversed(inverse["edits"]):
   need(text.count(edit["after"])==edit["count"],"whole controller inverse occurrence");text=text.replace(edit["after"],edit["before"])
  need(text.encode()==read(C/priorname,pin),"entire original controller recovered")
  compile(own,str(C/ownname),"exec",dont_inherit=True,optimize=0)
 first_inverse=json.loads(read(C/"prepare-runtime-cumextrema157-qualification-v2-derivation.json"))["first_preparation_full_inverse"]
 first=read(C/"prepare-runtime-cumextrema157-qualification-v1.py",first_inverse["original_sha256"]).decode()
 current=read(C/"prepare-runtime-cumextrema157-qualification-v2.py",first_inverse["derived_sha256"]).decode()
 restored=current
 for edit in reversed(first_inverse["edits"]):
  need(restored.count(edit["after"])==edit["count"],"complete first-preparation inverse count");restored=restored.replace(edit["after"],edit["before"])
 need(restored==first,"first preparation preserved and exactly recovered")
 original_native=read(P/"native.py","4e47e48d5704f643752073189650294e2f8e7253b2422e3c6123f4c4faece44b").decode()
 expected_native=original_native.replace('q[8:12] == (0, 0, 0, 0)','q[8:12] == (expected["version"], 0, 0, 0)')
 need(original_native.count('q[8:12] == (0, 0, 0, 0)')==1 and read(Q/"native.py").decode()==expected_native,"only expected observed Version metadata predicate changes in whole Run")
 need(intent["native_cases"]==43264 and intent["geometry_children"]==1691 and intent["total_children"]==1692 and intent["successful_pairs"]==29736 and intent["successful_outputs"]==59472 and intent["successful_batches"]==3093 and intent["protocol_refusals"]==139 and intent["late_failures"]==8 and intent["complete_snapshot_fields_per_output"]==17 and intent["original_session_timeout_seconds"]==120,"complete exact paired intent and original per-child budget")
 value=dict(schema="heptatorch.cumextrema157.complete-producer-source-review-handoff.v1",status="SOURCE_PASS_NATIVE_REQUEST_PENDING_REVIEW",files=rows,
  production_files=161,source_job="1a26a90731e-10ced-f245",source_sha256=report["source_sha256"],source_contract_sha256=sha(contract_raw),
  scope="Complete161 paired producer sources and147-file inverse, entire SOURCE controls and actual authority, both preparation versions, full controller inverses, own1443 cold metadata, fixed-reference summaries and exact proposed native request.",
  external_bound_inputs="Full348216564 reference observations, original135 Owner captures, complete1443 aggregate/transitive source inputs, compiler/linker/ELF/28 object bytes remain external at their exact contract/source-proof/build pins. No full offline-history claim.",
  compiler_executed_here=False,native_executed_here=False,Torch_executed_here=False,HIA_interpreted_here=False)
 packed_raw=js(value)
 # Each actual review document retains the original 16 MiB ceiling.
 # The combined evidence remains complete; only the transport is segmented.
 common={k:v for k,v in value.items()if k!="files"};groups=[];group=[]
 for row in rows:
  trial=dict(common,files=group+[row])
  if group and len(js(trial))>=8*(1<<20):groups.append(group);group=[]
  group.append(row)
 if group:groups.append(group)
 parts=[]
 for i,group in enumerate(groups):
  section=dict(common,files=group,section_index=i,section_count=len(groups))
  raw=js(section);need(len(raw)<16*(1<<20),"root bounded complete UTF8 handoff section")
  compressed=zlib.compress(raw,9);need(zlib.decompress(compressed)==raw,"whole section zlib inverse")
  rebuilt=json.loads(zlib.decompress(compressed));need(rebuilt==section,"whole section JSON roundtrip")
  parts.append((raw,compressed,rebuilt))
 restored_files=[row for raw,compressed,section in parts for row in section["files"]]
 need(restored_files==rows and js(dict(common,files=restored_files))==packed_raw,"all sections reconstruct complete original handoff")
 for row in restored_files:
  raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and raw==read(row["physical_path"],row["sha256"])and WATCH[row["physical_path"]][1]==row["mode"],"all file bytes/modes after inverse")
 O.mkdir();write(O/"handoff.json",packed_raw)
 part_indexes=[];total_chunks=0;compressed_total=0
 for i,(raw,compressed,section)in enumerate(parts):
  base=O/("part-%04d"%i);write(base/"handoff.json",raw);write(base/"handoff.zlib",compressed);chunks=[]
  for j,offset in enumerate(range(0,len(compressed),45000)):
   part=compressed[offset:offset+45000];encoded=base64.b64encode(part);name="chunk-%04d.b64"%j;write(base/"transport"/name,encoded)
   chunks.append(dict(index=j,path=str(base/"transport"/name),offset=offset,raw_bytes=len(part),raw_sha256=sha(part),text_bytes=len(encoded),text_sha256=sha(encoded)))
  index=dict(schema="heptatorch.zlib-base64-review-transport.v1",complete=dict(path=str(base/"handoff.json"),bytes=len(raw),sha256=sha(raw)),compressed=dict(path=str(base/"handoff.zlib"),bytes=len(compressed),sha256=sha(compressed)),chunk_raw_bytes=45000,chunks=chunks)
  write(base/"transport/index.json",js(index))
  part_indexes.append(dict(index=i,files=len(section["files"]),transport=dict(path=str(base/"transport/index.json"),bytes=len(js(index)),sha256=sha(js(index))),complete=index["complete"],compressed=index["compressed"],chunks=len(chunks)))
  total_chunks+=len(chunks);compressed_total+=len(compressed)
 manifest=dict(schema="heptatorch.cumextrema157.producer-review-manifest.v2",files=[{k:v for k,v in x.items()if k!="text"}for x in rows],production_files=161,handoff=dict(bytes=len(packed_raw),sha256=sha(packed_raw)),parts=part_indexes,maximum_section_bytes=16*(1<<20))
 write(O/"manifest.json",js(manifest))
 index=dict(schema="heptatorch.complete-handoff-section-transport.v1",whole=dict(path=str(O/"handoff.json"),bytes=len(packed_raw),sha256=sha(packed_raw)),files=len(rows),parts=part_indexes,original_maximum_section_bytes=16*(1<<20),reconstruction="Concatenate each section files list in section order, remove section_index/section_count from the identical common envelope, and serialize with original sort_keys=True/indent=2/allow_nan=False plus LF.")
 write(O/"transport/index.json",js(index))
 for p,(raw,mode)in WATCH.items():need(read(p,sha(raw))==raw and WATCH[p][1]==mode,"all input bytes/modes unchanged")
 result=dict(status="PASS_COMPLETE_SOURCE_REVIEW_HANDOFF_AND_FULL_BYTE_INVERSES_ONLY",files=len(rows),production_files=161,source_sha256=report["source_sha256"],source_job="1a26a90731e-10ced-f245",whole147_producer_inverse=True,whole_preparation_and_source_controller_inverses=True,whole_original_native_request_inverse=True,all_input_bytes_modes_unchanged=True,complete_in_memory_restore=True,no_filesystem_restore_claim=True,compiler_executed=False,native_executed=False,Torch_executed=False,
  manifest=dict(path=str(O/"manifest.json"),bytes=len(js(manifest)),sha256=sha(js(manifest))),handoff=manifest["handoff"],compressed_bytes=compressed_total,sections=len(parts),maximum_section_bytes=max(len(x[0])for x in parts),original_section_ceiling=16*(1<<20),transport=dict(path=str(O/"transport/index.json"),bytes=len(js(index)),sha256=sha(js(index)),chunks=total_chunks,sections=len(parts)))
 write(O/"report.json",js(result));write(O/"prepare.py",read(Path(__file__)));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
