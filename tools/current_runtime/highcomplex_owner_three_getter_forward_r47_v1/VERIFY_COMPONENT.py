"""Portable full component proof reader and unchanged 558-case HIA replay."""
import base64,hashlib,json,os,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(40)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def rawfile(p):
 need(not p.is_symlink(),"ordinary file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular file");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read")
 return b
def inflate(b,e):
 d=zlib.decompressobj();r=d.decompress(b,e["bytes"]+1)
 need(len(r)<=e["bytes"] and not d.unconsumed_tail,"bounded complete inflation")
 r+=d.flush();need(d.eof and not d.unused_data and pin(r)==ident(e),"strict complete compressed stream")
 return r
def module(name,raw):
 m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated nonoptimized Python")
 start=time.process_time_ns();root=Path(__file__).resolve().parent
 manifest_raw=rawfile(root/"PACKAGE_MANIFEST.json")
 need(pin(manifest_raw)==dict(bytes=7532,sha256="5641eec25ff38154d5c84f24379dacba88e2f119e5ac7d91d6db7ee8798563b7"),"original package manifest")
 M=json.loads(manifest_raw);used={}
 def read(rel):
  need(rel in M["files"] and not Path(rel).is_absolute() and ".." not in Path(rel).parts,"exact declared member")
  b=rawfile(root/rel);need(pin(b)==ident(M["files"][rel]),"complete member "+rel);used[rel]=pin(b);return b
 PM=json.loads(read("proof/PROOF_MANIFEST.original.json"));pieces=[]
 for e in PM["parts"]:
  rel="proof/"+Path(e["path"]).name;b=read(rel);need(pin(b)==ident(e)and b.endswith(b"\n")and not b.endswith(b"\n\n"),"exact original proof part")
  pieces.append(b[:-1])
 packed=base64.b64decode(b"".join(pieces),validate=True);need(pin(packed)==ident(PM["file"]),"whole original compressed proof")
 raw=inflate(packed,PM["decoded"]);P=json.loads(raw)
 S=json.loads(read("source/GETTER3_SPEC.json"));V=read("model/ORIGINAL_VM.py")
 FM=module("_portable_three_getter_full_hia",read("source/FULL_HIA_MODEL.py"))
 result=FM.verify(S,V);need(result==P["full_HIA_equivalence"],"all 558 original full-HIA records byte-value equivalent")
 IV=module("_portable_three_getter_structure",read("source/INDEPENDENT_VERIFY.py"))
 need(IV.verify(S)==P["typed_whole_body_refinement"],"whole typed structural relation")
 need(IV.negative_controls(S)==P["component_structural_negatives"],"all eight structural negatives")
 need(len(P["controls"])==28 and len(P["definition_pin_controls"])==3,"complete original lexical controls")
 for c in P["controls"]:
  need(c["whole_state_equal"]is True and c["all_original_counters_equal"]is True,"original complete lexical predicates")
  a,b=c["records"]
  for k in("semantic","whole_before","whole_after","whole_output"):need(a[k]==b[k],"same original lexical record "+k)
 for c in P["definition_pin_controls"]:
  for k in("changed_definition_uncached","fresh_dictionary","mutation_isolated"):need(c[k]is True,"definition control "+k)
  d=c["whole_definition"];need(pin(d["whole_utf8"].encode())==ident(d),"complete definition pin")
 C=P["construction_comparison"];obs=C["observations"];need(len(obs)==2,"original pair")
 for flag in("all39_original_controls_equal","full_intermediate_and_final_Owner_memory_equal","full_output_and_request_equal"):need(C[flag]is True,"original same-case predicate "+flag)
 decoded=[]
 for o in obs:
  need(o["fresh_VM_and_memory"]and o["cold_immutable_lexical_cache"],"same fresh cold construction")
  need(len(o["strict_original_checks"])==39 and all(c["actual"]==c["expected"]for c in o["strict_original_checks"]),"all 39 original assertions")
  vals={}
  for k in("whole_memory","whole_output"):
   e=o[k]
   if k=="whole_memory":
    need(e["encoding"]=="zlib-base64","original memory encoding");vals[k]=inflate(base64.b64decode(e["data"],validate=True),e)
   else:
    need(e["encoding"]=="hex","original output encoding");vals[k]=bytes.fromhex(e["data"]);need(pin(vals[k])==ident(e),"whole raw output identity")
  decoded.append(vals)
 need(decoded[0]==decoded[1],"entire decoded final memory and output")
 for k in("request_hex","named_state","root_state","strict_original_checks"):need(obs[0][k]==obs[1][k],"entire construction relation "+k)
 baseline,candidate=obs[0]["counters"],obs[1]["counters"]
 bc,ac=baseline["calls"],candidate["calls"];n=sum(bc.get(k,0)for k in S["functions"]);pooled=bc.get("so_data_base",0)-ac.get("so_data_base",0)
 need(n==14855 and 0<=pooled<=n and all(bc.get(k,0)==ac.get(k,0)for k in S["functions"]),"all original getter calls")
 expected=dict(bc)
 for k,delta in(("getw",n),("object_address",-n),("so_data_base",-pooled),("so_uget",-pooled)):
  expected[k]=expected.get(k,0)+delta;need(expected[k]>=0,"exact nonnegative call refinement")
  if expected[k]==0:del expected[k]
 need(ac==expected,"whole canonical dynamic-call refinement")
 need(candidate["steps"]==baseline["steps"]-20*n-pooled and candidate["reads"]==baseline["reads"]-7*n-pooled,"exact original block/read accounting")
 for k in("request_reads","depth","stack","error_word"):need(candidate[k]==baseline[k],"unchanged non-refined runtime counters")
 record=json.loads(json.dumps(obs[1]["record"]));record["calls"]=obs[0]["record"]["calls"];record["steps"]=obs[0]["record"]["steps"]
 need(record==obs[0]["record"],"all original fixture fields with exact diagnostics projection")
 need(len(P["complete64_physical_inputs"])==64,"original complete physical domain")
 checked_utf8=0
 def check_text(v):
  nonlocal checked_utf8
  if isinstance(v,dict):
   if "whole_utf8"in v and "bytes"in v and "sha256"in v:
    need(pin(v["whole_utf8"].encode())==ident(v),"nested whole original source identity");checked_utf8+=1
   for x in v.values():check_text(x)
  elif isinstance(v,list):
   for x in v:check_text(x)
 check_text(P)
 report=dict(schema="r47.three-getter-portable-component-reader.v1",status="PASS_COMPLETE_COMPONENT_PROOF_AND_558_REPLAY",
  verified_package_members=len(used),package_manifest_members=len(M["files"]),decoded_proof=pin(raw),compressed_proof=pin(packed),
  full_HIA_controls=len(result["controls"]),dynamic_negative_controls=len(result["mutation_controls"]),
  structural_negatives=len(P["component_structural_negatives"]),original_lexical_controls=28,definition_controls=3,
  original_assertions_per_recorded_construction=39,whole_recorded_memory_and_output_equal=True,nested_whole_utf8_pins=checked_utf8,
  original_construction_reexecuted=False,full_Owner196_qualification=None,SOURCE_qualification=None,native_qualification=None,cpu_ns=time.process_time_ns()-start)
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
