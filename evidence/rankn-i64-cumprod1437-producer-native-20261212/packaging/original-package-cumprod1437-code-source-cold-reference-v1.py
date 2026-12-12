#!/usr/bin/env python3
"""Publish complete cumprod156 sources and actual own1437 SOURCE/cold metadata; no gate rerun."""
from pathlib import Path
import hashlib,importlib.util,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumprod_v1";R=T/"rankn_i64_cumprod_reference_v1"
S=B/"rankn-i64-cumprod-draft-v1/source-v1";D=B/"rankn-i64-cumprod-draft-v1/native-build-v1"
F=B/"rankn-i64-cumprod-fixed-reference-v1"
O=B/"publication-rankn-i64-cumprod1437-code-source-cold-reference-v1"
PREFIX="tools/current_runtime/rankn_i64_cumprod_v1";RPREFIX="tools/current_runtime/rankn_i64_cumprod_reference_v1"
E="evidence/rankn-i64-cumprod1437-code-source-cold-reference-20261212"
LIB=C/"selected-code-result-packet-library-v1.py"
SPECS=json.loads(r'''[{"logical":"source/source-proof.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/source-proof.json","sha256":null},{"logical":"source/source-controls.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/source-controls.json","sha256":null},{"logical":"source/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/report.json","sha256":null},{"logical":"source/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/actual-authority-raw-v1.json","sha256":null},{"logical":"source/input-inventory.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/input-inventory.json","sha256":null},{"logical":"source/partition.stdout","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/partition.stdout","sha256":null},{"logical":"source/partition.stderr","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/partition.stderr","sha256":null},{"logical":"source/partition-process.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/partition-process.json","sha256":null},{"logical":"source/partition/partition.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/partition/partition.json","sha256":null},{"logical":"source/partition/manifest.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-draft-v1/source-v1/partition/manifest.json","sha256":null},{"logical":"controllers/admit-runtime-rankn-i64-cumprod1437-source-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-runtime-rankn-i64-cumprod1437-source-v1.py","sha256":"6511c858e9daeeed650826ea3f386058348631826258909d62a7e7ced5fbed5c"},{"logical":"controllers/admit-runtime-rankn-i64-cumprod1437-source-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-runtime-rankn-i64-cumprod1437-source-v1-derivation.json","sha256":"e8a6381be28e7faa3389964d19fa39a1562db76f3d937126a53dc32ae986418d"},{"logical":"controllers/runtime-cumprod156-complete-source-inputs-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod156-complete-source-inputs-v1.json","sha256":"3926eb95bbed72c2f8c438ce54ced27e26fe529c9889592cb3d8f29a9154b441"},{"logical":"controllers/run-runtime-cumprod1437-own-cold-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod1437-own-cold-v1.py","sha256":"22f3327dc7789f5c53fe8eb0a81ef43392d6f08234a8cb1d91bcc449f3dd8fa3"},{"logical":"controllers/run-runtime-cumprod1437-own-cold-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-cumprod1437-own-cold-v1-derivation.json","sha256":"a2c2e2ce22910054704411731c80a2837a355f241c2127a4f780f383646d9415"},{"logical":"controllers/runtime-cumprod1437-own-cold-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod1437-own-cold-intent-v1.json","sha256":"e6c62f423148dd65a956a7a969bd04db5590c738f5c327d96eee2134f59d25ec"},{"logical":"controllers/admit-scope-rankn-i64-cumsum1431-source-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-scope-rankn-i64-cumsum1431-source-v1.py","sha256":null},{"logical":"controllers/admit-scope-rankn-i64-cumsum1431-source-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-scope-rankn-i64-cumsum1431-source-v1-derivation.json","sha256":null},{"logical":"controllers/run-scope-cumsum1431-own-cold-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-cumsum1431-own-cold-v1.py","sha256":null},{"logical":"controllers/scope-cumsum1431-own-cold-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-cumsum1431-own-cold-intent-v1.json","sha256":null},{"logical":"controllers/audit-runtime-cumprod156-actual-observations-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/audit-runtime-cumprod156-actual-observations-v1.py","sha256":null},{"logical":"controllers/audit-runtime-cumprod156-actual-observations-v1-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/audit-runtime-cumprod156-actual-observations-v1-derivation.json","sha256":null},{"logical":"controllers/cumprod156-observation-census-v1-failed-actual-authority.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/cumprod156-observation-census-v1-failed-actual-authority.json","sha256":null},{"logical":"controllers/audit-runtime-cumprod156-actual-observations-v2.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/audit-runtime-cumprod156-actual-observations-v2.py","sha256":null},{"logical":"controllers/audit-runtime-cumprod156-actual-observations-v2-derivation.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/audit-runtime-cumprod156-actual-observations-v2-derivation.json","sha256":null},{"logical":"parent1431/compose.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumsum_v1/compose.py","sha256":null},{"logical":"parent1431/source-contract.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumsum_v1/source-contract.json","sha256":null},{"logical":"fixed-reference/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-fixed-reference-v1/report.json","sha256":null},{"logical":"fixed-reference/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-fixed-reference-v1/actual-authority-raw-v1.json","sha256":null},{"logical":"observation-census-v2/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/cumprod156-observation-census-v2/report.json","sha256":null},{"logical":"observation-census-v2/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/cumprod156-observation-census-v2/actual-authority-raw-v1.json","sha256":null},{"logical":"fixed-build-framework/build_portable.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py","sha256":null},{"logical":"fixed-build-framework/partition_portable.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/partition_portable.py","sha256":null},{"logical":"fixed-build-framework/rng03.hepta","path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/rng03.hepta","sha256":null},{"logical":"fixed-build-framework/owners.hepta","path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/owners.hepta","sha256":null},{"logical":"reference-source-review/prepare-rankn-i64-cumprod-reference-v1.py","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn-i64-cumprod-reference-v1.py","sha256":"7cc7fbb304841349d47b50563a8dc4ebb6ad9946dd851ea0e41ef6d8b0f39e2d"},{"logical":"reference-source-review/prepare-rankn-i64-cumprod-reference-v1-input.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn-i64-cumprod-reference-v1-input.json","sha256":"3a5429a7524d7c299784b75a776236d7f977c29722eaac04026421d0990479e2"},{"logical":"reference-source-review/report.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-reference-source-v1/report.json","sha256":"a4a53ef29dd148cc792ba9aae4bbbb2852be0eb5239bd178d6f0ea60f4b52d25"},{"logical":"reference-source-review/actual-authority-raw-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-reference-source-v1/actual-authority-raw-v1.json","sha256":"10164093c94b1269d3d78856283b58e01211ce30e5c59b70d0c13f7e8b1d81b8"},{"logical":"reference-source-review/launch-cumprod156-fixed21422-reference-v1-intent.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/launch-cumprod156-fixed21422-reference-v1-intent.json","sha256":"66d05569d1241fc29dce4b41c6d218a4f0c3df19ecb52176b2b88ed7749134a6"},{"logical":"reference-source-review/scope-cumsum155-fixed-reference-intent-v1.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-cumsum155-fixed-reference-intent-v1.json","sha256":"b2580cdd2648ad3524576f4929a3911431b6c1ffaabede967b4201bdd746faee"},{"logical":"cold/root-review.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-cumprod1437-own-cold-v1.json","sha256":"2343c8dd7f33e05224536b7846ff62a3b020e84a25113391839cabd0e7b0139a"},{"logical":"cold/launch-actual-receipt.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/launch-runtime-cumprod1437-own-cold-v1-actual-receipt.json","sha256":"27e004b846913df63e94cb85a5c0ddf5030424305962b0c8233cc50b9f6c5973"}]''')
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
raw=LIB.read_bytes();need(sha(raw)=="3f8cdda3971dff71adabbcff7814a3afc7b799188ab2578955792e879c6b8ba6","whole unchanged packet library")
sp=importlib.util.spec_from_file_location("selected_packet",LIB);p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(LIB),"exec"),p.__dict__)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated observer mode")
def read(path,pin=None):
 b,mode=p.raw(path);need(pin is None or sha(b)==pin,"whole pinned input "+str(path));return b
def inverse(after,before,d):
 a=read(after);b=read(before);j=json.loads(read(d));value=a.decode()
 need(sha(a)==j.get("after_sha256",j.get("derived_sha256"))and sha(b)==j.get("before_sha256",j.get("original_sha256")),"whole derivation endpoints")
 for edit in reversed(j["edits"]):
  need(value.count(edit["after"])==edit["count"],"whole inverse occurrence");value=value.replace(edit["after"],edit["before"])
 need(value.encode()==b,"entire predecessor bytes")
 value=b.decode()
 for edit in j["edits"]:
  need(value.count(edit["before"])==edit["count"],"whole forward occurrence");value=value.replace(edit["before"],edit["after"])
 need(value.encode()==a,"entire successor bytes")
def authority(path,pin,job,stdout_bytes,report_path):
 a=json.loads(read(path,pin));t=json.loads(a["terminal_raw"]);l=json.loads(a["launch_raw"])
 need(a["job_id"]==t["job_id"]==l["job"]["id"]==job and t["state"]=="succeeded"and t["exit_code"]==0 and not t["cancelled"]and not t["timed_out"]
  and t["output_complete"]and t["output_durable"]and t["terminal_publication_confirmed"],"original actual successful authority")
 data={k:bytearray()for k in("stdout","stderr")};eof={k:False for k in data}
 for rawpage in a["output_pages_raw"]:
  page=json.loads(rawpage);need(page["job_id"]==job,"same complete output job")
  for k in data:
   s=page[k];b=s["text"].encode();need(b==bytes.fromhex(s["bytes_hex"])and s["offset"]==len(data[k])and s["next_offset"]==s["offset"]+len(b)
    and s["size"]==t["log_bytes"][k]["seen"]==t["log_bytes"][k]["stored"],"complete raw output pages")
   data[k].extend(b);eof[k]=s["eof"]
 for k,n in(("stdout",stdout_bytes),("stderr",0)):
  need(len(data[k])==n and eof[k]and t["log_synced"][k]and not t["log_truncated"][k]and t["log_errors"][k]is None,"complete durable EOF")
 need(json.loads(bytes(data["stdout"]).splitlines()[-1])==json.loads(read(report_path)),"whole emitted actual report")
 return a
contract_raw=read(Q/"source-contract.json","e132669b26a72a7ec49d1489cafd3ca114531b9e2894f3d125ee58c30778c468");contract=json.loads(contract_raw)
reference_raw=read(R/"reference-contract.json","59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c");reference=json.loads(reference_raw)
pack=p.Packet(O,PREFIX,E,"Opcode156 rank0..64 cumprod: complete1437 HIA, complete31 fixed-reference source and own fresh cold; native qualification excluded")
for root,ct,ctname,prefix,label,count in((Q,contract,"source-contract.json",PREFIX,"production",23),(R,reference,"reference-contract.json",RPREFIX,"reference-production",31)):
 pins=dict(ct["local_inputs"]);pins[ctname]=sha(read(root/ctname))
 need(len(pins)==count and {x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file()}==set(pins),"complete immutable source inventory")
 for name,pin in sorted(pins.items()):
  b=read(root/name,pin);pack.add(root/name,label+"/"+name,dict(bytes=len(b),sha256=pin),prefix+"/"+name)
for row in SPECS:
 b=read(Path(row["path"]),row["sha256"]);pack.add(Path(row["path"]),row["logical"],dict(bytes=len(b),sha256=sha(b)),E+"/"+row["logical"])
for name in("build.json","manifest.json","link.stderr","own-controller-report.json","actual-authority-raw-v1.json","controller-input-inventory.json","own-cold-controller.py"):
 pack.add(D/name,"cold/"+name,publication=E+"/cold/"+name)
source_report=json.loads(read(S/"report.json","c5a186d7e5a42e91aedc49318c80135901dc5bf19d97826c78f7e588514d61f3"))
need(source_report["status"]=="PASS_COMPLETE_1437_SOURCE_INVERSE_AND_PARTITION_ONLY"and source_report["functions"]==1437 and source_report["source_variants"]==10
 and source_report["source_refusals"]==20 and source_report["units_planned"]==27 and source_report["unchanged_complete_parent_bodies"]==1430,"own actual complete SOURCE")
source_authority=authority(S/"actual-authority-raw-v1.json","cc08b5821a59cc57f577a7d129da4dfba8964d5214966c8c838498ec0b26bacb","1a26a131c7e-10ced-e8ea",893,S/"report.json")
cold_authority=authority(D/"actual-authority-raw-v1.json","c33146e7657ad49b8ea735274a7cf58a023b077b34f3954650319d17713bee85","1a26a2ad9dd-10ced-eb3d",803,D/"own-controller-report.json")
authority(F/"actual-authority-raw-v1.json","4bce3b6ddca78b51658a8ab0e80a83b44e8354a54d27275ea414c5ff28f1ba9f","1a26a0a9e0d-10ced-e7f6",4529,F/"report.json")
authority(B/"rankn-i64-cumprod-reference-source-v1/actual-authority-raw-v1.json","10164093c94b1269d3d78856283b58e01211ce30e5c59b70d0c13f7e8b1d81b8","1a269faf529-10ced-e63b",2738,B/"rankn-i64-cumprod-reference-source-v1/report.json")
cold_intent=json.loads(read(C/"runtime-cumprod1437-own-cold-intent-v1.json","e6c62f423148dd65a956a7a969bd04db5590c738f5c327d96eee2134f59d25ec"))
need(cold_authority["request"]==cold_intent["request"],"actual cold whole approved request")
prior_intent=json.loads(read(C/"scope-cumsum1431-own-cold-intent-v1.json","de865d2c8027ab798fa46d55c538ea2b6a8de88ae958750ad8b9979ee86be6a0"));restored=json.loads(json.dumps(cold_intent["request"]))
for e in cold_intent["request_changes"]:
 cur=restored
 for k in e["path"][:-1]:cur=cur[k]
 k=e["path"][-1];need(cur[k]==e["after"],"request inverse endpoint");cur[k]=e["before"]
need(restored==prior_intent["request"]and len(cold_intent["request_changes"])==2,"whole original cold request")
inverse(C/"run-runtime-cumprod1437-own-cold-v1.py",C/"run-scope-cumsum1431-own-cold-v1.py",C/"run-runtime-cumprod1437-own-cold-v1-derivation.json")
inverse(C/"admit-runtime-rankn-i64-cumprod1437-source-v1.py",C/"admit-scope-rankn-i64-cumsum1431-source-v1.py",C/"admit-runtime-rankn-i64-cumprod1437-source-v1-derivation.json")
for after,before,der in((R/"cases.py",R/"origins/cumsum-inputs/cases.py",R/"cases-derivation.json"),(R/"reference.py",R/"origins/cumsum-inputs/reference.py",R/"observer-derivation.json"),
 (C/"prepare-rankn-i64-cumprod-reference-v1.py",R/"origins/cumsum-reference-preparer.py",R/"preparer-derivation.json")):inverse(after,before,der)
mapped=0
for name,pin in reference["local_inputs"].items():
 if name.startswith("origins/cumsum-inputs/"):
  prior=T/"rankn_i64_cumsum_reference_v1"/name[len("origins/cumsum-inputs/"):]
  need(read(prior,pin)==read(R/name,pin),"whole original fixed-reference source");mapped+=1
need(mapped==23,"complete23 reference predecessor mapping")
candidate=read(S/"aggregate.hepta",contract["source_sha256"]);parent=read(B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta",contract["parent_source_sha256"])
module=type(sys)("cumprod1437_package_inverse");module.__file__=str(Q/"compose.py");sys.modules[module.__name__]=module
exec(compile(read(Q/"compose.py",contract["local_inputs"]["compose.py"]),str(Q/"compose.py"),"exec",dont_inherit=True,optimize=0),module.__dict__)
need(module.recover_parent(candidate)==parent and len(module.functions(candidate))==1437 and len(module.functions(parent))==1431,"whole1431 parent and1437 candidate inverse")
build=json.loads(read(D/"build.json","d88397db1ade55138e51674bd36032b3af69b247e0dd5d3a1f60be16f94cd70d"))
need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==1437 and build["units_planned"]==len(build["units"])==27 and len(build["processes"])==28
 and not build["objects_reused"]and build["all_inputs_unchanged"]and not build["runtime_qualified"]and not build["result_executable_executed"],"complete actual fresh cold only")
need(build["source_sha256"]==contract["source_sha256"]=="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"and build["native_sha256"]=="7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49","exact own image/source")
for proc in build["processes"]:need(proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0,"all28 actual child exits and EOF")
for row in build["units"]:
 name=row["name"];pack.add(D/(name+".stderr"),"cold/"+name+".stderr",publication=E+"/cold/"+name+".stderr")
 pack.external_file(D/(name+".hepta"),dict(bytes=(D/(name+".hepta")).stat().st_size,sha256=row["source_sha256"]),reason="exact compiled source unit; external physical bytes")
 pack.external_file(D/(name+".o"),dict(bytes=row["object_bytes"],sha256=row["object_sha256"]),reason="actual independent fresh object; external binary bytes")
for path,pin,n,why in((S/"aggregate.hepta",contract["source_sha256"],4668751,"whole candidate; reconstructible from exact published1431 and this complete composer"),
 (D/"runtime.hepta",contract["source_sha256"],4668751,"whole actual cold input"),
 (B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta",contract["parent_source_sha256"],4650256,"exact parent1431 physical source"),
 (D/"heptatorch",build["native_sha256"],6041600,"actual own native image; no numerical qualification transferred"),
 (F/"observations.jsonl","6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087",124717557,"all21422 fixed independent actual observations; large raw reference remains external")):
 pack.external_file(path,dict(bytes=n,sha256=pin),reason=why)
m=reference["finite_matrix_manifest"];pack.external_file(Path(m["path"]),dict(bytes=m["bytes"],sha256=m["sha256"]),reason="whole frozen premeasurement matrix; complete source generator included")
link=next(x for x in build["processes"]if x["name"]=="link");pack.external_file(D/"link.request.bin",dict(bytes=link["input_bytes"],sha256=link["input_sha256"]),reason="whole actual linker request")
for name in("stack-module-compiler","stack-linker-session"):pack.external_file(D/"toolchain"/name,reason="unchanged fixed original compiler/linker snapshot")
pack.add(LIB,"packaging/selected-code-result-packet-library-v1.py",dict(bytes=len(raw),sha256=sha(raw)),E+"/packaging/selected-code-result-packet-library-v1.py")
pack.add(Path(__file__),"packaging/package-cumprod1437-code-source-cold-reference-v1.py",publication=E+"/packaging/package-cumprod1437-code-source-cold-reference-v1.py")
pack.add(C/"package-cumprod1437-code-source-cold-reference-v1-derivation.json","packaging/package-cumprod1437-code-source-cold-reference-v1-derivation.json",publication=E+"/packaging/package-cumprod1437-code-source-cold-reference-v1-derivation.json")
pack.add(C/"package-rankn-i64-prod1425-code-source-cold-v1.py","packaging/original-package-rankn-i64-prod1425-code-source-cold-v1.py",dict(bytes=10358,sha256="c36720e9e680cf1de5a0dbd960533baa6e8d5204f5036f328939f9f5d8074fd1"),E+"/packaging/original-package-rankn-i64-prod1425-code-source-cold-v1.py")
inverse(Path(__file__),C/"package-rankn-i64-prod1425-code-source-cold-v1.py",C/"package-cumprod1437-code-source-cold-reference-v1-derivation.json")
readme="""# CPU I64 cumprod: complete1437 implementation, fixed reference source and own cold

This increment contains all23 immutable HIA production files and all31 fixed-reference source files, including the full23 predecessor reference sources. It preserves the complete old/new HIA templates, dispatcher and composer; full source/cold controllers and inverses; actual requests and original authoritative H records; SOURCE proof, controls and full input inventory; cold build/stack/process records and all27 compiler stderr streams. Every selected original is CAS archived and physically restored with its complete bytes and original POSIX mode verified.

Opcode156 extends required-axis CPU no-gradient I64 cumprod to existing rank0..64 geometry. Existing opcode136 rank<=4 cumulative product remains unchanged. The six new functions use inclusive wrapping I64 multiplication, identity1, checked logical loads without zero short-circuit, and fresh canonical-C results with version0. It is a finite ABI, not a claim of complete PyTorch cumprod dtype/out/autograd support.

SOURCE e8ea passed1437 functions/18098 blocks/65366 instructions, complete1431 inverse,1430 unchanged non-dispatch bodies, all27 original partitions and10 variants/20 refusals. Cold eb3d independently compiled27 new objects and linked once:6041600-byte image SHA256 7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49. All28 processes returned0 with complete streams. Original compiler/linker,120-second per-tool limits,3600-second outer timeout,CPU100 and16GiB memory were preserved.

The independent fixed reference e7f6 completed all21422 pre-frozen cases over1666 geometries:14758 successful results and6664 IndexError observations, all17 fields and original11/12567 custody. Actual wheel2.15.0+cpu build d0f2af8 and source inventory31a77fc9 remain separately pinned. The previous e87f observation-census wrapper failure is preserved, together with its explicit v2 whole-file inverse and actual successful e8b6 census.

No candidate Tensor execution, numerical qualification, independent pure numerical replay, OOM qualification or inherited qualification is claimed in this source/cold increment. The separate147-source validator and proposed full21422 native request are outside this packet. No completed compiler, reference or qualification gate was rerun for packaging.

The complete candidate/parent aggregates,27 unit sources and27 objects, actual ELF, linker request, fixed tool snapshots,3556500-byte premeasurement matrix and124717557-byte observations are individually full-hash indexed as external physical originals. Source proof and input inventory retain all transitive input identities; the official installation is not copied. This selected-code/results archive is fully restorable for its explicit members, not a complete offline runtime-evidence bundle. Git tree/commit/ref publication remains with the root agent.
"""
result=dict(status="SOURCE_REFERENCE_SOURCE_AND_FRESH_COLD_ONLY",source_job="1a26a131c7e-10ced-e8ea",cold_job="1a26a2ad9dd-10ced-eb3d",reference_job="1a26a0a9e0d-10ced-e7f6",
 source_sha256=contract["source_sha256"],functions=1437,units=27,production_files=23,fixed_reference_source_files=31,source_variants=10,source_refusals=20,
 native_sha256=build["native_sha256"],runtime_qualified=False,numerical_candidate_cases_run=0,fixed_reference_cases=21422,fixed_reference_successes=14758,fixed_reference_rejected=6664,
 whole_parent_inverse_checked=True,whole_reference_source_inverses_checked=True,whole_original_cold_request_inverse_checked=True,full_upstream_contract_qualified=False)
pack.finish(readme,result)
