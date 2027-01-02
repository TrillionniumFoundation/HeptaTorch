"""Select complete public original records; large binary bodies remain in the exact original ZIP."""
import base64,hashlib,json,os,resource,stat,zlib
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53240657605-original-v1")
C=Path("/dev/shm/heptatorch-ci53240657605-original-recovery-v1/complete-stream-v2")
PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v3/original-success-v1/"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if type(b)is not bytes:b=enc(b)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole new small custody")
 need(p.read_bytes()==b,"whole custody inverse");return pin(b)
need(resource.getrlimit(resource.RLIMIT_CPU)==(10,10)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456),"original small preparation limits")
census=json.loads((R/"COMPLETE_ARTIFACT_READBACK_STREAM.v2.json").read_bytes());by={r["path"]:r for r in census["files"]}
report=json.loads((C/"machine-controls/result/REPORT.json").read_bytes());want=report["complete_machine_proof"]
raw=(C/"machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib").read_bytes()
need(all(pin(raw)[k]==want["compressed"][k]for k in("bytes","sha256")),"complete original compressed machine proof")
z=zlib.decompressobj();decoded=z.decompress(raw,want["decoded"]["bytes"]+1);decoded+=z.flush()
need(z.eof and not z.unused_data and not z.unconsumed_tail and len(decoded)==want["decoded"]["bytes"]and hashlib.sha256(decoded).hexdigest()==want["decoded"]["sha256"],"entire original machine proof exact EOF")
body={"schema":"heptatorch.original-machine-proof-lossless-custody.v1","run_id":53240657605,"artifact_id":18442765899,"original_member":"machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib","compressed":pin(raw),"decoded":pin(decoded),"base64":base64.b64encode(raw).decode(),"actual_original_report":pin((C/"machine-controls/result/REPORT.json").read_bytes()),"original_HIA_model_reexecuted":False}
need(base64.b64decode(body["base64"],validate=True)==raw,"whole carrier inverse")
put(R/"ORIGINAL_MACHINE_PROOF_LOSSLESS.json",body)
selected={"final/REPORT.json","source/SOURCE_CHECK_REPORT.json","source/ENTRY.py","source/package/PROFILE.json","preflight/REPORT.json","small-log/REPORT.json","bootstrap/result/REPORT.json","native/result/REPORT.json","native/result/cold/build.json","native/result/builder.stdout","native/result/builder.stderr","machine-controls/result/REPORT.json","machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json","machine-controls/result/COMPLETE_EXECUTED_BUILDER_RELATION.json","machine-controls/result/ACTUAL_LOCAL65_ROLE_ADAPTER.json","machine-controls/result/CANONICAL_SOURCE_INDEX.json","machine-controls/result/ORIGINAL_COMPUTATION_BLOCKS.json","machine-controls/result/CONTROLLER.py","machine-controls/CHECK_COMPLETE_ORIGINAL_HEADER.py","paired/result/REPORT.json","paired/result/COMPLETE_HEADER_RELATION.json","paired/result/COMPLETE_SOURCE_PAIR_BINDING.json","paired-controls/READ_COMPLETE_DISP8_RELATION.py"}
for role in("preflight-process","restore-process","source-process","final-process","prepare-bootstrap-process","prepare-native-process","prepare-machine-process","prepare-paired-process"):
 for leaf in("REQUEST.json","TERMINAL.json","stdout","stderr"):selected.add(role+"/"+leaf)
for stage in("bootstrap","native","machine","paired"):
 for leaf in("REQUEST.json","TERMINAL.json","MANAGER_BEFORE.json","MANAGER_LIVE.json","MANAGER_AFTER.json","stdout","stderr"):selected.add("launch-"+stage+"/"+leaf)
 for leaf in("CI_STAGE_REPORT.json","CGROUP_BEFORE.json","CGROUP_AFTER.json"):selected.add(stage+"/"+leaf)
for name in by:
 if name.startswith("bootstrap/result/processes/")and name.rsplit("/",1)[-1]in("REQUEST.json","START.json","TERMINAL.json"):selected.add(name)
need(len(selected)==len(set(selected))and selected<=set(by),"all requested raw originals present")
rows=[]
def add(name,p,w=None):
 b=p.read_bytes();b.decode("utf-8");h=pin(b)
 if w:need(all(h[k]==w[k]for k in("bytes","sha256","git_blob_sha")),"whole selected original corpus identity")
 need(not p.is_symlink()and stat.S_ISREG(p.lstat().st_mode),"ordinary selected raw file")
 need("private"not in p.name.lower()and "signed"not in p.name.lower(),"exclude private download credentials")
 rows.append({"name":name,"local_path":str(p),"install_target":PREFIX+name,**h})
for name in sorted(selected):add("original/"+name,C/name,by[name])
for p in sorted(R.rglob("*")):
 if not p.is_file():continue
 rel=p.relative_to(R).as_posix()
 if rel.startswith(("core-selection-process-v1/","git-core/"))or p.name in("CORE_SELECTION.json","COMPLETE_CORE_DELIVERY.json","README.md"):continue
 add(rel,p)
add("RUN_BOUNDED.py",Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53235896912-original-v1/RUN_BOUNDED.py"))
need(len(rows)==len({r["name"]for r in rows}),"all unique deliverable roles")
out={"schema":"heptatorch.disp8-ci53240657605.complete-small-core-selection.v1","run_id":53240657605,"artifact_id":18442765899,"original_member_count":988,"original_decoded_bytes":421874663,"original_archive":{"bytes":127775549,"sha256":"783914a00919c71404840b74f7923218b52a50a8c2d4b1811d33f0fd961379f1"},"files":rows,"selected_original_count":len(selected),"all_selected_raw_bytes_unchanged":True,"entire_original_ZIP_Git_transport":"PENDING; this is complete report/control/terminal custody only","complete_local_artifact_readback_and_all_final_proof_admission":"PASS","native_compiler_VM_or_CI_reexecuted":False}
hp=put(R/"CORE_SELECTION.json",out)
print(json.dumps({"status":"PASS_COMPLETE_PUBLIC_CORE_SELECTION_AND_ORIGINAL_MACHINE_PROOF_INVERSE","files":len(rows),"selected_originals":len(selected),"selection":hp,"total_bytes":sum(r["bytes"]for r in rows)},sort_keys=True))
