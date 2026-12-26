#!/usr/bin/env python3
"""Offline one-method, original records, protocol and complete Owner replay."""
import argparse,ast,base64,collections,functools,hashlib,json,lzma,pathlib,struct,sys,types,zlib
ROOT=pathlib.Path(__file__).resolve().parent
def require(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def readpath(p):
 p=pathlib.Path(p);s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular exact file");return p.read_bytes()
def raw(rel):return readpath(ROOT/rel)
def js(rel):return json.loads(raw(rel))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(ROOT/rel);sys.modules[name]=m;exec(compile(raw(rel),str(ROOT/rel),"exec"),m.__dict__);return m
@functools.lru_cache(maxsize=3)
def bundle(rel):return js(rel)["files"]
def artifact(group,rel):
 e=INDEX[group][rel];a=bundle(e["bundle"])[rel]
 require(a["encoding"]=="zlib+base64" and all(a[k]==e[k]for k in ("original","published")),"logical bundle index")
 z=base64.b64decode(a["data"],validate=True);d=zlib.decompressobj();b=d.decompress(z)+d.flush()
 require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==e["published"],"whole evidence bytes")
 return b
def obj(group,rel):return json.loads(artifact(group,rel))
def frames(b,magic):
 at=0;out=[]
 while at<len(b):
  require(b[at:at+8]==magic and at+16<=len(b),"complete frame header");n=struct.unpack_from("<Q",b,at+8)[0]
  require(32<=n<=1048576 and at+16+n<=len(b),"bounded full frame");out.append(b[at+16:at+16+n]);at+=16+n
 require(at==len(b),"whole frame stream");return out
def inverse(d):
 b=d["whole_before"].encode();a=d["whole_after"].encode();cur=b
 for e in reversed(d["exact_edits"]):
  at=e["before_offset"];v=e["whole_before"].encode();require(cur[at:at+len(v)]==v,"forward exact span");cur=cur[:at]+e["whole_after"].encode()+cur[at+len(v):]
 require(cur==a,"complete forward inverse record")
 for e in reversed(d["exact_edits"]):
  at=e["after_offset"];v=e["whole_after"].encode();require(cur[at:at+len(v)]==v,"reverse exact span");cur=cur[:at]+e["whole_before"].encode()+cur[at+len(v):]
 require(cur==b,"complete reverse inverse record")
def original_dump(n):
 kw={"show_empty":True}if "show_empty"in(ast.dump.__kwdefaults__ or {})else{}
 return ast.dump(n,include_attributes=False,**kw)
def check_terminal(t):
 require(t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and not t["cleanup_errors"] and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"clean original native terminal")
def main():
 global INDEX
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--item-package");a=ap.parse_args();out=pathlib.Path(a.output).resolve()
 require(not out.exists() and out!=ROOT and ROOT not in out.parents,"fresh output outside package")
 lock=js("LOCK.json");files=lock["files"];actual={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}
 require(actual==set(files)|{"LOCK.json","MANIFEST.json"},"complete package membership")
 for rel,e in files.items():
  b=raw(rel);require(pin(b)=={k:e[k]for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"whole public member "+rel)
 require(js("MANIFEST.json")["files"]==dict(files,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"manifest")
 dep=js("DEPENDENCIES.json")["item_package"];dp=pathlib.Path(a.item_package)if a.item_package else ROOT.parent/dep["scope"].split("/")[-1]
 dependency={}
 for rel,e in dep["files"].items():
  b=readpath(dp/rel);require(pin(b)=={k:e[k]for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"exact existing public dependency");dependency[rel]=b
 def audit(event,args):
  if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("offline replay has no Torch")
  if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay has no process or network")
 sys.addaudithook(audit);INDEX=js("ARTIFACTS.json")
 T=load("index_original_T","code/TRANSFORM.py");V=load("index_original_V","code/INDEPENDENT_VERIFIER.py")
 before=raw("client/before/heptatorch/_tensor.py");after=raw("client/after/heptatorch/_tensor.py")
 require(T.transform(before)==after and after.count(T.ADDED)==1 and after.replace(T.ADDED,b"",1)==before,"original exact insertion and inverse")
 effect=V.verify(before,after,raw("upstream/python_variable_methods.cpp"));require(effect==js("static/COMPLETE_EXISTING_METHODS_AND_NEW_CONTRACT.json"),"original verifier result")
 manifest=js("static/CURRENT_CLIENT_MANIFEST.json");require(len(manifest["before"])==len(manifest["after"])==14 and manifest["other13_exact"],"full canonical14")
 for rel,e in manifest["before"].items():
  b=raw("client/before/"+rel);v=after if rel=="heptatorch/_tensor.py"else b
  require(pin(b)=={k:e[k]for k in ("bytes","sha256")} and pin(v)=={k:manifest["after"][rel][k]for k in ("bytes","sha256")} and git(b)==manifest["parent_client_git"][rel],"all canonical14 whole identities")
 repairs=js("static/ALL_CONTROL_AND_REQUEST_EXACT_INVERSES.json")["repairs"]
 for d in repairs:inverse(d)
 # Only raw identity strings were projected; all inverse offsets remain valid.
 byte_index=js("PUBLIC_BYTE_INDEX.json");projection=js("IDENTITY_PROJECTION.json")
 require(projection["raw_JSON_numbers_reformatted"]is False and projection["raw_owner_uint64_projected"]is False and projection["binary_frames_projected"]is False,"no numerical projection")
 for group,entries in INDEX.items():
  for rel,e in entries.items():
   b=artifact(group,rel);require(pin(b)==e["published"],"full indexed evidence")
   if rel.endswith((".frames.bin",".owner.xz")):require(e["original"]==e["published"],"binary original unchanged")
 sys.path.insert(0,str(ROOT/"code"));common=load("ITEM_COMMON","code/ITEM_COMMON.py");ic=load("INDEX_COMMON","code/INDEX_COMMON.py")
 native=load("index_recorded_native","client/before/heptatorch/_native.py");owner=load("index_original_owner","code/owner/owner_observer.py")
 ref=obj("reference","REPORT.json");base=obj("baseline","REPORT.json");fixed=obj("candidate","REPORT.json");cmp=obj("comparison","REPORT.json")
 spec=js("static/ACTUAL_CONTRACT_CASES.json");cases=spec["cases"];old=js("static/ORIGINAL70_CONTRACT_CASES.json")["cases"]
 require(len(cases)==101 and len({c["id"]for c in cases})==101 and cases[:70]==spec["original70_retained"]==old,"complete fixed101/original70")
 require(set(c["dtype"]for c in cases)==set(ic.FORMATS) and all(len(c["shape"])<=4 for c in cases),"all exposed dtype contracts/lowrank")
 require(ref["status"]=="PASS_FINITE_INDEX_REFERENCE" and ref["count"]==101 and ref["accepted"]==43 and ref["rejected"]==58,"actual reference")
 require(len(ref["original_eleven_checks"])==11 and all(ref["original_eleven_checks"].values()) and ref["original_eleven_checks"]==cmp["original_eleven_checks"],"actual eleven original provenance predicates")
 require(cmp["status"]=="PASS_FINITE_INDEX_CANDIDATE_COMPARISON" and cmp["original_assertEqual_comparisons"]==202,"actual original comparison")
 require(cmp["comparisons"]["baseline"]["passed"]==0 and cmp["comparisons"]["baseline"]["failed"]==101 and cmp["comparisons"]["candidate"]["passed"]==101 and cmp["comparisons"]["candidate"]["failed"]==0,"actual baseline fails/candidate passes")
 require(base["status"]=="FAIL_FINITE_INDEX_CONTRACT" and fixed["status"]=="PASS_FINITE_INDEX_NATIVE","original native outcome")
 cp=dependency["original/common_utils.py"];cu=ast.parse(cp);tc=[x for x in cu.body if isinstance(x,ast.ClassDef)and x.name=="TestCase"];require(len(tc)==1,"original TestCase")
 ae=[n for n in tc[0].body if isinstance(n,ast.FunctionDef)and n.name=="assertEqual"];require(len(ae)==1,"complete original assertEqual")
 for r in (ref,cmp):
  require({k:r["framework_files"]["common_utils"][k]for k in ("bytes","sha256")}==pin(cp),"same original comparator source")
  require(not r["original_Dynamo_methods_executed"] and not r["full_suite_qualification"],"explicit original test scope")
 rc=ast.parse(raw("code/REFERENCE.py"))
 calls=[n for n in ast.walk(rc)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="assertEqual"]
 require(calls and all(not n.keywords for n in calls),"unchanged original default comparison calls")
 require("case.precision==0 and case.rel_tol==0"in raw("code/REFERENCE.py").decode(),"original tolerances")
 for c,r in zip(cases,ref["records"]):
  require(c==r["spec"] and c["id"]==r["id"] and ic.raw_case(c).hex()==r["raw_hex"] and r["observation"]["warnings"]==[],"complete reference literals")
  if ic.accepted(c):
   v=struct.unpack("<"+ic.FORMATS[c["dtype"]],bytes.fromhex(r["raw_hex"]))[0]
   want=dict(status="RETURN",result=ic.value_record(ic.invoke(int(v),c["operation"])),warnings=[])
  else:want=dict(status="EXCEPTION",exception=dict(type="builtins.TypeError",text=ic.INDEX_ERROR),warnings=[])
  require(r["observation"]==want,"exact recorded reference contract")
 evidence={}
 for label,r,frame_count in (("baseline",base,204),("candidate",fixed,434)):
  require(r["test_execution_complete"] and len(r["records"])==len(r["owner_checks"])==101 and r["native"]["sha256"]==lock["native_sha256"],"actual full same-image native")
  check_terminal(r["native_terminal"]);check_terminal(r["replay_terminal"])
  req=artifact(label,"native/transport/requests.frames.bin");res=artifact(label,"native/transport/responses.frames.bin")
  require(req==artifact(label,"replay/requests.frames.bin") and res==artifact(label,"replay/responses.frames.bin"),"entire actual raw replay")
  rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");require(len(rf)==len(sf)==r["frames"]==frame_count,"all complete actual frames")
  decoded=[native._parse_response(v)for v in sf]
  for c,refrow,row,cc in zip(cases,ref["records"],r["records"],r["command_checks"]):
   require(c==row["spec"] and row["id"]==refrow["id"] and row["raw_hex"]==refrow["raw_hex"],"same actual literal order")
   cmds=[v for body in rf[row["frame_start"]:row["frame_end"]]for v in common.commands(body)];codes=[v[0]for v in cmds]
   if label=="baseline":expected=[]
   else:
    initial=[147,96]if row["rankn_before"]else([13,96,147,96]if row["rankn_after"]else[13,96])
    expected=initial+(([147,96,147,96,147]if row["rankn_after"]else[13,96,13,96,98])if ic.accepted(c)else[])
   require(codes==expected==cc["codes"] and cc["status"]=="PASS","original metadata/item command order")
   require(row["matches_reference"]==(row["observation"]==refrow["observation"]),"exact observed comparison")
   ce=cmp["comparisons"][label]["entries"][cases.index(c)]
   require(ce["id"]==row["id"] and ce["status"]==("PASS"if row["matches_reference"]else"FAIL"),"actual original202 result")
   if label=="candidate" and ic.accepted(c):
    rr=decoded[row["frame_end"]-1];require(not row["rankn_after"] and len(rr)==1 and rr[0].opcode==98 and cmds[-1][2:4]==[0,1],"one original scalar read")
    raw_value=rr[0].payload;require(raw_value.hex()==row["raw_hex"] and len(raw_value)==ic.WIDTHS[c["dtype"]],"full int64/Bool bytes")
    v=struct.unpack("<"+ic.FORMATS[c["dtype"]],raw_value)[0]
    require(row["observation"]==dict(status="RETURN",result=ic.value_record(ic.invoke(int(v),c["operation"])),warnings=[]),"complete64bit Python consumer result")
  rows=obj(label,"native/owners/index.json");replay=r["owner_replay"]
  require(len(rows)==replay["reads"]==replay["expected_reads"]==204 and replay["status"]=="PASS" and len(replay["records"])==204,"all original Owner observations")
  @functools.lru_cache(maxsize=4)
  def owner_bytes(rel):
   z=artifact(label,"native/owners/"+rel);d=lzma.LZMADecompressor();b=d.decompress(z);require(d.eof and not d.unused_data,"whole Owner xz");return b
  for row,rr in zip(rows,replay["records"]):
   b=owner_bytes(row["raw"]);require(len(b)==row["length"]==rr["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]==rr["sha256"] and rr["equal"],"entire original and replay Owner bytes")
   mem=owner.Memory(b);census=obj(label,"native/owners/"+row["census"]["path"])
   tables={str(k):{str(t):list(v)for t,v in owner.live_rows(mem,k).items()}for k in range(1,9)}
   nodes={str(i):list(owner.indexed_node(mem,i))for i in range(1,mem.q(8))if owner.indexed_node(mem,i)[38]}
   require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all8 tables/all84 words")
  for row,check in zip(r["records"],r["owner_checks"]):
   before_mem=owner.Memory(owner_bytes(check["before"]["raw"]));after_mem=owner.Memory(owner_bytes(check["after"]["raw"]))
   created=decoded[row["frame_start"]-1];require(len(created)==1,"original creation response");token=created[0].value
   require(all(owner.live_rows(before_mem,k)==owner.live_rows(after_mem,k)for k in range(1,9)) and before_mem.node(token)==after_mem.node(token),"all8/input84 unchanged")
   require(check["all8_tables_equal"] and check["input84_equal"] and check["complete_owner_equal"]==(owner_bytes(check["before"]["raw"])==owner_bytes(check["after"]["raw"])),"original ownership flags")
  first=owner.Memory(owner_bytes(rows[0]["raw"]));roots=owner.live_rows(first,1);require(len(roots)==1,"original first input");token,row=next(iter(roots.items()));node=first.node(token)
  owner.descriptor_only_contract(owner_bytes(rows[-1]["raw"]),row[6],node[27],node[28]);owner_bytes.cache_clear()
  evidence[label]=dict(frames=frame_count,owner_reads=204,input84_and_all8_checks=101,contract_matches=r["matched"],contract_failures=r["failed"],native_exit=0,replay_exit=0)
 authorities=js("ACTUAL_AUTHORITIES.json")
 for role,e in authorities.items():
  g="authority/"+role;ex=obj(g,"exit.json");req=obj(g,"request.json");w=obj(g,"exit.witness.json");st=obj(g,"started.json")
  require(ex["exit_code"]==e["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["cancelled"] and not ex["timed_out"],"actual terminal")
  require(all(x["job_id"]==e["job_id"] and x["launch_nonce"]==e["nonce"]for x in (ex,req,w,st)),"published exact identity aliases")
  require(w["exit_sha256"]==INDEX[g]["exit.json"]["original"]["sha256"],"original exit witness, not rewritten signature")
  for stream in ("stdout","stderr"):
   b=artifact(g,stream+".log");require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==len(b) and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream]is None,"all original complete streams")
  if e["status"]is not None:require(not artifact(g,"stderr.log") and json.loads(artifact(g,"stdout.log"))["status"]==e["status"],"original stdout")
  else:require(e["kind"]in("preparation_failure","packaging_failure") and e["expected_exit"]==1 and e["failure_signature"].encode()in artifact(g,"stderr.log"),"retained actual failure")
 out.mkdir(parents=True,exist_ok=False);cr=out/"client-after"
 for rel in manifest["after"]:
  p=cr/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(after if rel=="heptatorch/_tensor.py"else raw("client/before/"+rel))
 mock=load("index_original_mock","code/TEST_ONLY_MOCK_WIRE.py").run(cr,old);require(mock["methods"]==4 and mock["cases"]==70 and mock["assertions"]==187,"original finite mock suite")
 report=dict(status="PASS_PORTABLE_CANONICAL_INDEX_STATIC_REPLAY",package_files=len(actual),client_members=14,one_new_method="Tensor.__index__",method_added_bytes=342,reference_cases=101,accepted=43,rejected=58,recorded_actual=evidence,original_assertEqual_comparisons=202,original_control_inverses=len(repairs),actual_authorities=len(authorities),mock=dict(methods=4,cases=70,assertions=187),original_Dynamo_tests_executed=False,raw_owner_uint64_preserved=True,canonical_overlay_not_SOURCE_client=True,full_SOURCE_qualification=False,executed_now=dict(native=False,Torch=False,source=False,compiler=False,cold=False))
 b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"complete report")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
