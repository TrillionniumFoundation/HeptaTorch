"""Strict offline verification of six preserved C32 case792 model attempts.
No model, compiler, native executable, or historical source path is executed.
"""
import argparse,ast,base64,hashlib,json,os,re,resource,signal,stat,sys,time,zlib
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(60)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
START=time.monotonic()
def need(ok,label):
 if not ok:raise AssertionError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def same(p):return{k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key "+k);d[k]=v
 return d
def js(b):return json.loads(b,object_pairs_hook=unique)
def safe(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and".."not in p.parts and"\\"not in name,"normalized package member")
 q=root
 for part in p.parts:q=q/part;need(not q.is_symlink(),"no package symlink")
 return q
def read(p,expected=None):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable whole read")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==same(expected),"whole bytes and SHA256 "+str(p))
 return b
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--output",type=Path)
a=p.parse_args();root=a.root.resolve(strict=True)
lock=js(read(safe(root,"PACKAGE_LOCK.json")));manifest_raw=read(safe(root,"PACKAGE_MANIFEST.json"),lock["manifest"]);manifest=js(manifest_raw)
blobs={};jsons={}
for name,entry in manifest["files"].items():
 raw=read(safe(root,name),entry);need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==entry["git_sha"],"whole Git identity "+name)
 blobs[name]=raw
 if name.endswith(".py"):ast.parse(raw,filename=name)
 if name.endswith(".json"):jsons[name]=js(raw)
need(len(blobs)>=217 and"VERIFY.py"in blobs,"complete payload and reader")
need(read(Path(__file__).resolve())==blobs["VERIFY.py"],"executed exact default reader")
checked_inverse=set();inverse_count=0;whole_texts=0
def visit(x,label):
 global inverse_count,whole_texts
 if isinstance(x,list):
  for i,y in enumerate(x):visit(y,label+"/"+str(i))
 elif isinstance(x,dict):
  if isinstance(x.get("whole_utf8"),str)and"sha256"in x and"bytes"in x:
   need(pin(x["whole_utf8"].encode())==same(x),"whole embedded UTF8 "+label);whole_texts+=1
  before=x.get("whole_before_utf8");after=x.get("whole_after_utf8")
  if before is None and isinstance(x.get("before"),dict)and isinstance(x.get("after"),dict):
   before=x["before"].get("whole_utf8");after=x["after"].get("whole_utf8")
  if isinstance(before,str)and isinstance(after,str)and isinstance(x.get("before"),dict)and isinstance(x.get("after"),dict):
   need(pin(before.encode())==same(x["before"])and pin(after.encode())==same(x["after"]),"complete inverse endpoint "+label)
   edits=x.get("exact_edits",x.get("edits"))
   if isinstance(edits,list):
    z=before
    for e in edits:
     old=e.get("before_utf8",e.get("before"));new=e.get("after_utf8",e.get("after"))
     need(isinstance(old,str)and isinstance(new,str)and e.get("count",1)==1 and z.count(old)==1,"unique forward span "+label);z=z.replace(old,new,1)
    need(z==after,"whole forward "+label)
    for e in reversed(edits):
     old=e.get("before_utf8",e.get("before"));new=e.get("after_utf8",e.get("after"))
     need(z.count(new)==1,"unique reverse span "+label);z=z.replace(new,old,1)
    need(z==before,"whole reverse "+label);inverse_count+=1
   elif"changed_keys"in x:
    l=js(before);r=js(after);keys={k for k in set(l)|set(r)if l.get(k)!=r.get(k)}
    need(keys==set(x["changed_keys"]),"exact request changed keys "+label);inverse_count+=1
  for k,y in x.items():
   if isinstance(y,(dict,list)):visit(y,label+"/"+k)
for name,x in jsons.items():
 if"INVERSE"in name or"SPEC"in name or"PRODUCT_MODEL_INPUTS"in name:visit(x,name)
I=jsons["parent/ORIGINAL_STATIC_SOURCE_INDEX.json"];physical=jsons["parent/PHYSICAL_INPUTS.json"]
need(set(physical)=={"source82","client14","canonical_client14"},"original physical three groups")
for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
 need(len(I[g])==count and set(I[g])==set(physical[g]),"complete original population "+g)
 for n,q in physical[g].items():need(same(q)==same(I[g][n]),"unchanged relocated input "+g+"/"+n)
execution_rows=[]
for v in range(1,7):
 C="controls-v"+str(v)+"/";Q=jsons[C+"INPUTS.json"];M=jsons[C+"CONTROL_MANIFEST.json"]
 for n,q in M["files"].items():need(pin(blobs[C+n])==same(q),"original control "+C+n)
 need(Q["budget"]==dict(timeout_seconds=180,cpu_seconds=180,address_space_limit_bytes=2147483648,cgroup_limit_claimed=False),"original model budget")
 budget=jsons["actual-model-v"+str(v)+"/OBSERVED_BUDGET.json"]
 need(budget["cpu_limit"]==[180,180]and budget["address_space_limit"]==[2147483648,2147483648]and budget["wall_alarm_seconds"]==180 and budget["cgroup_limit_claimed"]is False,"actual observed POSIX limits")
 for phase in("prepare","actual"):
  P="records-v"+str(v)+"/"+phase+"/";request=jsons[P+"REQUEST.json"];start=jsons[P+"START.json"];status=jsons[P+"STATUS.json"];streams=jsons[P+"STREAMS.json"]
  need(start["reused"]is False and start["job"]["host"]=="ai395","unique original operator identity")
  need(start["job"]["id"]==status["job_id"]==streams["job_id"],"same original job")
  need(start["job"]["args"]==request["args"]and start["job"]["idempotency_key"]==request["idempotency_key"],"exact operator request")
  expected=0 if phase=="prepare"or v==6 else 1
  need(status["exit_code"]==expected and status["timed_out"]is False and status["output_complete"]is True,"preserved original terminal "+P)
  for stream in("stdout","stderr"):
   s=streams[stream];b=bytes.fromhex(s["bytes_hex"])
   need(s["offset"]==0 and s["eof"]is True and s["next_offset"]==s["size"]==len(b),"complete original stream "+P+stream)
   need(b==s["text"].encode()==blobs[P+stream+".txt"],"exact original stream bytes")
  execution_rows.append(dict(version=v,phase=phase,job=status["job_id"],exit_code=status["exit_code"],stdout_bytes=streams["stdout"]["size"],stderr_bytes=streams["stderr"]["size"]))
streams_index=jsons["proofs/INDEX.json"];need([x["version"]for x in streams_index["streams"]]==[1,2,3,4,5,6],"all six original streams")
proof_rows=[];decoded_total=0;success=None
for s in streams_index["streams"]:
 parts=[]
 for q in s["parts"]:
  b=blobs[q["path"]];need(pin(b)==same(q)and b.endswith(b"\n")and b.count(b"\n")==1,"whole original transport part");parts.append(b[:-1])
 packed=base64.b64decode(b"".join(parts),validate=True);need(pin(packed)==same(s["compressed"]),"whole original compressed stream")
 d=zlib.decompressobj();raw=d.decompress(packed,s["decoded"]["bytes"]+1)
 need(not d.unconsumed_tail and d.eof and not d.unused_data,"single exact bounded zlib stream")
 need(pin(raw)==same(s["decoded"]),"whole decoded stream");decoded_total+=len(raw);x=js(raw)
 v=s["version"];R=jsons["actual-model-v"+str(v)+("/REPORT.json"if v==6 else"/FAILURE.json")]
 link=R["proof"]if v==6 else R["whole_failure"]
 need(same(link["compressed"])==same(s["compressed"])and same(link["decoded"])==same(s["decoded"]),"original report proof binding")
 if v<6:
  need(x["phase"]==R["phase"]and x["error"]==R["error"],"whole preserved failure summary")
  model=x.get("model_failure")
 else:
  need(x["all110_parent_inputs_rechecked"]is True and x["source_gate_executed"]is False and x["compiler_executed"]is False and x["native_executed"]is False,"model-only original scope")
  model=x["model"];success=x
 if model:
  for sha,o in model["whole_memory_objects"].items():
   b=bytes.fromhex(o["hex"]);need(pin(b)==dict(bytes=o["bytes"],sha256=sha),"complete original Owner memory")
  for snap in model["snapshots"]:
   o=model["whole_memory_objects"][snap["sha256"]];need(o["bytes"]==snap["bytes"],"complete snapshot binding")
 proof_rows.append(dict(version=v,compressed=same(s["compressed"]),decoded=same(s["decoded"]),model_phase=None if not model else model.get("phase"),whole_memory_objects=0 if not model else len(model["whole_memory_objects"])))
 del raw,x,model
need(success is not None,"complete V6 proof")
M=success["model"];R=jsons["actual-model-v6/REPORT.json"];case=jsons["controls-v6/CASE792.json"]
need(M["counts"]==R["counts"]==dict(original_cases=1,original_backward_steps=3,negative_owner_controls=18,positive_owner_controls=8,visited_functions=363),"full bounded original model census")
need(M["original_case_id"]==case["case"]["id"]==792 and case["case"]["source"]=="complex32"and case["case"]["target"]=="float32","original case792")
need(M["source_reference"]==pin(blobs["controls-v6/CASE792.json"]),"complete original case/reference")
for key in("source_gate_executed","compiler_executed","native_executed","warning_capture_executed","client_guards_executed","whole_owners_protocol_step_executed"):need(M[key]is False,"bounded exact qualification scope "+key)
def equal_metadata(row,reference):
 need(row["all_fields_equal"]is True and row["actual"]["value"]==row["expected"]==reference["value"]and reference["kind"]=="value","complete original metadata/raw/version equality")
equal_metadata(M["forward"]["input"],case["expected"]["forward"]["state"]["input"])
equal_metadata(M["forward"]["output"],case["expected"]["forward"]["state"]["output"])
need(len(M["backward"])==3,"three complete backward steps")
for i,row in enumerate(M["backward"]):
 equal_metadata(row["gradient"],case["expected"]["backward"][i]["after"]["root_grad"])
 need(row["ordinal"]==i+1 and row["retain_graph"]==case["case"]["backward"][i]["retain_graph"]and row["returned"]==0 and row["output_words"][0]==0 and min(row["output_words"][1:3])>0,"original full backward command")
 need(row["gradient"]["actual"]["value"]["version"]==i,"original gradient versions0/1/2")
need(len(M["strict_negative_controls"])==18 and len(M["strict_positive_controls"])==8,"complete strict Owner controls")
for positive,rows in((True,M["strict_positive_controls"]),(False,M["strict_negative_controls"])):
 for row in rows:need(row["actual"]==row["expected"]==int(positive)and row["all_bytes_unchanged"]is True,"strict Owner complete unchanged bytes")
for g in physical:
 for n,q in physical[g].items():need(success["inputs"][q["path"]]==same(q),"all110 actual read bindings")
relations={x["alias"]:x for x in success["complete_namespace_inverse"]}
need(len(relations)==4489 and len(M["complete_visited_bodies"])==363,"complete namespace and executed body populations")
pattern=re.compile(r'(\{"function"\s*:\s*")([A-Za-z_][A-Za-z_0-9]*)("\})')
for alias,x in M["complete_visited_bodies"].items():
 need(pin(x["whole_utf8"].encode())==x["pin"],"complete visited HIA")
 r=x["source"];need(r["alias"]==alias and {k:v for k,v in r.items()if k!="whole_before_utf8"}==relations[alias],"whole source namespace relation")
 original=r["whole_before_utf8"];need(pin(original.encode())==r["before"],"whole original visited HIA")
 reverse={z["context"]+"__"+z["name"]:z["name"]for z in r["calls"]}
 undo=re.sub(r"^fn "+re.escape(alias)+r"\(","fn "+r["name"]+"(",x["whole_utf8"],count=1)
 undo=pattern.sub(lambda q:q[1]+reverse[q[2]]+q[3],undo)
 need(undo==original and x["pin"]==r["after"],"complete namespace inverse")
need(M["primitive_scope"]["no_r43_prefix_shortcut"]is True and M["primitive_scope"]["no_float_arithmetic_shortcut"]is True,"exact primitive scope")
boundary=M["owner_primitive_boundary"]
need(boundary["all_original_integer_hia_body_executed"]is True and boundary["all_ordered_byte_reads_and_trap_prefixes_equal"]is True,"ordinary whole so_uget boundary")
for row in boundary["cases"]:need(row["original"]==row["projected"],"exact ordered read and trap boundary")
need(len(boundary["mutants"])==3 and all(x["detected"]and x["differences"]>0 for x in boundary["mutants"]),"all three read mutants")
def memory(snap):return bytes.fromhex(M["whole_memory_objects"][snap["sha256"]]["hex"])
def census(raw):
 def word(at):
  need(type(at)is int and 0<=at<(1<<64),"recorded logical u64 address")
  if at>=(1<<63):at=(pool_base+(at&((1<<63)-1)))&((1<<64)-1)
  need(0<=at<=len(raw)-8,"complete recorded word bounds")
  return int.from_bytes(raw[at:at+8],"little")
 slots=int.from_bytes(raw[139280:139288],"little");need(slots==64,"original slot table population")
 pool_base=139264+552*slots+144
 tables={}
 for kind in range(1,9):
  rows=[]
  for index in range(1,slots+1):
   at=139264+128+((kind-1)*slots+index-1)*64;words=[word(at+8*j)for j in range(8)]
   if words[1]==1:rows.append(dict(index=index,handle=(words[0]<<32)|(kind<<24)|index,words=words))
  tables[str(kind)]=rows
 live={};end=word(8);need(end<65536,"bounded original descriptor high-water")
 for n in range(1,end):
  pointer=word(4096+8*(n>>8))+672*(n&255);words=[word(pointer+8*j)for j in range(84)]
  if words[38]==1:live[str(n)]=words
 pages=[]
 for page in range(256):
  pointer=word(4096+8*page);handle=word(6144+8*page);need(bool(pointer)==bool(handle),"whole page pointer/Buffer pairing")
  if pointer:pages.append(dict(index=page,pointer=pointer,buffer_handle=handle))
 return dict(tables=tables,live_descriptors84=live,directory_pages=pages)
baseline=census(memory(M["original_page_baseline_snapshot"]));final=census(memory(M["final"]))
need(baseline==M["original_page_only_baseline"]and final==M["final_complete_release_census"],"independent complete eight-table/raw-memory census")
need(final==baseline and not final["live_descriptors84"]and len(final["directory_pages"])==1,"final exact independent page-only baseline")
need({k:len(v)for k,v in baseline["tables"].items()}=={"1":0,"2":1,"3":0,"4":0,"5":0,"6":1,"7":0,"8":0},"sole original page Storage/Buffer")
need(baseline["tables"]["2"][0]["words"][3:7]==[172032,172032,1,1],"exact original cached-page bytes")
need({x["name"]for x in M["release_census_mutants"]}=={"extra Buffer","extra Storage","missing page","wrong page Storage","live tensor descriptor"}and all(x["rejected"]for x in M["release_census_mutants"]),"all five recorded release mutants")
need(M["final_all_eight_live_tables"]==final["tables"]and M["final_all_live_descriptors84"]=={},"complete recorded final census")
for name in("init_state","descriptor_page"):
 source=M["complete_visited_bodies"]["runtime__"+name]["source"]["whole_before_utf8"]
 need(source.encode()==blobs["original-bodies/"+name+".hepta"],"independent original baseline function full body")
report=dict(schema="r47.complex32.case792.owner-package-verification.v1",status="PASS_ALL_ORIGINAL_FILES_SIX_STREAMS_AND_INDEPENDENT_RECORDED_OWNER_CENSUS",files=len(blobs),bytes=sum(map(len,blobs.values())),proof_streams=proof_rows,decoded_bytes=decoded_total,whole_inverse_objects=inverse_count,whole_embedded_text_pins=whole_texts,original_executions=execution_rows,original_case792_complete=True,backward_versions=[0,1,2],strict_positive_controls=8,strict_negative_controls=18,visited_full_bodies=363,complete_namespace_rows=4489,independent_final_eight_tables_equal_original_page_baseline=True,release_mutants=5,all110_original_input_pins_bound=True,source_runtime_files_embedded=False,model_reexecuted=False,source_gate_executed=False,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-START,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=60,cgroup_claimed=False))
if a.output:
 a.output.mkdir(parents=True,exist_ok=False);b=enc(report);q=a.output/"REPORT.json"
 with q.open("xb")as f:f.write(b)
 need(q.read_bytes()==b,"whole verification report readback")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(q),**pin(b)),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
else:sys.stdout.buffer.write(enc(report))
