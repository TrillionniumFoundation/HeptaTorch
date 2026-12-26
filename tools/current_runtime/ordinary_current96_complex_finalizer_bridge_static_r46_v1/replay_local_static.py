#!/usr/bin/env python3
"""Offline current96 finalizer bridge and complete existing execution records."""
import argparse,ast,base64,hashlib,json,lzma,pathlib,struct,sys,types,zlib
ROOT=pathlib.Path(__file__).resolve().parent
def require(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def raw(rel):
 p=ROOT/rel;s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular member");return p.read_bytes()
def js(rel):return json.loads(raw(rel))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(ROOT/rel);sys.modules[name]=m
 exec(compile(raw(rel),str(ROOT/rel),"exec"),m.__dict__);return m
BUNDLES={}
def artifact(group,rel):
 e=INDEX[group][rel]
 require(e["encoding"]=="zlib+base64-parts" and e["parts"],"explicit physical part encoding")
 key=e["published"]["sha256"]
 if key not in BUNDLES:
  chunks=[raw(n) for n in e["parts"]];require(all(0<len(b)<=48000 for b in chunks),"bounded physical text parts")
  packed=b"".join(chunks);compressed=base64.b64decode(packed,validate=True)
  d=zlib.decompressobj();v=d.decompress(compressed)+d.flush()
  require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(v)==e["published"],"entire original logical artifact")
  BUNDLES[key]=v
 require(pin(BUNDLES[key])==e["published"],"content-addressed byte identity")
 return BUNDLES[key]
def obj(group,rel):return json.loads(artifact(group,rel))
def frames(b,magic):
 at=0;out=[]
 while at<len(b):
  require(b[at:at+8]==magic and at+16<=len(b),"complete frame")
  n=struct.unpack_from("<Q",b,at+8)[0];require(32<=n<=1048576 and at+16+n<=len(b),"bounded frame")
  out.append(b[at+16:at+16+n]);at+=16+n
 require(at==len(b),"whole stream");return out
def inverse(d):
 before=d["whole_before"].encode();after=d["whole_after"].encode();cur=before
 for e in reversed(d["exact_edits"]):
  a=e["before_offset"];v=e["whole_before"].encode();require(cur[a:a+len(v)]==v,"forward span");cur=cur[:a]+e["whole_after"].encode()+cur[a+len(v):]
 require(cur==after,"whole forward")
 for e in reversed(d["exact_edits"]):
  a=e["after_offset"];v=e["whole_after"].encode();require(cur[a:a+len(v)]==v,"inverse span");cur=cur[:a]+e["whole_before"].encode()+cur[a+len(v):]
 require(cur==before,"whole inverse")
def original_dump(node):
 # Python 3.13+ can omit empty optional lists by default; use the original
 # Python 3.12 ast.dump spelling without changing any node or body field.
 kwargs={"show_empty":True} if "show_empty" in (ast.dump.__kwdefaults__ or {}) else {}
 return ast.dump(node,include_attributes=False,**kwargs)

def main():
 global INDEX
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);args=ap.parse_args();out=pathlib.Path(args.output).resolve()
 require(not out.exists() and out!=ROOT and ROOT not in out.parents,"fresh output outside package")
 lock=js("LOCK.json");files=lock["files"]
 require({str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}==set(files)|{"LOCK.json","MANIFEST.json"},"all public files")
 for rel,e in files.items():require(pin(raw(rel))=={k:e[k]for k in ("bytes","sha256")} and git(raw(rel))==e["git_blob_sha1"],"exact public member "+rel)
 require(js("MANIFEST.json")["files"]==dict(files,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"manifest")
 def audit(event,a):
  if event=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("offline replay: no Torch")
  if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay: no child or network")
 sys.addaudithook(audit);INDEX=js("ARTIFACTS.json");byte_index=js("PUBLIC_BYTE_INDEX.json")
 for group,rows in INDEX.items():
  for rel in rows:artifact(group,rel)
 def original_artifact(group,rel,identity):
  require(INDEX[group][rel]["original"]=={k:identity[k]for k in ("bytes","sha256")},"original artifact identity "+group+"/"+rel)
  return artifact(group,rel)
 def find_record(identity):
  rows=[(g,n)for g,entries in INDEX.items()for n,e in entries.items()if e["original"]=={k:identity[k]for k in ("bytes","sha256")}]
  require(rows,"complete referenced actual record");values=[artifact(g,n)for g,n in rows]
  require(all(b==values[0]for b in values),"same exact referenced record");return values[0]
 for d in js("static/PACKAGING_TEMPLATE_COMPLETE_DERIVATION.json")["repairs"]:inverse(d)
 oldindex=js("static/ORIGINAL_PACKAGING_V1_ARTIFACTS.json")
 for group,entries in oldindex.items():
  require(set(INDEX[group])==set(entries),"every original logical artifact retained")
  for rel,e in entries.items():require(INDEX[group][rel]["original"]==e["original"],"logical byte identity retained across physical split")
 T=load("bridge_T","code/TRANSFORM.py");V=load("bridge_V","code/INDEPENDENT_VERIFIER.py")
 iv=js("static/COMPLETE14_FORWARD_INVERSE.json");b=raw("client/before/heptatorch/_tensor.py");a=raw("client/after/heptatorch/_tensor.py")
 require(T.transform(b)==a and T.inverse(a)==b,"full product forward and inverse");facts=V.verify(b,a)
 require(iv["whole_before"].encode()==b and iv["whole_after"].encode()==a and len(iv["before"])==len(iv["after"])==14,"complete14 original bodies")
 for n in iv["before"]:
  bv=raw("client/before/"+n);av=raw("client/after/"+n)
  require(pin(bv)=={k:iv["before"][n][k]for k in ("bytes","sha256")} and pin(av)=={k:iv["after"][n][k]for k in ("bytes","sha256")},"all fourteen")
  require(n=="heptatorch/_tensor.py" or bv==av,"thirteen unchanged")
 two=raw("client/fault-before-item/heptatorch/_tensor.py");fd=js("static/FAULT_TWO_EDITS_TO_FINAL_THREE.json")
 require(two==fd["whole_before"].encode() and a==fd["whole_after"].encode(),"fault exact whole intermediate")
 e=fd["edits"][0];require(two.count(e["old"].encode())==1 and two.replace(e["old"].encode(),e["new"].encode(),1)==a,"only published item fix after fault run")
 negatives=[]
 for name,old,new in (("dtype_filter_removed",b"if dtype is not float32:",b"if False:"),
                       ("wrong_physical_query",b"typed = self.native.command(96, tensor._handle, 6)",b"typed = self.native.command(96, tensor._handle, 7)"),
                       ("public_cleanup_removed",b"self._release_owned_public_reference(handle, rankn=rankn)",b"None"),
                       ("wrong_item_error",b'raise RuntimeError(f"a Tensor with {count} elements cannot be converted to Scalar")',b'raise ValueError("wrong")')):
  require(a.count(old)==1,"one independent negative")
  try:V.verify(b,a.replace(old,new,1))
  except (ValueError,AssertionError,SyntaxError):negatives.append(name)
  else:raise ValueError("negative accepted: "+name)
 H=js("static/ROOT_BEHAVIOR_HANDOFF.json")
 authority_results={}
 for label,spec in js("ACTUAL_AUTHORITIES.json").items():
  group="authority/"+label;req=obj(group,"request.json");ex=obj(group,"exit.json");w=obj(group,"exit.witness.json")
  require(req["job_id"]==ex["job_id"]==w["job_id"] and req["launch_nonce"]==ex["launch_nonce"]==w["launch_nonce"],"exact job and nonce")
  require(ex["exit_code"]==spec["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["timed_out"] and not ex["cancelled"],"actual complete outcome")
  require(w["exit_sha256"]==INDEX[group]["exit.json"]["original"]["sha256"],"unmodified raw exit witness pin")
  for stream in ("stdout","stderr"):
   data=artifact(group,stream+".log")
   require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==len(data) and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream]is None,"full durable actual stream")
  require(spec["stdin_present"]==("stdin.bin" in INDEX[group])==(req.get("stdin_path")is not None),"actual absent stdin remains absent")
  if label.startswith("packaging-"):
   require(ex["exit_code"]==1 and not artifact(group,"stdout.log") and spec["failure_signature"].encode() in artifact(group,"stderr.log"),"original packaging failure preserved")
   authority_results[label]=dict(exit_code=1,stdout=0,stderr=len(artifact(group,"stderr.log")),actual_files=len(INDEX[group]));continue
  stdout=artifact(group,"stdout.log").decode();lines=stdout.rstrip().splitlines();require(lines,"actual stdout")
  tail=json.loads(lines[-1]);R=obj(label,"REPORT.json")
  require(tail["status"]==R["status"],"actual stdout status matches report")
  if "report"in tail:original_artifact(label,"REPORT.json",tail["report"])
  elif "report_path"in tail:require(tail["report_path"].endswith("/REPORT.json"),"original report output path")
  source_auth=(H["actual_factory"]if label=="factory"else H["reference"]if label=="reference"else H["fault"]["authority"]if label=="fault"else H["f32_regressions"]["cases"][label[4:]]["authority"]if label.startswith("f32-")else None)
  if source_auth:
   require(source_auth["status"]["job_id"]==ex["job_id"] and source_auth["status"]["launch_nonce"]==ex["launch_nonce"] and source_auth["status"]["exit_code"]==ex["exit_code"],"original status authority")
   for stream in ("stdout","stderr"):require("".join(p[stream]["text"]for p in source_auth["pages"]).encode()==artifact(group,stream+".log"),"all read pages")
   for name,p in source_auth["runtime_files"].items():original_artifact(group,name,p)
  authority_results[label]=dict(exit_code=ex["exit_code"],stdout=len(artifact(group,"stdout.log")),stderr=len(artifact(group,"stderr.log")),actual_files=len(INDEX[group]))
 resources=js("RESOURCE_CONTRACT.json")
 for label,rec in resources.items():
  req=obj("authority/"+label,"request.json")
  require(all(req.get(k)==v for k,v in rec.items()),"original complete resources")
 # The existing response and Owner parsers are used without starting a process.
 native=load("bridge_original_native","client/after/heptatorch/_native.py")
 common=load("ITEM_COMMON","controls/factory-inputs/common.py")
 sys.path.insert(0,str(ROOT/"controls/factory-inputs"))
 owner=load("bridge_original_owner","controls/factory-inputs/owner_observer.py")
 def outcome(body):
  try:return ("RETURN",native._parse_response(body))
  except native.NativeError as error:return ("NATIVE_ERROR",error.status)
 wire_results={};owner_bytes={}
 for group in ("factory","fault","f32-mean8","f32-next_functions","f32-variable_traverse"):
  entries=INDEX[group];traces=[]
  for rel in entries:
   if not rel.endswith("/requests.frames.bin"):continue
   prefix=rel[:-len("requests.frames.bin")]
   reqraw=artifact(group,rel);resraw=artifact(group,prefix+"responses.frames.bin")
   rf,sf=frames(reqraw,b"HTOWNR01"),frames(resraw,b"HTOWNS01");require(len(rf)==len(sf),"complete paired framing")
   term=obj(group,prefix+"transport.json")
   require(term["exit_code"]==0 and term["clean_eof"] and term["process_stopped"] and not term["cleanup_errors"] and term["stderr"]["bytes"]==term["stdout_after_responses"]["bytes"]==0,"all original native and replay terminals")
   for name,value in (("requests.frames.bin",reqraw),("responses.frames.bin",resraw)):require(term[name]==pin(value),"entire transport hashes")
   require(term["binary_before"]==term["binary_after"]==lock["native"],"same original image")
   for x,y in zip(rf,sf):
    commands=common.commands(x);o=outcome(y)
    if o[0]=="RETURN":require(len(commands)==len(o[1]) and all(c[0]==z.opcode for c,z in zip(commands,o[1])),"every actual response opcode")
    else:require(isinstance(o[1],int) and o[1]!=0,"exact native refusal")
   traces.append((prefix,reqraw,resraw,len(rf)))
  require(traces and len(traces)%2==0,"original and fresh replay pairs")
  for prefix,qr,rs,n in traces:
   if "replay" in pathlib.PurePosixPath(prefix).parts:continue
   candidates=[x for x in traces if "replay" in pathlib.PurePosixPath(x[0]).parts and x[1]==qr and x[2]==rs]
   require(len(candidates)==1,"full byte-for-byte fresh replay")
  owners=[]
  for rel in entries:
   if not rel.endswith("/owners/index.json"):continue
   prefix=rel[:-len("index.json")];index=obj(group,rel);rawmap={}
   for row in index:
    comp=artifact(group,prefix+row["raw"]);d=lzma.LZMADecompressor();data=d.decompress(comp,max_length=row["length"]+1)
    require(d.eof and not d.unused_data and len(data)==row["length"] and hashlib.sha256(data).hexdigest()==row["sha256"],"entire raw Owner bytes")
    mem=owner.Memory(data);census=obj(group,prefix+row["census"]["path"])
    require(INDEX[group][prefix+row["census"]["path"]]["original"]=={k:row["census"][k]for k in ("bytes","sha256")},"actual census pin")
    tables={str(k):{str(t):list(v)for t,v in owner.live_rows(mem,k).items()}for k in range(1,9)}
    nodes={str(i):list(owner.indexed_node(mem,i))for i in range(1,mem.q(8))if owner.indexed_node(mem,i)[38]}
    require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all eight tables and all84 descriptor words")
    rawmap[row["raw"]]=data
   require(index,"real owner reads")
   summaries=[obj(group,n)for n in entries if n.endswith("/full-owner-replay.json")]
   replay=[x for x in summaries if x.get("status")=="PASS" and x.get("reads")==len(index) and [z["sha256"]for z in x["records"]]==[z["sha256"]for z in index]]
   require(replay,"every raw Owner reread")
   for rr,row in zip(replay[0]["records"],index):require(rr["equal"] and rr["bytes"]==row["length"] and rr["frame"]==row["frame"],"whole Owner replay identity")
   initial=owner.Memory(rawmap[index[0]["raw"]]);roots=owner.live_rows(initial,1);require(len(roots)==1,"one actual root")
   token,row=next(iter(roots.items()));node=initial.node(token);owner.descriptor_only_contract(rawmap[index[-1]["raw"]],row[6],node[27],node[28])
   owners.append(dict(reads=len(index),root=token));owner_bytes[(group,prefix)]=rawmap
  require(owners,"complete original Owner groups")
  wire_results[group]=dict(original_frames=sum(x[3]for x in traces if "replay"not in pathlib.PurePosixPath(x[0]).parts),fresh_replay_pairs=len(traces)//2,owner_reads=sum(x["reads"]for x in owners),eight_tables_and_all84_checked=True)
 factory=obj("factory","REPORT.json");fault=obj("fault","REPORT.json");reference=obj("reference","REPORT.json");baseline=obj("baseline","REPORT.json");comparison=obj("comparison","REPORT.json")
 require(factory["status"]=="COMPLETE_ACTUAL_DIAGNOSIS" and baseline["status"]=="FAIL_DIAGNOSTIC_EXECUTION","actual baseline failure retained")
 require(factory["frames"]==wire_results["factory"]["original_frames"]==114 and fault["frames"]==wire_results["fault"]["original_frames"]==92,"exact wire populations")
 checks=reference["eleven_checks"];require(len(checks)==11 and all(v is True for v in checks.values()) and reference["provenance"]["status"]=="PASS","all eleven actual predicates")
 def semantic(row):return {k:v for k,v in row.items()if k not in ("before","after","frame_start","frame_end")}
 require(comparison["removed_native_audit_fields"]==["before","after","frame_start","frame_end"],"original comparison projection only")
 require(len(factory["events"])==len(reference["events"])==len(baseline["events"])==len(comparison["rows"])==12,"complete 12 cases")
 matched=blocked=0
 for cand,ref,old,row in zip(factory["events"],reference["events"],baseline["events"],comparison["rows"]):
  c,r,o=semantic(cand),semantic(ref),semantic(old)
  require(row["candidate"]==c and row["reference"]==r and row["baseline"]==o,"all original observation fields")
  require(old["constructor_status"]=="EXCEPTION" and old["exception"]["native_status"]==7,"original F32-only probe refusal")
  difference=sorted(k for k in set(c)|set(r)if c.get(k)!=r.get(k))
  require(row["different_fields"]==difference and row["matched"]==(c==r),"exact existing comparer")
  if cand["mode"]=="requires_method":
   require(cand["constructor_status"]=="EXCEPTION" and cand["exception"]["native_status"]==7,"four original90 blockers retained");blocked+=1
  else:require(c==r and cand["constructor_status"]=="RETURN","whole factory metadata, bytes and item result match");matched+=1
 require(matched==comparison["matched_factory_contracts"]==8 and blocked==comparison["remaining_requires_grad_method_failures"]==4 and not comparison["all17_closed"],"finite eight/four boundary")
 require(fault["status"]=="PASS_ACTUAL_FINALIZER_REFUSAL_CLEANUP" and len(fault["events"])==8,"actual two failures plus six controls")
 fmap=owner_bytes[("fault","native/owners/")]
 for row in fault["events"][:2]:
  require(row["exception"]["native_status"]==7 and row["all8_live_tables_equal"] and row["root84_equal"],"real failure cleanup")
  before=owner.Memory(fmap[row["before"]["raw"]]);after=owner.Memory(fmap[row["after"]["raw"]])
  require(all(owner.live_rows(before,k)==owner.live_rows(after,k)for k in range(1,9)),"all eight unchanged after refusal")
  require(all(before.node(t)==after.node(t)for t in owner.live_rows(before,1)),"all root84 unchanged")
 require([e["control_dtype"]for e in fault["events"][2:]]==["float32","float64","bool","int64","complex64","complex128"],"six actual dtype controls")
 # All three original driver, native, reference and comparison receipts stay separate.
 regressions={}
 for name,c in H["f32_regressions"]["cases"].items():
  group="f32-"+name;R=obj(group,"REPORT.json");original_artifact(group,"REPORT.json",c["report"])
  require(R==c["report_body"] and R["client_root"]==H["product_directory"]+"/client-after" and not R["compiler_source_or_cold_admission_executed"],"actual client-only original suite")
  stage_results={}
  for stage,spec in R["stages"].items():
   pr=spec["process"];require(pr["started"] and pr["exit_code"]==0 and pr["stdout_EOF"] and pr["stderr_EOF"] and pr["stderr_bytes"]==0 and not pr["cleanup_errors"] and not pr["running_descendants_after_cleanup"],"every actual child terminal")
   body=json.loads(find_record(spec["report"]));stage_results[stage]=body
  native_report=stage_results["native"];require(native_report["native_imported_oracle_modules"]==[] and not native_report["Torch_executed"],"real native without oracle import")
  suite="original-tests/"+name;pf=js(suite+"/PACKAGE_FILES.json")
  for member,e in pf["files"].items():require(byte_index[suite+"/"+member]["original"]=={k:e[k]for k in ("bytes","sha256")},"whole original suite identity")
  if name=="mean8":
   require(R["native_calls"]==R["comparison_calls"]==8 and R["passed_methods"]==R["expected_methods"]==2 and R["numerical_success"],"both original mean methods and eight calls")
   require(native_report["total_calls"]==8 and native_report["operation_errors"]==0,"all actual native calls")
  else:
   method="test_next_functions"if name=="next_functions"else"test_variable_traverse"
   whole=raw(suite+"/original/test_autograd.py");tree=ast.parse(whole)
   cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="TestAutograd")
   fn=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name==method)
   require(original_dump(fn)==native_report["selection"]["whole_method_AST"],"complete original method AST unchanged")
   require(native_report["selection"]["method_and_decorators_exactly_original"] and native_report["selection"]["no_original_statement_or_parameter_changed"],"original full method")
   if name=="next_functions":
    require(R["original_assertions_completed"]==R["original_assertions_required"]==9 and R["general_graph_structure_success"] and not R["mean_graph_qualified"] and not R["lifetime_or_saved_metadata_qualified"],"original9 Add assertions only")
   else:require(R["original_methods_completed"]==1 and R["original_randn_calls"]==2 and R["original_view_calls"]==2 and R["original_GC_calls"]==1 and R["original_backward_calls"]==1 and R["original_variable_traversal_GC_success"] and not R["all_Node_lifetime_contracts_qualified"],"whole original generic GC method only")
  regressions[name]=dict(status=R["status"],native_report_status=native_report["status"],wire=wire_results[group])
 apply=load("bridge_apply","APPLY_CLIENT_BRIDGE.py");before={n:raw("client/before/"+n)for n in iv["before"]}
 after,app=apply.apply_client14(before,ROOT);require(after=={n:raw("client/after/"+n)for n in iv["after"]},"exact14 portable apply")
 deriver=load("bridge_entry_deriver","integration/ENTRY_PREPARATION.py");entry,entry_proof=deriver.derive(ROOT)
 for d in entry_proof["files"]:inverse(d)
 out.mkdir(parents=True)
 for rel,data in after.items():
  p=out/"client14"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 for rel,data in entry.items():
  p=out/"current96-entry-candidate"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 (out/"CURRENT96_ENTRY_WHOLE_FORWARD_INVERSE.json").write_bytes(enc(entry_proof))
 (out/"CLIENT_APPLICATION.json").write_bytes(enc(app))
 result=dict(status="PASS_CURRENT96_FINALIZER_BRIDGE_PORTABLE_STATIC_AND_RECORDED_EVIDENCE",product=facts,negative_controls=negatives,client_files=14,changed_clients=1,
  factory_matches=matched,command90_blockers=blocked,fault_errors=2,normal_dtype_controls=6,wire_and_owner=wire_results,original_f32_regressions=regressions,
  actual_original_authorities=authority_results,entry_candidate=pin(enc(entry_proof)),entry_actual_assembly_run=False,
  original14_limits=json.loads(entry["FINAL96.json"])["original14_limits"],native_SHA256=lock["native"]["sha256"],
  this_CLI_native_executed=False,this_CLI_Torch_executed=False,this_CLI_compiler_executed=False,this_CLI_SOURCE_or_cold_executed=False,full_pytorch_rewrite_complete=False)
 (out/"REPORT.json").write_bytes(enc(result))
 print(json.dumps({k:result[k]for k in ("status","factory_matches","command90_blockers","fault_errors","normal_dtype_controls","client_files","entry_actual_assembly_run","full_pytorch_rewrite_complete")},sort_keys=True),flush=True)
if __name__=="__main__":main()
