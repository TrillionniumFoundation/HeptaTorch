#!/usr/bin/env python3
"""Restore the exact original proof bytes from complete frozen current H pages.

This performs byte transport and original codec inversion only. It does not
execute SOURCE, native code, Torch, Core/Query models or historical jobs.
"""
import argparse,ast,base64,hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
MANIFEST={"bytes":6202,"sha256":"327ba62bc8215ec503f9cea7379e688be4e39d83d6cbfc2e08edc907b2066f57"}
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON field");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(AssertionError("nonfinite JSON")))
def entity(s):return {n:getattr(s,n) for n in ("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def opened(path):
 p=Path(path).absolute();need(str(p)==os.path.normpath(str(p)),"normalized path")
 cur=Path(p.anchor)
 for n in p.parts[1:]:cur/=n;need(not cur.is_symlink(),"no symlink in complete current input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(fd);need(stat.S_ISREG(s.st_mode),"regular complete current input");return p,fd,entity(s)
def whole(path,want=None):
 p,fd,before=opened(path)
 try:
  with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read((want["bytes"]+1) if want else -1);need(f.read(1)==b"","whole EOF")
  after=entity(os.fstat(fd))
 finally:os.close(fd)
 need(before==after==entity(p.lstat()) and len(raw)==after["st_size"],"whole current bytes and nine stable fields")
 q=pin(raw)
 if want:
  need(q=={k:want[k] for k in ("bytes","sha256")},"complete fixed pin "+p.name)
  if "git_blob_sha" in want:need(gid(raw)==want["git_blob_sha"],"complete immutable Git pin "+p.name)
 row=dict(path=str(p),**q,git_blob_sha=gid(raw),entity=after)
 if str(p) in WATCH:need(WATCH[str(p)]==row,"same physical input on complete repeat")
 else:WATCH[str(p)]=row
 return raw
def stream_pin(path,want=None):
 p,fd,before=opened(path);h=hashlib.sha256();n=0
 try:
  with os.fdopen(fd,"rb",closefd=False) as f:
   while True:
    b=f.read(1048576)
    if not b:break
    n+=len(b);h.update(b)
  after=entity(os.fstat(fd))
 finally:os.close(fd)
 need(before==after==entity(p.lstat()) and n==after["st_size"],"streamed whole EOF and stable nine fields")
 row=dict(bytes=n,sha256=h.hexdigest())
 if want:need(row=={k:want[k] for k in ("bytes","sha256")},"complete streamed expected pin "+p.name)
 return dict(path=str(p),**row,entity=after)
def put(path,raw):
 with Path(path).open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(whole(path)==raw,"create-only full output readback");return dict(path=str(path),**pin(raw))
def rpc(response):
 need(response["isError"] is False and response["structuredContent"] is None and len(response["content"])==1 and response["content"][0]["type"]=="text","one complete original successful RPC")
 return parse(response["content"][0]["text"])
def expected_info(doc,remote):
 need(doc["path"]==remote["path"] and doc["version"]==remote["version"] and doc["size"]==remote["bytes"] and doc["sha256"]==remote["sha256"],"same complete current physical file version and full identity")
 need(doc["metadata"]["link_count"]==1 and doc["metadata"]["uid"]==doc["metadata"]["gid"]==1000 and doc["mode"]==384,"same current physical file ownership and mode")
def original_packed_relation(raw):
 tree=ast.parse(raw);chosen={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ("enc","packed")}
 need(set(chosen)=={"enc","packed"},"original whole encoder and packed definitions")
 calls=[n for n in ast.walk(chosen["packed"]) if isinstance(n,ast.Call)]
 comp=[n for n in calls if isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="zlib" and n.func.attr=="compress"]
 need(len(comp)==1 and len(comp[0].args)==2 and isinstance(comp[0].args[1],ast.Constant) and comp[0].args[1].value==1,"original exact zlib level1")
 ret=chosen["packed"].body[-1].value
 need(isinstance(ret,ast.Call) and isinstance(ret.func,ast.Name) and ret.func.id=="dict" and [k.arg for k in ret.keywords]==["compressed","decoded"],"original exact two-field packed envelope")
 dumps=[n for n in ast.walk(chosen["enc"]) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="dumps"]
 need(len(dumps)==1 and {k.arg:ast.literal_eval(k.value) for k in dumps[0].keywords}==dict(sort_keys=True,indent=2,allow_nan=False),"original complete canonical encoding options")
 return "\n\n".join(ast.get_source_segment(raw.decode(),chosen[n]) for n in ("enc","packed"))+"\n"
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--inputs",type=Path,required=True);ap.add_argument("--manifest",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated original checked Python")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 def deadline(*x):raise TimeoutError("byte restoration wall115")
 signal.signal(signal.SIGALRM,deadline);signal.alarm(115);start=time.monotonic_ns();cpu=time.process_time_ns()
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.source147.current-DAG.complete-byte-restoration.v1",status="RUNNING",SOURCE_executed=False,native_executed=False,Torch_executed=False,Core_or_Query_models_executed=False,historical_execution_inferred=False,full_SOURCE_admission=None,original32_admission=None,original_H_job_repeated=False,aggregate_cgroup_qualification=False,physical_origin_reconstruction_claim=False)
 code=1
 try:
  self_raw=whole(Path(__file__).absolute());report["executing_controller"]=dict(path=str(Path(__file__).absolute()),**pin(self_raw),git_blob_sha=gid(self_raw))
  manifest_raw=whole(a.manifest,MANIFEST);m=parse(manifest_raw);rows=m["files"];by={r["local_name"]:r for r in rows}
  need(len(rows)==len(by)==m["logical_files"]==22 and set(p.name for p in a.inputs.iterdir())==set(by),"closed complete22 frozen input files")
  for row in rows:whole(a.inputs/row["local_name"],row)
  remote=m["remote_source"];groups=[];page_rows=[];n=0;h=hashlib.sha256();first_info=None
  target=out/"COMPLETE_PHYSICAL_VALUE_DAG.json.zlib"
  with target.open("xb") as f:
   for i in range(11):
    name="pages-%02d.json"%i;raw=whole(a.inputs/name,by[name]);d=parse(raw)
    need(d["schema"]=="heptatorch.source147.original-dag-current-complete-pages.v1" and d["original_expected"]=={k:remote[k] for k in ("bytes","sha256")} and d["offset"]==n,"entire ordered original page group")
    info=rpc(d["current_before"]["response"]);expected_info(info,remote)
    if first_info is None:first_info=info
    else:need(info==first_info,"same original complete file_info in all groups")
    need(len(d["all_original_current_responses"])==len(d["current_complete_page_checks"]),"all original page responses and checks")
    for item,old_check in zip(d["all_original_current_responses"],d["current_complete_page_checks"]):
     req=item["request"];need(req==dict(host=remote["host"],path=remote["path"],offset=n,limit=65536,expected_version=remote["version"]),"exact current-version page request")
     q=rpc(item["response"])
     need(set(q)=={"chunk_sha256","data_base64","eof","next_offset","offset","path","size","version"} and q["offset"]==n and q["path"]==remote["path"] and q["size"]==remote["bytes"] and q["version"]==remote["version"],"complete bounded response identity")
     b=base64.b64decode(q["data_base64"],validate=True);need(base64.b64encode(b).decode()==q["data_base64"],"strict canonical base64")
     p=pin(b);next_offset=n+len(b);need(0<len(b)<=65536 and next_offset<=remote["bytes"] and q["next_offset"]==next_offset and q["chunk_sha256"]==p["sha256"] and q["eof"] is (next_offset==remote["bytes"]),"full independently hashed page and exact EOF")
     actual=dict(offset=n,next_offset=next_offset,**p,eof=q["eof"]);need(actual==old_check,"complete original per-page check replay")
     f.write(b);h.update(b);page_rows.append(actual);n=next_offset
    need(n==d["next_offset"],"whole page-group range")
    groups.append(dict(name=name,**pin(raw),git_blob_sha=gid(raw),first_offset=d["offset"],next_offset=n))
   f.flush();os.fsync(f.fileno())
  need(len(page_rows)==79 and page_rows[-1]["bytes"]==30448 and n==remote["bytes"] and dict(bytes=n,sha256=h.hexdigest())=={k:remote[k] for k in ("bytes","sha256")},"all79 complete pages independently concat to original5.14MB")
  after=rpc(parse(whole(a.inputs/"COMPLETE_AFTER_FILE_INFO.json",by["COMPLETE_AFTER_FILE_INFO.json"]))["response"]);expected_info(after,remote);need(after==first_info,"entire before/after original physical information equal")
  compressed_row=stream_pin(target,remote)
  transport=dict(schema="heptatorch.source147.current-DAG.whole79-page-readback.v1",status="PASS_COMPLETE79_PAGES_WHOLE_ORIGINAL_COMPRESSED_BYTES",remote_source=remote,groups=groups,all79_complete_pages=page_rows,all_original_before_after_information_equal=True,original_raw_JSON_responses_retained=True,complete_restored_local=compressed_row,physical_identity_is_new_current_copy=True,historical_execution_inferred=False,DAG_inverse_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
  transport_row=put(out/"TRANSPORT_REPORT.json",enc(transport));report["transport_report"]=transport_row;print(json.dumps(dict(stage="transport",status=transport["status"],report=transport_row),sort_keys=True),flush=True)
  codec_raw=whole(a.inputs/"ORIGINAL_TRANSFER.py",by["ORIGINAL_TRANSFER.py"]);scope=dict(need=need,hashlib=hashlib,json=json,zlib=zlib,enc=enc);exec(compile(codec_raw,str(a.inputs/"ORIGINAL_TRANSFER.py"),"exec"),scope)
  measurement=parse(whole(a.inputs/"ORIGINAL_DAG_MEASUREMENT.json",by["ORIGINAL_DAG_MEASUREMENT.json"]))
  need(measurement["archive"]==m["DAG_decoded"] and measurement["decoded"]==m["original_canonical"] and measurement["compressed_archive"]=={k:remote[k] for k in ("bytes","sha256")} and {k:measurement["source"][k] for k in ("bytes","sha256")}==m["original_compressed"],"all exact independently frozen historical byte endpoints")
  original_source=whole(a.inputs/"ORIGINAL_SOURCE_V14_CURRENT.py",by["ORIGINAL_SOURCE_V14_CURRENT.py"]);packed_source=original_packed_relation(original_source);packed_row=put(out/"ORIGINAL_PACKED_FUNCTIONS.py",packed_source.encode())
  raw=whole(target,remote);z=zlib.decompressobj();decoded=z.decompress(raw,m["DAG_decoded"]["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==m["DAG_decoded"] and len(decoded)<=134217728,"original complete single-stream DAG under original128MiB packed limit")
  put(out/"COMPLETE_PHYSICAL_VALUE_DAG.json",decoded);graph=parse(decoded);del decoded,raw,z
  need(len(graph["nodes"])==m["original_node_count"] and graph["root"]==m["original_root"],"complete original canonical node population")
  validation=scope["ci147_transfer_validate"](graph,m["original_canonical"])
  need(validation["independent_mutable_containers"]==m["original_container_count"] and validation["node_count"]==m["original_node_count"],"entire original codec validates cycles/references/order/scalar types/integer precision/container population")
  canonical_path=out/"COMPLETE_CURRENT_PHYSICAL_GATE.json";packed_path=out/"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib";compressor=zlib.compressobj(1);total=0;digest=hashlib.sha256();buffer=bytearray()
  with canonical_path.open("xb") as plain,packed_path.open("xb") as zipped:
   for text in scope["ci147_transfer_text"](graph):
    b=text.encode();total+=len(b);need(total<=m["original_canonical"]["bytes"],"exact complete expanded original bound");digest.update(b);buffer.extend(b)
    if len(buffer)>=65536:plain.write(buffer);zipped.write(compressor.compress(buffer));buffer.clear()
   if buffer:plain.write(buffer);zipped.write(compressor.compress(buffer));buffer.clear()
   zipped.write(compressor.flush());plain.flush();zipped.flush();os.fsync(plain.fileno());os.fsync(zipped.fileno())
  need(dict(bytes=total,sha256=digest.hexdigest())==m["original_canonical"],"every emitted canonical byte matches original whole352MB proof identity")
  report["complete_canonical"]=stream_pin(canonical_path,m["original_canonical"])
  report["compressed_candidate"]=stream_pin(packed_path)
  need({k:report["compressed_candidate"][k] for k in ("bytes","sha256")}==m["original_compressed"],"exact original compressed51MB bytes restored with original level1")
  z=zlib.decompressobj();ih=hashlib.sha256();count=0
  with packed_path.open("rb") as f,canonical_path.open("rb") as g:
   while True:
    raw=f.read(65536)
    if not raw:break
    pending=raw
    while pending:
     block=z.decompress(pending,1048576);pending=z.unconsumed_tail;need(not z.unused_data,"single restored original zlib stream")
     if block:need(g.read(len(block))==block,"complete independent physical compressed/canonical byte inverse");count+=len(block);ih.update(block)
   while True:
    block=z.decompress(b"",1048576)
    if not block:break
    need(g.read(len(block))==block,"entire remaining compressed inverse");count+=len(block);ih.update(block)
   need(g.read(1)==b"" and z.eof and not z.unused_data and not z.unconsumed_tail and dict(bytes=count,sha256=ih.hexdigest())==m["original_canonical"],"both complete inverse streams end together")
  for row in rows:whole(a.inputs/row["local_name"],row)
  need(time.process_time_ns()-cpu<90000000000 and time.monotonic_ns()-start<115000000000,"original byte-representation CPU90/wall115 bounds")
  report.update(status="PASS_COMPLETE_CURRENT79_PAGES_ORIGINAL_DAG_CODEC_AND_EXACT51MB_ORIGINAL_GATE_BYTES",all22_frozen_inputs_unchanged=True,all79_page_bodies_reverified=True,original_codec=dict(**pin(codec_raw),git_blob_sha=gid(codec_raw)),original_packed_source=packed_row,original_two_field_packed_contract_unchanged=True,original_single_packed_bound=134217728,full_original_canonical_inverse_verified=True,full_restored_original_zlib_inverse_verified=True,original_graph_validation=validation,expanded_container_objects_materialized=False,expanded_container_semantics_executed=False,top_level_keys=[row[0] for row in graph["nodes"][graph["root"]][1]],original_DAG_MEASUREMENT_reexecuted=False)
  code=0
 except BaseException as error:report.update(status="FAIL_CURRENT_DAG_BYTE_RESTORATION",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 finally:
  report.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,actual_address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),actual_cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),wall_alarm_seconds=115,actual_proc_cgroup=Path("/proc/self/cgroup").read_text(),aggregate_cgroup_fs_present=Path("/sys/fs/cgroup").exists(),zlib_runtime_version=zlib.ZLIB_RUNTIME_VERSION,complete_observed_files=list(WATCH.values()))
  result=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=result,full_SOURCE_admission=None),sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
