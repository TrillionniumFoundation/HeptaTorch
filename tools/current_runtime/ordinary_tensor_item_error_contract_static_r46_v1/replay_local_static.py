#!/usr/bin/env python3
"""Offline exact edit, original test bodies, recorded frames and ownership replay."""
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
def artifact(group,rel):
 e=INDEX[group][rel];b=raw(e["file"])
 if e["encoding"]=="zlib+base64":
  a=json.loads(b);z=base64.b64decode(a["data"],validate=True);d=zlib.decompressobj();b=d.decompress(z)+d.flush()
  require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==a["logical"],"whole binary envelope")
 require(pin(b)==e["published"],"whole published artifact")
 return b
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
 require(actual==set(files)|{"LOCK.json","MANIFEST.json"},"complete package membership")
 for rel,e in files.items():
  b=raw(rel);require(pin(b)=={k:e[k] for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"member "+rel)
 require(js("MANIFEST.json")["files"]==dict(files,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"manifest")
 def audit(event,args):
  if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("offline replay has no Torch")
  if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay has no child or network")
 sys.addaudithook(audit);INDEX=js("ARTIFACTS.json")
 T=load("item_public_T","code/TRANSFORM.py");V=load("item_public_V","code/INDEPENDENT_VERIFIER.py")
 iv=js("static/COMPLETE14_CLIENT_FORWARD_INVERSE.json");require(len(iv)==14,"all14");changed=[]
 for rel,e in iv.items():
  b=raw("client/v4/"+rel);v=raw("client/v5/"+rel)
  require(b==e["whole_before_utf8"].encode() and v==e["whole_after_utf8"].encode(),"whole clients")
  if b!=v:changed.append(rel);require(T.transform(b)==v and T.inverse(v)==b,"T both directions");check=V.verify(b,v)
  else:require(e["changed"] is False,"unchanged client")
 require(changed==["heptatorch/_tensor.py"],"one method only")
 s=js("static/STATIC_REPORT.json");require(check==s["verification"] and len(s["source82_unchanged"])==82,"original static verification/source82")
 b=raw("client/v4/heptatorch/_tensor.py");v=raw("client/v5/heptatorch/_tensor.py");negative={}
 bad={"extra_other_code":v+b"\n# extra\n","wrong_error":v.replace(T.AFTER.encode(),T.AFTER.replace("raise RuntimeError","raise ValueError").encode()),"second_numel":v.replace(b"count = self.numel()",b"count = self.numel() + self.numel()",1),"changed_decoder":v.replace(T.AFTER.encode(),T.AFTER.replace('struct.unpack("<"','struct.unpack(">"').encode())}
 for name,w in bad.items():
  try:V.verify(b,w)
  except ValueError as e:negative[name]=dict(status="REJECTED",reason=str(e))
  else:raise ValueError("negative accepted")
 require(negative==s["negative_verifier_checks"],"original verifier negatives")
 for rel in lock["control_inverses"]:inverse(js(rel))
 common=load("item_public_common","code/ITEM_COMMON.py");native=load("item_public_decode","client/v4/heptatorch/_native.py");owner=load("item_public_owner","code/owner/owner_observer.py")
 ref=obj("reference","REPORT.json");base=obj("v4","REPORT.json");fixed=obj("v5","REPORT.json");compare=obj("comparison","REPORT.json")
 require(ref["status"]=="PASS_ORIGINAL_ITEM_REFERENCE" and base["status"]=="FAIL_ITEM_CONTRACT_FINITE_NATIVE" and fixed["status"]=="PASS_ITEM_CONTRACT_FINITE_NATIVE" and compare["status"]=="PASS_ORIGINAL_ITEM_SCALAR_COMPARISONS","actual outcomes")
 common.verify_population(ref["population"])
 tree=ast.parse(raw("original/test_ops.py"))
 methods={n.name:n for c in tree.body if isinstance(c,ast.ClassDef) and c.name=="TestCommon" for n in c.body if isinstance(n,ast.FunctionDef) and n.name in ("test_errors","test_variant_consistency_eager")}
 require(len(methods)==2,"both whole original tests")
 for name,n in methods.items():
  h=hashlib.sha256(original_dump(ast.Module(body=n.body,type_ignores=[])).encode()).hexdigest()
  require(ref["selection"][name]["body_ast_sha256"]==h and ref["selection"]==base["selection"]==fixed["selection"],"original bodies")
 cu=ast.parse(raw("original/common_utils.py"));m=[n for c in cu.body if isinstance(c,ast.ClassDef) and c.name=="TestCase" for n in c.body if isinstance(n,ast.FunctionDef) and n.name=="assertRaisesRegex"]
 require(len(m)==1 and hashlib.sha256(original_dump(m[0]).encode()).hexdigest()==ref["assertion_contract"]["method_ast_sha256"],"original assertion body")
 require(ref["assertion_contract"]["ignore_not_implemented_error"] is False and ref["assertion_contract"]["device_type_attribute_present"] is False,"no skip/error bypass")
 require(ref["provenance"]["status"]==compare["provenance"]["status"]=="PASS" and len(compare["comparisons"])==16 and all(e["status"]=="PASS" for e in compare["comparisons"]),"actual reference and sixteen original comparisons")
 require(base["failed_contracts"]==5 and fixed["failed_contracts"]==0,"actual old failure/new pass")
 er=[e for e in ref["events"] if e["kind"]!="positive"]
 for e,n in zip(er,[10,5,25,1000,0]):require(e["exception"]==dict(type="builtins.RuntimeError",text="a Tensor with %d elements cannot be converted to Scalar"%n),"exact count message")
 evidence={}
 for label,r in (("v4",base),("v5",fixed)):
  require(r["native"]["sha256"]==lock["native_sha256"] and r["variant_metadata"]==ref["variant_metadata"] and len(r["events"])==13,"same cold/native/population")
  for x in (r["native_terminal"],r["replay_terminal"]):require(x["exit_code"]==0 and x["clean_eof"] and x["process_stopped"] and not x["cleanup_errors"] and x["stderr"]["bytes"]==x["stdout_after_responses"]["bytes"]==0,"clean actual native terminal")
  req=artifact(label,"native/transport/requests.frames.bin");res=artifact(label,"native/transport/responses.frames.bin")
  require(req==artifact(label,"replay/requests.frames.bin") and res==artifact(label,"replay/responses.frames.bin"),"entire actual wire replay")
  rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");require(len(rf)==len(sf)==r["frames"]==83,"all original frames")
  decoded=[native._parse_response(v) for v in sf];err_index=0
  for e in r["events"]:
   cs=[c for v in rf[e["frame_start"]:e["frame_end"]] for c in common.commands(v)]
   codes=[13,96,13,96,98] if e["kind"]=="positive" else [13,96]
   require([c[0] for c in cs]==codes and all(c[2]==6 for c in cs if c[0]==96),"one numel and original read path")
   if e["kind"]=="positive":
    rr=decoded[e["frame_end"]-1];require(cs[-1][2:4]==[0,1] and len(rr)==1 and rr[0].opcode==98 and len(rr[0].payload)==4,"one original F32 element")
    require(common.atom(struct.unpack("<f",rr[0].payload)[0])==e["result"],"unchanged little endian decoder")
   else:
    expected=dict(type="builtins.ValueError",text="item() requires exactly one Tensor element") if label=="v4" else er[err_index]["exception"];err_index+=1
    require(e["exception"]==expected,"complete actual exception")
  require(err_index==5,"four original errors plus separate empty")
  rows=obj(label,"native/owners/index.json");replay=r["owner_replay"]
  require(len(rows)==replay["reads"]==replay["expected_reads"]==28 and replay["status"]=="PASS","all Owner observations replayed")
  byraw={}
  for row in rows:
   packed=artifact(label,"native/owners/"+row["raw"]);d=lzma.LZMADecompressor();b=d.decompress(packed)
   require(d.eof and not d.unused_data and len(b)==row["length"] and hashlib.sha256(b).hexdigest()==row["sha256"],"all exact recorded Owner bytes")
   mem=owner.Memory(b);census=obj(label,"native/owners/"+row["census"]["path"])
   tables={str(k):{str(t):list(v) for t,v in owner.live_rows(mem,k).items()} for k in range(1,9)}
   nodes={str(i):list(owner.indexed_node(mem,i)) for i in range(1,mem.q(8)) if owner.indexed_node(mem,i)[38]}
   require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all eight tables and all descriptor words")
   byraw[row["raw"]]=b
  require(len(r["owner_checks"])==13,"all actual item Owner checks")
  for e,c in zip(r["events"],r["owner_checks"]):
   b=owner.Memory(byraw[c["before"]["raw"]]);v=owner.Memory(byraw[c["after"]["raw"]]);token=common.commands(rf[e["frame_start"]])[0][1]
   require(all(owner.live_rows(b,k)==owner.live_rows(v,k) for k in range(1,9)) and b.node(token)==v.node(token),"all eight tables/input84 unchanged")
  initial=owner.Memory(byraw[rows[0]["raw"]]);roots=owner.live_rows(initial,1);require(len(roots)==1,"actual initial root")
  token,row=next(iter(roots.items()));node=initial.node(token);owner.descriptor_only_contract(byraw[rows[-1]["raw"]],row[6],node[27],node[28])
  evidence[label]=dict(frames=83,owner_reads=28,complete_input84_checks=13,all_eight_table_checks=13,contract_failures=r["failed_contracts"],native_exit=0,replay_exit=0)
 authorities=js("ACTUAL_AUTHORITIES.json")
 for role,e in authorities.items():
  ex=obj("authority/"+role,"exit.json")
  require(ex["exit_code"]==e["expected_exit"] and e["public_identity_projection"] is True,"original job terminal "+role)
  if "stdin.bin" in e["absent_original_files"]:
   require("stdin.bin" not in INDEX["authority/"+role],"original no-stdin launch; no fabricated empty file")
  else:require(pin(artifact("authority/"+role,"stdin.bin"))==INDEX["authority/"+role]["stdin.bin"]["published"],"full recorded runtime input")
 report=dict(status="PASS_PORTABLE_ITEM_V5_STATIC_REPLAY",package_files=len(actual),client_members=14,source_members_unchanged=82,
  method_bytes=[363,410],client_bytes=[142445,142492],changed=["Tensor.item"],negative_verifier_checks=negative,recorded_actual=evidence,
  original_error_samples=4,original_positive_samples=4,positive_calls_per_version=8,separate_empty_contract_cases=1,original_comparer_checks=16,
  actual_authorities=len(authorities),original_test_and_assertion_bodies_unchanged=True,raw_owner_uint64_preserved=True,
  executed_now=dict(native=False,Torch=False,source=False,compiler=False,cold=False),
  whole_SOURCE_qualified=False,all17_closed=False,scope="finite ordinary F32 item error contract and unchanged scalar decoding")
 out.mkdir(parents=True,exist_ok=False);b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"report readback")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
