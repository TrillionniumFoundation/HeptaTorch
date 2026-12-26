#!/usr/bin/env python3
"""Offline length-method, original eager bodies, recorded frames and ownership replay."""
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
 T=load("length_public_T","code/TRANSFORM.py");V=load("length_public_V","code/INDEPENDENT_VERIFIER.py")
 s=js("static/STATIC_REPORT.json");iv=js("static/COMPLETE14_CLIENT_FORWARD_INVERSE.json")
 for d in js("static/PACKAGING_FAILURE_AND_COMPLETE_REPAIR.json")["repairs"]:inverse(d)
 require(len(iv["before"])==len(iv["after"])==14 and len(iv["whole_changed"])==1 and len(iv["unchanged"])==13,"complete14")
 changed=[]
 for rel in iv["before"]:
  b=raw("client/v5/"+rel);v=raw("client/v6/"+rel)
  require(pin(b)=={k:iv["before"][rel][k] for k in ("bytes","sha256")} and pin(v)=={k:iv["after"][rel][k] for k in ("bytes","sha256")},"client pin")
  if b!=v:
   changed.append(rel);e=iv["whole_changed"][rel]
   require(b==e["whole_before"].encode() and v==e["whole_after"].encode(),"whole client inverse")
   require(T.transform(b)==v and T.inverse(v)==b,"exact full transform and inverse")
   require(V.verify(b,v)==s["facts"]["frozen_v5"],"independent whole client verification")
  else:require(rel in iv["unchanged"],"unchanged13")
 require(changed==["heptatorch/_tensor.py"] and s["HIA_changed"] is False and s["source82_unchanged"] is True,"one client method")
 ci=js("static/CANONICAL_MAIN_COMPLETE_FORWARD_INVERSE.json");b=raw("canonical/main-before.py");v=raw("canonical/main-after.py")
 require(b==ci["whole_before"].encode() and v==ci["whole_after"].encode() and pin(b)==ci["before"] and pin(v)==ci["after"],"canonical whole context")
 require(T.transform(b)==v and T.inverse(v)==b and V.verify(b,v)==s["facts"]["canonical_main"],"canonical exact independent inverse")
 b=raw("client/v5/heptatorch/_tensor.py");v=raw("client/v6/heptatorch/_tensor.py");neg=[]
 for name,bad in [
  ("wrong_exception_type",v.replace(b'raise TypeError("len() of a 0-d tensor")',b'raise RuntimeError("len() of a 0-d tensor")')),
  ("extra_shape_read",v.replace(b'        shape = self.shape\n        if not shape:',b'        shape = self.shape\n        shape = self.shape\n        if not shape:')),
  ("wrong_non_scalar_result",v.replace(b'        return shape[0]\n',b'        return 1\n')),
  ("wrong_text",v.replace(b'len() of a 0-d tensor',b'length of a scalar'))]:
  try:V.verify(b,bad)
  except (AssertionError,ValueError):neg.append(dict(name=name,rejected=True))
  else:raise ValueError("independent negative accepted")
 require(neg==s["negative_controls"],"four actual verifier negatives")
 common=load("ITEM_COMMON","code/ITEM_COMMON.py");LC=load("length_public_common","code/LEN_COMMON.py")
 native=load("length_public_decode","client/v5/heptatorch/_native.py");owner=load("length_public_owner","code/owner/owner_observer.py")
 class Placeholder:pass
 cls,selection=LC.selected_length_class(raw("upstream/test_len_protocol.py"),"upstream/test_len_protocol.py",Placeholder,Placeholder)
 contract=LC.length_contract(raw("upstream/torch_tensor.py"),"upstream/torch_tensor.py")
 require(selection==s["original_selection"] and contract==s["upstream_contract"],"whole original test bodies/decorators and scalar contract")
 ref=obj("reference","REPORT.json");base=obj("v5","REPORT.json");fixed=obj("v6","REPORT.json")
 require(ref["status"]=="PASS_LENGTH_REFERENCE_EAGER_AND_SCALAR_CONTRACT" and base["status"]=="FAIL_LENGTH_CONTRACT_FINITE_NATIVE" and fixed["status"]=="PASS_LENGTH_CONTRACT_FINITE_NATIVE","actual statuses")
 require(base["failed_contracts"]==3 and fixed["failed_contracts"]==ref["failed_contracts"]==0,"original failures retained")
 methods=list(LC.METHODS)
 for r in (ref,base,fixed):
  require(r["selection"]==selection and r["contract"]==contract,"same whole original contract")
  require(r["original_positive_methods"]==4 and r["original_positive_assertions"]==12 and r["scalar_contract_forms"]==3,"finite counts")
  require([x["method"] for x in r["positive"]]==methods and all(x["status"]=="PASS_ORIGINAL_EAGER_BODY" and x["original_assertions"]==3 for x in r["positive"]),"all four actual original eager positives")
  require(r["provenance"]["status"]=="PASS" and len(r["provenance"]["checks"])==11 and all(r["provenance"]["checks"].values()),"all11 actual provenance predicates")
  require(not r["original_compiled_decorators_executed"] and not r["Dynamo_setUp_tearDown_executed"] and not r["full_Dynamo_or_SOURCE_qualification"] and not r["all17_closed"],"qualification boundary")
  require(r["framework_Torch_imported"] is True and r["native_Tensor_numerical_fallback"] is False and r["scalar_cases_are_contract_derived_not_frozen_original_test_cases"],"framework and scalar case scope")
  for name in ("common_utils","expecttest"):
   require({k:r["framework_files"][name][k] for k in ("bytes","sha256")}==pin(raw("upstream/"+name+".py")),"actual original framework bytes")
  require(r["population"]==ref["population"],"same captured numerical inputs")
 require(set(ref["population"])==set(methods)|{"scalar_contract"},"exact finite factory population")
 for name in methods+["scalar_contract"]:
  row=ref["population"][name];shape=row["shape"];n=1
  for d in shape:require(type(d) is int and d>=0,"ordinary extent");n*=d
  require(row["dtype"]=="torch.float32" and row["requires_grad"] is False and len(bytes.fromhex(row["raw"]))==4*n,"full F32 capture")
 evidence={}
 for label,r in (("v5",base),("v6",fixed)):
  require(r["native"]["sha256"]==lock["native_sha256"] and r["native"]["bytes"]==16433152,"same actual cold image")
  for x in (r["native_terminal"],r["replay_terminal"]):
   require(x["exit_code"]==0 and x["clean_eof"] and x["process_stopped"] and not x["cleanup_errors"] and x["stderr"]["bytes"]==x["stdout_after_responses"]["bytes"]==0,"clean child terminal")
  req=artifact(label,"native/transport/requests.frames.bin");res=artifact(label,"native/transport/responses.frames.bin")
  require(req==artifact(label,"replay/requests.frames.bin") and res==artifact(label,"replay/responses.frames.bin"),"entire recorded wire replay")
  rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01")
  require(len(rf)==len(sf)==r["frames"]==47,"all47 paired frames")
  decoded=[native._parse_response(v) for v in sf]
  require(len(r["command_checks"])==len(r["owner_checks"])==7,"four complete positive and three scalar ranges")
  for e in r["command_checks"]:
   cs=[c for v in rf[e["frame_start"]:e["frame_end"]] for c in common.commands(v)]
   require([c[0] for c in cs]==[13,96]*e["calls"] and all(c[2]==6 for c in cs if c[0]==96),"one original metadata observation per len")
   name=e["label"] if e["label"] in methods else "scalar_contract";row=ref["population"][name];shape=row["shape"]
   for j in range(e["frame_start"],e["frame_end"],2):
    require(len(decoded[j])==len(decoded[j+1])==1,"one response per original command")
    meta,typed=decoded[j][0],decoded[j+1][0];token=common.commands(rf[j])[0][1]
    require(meta.opcode==13 and meta.value==token and len(meta.payload)==128 and typed.opcode==96 and len(typed.payload)==40,"whole physical metadata responses")
    words=struct.unpack("<16Q",meta.payload);code,width,incarnation,leaf,view=struct.unpack("<5Q",typed.payload)
    require(words[0]==len(shape) and list(words[3:3+words[0]])==shape and words[1]*4==len(bytes.fromhex(row["raw"])) and words[2]==0,"actual shape/numel/requires")
    require(width==4 and incarnation!=0 and leaf in (0,1) and view in (0,1) and typed.value==code,"actual physical F32 record")
  expected_text="len() is undefined for a scalar Tensor" if label=="v5" else "len() of a 0-d tensor"
  require([x["style"] for x in r["scalar_contract"]]==["builtin","bound","unbound"],"all three scalar forms")
  for x in r["scalar_contract"]:
   require(x["actual_exception"]==dict(type="builtins.TypeError",text=expected_text),"complete actual type and message")
   require(x["status"]==("FAIL_COMPLETE_SCALAR_TYPE_AND_TEXT" if label=="v5" else "PASS_COMPLETE_SCALAR_TYPE_AND_TEXT"),"original scalar assertions")
  rows=obj(label,"native/owners/index.json");replay=r["owner_replay"]
  require(len(rows)==replay["reads"]==replay["expected_reads"]==17 and replay["status"]=="PASS" and len(replay["records"])==17,"all17 Owner observations")
  byraw={}
  for row,replayrow in zip(rows,replay["records"]):
   packed=artifact(label,"native/owners/"+row["raw"]);d=lzma.LZMADecompressor();b=d.decompress(packed)
   require(d.eof and not d.unused_data and len(b)==row["length"] and hashlib.sha256(b).hexdigest()==row["sha256"],"complete raw Owner observation")
   require(replayrow["equal"] is True and replayrow["sha256"]==row["sha256"] and replayrow["bytes"]==row["length"] and replayrow["frame"]==row["frame"],"original recorded replay observation")
   mem=owner.Memory(b);census=obj(label,"native/owners/"+row["census"]["path"])
   tables={str(k):{str(t):list(v) for t,v in owner.live_rows(mem,k).items()} for k in range(1,9)}
   nodes={str(i):list(owner.indexed_node(mem,i)) for i in range(1,mem.q(8)) if owner.indexed_node(mem,i)[38]}
   require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all8 tables and all84 descriptor words")
   byraw[row["raw"]]=b
  for e,c in zip(r["command_checks"],r["owner_checks"]):
   require(e["label"]==c["label"],"same observed method")
   b=owner.Memory(byraw[c["before"]["raw"]]);v=owner.Memory(byraw[c["after"]["raw"]]);token=common.commands(rf[e["frame_start"]])[0][1]
   require(all(owner.live_rows(b,k)==owner.live_rows(v,k) for k in range(1,9)) and b.node(token)==v.node(token),"all8 table/input84 invariance")
  initial=owner.Memory(byraw[rows[0]["raw"]]);roots=owner.live_rows(initial,1);require(len(roots)==1,"initial native root")
  token,row=next(iter(roots.items()));node=initial.node(token);owner.descriptor_only_contract(byraw[rows[-1]["raw"]],row[6],node[27],node[28])
  evidence[label]=dict(frames=47,owner_reads=17,complete_input84_and_all8_table_checks=7,contract_failures=r["failed_contracts"],native_exit=0,replay_exit=0)
 for x in ref["scalar_contract"]:
  require(x["actual_exception"]==dict(type="builtins.TypeError",text="len() of a 0-d tensor") and x["status"]=="PASS_COMPLETE_SCALAR_TYPE_AND_TEXT","actual reference scalar")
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
   require(rq["inputs"]["worker"]["sha256"]==js("PUBLIC_BYTE_INDEX.json")["code/TEST_LENGTH.py"]["original"]["sha256"],"actual unchanged full worker")
   if role!="reference":require(rq["client_root"]==rr["client_root"] and rr["client14"]==s["client14_before" if role=="v5" else "client14_after"],"actual full14 client binding")
 report=dict(status="PASS_PORTABLE_LENGTH_V6_STATIC_REPLAY",package_files=len(actual),logical_evidence_files=sum(map(len,INDEX.values())),
  client_members=14,source82_HIA_unchanged=True,changed_methods=["Tensor.__len__"],method_bytes=[166,149],
  frozen_client_bytes=[142492,142475],canonical_client_bytes=[67232,67215],complete_both_context_inverses=True,
  original_positive_eager_methods=4,original_positive_assertions_per_native=12,scalar_contract_forms=3,
  scalar_cases_are_explicit_contract_derived=True,Dynamo_compiled_pass_or_setup_executed=False,
  independent_negative_checks=neg,recorded_actual=evidence,actual_authorities=len(authorities),
  original_binary_frames_and_owner_uint64_unchanged=True,executed_now=dict(native=False,Torch=False,compiler=False,source=False,cold=False),
  full_SOURCE_qualified=False,all17_closed=False)
 out.mkdir(parents=True,exist_ok=False);b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"full report readback")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
