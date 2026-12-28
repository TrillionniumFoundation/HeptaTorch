"""Read and bind every archived original cold/native metadata payload."""
import base64,hashlib,json,os,pathlib,resource,signal,sys,time,zlib
P=pathlib.Path;q=json.loads(sys.argv[1]);resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60);t=time.monotonic();root=P(q["package"])
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
raw={}
for n,p in q["files"].items():
 f=root/n;need(f.is_file()and not f.is_symlink(),"ordinary package member")
 b=f.read_bytes();need(pin(b)==p,"whole Git-bound member "+n);raw[n]=b
M=json.loads(raw["MANIFEST.json"]);idx=json.loads(raw["RECORDS_INDEX.json"]);need(pin(raw["MANIFEST.json"])==json.loads(raw["LOCK.json"])["manifest"],"manifest lock")
packed=[]
for row in idx["chunks"]:
 text=raw[row["file"]];need(pin(text)==row["file_pin"],"chunk bytes");b=base64.b64decode(text.rstrip(b"\n"),validate=True);need(pin(b)==row["decoded_pin"],"decoded chunk");packed.append(b)
packed=b"".join(packed);need(pin(packed)==idx["compressed"],"whole compressed archive")
z=zlib.decompressobj();decoded=z.decompress(packed,idx["decoded"]["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==idx["decoded"],"complete bounded archive")
A=json.loads(decoded);need(A["files"]==idx["original_files"],"complete metadata index");pool={}
for digest,p in A["pool"].items():
 b=base64.b64decode(p["base64"],validate=True);need(pin(b)==dict(bytes=p["bytes"],sha256=digest),"every whole unique payload");pool[digest]=b
need(set(pool)=={p["sha256"]for p in A["files"].values()},"no omitted or extra payload")
files={n:pool[p["sha256"]]for n,p in A["files"].items()}
for n,p in A["files"].items():need(pin(files[n])=={k:p[k]for k in("bytes","sha256")},"every original metadata member")
def get(n):return json.loads(files[M["semantic_files"][n]])
need(M["native"]==q["native"]and M["source_index"]==q["source_index"],"specific41fa/4966 source and image")
build,cold=get("cold_build"),get("cold_report")
need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and cold["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY","original cold statuses")
need(len(build["processes"])==65 and len(build["units"])==64 and cold["native"]==M["native"],"complete64 compile and link")
need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 and not x.get("timed_out",False)for x in build["processes"]),"complete original clean cold processes")
summaries={}
for role in("canonical","matching"):
 r=get(role+"_report");receipt=get(role+"_receipt")
 need(r["counts"]==M["counts"][role]and r["counts"]["matched"]==318 and r["counts"]["fields"]==r["counts"]["errors"]==r["counts"]["mismatched"]==0,"original318 counts")
 need(r["source_index"]==M["source_index"]and r["native"]==M["native"],"actual source/native binding")
 need(receipt["exit_code"]==0 and receipt["error"]is None and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["stderr"]["bytes"]==0,"actual original318 receipt")
 need(len(r["actual_children"])==6 and len(r["batches"])==3 and r["batch_size"]==128,"all batches")
 need(all(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and b["audit_after_release"]and b["replay"]["all_wire_bytes_equal"]and b["replay"]["owner"]["status"]=="PASS"for b in r["batches"]),"full recorded wire/Owner results")
 summaries[role]=dict(report=pin(files[M["semantic_files"][role+"_report"]]),receipt=pin(files[M["semantic_files"][role+"_receipt"]]),counts=r["counts"],elapsed_seconds=receipt["elapsed_seconds"],observations=pin(files[M["semantic_files"][role+"_observations"]]),differences=pin(files[M["semantic_files"][role+"_differences"]]))
need(files[M["semantic_files"]["canonical_observations"]]==files[M["semantic_files"]["matching_observations"]],"both whole observation sets equal")
rr=get("complete_readback_report");aa=get("complete_readback_actual")
need(rr["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and aa["exit_code"]==0 and aa["output_complete"]and not aa["timed_out"]and not aa["native_execution"],"actual full raw reader")
R=dict(schema="r47.original65-dual318.root-complete-record-read.v1",status="PASS_ALL_ARCHIVED_ORIGINAL_RECORDS_BOUND",whole_package_files=len(raw),original_metadata_members=len(files),unique_payloads=len(pool),original_metadata_bytes=sum(len(b)for b in files.values()),source_index=M["source_index"],native=M["native"],original_cold_processes=65,original_native=summaries,complete_original_raw_readback=rr,original_actual_raw_reader=aa,archive_index=pin(raw["RECORDS_INDEX.json"]),all_original_metadata_identities=A["files"],original_strict_comparison_reexecuted=False,new_compiler_executed=False,new_native_executed=False,raw_wire_re_read_in_this_step=False,elapsed_seconds=time.monotonic()-t)
out=P(q["output"]);out.mkdir(parents=True);b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();p=out/"REPORT.json"
with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
need(p.read_bytes()==b,"root report readback");print(json.dumps(dict(status=R["status"],report=dict(path=str(p),**pin(b)),members=len(files),unique_payloads=len(pool),elapsed_seconds=R["elapsed_seconds"]),sort_keys=True))
