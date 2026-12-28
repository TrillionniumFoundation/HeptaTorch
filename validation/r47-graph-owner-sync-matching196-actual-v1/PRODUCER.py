"""Archive original matching196 overlay records; no compiler, native, Torch or raw Owner replay."""
import base64,hashlib,json,os,resource,signal,stat,struct,subprocess,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));signal.alarm(600)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def entry(p):b=Path(p).read_bytes();return dict(path=str(p),**pin(b))
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))

assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
assert len(sys.argv)==3
qraw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(qraw).hexdigest()==sys.argv[2]
q=json.loads(qraw);assert q["schema"]=="r47.graph-owner-sync.matching196-record-package-inputs.v1"
out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);pkg=out/"repository"/q["namespace"];pkg.mkdir(parents=True)
write(out/"REQUEST.json",qraw);write(out/"CONTROLLER.py",Path(__file__).read_bytes())
members={};payloads={}
def add(e):
 b=read(e);e={k:e[k]for k in("path","bytes","sha256")}
 if e["path"]in members:assert members[e["path"]]==e
 members[e["path"]]=e
 if e["sha256"]in payloads:assert payloads[e["sha256"]]==b
 payloads[e["sha256"]]=b;return b
native_report=json.loads(add(q["native_report"]));cold=json.loads(add(q["cold_report"]));readback=json.loads(add(q["complete_readback"]))
assert readback["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and readback["native_executed"]is False
for e in q["metadata"]:add(e)
for key in("observations","differences","evidence","autograd_owner_checkpoints"):add(native_report[key])
for name,e in native_report["artifacts"].items():
 if name in("REQUEST.raw.json","ORIGINAL_FUNCTION_CUSTODY.json","CURRENT_SOURCE_COLD_CLIENT_BINDING.json")or name.endswith(("/transport.json","/owners/index.json","/owners/SUMMARY.json","/full-owner-replay.json")):add(e)
for key in("physical_file_index","decoded_owner_index"):add(readback[key])
for key in("original65","product_readback","source_index"):add(cold[key])
for e in q["operator_indexes"]:
 ix=json.loads(add(e))
 for x in ix["files"].values():add(x)
population=json.loads(add(q["population"]));original=json.loads(add(population["original_population"]))
add(population["parent_reference_report"])
cp=q["selected_cases"];rp=q["selected_reference"];cb=add(cp);rb=add(rp);cases=json.loads(cb);wants=json.loads(rb);ids=population["original_case_ids"]
assert len(ids)==196 and cases==original["cases"]and [x["id"]for x in cases]==[x["case_id"]for x in wants]==ids
assert pin(cb)==population["selected_cases_identity"]and pin(rb)==population["selected_reference_identity"]
client_h=json.loads(add(q["client_handoff"]))
for group in("client14","canonical_client14"):
 assert len(client_h["clients"][group])==14
 for e in client_h["clients"][group].values():add(e)
for e in(q["old_timeout_receipt"],q["old_timeout_unit_after"],q["native_controller"],q["native_request"],q["client_report"],q["client_inverse"],q["patch_spec"],q["overlay_source_index"],q["overlay_binding"],q["overlay_endpoint"],q["parent_source_index"]):add(e)
native_q=json.loads(add(q["native_request"]))
for k in("original_request","original_worker"):add(native_q[k])
template=add(q["verifier_template"]).decode();adapt=add(q["verifier_control_inverse"])
original_verifier=add(q["original_canonical_verifier"])
control=json.loads(adapt);assert control["whole_before_utf8"].encode()==original_verifier and control["whole_template_after_utf8"]==template
forward=control["whole_before_utf8"]
for e in control["exact_edits"]:
 assert forward.count(e["before"])==1;forward=forward.replace(e["before"],e["after"],1)
assert forward==template
reverse=template
for e in reversed(control["exact_edits"]):
 assert reverse.count(e["after"])==1;reverse=reverse.replace(e["after"],e["before"],1)
assert reverse==control["whole_before_utf8"]
add(entry(out/"REQUEST.json"));add(entry(out/"CONTROLLER.py"))
payload_order=[pin(payloads[k])for k in sorted(payloads)]
decoded=b"R47REC02"+b"".join(struct.pack("<Q",e["bytes"])+payloads[e["sha256"]]for e in payload_order)
packed=zlib.compress(decoded,9);parts=[]
for i,start in enumerate(range(0,len(packed),660000)):
 part=packed[start:start+660000];text=base64.b64encode(part)+b"\n";name="data/part-%03d.zlib.b64"%i;write(pkg/name,text);parts.append(dict(file=name,file_pin=pin(text),decoded_pin=pin(part)))
index=dict(schema="r47.original196.lossless-complete-metadata-archive.v1",codec="zlib+base64",compressed=pin(packed),decoded=pin(decoded),parts=parts,payloads=payload_order,members=members,member_count=len(members),raw_owner_wire_uploaded=False,raw_owner_wire_retained_at_original_paths=True)
ib=enc(index);write(pkg/"RECORDS_INDEX.json",ib)
qual=dict(schema="r47.original196.recorded-matching-overlay-qualification.v1",client_kind="matching",behavioral_status=native_report["status"],counts=native_report["counts"],native_report=q["native_report"],native_receipt=q["native_receipt"],source_index=native_report["source_index"],native=native_report["native"],cold_report=q["cold_report"],complete_readback=q["complete_readback"],readback_actual=q["readback_actual"],population=q["population"],selected_cases=cp,selected_reference=rp,original_reference_observations=population["reference_observations"],custody=native_report["artifacts"]["ORIGINAL_FUNCTION_CUSTODY.json"],raw_owner_wire_uploaded=False,raw_owner_wire_retained_at_original_paths=True,original_raw_artifact_count=len(native_report["artifacts"]),original_raw_artifact_bytes=sum(e["bytes"]for e in native_report["artifacts"].values()),original_raw_artifact_index="native_report.artifacts",complete_physical_read_index=readback["physical_file_index"],complete_decoded_owner_index=readback["decoded_owner_index"],record_only_new_native_executed=False,new_native_executed_by_archive=False,canonical_overlay_native_qualification=None,old_timeout_not_replaced=True,same_native_old_and_new=True,graph_source_package_commit=q["graph_published_commit"])
for k in("old_timeout_receipt","old_timeout_unit_after","client_handoff","client_report","client_inverse","patch_spec","overlay_binding","overlay_endpoint","parent_source_index","native_request","native_controller"):qual[k]=q[k]
qb=enc(qual);write(pkg/"QUALIFICATION.json",qb)
assert template.count("__INDEX_PIN__")==template.count("__QUALIFICATION_PIN__")==1
verifier=template.replace("__INDEX_PIN__",repr(pin(ib))).replace("__QUALIFICATION_PIN__",repr(pin(qb)))
write(pkg/"VERIFY.py",verifier.encode());write(pkg/"CANONICAL_VERIFY.original.py",original_verifier);write(pkg/"CONTROL_ADAPTATION.json",adapt)
write(pkg/"PRODUCER.py",Path(__file__).read_bytes());write(pkg/"INPUTS.json",qraw)
readme=(
"# Original matching196 with the request synchronization overlay\n\n"
"The recorded matching run passed 196 of the original 196 cases, with zero differences or errors, in 944.916794646997 seconds under the original 1200-second systemd limit and 4 GiB MemoryMax. Its complete source identity is "+qual["source_index"]["sha256"]+" and native identity is "+qual["native"]["sha256"]+". The original 128+68 case order, strict comparer, 30-second native and 10-second replay budgets are unchanged.\n\n"
"The separate original full-record collector read 3489 artifacts (200899921 bytes), replayed 156668 frames byte for byte, and checked 1964 Owner reads and 1372 checkpoints. Its complete controls, actual request and streams, full native report and full physical/decoded indexes are archived. The 200899921 bytes of raw Owner/wire products remain at their original host paths and are not embedded in this package.\n\n"
"Both complete client14 trees, the exact two Tensor-file forward/inverse, source indexes, and the full recorded lifecycle model are archived. Only this new matching execution is qualified here. The old canonical196 run used its own earlier client bytes; it supplies the frozen original reference partition and unchanged reader/comparer code, not native qualification for the new canonical overlay. The earlier matching systemd timeout, SIGTERM and empty streams are retained separately in this archive.\n\n"
"Run python3 -I -S -B VERIFY.py from this directory. The default reader checks every archived byte, reruns the original strict comparison over all 196 observations, and validates the matching source overlay, controller, exact live resource observations, original full-record collector result, and preserved old timeout. It does not execute clients, models, a compiler, native code or Torch, and does not repeat the raw Owner/wire collector. All original JSON, timestamps and nanoseconds are stored as their original bytes.\n\n"
"CANONICAL_VERIFY.original.py and CONTROL_ADAPTATION.json preserve the exact original reader and all four reversible template edits; the two index literals are instantiated from the new lossless archive. PRODUCER.py and INPUTS.json record archive creation, not a native-run launch.\n").encode()
write(pkg/"README.md",readme)
cli=pkg/"actual-default-cli";cli.mkdir()
argv=["/usr/bin/python3","-I","-S","-B",str(pkg/"VERIFY.py")]
request=dict(argv=argv,cwd=str(pkg),env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},timeout_seconds=600,address_space_limit_bytes=4294967296,cgroup_limit_claimed=False,native_executed=False)
rq=write(cli/"REQUEST.json",enc(request));start=time.monotonic();timed=False
with(cli/"stdout.log").open("xb")as so,(cli/"stderr.log").open("xb")as se:
 p=subprocess.Popen(argv,cwd=pkg,env=request["env"],stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
 try:p.wait(timeout=600)
 except subprocess.TimeoutExpired:timed=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
 so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
act=dict(request=rq,exit_code=p.returncode,pid=p.pid,elapsed_seconds=time.monotonic()-start,timed_out=timed,output_complete=True,streams={x:entry(cli/x)for x in("stdout.log","stderr.log")},native_executed=False,Torch_executed=False,cgroup_limit_claimed=False)
ap=write(cli/"ACTUAL.json",enc(act));assert p.returncode==0 and not timed and not(cli/"stderr.log").read_bytes()
files={}
for p in sorted(pkg.rglob("*")):
 if p.is_file():
  b=p.read_bytes();files[str(p.relative_to(pkg))]={**pin(b),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
pf=write(out/"PACKAGE_FILES.json",enc(dict(schema="r47.original196.matching-overlay-record-package-files.v1",namespace=q["namespace"],files=files,total_files=len(files),total_bytes=sum(x["bytes"]for x in files.values()))))
h=dict(status="READY_MATCHING196_OVERLAY_RECORDS_ONLY",namespace=q["namespace"],package=str(pkg),package_files=pf,original_native_report=q["native_report"],original_receipt=q["native_receipt"],complete_readback=q["complete_readback"],actual_readback=q["readback_actual"],actual_default_cli=ap,records=entry(pkg/"RECORDS_INDEX.json"),members=len(members),unique_payloads=len(payload_order),raw_original_artifacts_retained=True,raw_original_artifacts_uploaded=False,original_counts=native_report["counts"],source_index=qual["source_index"],native=qual["native"],old_timeout_receipt=q["old_timeout_receipt"],original_canonical_verifier=q["original_canonical_verifier"],canonical_new_overlay_native_qualification=None)
hp=write(out/"HANDOFF.json",enc(h));print(json.dumps(dict(handoff=hp,files=len(files),bytes=sum(x["bytes"]for x in files.values()),archive=pin(packed),members=len(members),actual_cli=ap),sort_keys=True),flush=True)
