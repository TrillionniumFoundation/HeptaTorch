import base64,gzip,hashlib,importlib.util,io,json,stat,tarfile
from pathlib import Path
delivery=Path("/tmp/heptatorch_slice_scatter60007_cold_delivery_v1")
out=Path("/workspace/scratch/96be4b2d4f31/root_recovery_v973/slice-scatter60007-root-cold-review-v1090.json")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def check(b,p,label):need(all(pin(b)[k]==p[k] for k in ("bytes","sha256","git_blob_sha1") if k in p),label);return b
def phys(p):return {k:getattr(p.lstat(),k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 a=phys(p);need(stat.S_ISREG(a["st_mode"]) and a["st_nlink"]==1 and p.resolve()==p,"regular file "+str(p));b=p.read_bytes();need(phys(p)==a,"stable file "+str(p));return b
master_raw=check(read(delivery/"master.json"),{"bytes":25320,"sha256":"25a5fcda66fef4654ad830388a03c43ef7670b16cb8a7f2a1ced70d674adbfc0","git_blob_sha1":"312909c80ab3669024cfeccc65aef54dbdbe33e6"},"master")
m=json.loads(master_raw);cold=Path(m["local_root"]);root=cold.parent
member_raw=check(read(delivery/"complete-members.json"),m["archive"]["complete_members"],"member manifest");manifest=json.loads(member_raw);members=manifest["members"]
compressed=bytearray();carriers=[]
for c in m["archive"]["carriers"]:
 raw=check(read(delivery/c["path"]),c["actual_text_git"],"carrier");b=base64.b64decode(raw.strip(),validate=True);check(b,c["decoded"],"decoded carrier")
 need(c["offset"]==len(compressed),"ordered original chunks");compressed.extend(b);carriers.append({"path":c["path"],"text":pin(raw),"decoded":pin(b)})
check(compressed,m["archive"]["gzip"],"entire gzip");tar=gzip.decompress(compressed);check(tar,m["archive"]["tar"],"entire tar")
verified={};contents={}
with tarfile.open(fileobj=io.BytesIO(tar),mode="r:") as a:
 for t in a.getmembers():
  need(t.isfile() and t.name in members and t.name not in verified,"known unique regular member")
  need(t.name and not t.name.startswith("/") and all(x not in ("",".","..") for x in t.name.split("/")),"relative archive path")
  b=a.extractfile(t).read();p=members[t.name];check(b,p,"archive member "+t.name);need(t.size==p["bytes"] and t.mode==p["mode"],"size and mode")
  need(read(root/t.name)==b and phys(root/t.name)==p["physical"],"original physical bytes "+t.name)
  contents[t.name]=b;verified[t.name]={"pin":pin(b),"mode":t.mode,"original_physical":p["physical"]}
need(set(verified)==set(members) and len(verified)==286 and sum(x["pin"]["bytes"] for x in verified.values())==97036719,"all286 original members")
report_raw=check(contents["own-cold-v1/report.json"],m["original_report"],"cold report");report=json.loads(report_raw)
build_raw=check(contents["own-cold-v1/native/build.json"],m["original_build"],"build");build=json.loads(build_raw)
need(report["status"]=="PASS_OWN_SLICE_SCATTER60007_COLD_ONLY" and report["all_inputs_unchanged"] and report["source_functions"]==2393 and report["source_units"]==43 and report["tool_processes"]==44 and report["complete_artifacts"]==135,"original cold status")
need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==build["complete_core_bodies_matched"]==2393 and build["blocks"]==25343 and build["instructions"]==103316 and build["units_planned"]==43 and len(build["processes"])==44 and not build["objects_reused"],"new own43 original build")
need(not report["result_executable_executed"] and not report["torch_executed"] and not report["qualification_transferred"] and not build["result_executable_executed"] and not build["runtime_qualified"],"build qualification only")
native=check(contents["own-cold-v1/native/heptatorch"],m["native"],"complete new ELF")
need(native[:4]==b"\x7fELF" and pin(native)["sha256"]==build["native_sha256"] and len(native)==build["native_bytes"],"full original image")
check(read(root/"generated-v1/aggregate.hepta"),m["source"],"unchanged complete source")
inputs={}
for name,p in report["inputs"].items():
 path=Path(name);rel=str(path.relative_to(root));b=check(read(path),p,"original source input "+rel)
 need(contents["own-cold-v1/complete-inputs/"+rel]==b,"whole frozen original input "+rel);inputs[rel]=pin(b)
for name,p in build["inputs"].items():
 path=Path(name);b=check(read(path),p,"original builder input")
 rel=str(path.relative_to(root));frozen=rel if rel in contents else "own-cold-v1/complete-inputs/"+rel
 need(contents[frozen]==b,"complete builder input in archive")
for row in report["processes"]:
 receipt=row["receipt"];directory=Path(row["directory"]);rel=str(directory.relative_to(root))
 need(json.loads(contents[rel+"/runner.json"])==receipt and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0,"original controller child")
 need(not any(receipt.get(k) for k in ("forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),"clean original controller child")
 for stream in ("stdout","stderr"):
  b=contents[rel+"/runner."+stream];need(len(b)==receipt[stream+"_bytes"] and pin(b)["sha256"]==receipt[stream+"_sha256"],"entire original controller stream")
reader_path=root/"cold-v1/artifacts43.py"
check(read(reader_path),{"bytes":4253,"sha256":"56ad1e38ad9e338fc50c203a86079c12e5a55bd411a5bf665b0ac85e9cfd7db0","git_blob_sha1":"76be45977c133634f6001b662cd6ef913bcdcac5"},"exact reader")
spec=importlib.util.spec_from_file_location("root_slice_scatter_artifacts_v1090",reader_path);reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
actual=reader.bind(cold/"native",2393,"slice_scatter60007_f32_v1",root/"repository")
need(actual==report["actual_artifact_binding"] and len(actual["artifacts"])==135,"original complete artifact reader independently identical")
proof=reader.proof(root/"repository");need(proof==report["artifact_reader_proof"],"complete original reader inverse identical")
result={"schema":"heptatorch.root.slice-scatter60007.complete-own-cold-review.v1090","status":"PASS_ROOT_ALL_ORIGINAL_COLD_BYTES_AND_READER","master":pin(master_raw),"source":m["source"],"native":pin(native),"native_blob_computed_only":True,"native_original_archive_member":"own-cold-v1/native/heptatorch","original_cold_report":pin(report_raw),"original_build_report":pin(build_raw),"cold_processes":report["processes"],"functions":2393,"blocks":25343,"instructions":103316,"objects":43,"tool_processes":44,"complete_build_artifacts":135,"every_original_artifact_reader_result_equal":True,"complete_original_reader_inverse_equal":True,"original_inputs":inputs,"original_build_input_count":len(build["inputs"]),"archive_member_count":286,"archive_member_bytes":97036719,"archive_members":verified,"carriers":carriers,"archive_gzip":pin(compressed),"archive_tar":pin(tar),"root_compiler_executed":False,"root_product_runtime_executed":False,"root_Torch_executed":False,"official":None,"scope":"Read-only verification of the original own43 build and all archive members; no new build or product execution, no transferred runtime qualification."}
need(not out.exists(),"new root result");raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with out.open("xb") as f:f.write(raw)
need(read(out)==raw,"complete root result")
print(json.dumps({"status":result["status"],"output":str(out),"pin":pin(raw),"members":286,"bytes":97036719,"artifact_reader_equal":True,"root_product_runtime_executed":False},sort_keys=True))
