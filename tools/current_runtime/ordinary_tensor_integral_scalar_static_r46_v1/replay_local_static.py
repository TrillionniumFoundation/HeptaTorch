#!/usr/bin/env python3
"""Offline integral-slot, complete original records, raw frames and ownership replay."""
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
 e=INDEX[group][rel];name=e["bundle"]
 if name not in BUNDLES:
  bundle=js(name);require(bundle["schema"]=="logical-evidence-bundle-r46-v1","bundle schema")
  BUNDLES[name]=bundle["files"]
 row=BUNDLES[name][rel];require({k:row[k] for k in ("original","published")}=={k:e[k] for k in ("original","published")},"artifact index")
 z=base64.b64decode(row["data"],validate=True);d=zlib.decompressobj();v=d.decompress(z)+d.flush()
 require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(v)==e["published"],"entire bundled artifact")
 return v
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args();out=pathlib.Path(a.output).resolve()
 require(not out.exists() and out!=ROOT and ROOT not in out.parents,"new output outside package")
 lock=js("LOCK.json");files=lock["files"];actual={str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()}
 require(actual==set(files)|{"LOCK.json","MANIFEST.json"},"complete physical membership")
 for rel,e in files.items():
  b=raw(rel);require(pin(b)=={k:e[k] for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"member "+rel)
 require(js("MANIFEST.json")["files"]==dict(files,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"complete manifest")
 def audit(event,args):
  if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("offline replay has no Torch")
  if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay has no child or network")
 sys.addaudithook(audit);INDEX=js("ARTIFACTS.json")
 for group,rows in INDEX.items():
  for rel in rows:artifact(group,rel)
 T=load("integral_public_T","code/TRANSFORM.py");V=load("integral_public_V","code/INDEPENDENT_VERIFIER.py")
 s=js("static/STATIC_REPORT.json");iv=js("static/COMPLETE14_CLIENT_FORWARD_INVERSE.json")
 for d in js("static/PACKAGING_TEMPLATE_COMPLETE_DERIVATION.json")["repairs"]:inverse(d)
 require(len(iv["before"])==len(iv["after"])==14 and len(iv["whole_changed"])==1 and len(iv["unchanged"])==13,"complete14")
 changed=[]
 for rel in iv["before"]:
  b=raw("client/before/"+rel);v=raw("client/after/"+rel)
  require(pin(b)=={k:iv["before"][rel][k] for k in ("bytes","sha256")} and pin(v)=={k:iv["after"][rel][k] for k in ("bytes","sha256")},"client pin")
  if b!=v:
   changed.append(rel);e=iv["whole_changed"][rel]
   require(b==e["whole_before"].encode() and v==e["whole_after"].encode(),"whole client inverse")
   require(T.transform(b)==v and T.inverse(v)==b and V.verify(b,v)==s["facts"],"exact independent transform and inverse")
  else:require(rel in iv["unchanged"],"unchanged13")
 require(changed==["heptatorch/_tensor.py"] and s["HIA_unchanged"] and s["source82_unchanged"],"one integral slot")
 require(raw("canonical/main-before.py")==raw("client/before/heptatorch/_tensor.py"),"same canonical original")
 b=raw("client/before/heptatorch/_tensor.py");v=raw("client/after/heptatorch/_tensor.py");neg=[]
 for name,bad in (
  ("wrong_numel_exception",v.replace(b'raise ValueError("only one element',b'raise RuntimeError("only one element',1)),
  ("ignore_imaginary_component",v.replace(b'value.imag != 0 or ',b'',1)),
  ("wrong_complex_upper_boundary",v.replace(b'value.real < (1 << 63)',b'value.real <= (1 << 63)',1)),
  ("change_existing_item",v.replace(b'a Tensor with {count} elements cannot be converted to Scalar',b'wrong previous item error',1))):
  try:V.verify(b,bad)
  except (AssertionError,ValueError):neg.append(dict(name=name,rejected=True))
  else:raise ValueError("independent negative accepted")
 require(neg==s["negative_controls"],"all four verifier negatives")
 common=load("ITEM_COMMON","code/ITEM_COMMON.py");IC=load("integral_public_common","code/INT_COMMON.py")
 native=load("integral_public_decode","client/before/heptatorch/_native.py");owner=load("integral_public_owner","code/owner/owner_observer.py")
 contract=IC.scalar_contracts(raw("upstream/python_variable_methods.cpp"),raw("upstream/python_numbers.h"),raw("upstream/TypeCast.h"),raw("upstream/overflows.h"))
 # Exact two recorded serialization formats. Preparation used compact empty-list
 # omission; the actual Python3.12 worker included every empty list. Whole source
 # method bytes are unchanged and both recorded AST hashes must be reproduced.
 # Rules: CPython Lib/ast.py 3.12.16 (6d9785cc...) and 3.14.2 (2f11683e...).
 original_ast_dump=ast.dump
 def closed_dump(node,*,include_attributes=False,show_empty=True):
  require(include_attributes is False,"recorded AST excludes positions")
  def fmt(value):
   if isinstance(value,ast.AST):
    args=[]
    for name in value._fields:
     try:v=getattr(value,name)
     except AttributeError:continue
     if v is None and getattr(type(value),name,...) is None:continue
     if isinstance(v,list) and not v and not show_empty:
      require(not isinstance(value,ast.Constant),"no arbitrary Constant list field")
      continue
     args.append(name+"="+fmt(v))
    return type(value).__name__+"("+", ".join(args)+")"
   if isinstance(value,list):return "["+", ".join(map(fmt,value))+"]"
   return repr(value)
  return fmt(node)
 try:
  ast.dump=lambda node,**kw:closed_dump(node,show_empty=False,**kw)
  static_boundary=IC.original_test_boundary(raw("upstream/test_tensor_creation_ops.py"),raw("upstream/test_nb_int.py"))
  ast.dump=lambda node,**kw:closed_dump(node,show_empty=True,**kw)
  boundary=IC.original_test_boundary(raw("upstream/test_tensor_creation_ops.py"),raw("upstream/test_nb_int.py"))
 finally:ast.dump=original_ast_dump
 require(contract==s["contract"] and static_boundary==s["original_tests"],"exact preparation-format AST and complete original source bytes")
 population=IC.cases();require(population==js("static/FINITE_CONTRACT_CASES.json") and len(population)==s["case_count"]==96,"complete finite cases")
 byname={r["name"]:r for r in population};forms=[(r["name"],style) for dtype in IC.DTYPES for r in population if r["dtype"]==dtype for style in IC.STYLES]
 ref=obj("reference","REPORT.json");base=obj("baseline","REPORT.json");fixed=obj("candidate","REPORT.json")
 require(ref["status"]=="PASS_INTEGRAL_SCALAR_REFERENCE" and base["status"]=="FAIL_INTEGRAL_SCALAR_FINITE_NATIVE" and fixed["status"]=="PASS_INTEGRAL_SCALAR_FINITE_NATIVE","actual statuses")
 require(base["failed_contracts"]==288 and fixed["failed_contracts"]==ref["failed_contracts"]==0,"all original baseline failures preserved")
 refrows={(x["name"],x["style"]):x for x in ref["rows"]}
 for label,r in (("reference",ref),("baseline",base),("candidate",fixed)):
  require(r["contract"]==contract and r["original_tests"]==boundary and r["population"]==population,"same complete contract and literal bytes")
  require(r["cases"]==96 and r["protocol_forms"]==288 and [(x["name"],x["style"]) for x in r["rows"]]==forms,"all three protocol forms without deduplication")
  require(r["provenance"]["status"]=="PASS" and len(r["provenance"]["checks"])==11 and all(r["provenance"]["checks"].values()),"eleven original reference predicates")
  require(r["actual_contract_matrix_not_whole_upstream_tests"] and not r["native_Tensor_numerical_fallback"] and not r["source_compiler_cold_executed"] and not r["full_SOURCE_or_17_gate_qualification"],"exact execution boundary")
  for name in ("common_utils","expecttest"):
   require({k:r["framework_files"][name][k] for k in ("bytes","sha256")}==pin(raw("upstream/"+name+".py")),"whole original assertion framework")
  for row in r["rows"]:
   key=(row["name"],row["style"]);observed=row["actual"]
   require(observed["warnings"]==[],"no implicit float-only warning transferred")
   if label=="candidate":require(observed==row["expected"]==refrows[key]["actual"] and row["status"]=="PASS","all actual candidate results match unchanged original comparison")
   elif label=="baseline":require(row["status"]=="FAIL" and row["expected"]==refrows[key]["actual"] and observed!=row["expected"],"actual absent-slot baseline failure")
   else:require(row["status"]=="PASS","all original reference observations")
   if observed["kind"]=="value":require(observed["type"]=="builtins.int" and str(int(observed["decimal"]))==observed["decimal"],"lossless arbitrary precision result")
 evidence={}
 dtypecode=dict(float32=0,bool=1,int64=2,float64=4,complex64=7,complex128=8)
 width=dict(float32=4,bool=1,int64=8,float64=8,complex64=8,complex128=16)
 for label,r in (("baseline",base),("candidate",fixed)):
  require(r["native"]["sha256"]==lock["native_sha256"] and r["native"]["bytes"]==16433152,"same actual native image")
  for x in (r["native_terminal"],r["replay_terminal"]):
   require(x["exit_code"]==0 and x["clean_eof"] and x["process_stopped"] and not x["cleanup_errors"] and x["stderr"]["bytes"]==x["stdout_after_responses"]["bytes"]==0,"complete clean child")
  req=artifact(label,"native/transport/requests.frames.bin");res=artifact(label,"native/transport/responses.frames.bin")
  require(req==artifact(label,"replay/requests.frames.bin") and res==artifact(label,"replay/responses.frames.bin"),"entire actual wire replay")
  rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");decoded=[native._parse_response(x) for x in sf]
  require(len(rf)==len(sf)==r["frames"]==(194 if label=="baseline" else 1238),"complete finite wire count")
  require(len(r["command_checks"])==288 and len(r["owner_checks"])==6,"all calls and six complete Owner boundaries")
  for e in r["command_checks"]:
   spec=byname[e["name"]];cs=[];pairs=[]
   for j in range(e["frame_start"],e["frame_end"]):
    commands=common.commands(rf[j]);require(len(commands)==len(decoded[j]),"whole batch response count")
    cs.extend(commands);pairs.extend(zip(commands,decoded[j]))
   count=1
   for size in spec["shape"]:count*=size
   want=[] if label=="baseline" else [13,96] if count!=1 else [13,96,13,96,13,96,98]
   require([x[0] for x in cs]==e["codes"]==want and e["count"]==count,"complete original metadata/item call order")
   for command,response in pairs:
    require(response.opcode==command[0],"same command response")
    if command[0]==13:
     require(response.value==command[1] and len(response.payload)==128,"complete metadata header")
     words=struct.unpack("<16Q",response.payload)
     require(words[0]==len(spec["shape"]) and list(words[3:3+words[0]])==spec["shape"] and words[1]==count and words[2]==int(spec["requires_grad"]),"actual numel/shape/grad")
    elif command[0]==96:
     require(command[2]==0 and len(response.payload)==32,"ordinary physical metadata query")
     code,w,incarnation,leaf=struct.unpack("<4Q",response.payload)
     require(code==dtypecode[spec["dtype"]] and w==width[spec["dtype"]] and incarnation and leaf in (0,1),"actual dtype representation")
    else:
     require(command[0]==98 and count==response.value==1 and command[2:4]==[0,1] and response.payload==bytes.fromhex(spec["raw"]),"complete actual scalar bytes before Python conversion")
  rows=obj(label,"native/owners/index.json");replay=r["owner_replay"]
  require(len(rows)==replay["reads"]==replay["expected_reads"]==14 and replay["status"]=="PASS" and len(replay["records"])==14,"all complete14 Owner observations")
  byraw={}
  for row,replayrow in zip(rows,replay["records"]):
   packed=artifact(label,"native/owners/"+row["raw"]);d=lzma.LZMADecompressor();b=d.decompress(packed)
   require(d.eof and not d.unused_data and len(b)==row["length"] and hashlib.sha256(b).hexdigest()==row["sha256"],"full raw Owner")
   require(replayrow["equal"] is True and replayrow["sha256"]==row["sha256"] and replayrow["bytes"]==row["length"] and replayrow["frame"]==row["frame"],"complete recorded Owner replay")
   mem=owner.Memory(b);census=obj(label,"native/owners/"+row["census"]["path"])
   tables={str(k):{str(t):list(v) for t,v in owner.live_rows(mem,k).items()} for k in range(1,9)}
   nodes={str(i):list(owner.indexed_node(mem,i)) for i in range(1,mem.q(8)) if owner.indexed_node(mem,i)[38]}
   require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all8 tables and every84 descriptor")
   byraw[row["raw"]]=b
  require([x["dtype"] for x in r["owner_checks"]]==list(IC.DTYPES),"six dtype boundaries")
  for c in r["owner_checks"]:
   b=owner.Memory(byraw[c["before"]["raw"]]);v=owner.Memory(byraw[c["after"]["raw"]]);tokens=list(owner.live_rows(b,1))
   require(len(tokens)==c["input84_count"]==96 and all(owner.live_rows(b,k)==owner.live_rows(v,k) for k in range(1,9)) and all(b.node(token)==v.node(token) for token in tokens),"every input84 and all8 table invariance")
   require(byraw[c["before"]["raw"]]==byraw[c["after"]["raw"]] and c["complete_owner_equal"],"complete observed owner bytes unchanged")
  initial=owner.Memory(byraw[rows[0]["raw"]]);roots=owner.live_rows(initial,1);require(len(roots)==1,"real initial root")
  token,row=next(iter(roots.items()));node=initial.node(token);owner.descriptor_only_contract(byraw[rows[-1]["raw"]],row[6],node[27],node[28])
  evidence[label]=dict(frames=r["frames"],owner_reads=14,input84_checks=576,all8_table_boundaries=6,contract_failures=r["failed_contracts"],native_exit=0,replay_exit=0)
 authorities=js("ACTUAL_AUTHORITIES.json")
 for role,e in authorities.items():
  group="authority/"+role;request=obj(group,"request.json");start=obj(group,"started.json");ex=obj(group,"exit.json");witness=obj(group,"exit.witness.json")
  require(ex["exit_code"]==e["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["timed_out"] and not ex["cancelled"],"original authoritative terminal "+role)
  require(ex["job_id"]==request["job_id"]==start["job_id"]==witness["job_id"] and ex["launch_nonce"]==request["launch_nonce"]==start["launch_nonce"]==witness["launch_nonce"],"same actual job and nonce")
  require(witness["exit_sha256"]==INDEX[group]["exit.json"]["original"]["sha256"],"witness binds unchanged original exit bytes")
  for stream in ("stdout","stderr"):
   rec=INDEX[group][stream+".log"]["original"]
   require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==rec["bytes"] and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream] is None,"whole original logs")
  if e["status"] is not None:
   require(INDEX[group]["stderr.log"]["original"]["bytes"]==0,"actual stderr empty")
   stdout=json.loads(artifact(group,"stdout.log"));require(stdout["status"]==e["status"],"exact original result line")
  else:
   require(e["kind"]=="packaging" and e["expected_exit"]==1 and not artifact(group,"stdout.log") and e["failure_signature"].encode() in artifact(group,"stderr.log"),"full first packaging failure")
  required=js("RESOURCE_CONTRACT.json")[role]
  require(all(request.get(k)==required[k] for k in ("executable","args","cwd","env","nice","timeout_seconds","memory_max_bytes","cpu_quota_percent")),"exact actual resources")
  if e["kind"]=="packaging":
   if "stdin.bin" not in e["original_files"]:require(request.get("stdin_path") is None,"original absent stdin not fabricated")
   continue
  if role=="preparation":
   require(request["args"][-1].encode()==raw("controls/PREPARATION_CONTROLLER.py"),"full preparation controller")
   require(stdout["report"]["sha256"]==js("PUBLIC_BYTE_INDEX.json")["static/STATIC_REPORT.json"]["original"]["sha256"],"static report in original stream")
  else:
   require(artifact(group,"stdin.bin")==artifact(role,"REQUEST.raw.json"),"whole actual worker input")
   rq=obj(group,"stdin.bin");rr=obj(role,"REPORT.json")
   require(stdout["report"]["sha256"]==INDEX[role]["REPORT.json"]["original"]["sha256"] and stdout["report"]["bytes"]==INDEX[role]["REPORT.json"]["original"]["bytes"],"actual report pinned by full stdout")
   require(rq["phase"]==rr["phase"] and rq["native"]==rr["native"],"actual source of phase and image")
   require(rq["inputs"]["worker"]["sha256"]==js("PUBLIC_BYTE_INDEX.json")["code/TEST_INTEGRAL.py"]["original"]["sha256"],"actual unchanged full worker")
   if role!="reference":require(rq["client_root"]==rr["client_root"] and rr["client14"]==s["client14_before" if role=="baseline" else "client14_after"],"actual full14 client binding")
 report=dict(status="PASS_PORTABLE_INTEGRAL_SCALAR_STATIC_REPLAY",package_files=len(actual),logical_evidence_files=sum(map(len,INDEX.values())),
  client_members=14,source82_HIA_unchanged=True,changed_methods=["Tensor.__int__"],new_method_bytes=727,insertion_bytes=728,
  complete_client_bytes=[67232,67960],complete14_forward_inverse=True,contract_cases=96,protocol_forms=288,
  actual_contract_matrix_not_whole_upstream_tests=True,Dynamo_or_mixed_cast_tests_executed=False,
  independent_negative_checks=neg,recorded_actual=evidence,actual_authorities=len(authorities),
  original_binary_frames_and_owner_uint64_unchanged=True,executed_now=dict(native=False,Torch=False,compiler=False,source=False,cold=False),
  full_SOURCE_qualified=False,all17_closed=False)
 out.mkdir(parents=True,exist_ok=False);b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"full report readback")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
