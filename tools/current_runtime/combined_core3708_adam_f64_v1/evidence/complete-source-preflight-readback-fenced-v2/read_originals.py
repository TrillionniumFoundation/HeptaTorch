import base64,gzip,hashlib,json,os,stat,traceback,zlib
from pathlib import Path
OUT=Path("/tmp/HeptaTorch-core3708-complete-source-preflight-readback-H-v2")
SOURCE_ROOT=Path("/tmp/HeptaTorch-combined-core3708-adam-f64-source-H-v1")
SOURCE=SOURCE_ROOT/"source"
PREFLIGHT=Path("/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1/preflight-v1")
SOURCE_PIN=dict(bytes=11914640,sha256="756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc")
SOURCE_PROOF=dict(bytes=2762567,sha256="3d94a76717df350020744df96b3537cf74a11a7d739f1c51982fc1457e4b9b1d")
SOURCE_OUTER=dict(bytes=32858,sha256="2ebe7c3fc85ced3d260e06d3b364033871d3cc2bfeb97085ba6ac64334a41a9d")
PREFLIGHT_OUTER=dict(bytes=3299,sha256="6fc5b39034c49582b94b5a09b23afe5ed8ea61e24b0e83b4e2089afa7731129e")
PHYSICAL=dict(bytes=914331,sha256="002f9cc464ada3778568e2cebcf1cbb8e3ff4bfab68ba64a450e1c95248f9167")
VERIFIER=dict(bytes=2610609,sha256="df116bfa1f22ede8007de87d3dc3d7e7d2dd4e30623c032057e6d224831b50f7")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=True)+"\n").encode()
def identity(p,s,raw):return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,identity=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns])
CAPTURED={}
def read(p,want=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete original "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable original "+str(p))
 row=identity(p,b,raw)
 if want is not None:need(pin(raw)==want,"whole frozen original pin "+str(p))
 CAPTURED[str(p)]=row
 return raw,row
def save(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644)
def record(relative,p,want=None):
 raw,meta=read(p,want)
 try:
  text=raw.decode("utf-8")
  if "\x00" in text:raise ValueError("binary zero")
  data=dict(encoding="utf-8",content=text)
 except (UnicodeDecodeError,ValueError):data=dict(encoding="base64",content=base64.b64encode(raw).decode("ascii"))
 return dict(relative=relative,original=meta,**data)
def check_identity(path,want):
 raw,actual=read(path)
 need(actual==want,"complete original physical source identity "+str(path))
 return raw
def archive(name,records,extra):
 raw=enc(dict(schema="heptatorch.complete-original-records-lossless.v1",scope=name,records=records,**extra))
 compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 d=zlib.decompressobj(31);again=d.decompress(compressed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and again==raw,"one complete gzip with CRC/EOF and exact original JSON")
 directory=OUT/name;directory.mkdir()
 save(directory/"complete-originals.json.gz",compressed)
 chunks=[]
 for offset in range(0,len(compressed),45000):
  piece=compressed[offset:offset+45000];text=base64.b64encode(piece)+b"\n";label=f"part-{offset//45000:04d}.b64";save(directory/label,text)
  chunks.append(dict(path=name+"/"+label,offset=offset,decoded=pin(piece),encoded=pin(text)))
 index=dict(schema="heptatorch.complete-original-records-transport.v1",archive=pin(compressed),uncompressed=pin(raw),record_count=len(records),chunks=chunks,
  originals=[dict(relative=r["relative"],bytes=r["original"]["bytes"],sha256=r["original"]["sha256"],mode=r["original"]["mode"]) for r in records])
 save(directory/"index.json",enc(index))
 return dict(index=pin(enc(index)),index_path=name+"/index.json",archive=pin(compressed),uncompressed=pin(raw),record_count=len(records),chunks=len(chunks))
def field(document,path):
 for item in path:document=document[item]
 return document
def rawrecord(rows,name):
 r=next(x for x in rows if x["relative"]==name)
 return r["content"].encode() if r["encoding"]=="utf-8" else base64.b64decode(r["content"],validate=True)
def phase(root,prefix,rows,outer):
 req=json.loads(rawrecord(rows,prefix+"/request.json"))
 terminal=json.loads(rawrecord(rows,prefix+"/terminal.json"))
 receipt=json.loads(rawrecord(rows,prefix+"/process/runner.json"))
 need(terminal==receipt==outer["terminal"],"entire actual inner receipt and outer join "+prefix)
 need(req==dict(argv=terminal["argv"],cwd=str(root),timeout_seconds=1200) and terminal["timeout_seconds"]==1200,"original argv/cwd and1200 budget "+prefix)
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and not any(terminal.get(k) for k in BAD),"actual phase exit0 and no incomplete cleanup "+prefix)
 for channel in ("stdout","stderr"):
  need(pin(rawrecord(rows,prefix+"/process/runner."+channel))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"entire original phase stream "+prefix+"/"+channel)
 need(not rawrecord(rows,prefix+"/process/runner.stderr"),"empty actual original stderr "+prefix)
FENCE=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28d1dfecc-774e-7a72/launch.json")
FENCE_PIN=dict(bytes=820,sha256="536d166c0b170c85efb5c5bc9ea31c30a9e88c805acf9caf19f70e1d468f6867")
fence_raw,fence_identity=read(FENCE,FENCE_PIN)
need(not Path("/tmp/HeptaTorch-core3708-complete-source-preflight-readback-H-v1").exists(),"original read-only UNKNOWN output remains absent")
os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False)
report=dict(schema="heptatorch.core3708-complete-source-preflight-readback.v1",status="FAIL_RETAINED",source_producer_replayed=False,verifier_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,original_unknown_management={"job_id":"1a28d1dfecc-774e-7a72","request_digest":"1ae23453bb2609056ff644ab3b926ea5359617bf54e04faf87b4f9b6836c4b89","future_original_launch_fenced":True,"historical_execution_outcome":"unknown","current_process_quiescence_verified":False,"fence":FENCE_PIN,"complete_original_fence_raw":fence_raw.decode(),"fence_physical_identity":fence_identity})
try:
 source_raw,_=read(SOURCE/"source-admission.json",SOURCE_PROOF)
 source=json.loads(source_raw);need(enc(source)==source_raw,"whole original canonical source proof")
 actual,_=read(SOURCE/"aggregate.hepta",SOURCE_PIN)
 need(source["status"]=="PASS_COMPLETE_CORE3708_ADAM_F64_SOURCE_ONLY" and source["source"]==SOURCE_PIN and source["functions"]==3708 and
      len(source["all_seventeen_direct_whole_source_inverses"])==17 and all(r["complete_byte_inverse"] for r in source["all_seventeen_direct_whole_source_inverses"]),"actual full successor and17 ancestors")
 cap=source["complete_original_partition_report"]["partition_capacity"]
 need(cap["external_call_sites"]==32492 and cap["global_patch_capacity"]==32768 and cap["units"]==32 and cap["functions"]==3708,"actual original partition capacity")
 c=("complete_original_order3700_source_proof",)
 d=c+("complete_original_common3700_source_proof",)
 m=d+("complete_MSE_source_proof",)
 k="complete_original_partition_report"
 nodes=[
  ("partition/partition.json",(k,)),
  ("previous3700order-complete-admission.json",("complete_original_order3700_physical_admission",)),
  ("focused-f64-admission.json",("complete_focused_f64_proof",)),
  ("previous3700order/partition/partition.json",c+(k,)),
  ("previous3700order/previous3700-complete-admission.json",c+("complete_original_common3700_physical_admission",)),
  ("previous3700order/focused-patch-admission.json",c+("complete_focused_patch_proof",)),
  ("previous3700order/source-admission.json",c),
  ("previous3700order/previous3700/partition/partition.json",d+(k,)),
  ("previous3700order/previous3700/source-admission.json",d),
  ("previous3700order/previous3700/mse3697/partition/partition.json",m+(k,)),
  ("previous3700order/previous3700/mse3697/source-admission.json",m),
  ("source-admission.json",()),
 ]
 records=[];node_pins={}
 for relative,path in nodes:
  expected=enc(field(source,path));original,_=read(SOURCE/relative,pin(expected))
  need(original==expected,"whole original child and embedded source equal "+relative)
  records.append(record("source/"+relative,SOURCE/relative,pin(expected)));node_pins[relative]=pin(original)
 base=("materialization-input.json","request.json","terminal.json","report.json","process/runner.json","process/runner.stdout","process/runner.stderr")
 for prefix,root,names in (("source-outer",SOURCE_ROOT,base),("preflight",PREFLIGHT,base+("complete-verifier-report.json","complete-physical-admission.json"))):
  records.extend(record(prefix+"/"+n,root/n) for n in names)
 need(len(records)==28 and len({r["relative"] for r in records})==28,"all28 exact original report records")
 so_raw=rawrecord(records,"source-outer/report.json");po_raw=rawrecord(records,"preflight/report.json")
 need(pin(so_raw)==SOURCE_OUTER and pin(po_raw)==PREFLIGHT_OUTER,"two original outer reports unchanged")
 so,po=json.loads(so_raw),json.loads(po_raw)
 need(so["status"]=="PASS_COMPLETE_CORE3708_SOURCE_ONLY" and so["source"]==SOURCE_PIN and so["source_proof"]==SOURCE_PROOF and so["partition_capacity"]==cap and so["all_inputs_unchanged"],"entire source outer and full source joined")
 need(po["status"]=="PASS_COMPLETE_CORE3708_NATIVE_PREFLIGHT_ONLY" and po["source"]==SOURCE_PIN and po["source_proof"]==SOURCE_PROOF and po["complete_verifier"]==VERIFIER and po["complete_physical_admission"]==PHYSICAL and po["all_inputs_unchanged"],"entire preflight outer and source joined")
 phase(SOURCE_ROOT,"source-outer",records,so);phase(PREFLIGHT,"preflight",records,po)
 verifier_raw=rawrecord(records,"preflight/complete-verifier-report.json");physical_raw=rawrecord(records,"preflight/complete-physical-admission.json")
 need(pin(verifier_raw)==VERIFIER and pin(physical_raw)==PHYSICAL and verifier_raw==rawrecord(records,"preflight/process/runner.stdout"),"complete original verifier stream and physical report")
 verifier,physical=json.loads(verifier_raw),json.loads(physical_raw)
 need(verifier["status"]=="PASS_COMPLETE_CORE3708_ADAM_F64_BUILD_SOURCE_ONLY" and verifier["source_files"]==15 and verifier["focused_F64_source_files"]==68 and verifier["total_build_inverses"]==18 and len(verifier["source_proof_corruption_controls"])==12 and len(verifier["closed_directory_and_mode_controls"])==2 and verifier["all_inputs_unchanged"] and verifier["all_source_modes_preserved"],"entire18inverse/12source/2mode verifier")
 need(enc(physical)==physical_raw and physical==verifier["complete_physical_source_admission"] and physical["source_proof"]==SOURCE_PROOF and
      physical["source"]==SOURCE_PIN and physical["status"]=="PASS_COMPLETE_PHYSICAL3708_ADAM_F64_AND_ORIGINAL_ORDER_CHAIN" and
      physical["complete_original_order3700_admission"]==source["complete_original_order3700_physical_admission"] and
      physical["complete_focused_f64_admission"]==source["complete_focused_f64_proof"],"complete physical and both nested raw source joins")
 need(physical["source_population_counts"]==dict(own=5,prior_native=15,focused_f64=68) and physical["all_full_inputs_reread"] and physical["all_package_directories_closed"] and physical["all_frozen_source_modes_0644"] and not physical["numerical_qualification_transferred"],"full original physical custody predicates")
 for path,want in physical["physical_inputs"].items():
  _,meta=read(path,dict(bytes=want["bytes"],sha256=want["sha256"]))
  need(meta["mode"]==want["mode"],"entire original physical source mode "+path)
 for path,want in list(CAPTURED.items()):check_identity(path,want)
 packed=archive("complete-originals",records,dict(source=SOURCE_PIN,source_proof=SOURCE_PROOF,physical=PHYSICAL,verifier=VERIFIER,source_child_reports=node_pins,physical_input_count=len(physical["physical_inputs"]),original_all17_ancestors=True,actual18_build_inverses=True,actual12_source_controls=True,actual2_mode_controls=True))
 report.update(status="PASS_COMPLETE28_SOURCE_AND_PREFLIGHT_ORIGINALS",archive=packed,source=SOURCE_PIN,source_proof=SOURCE_PROOF,physical=PHYSICAL,verifier=VERIFIER,complete_original_records=len(records),whole_child_reports=len(nodes),physical_input_count=len(physical["physical_inputs"]),current_captured_inputs=len(CAPTURED),all_original_bytes_modes_and_physical_identities_unchanged=True,source_only_transport=True)
except BaseException:report["error"]=traceback.format_exc()
save(OUT/"report.json",enc(report));print(json.dumps(report),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE28_SOURCE_AND_PREFLIGHT_ORIGINALS"))
