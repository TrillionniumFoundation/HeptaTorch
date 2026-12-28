"""Strict read-only archive verification. Does not execute models, SOURCE or native."""
import argparse,base64,hashlib,json,os,re,stat,sys,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def raw(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link archive member")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete member")
 finally:os.close(fd)
 return b
def unb64(b):
 need(b.endswith(b"\n")and b.count(b"\n")==1,"one original base64 line")
 c=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(c)==b[:-1],"canonical complete base64");return c
def decompress(b,decl):
 n=decl["bytes"];need(0<n<=33554432,"fixed bounded decoded proof")
 z=zlib.decompressobj();out=z.decompress(b,n+1)
 need(len(out)==n and z.eof and not z.unused_data and not z.unconsumed_tail,"one full bounded zlib stream")
 need(pin(out)==decl,"complete decoded identity");return out
def inverse(x):
 a=x["whole_before"];b=x["whole_after"];need(pin(a.encode())==x["before"]and pin(b.encode())==x["after"],"whole control endpoints")
 p=a
 for e in x["exact_edits"]:need(p.count(e["before"])==1,"unique control edit");p=p.replace(e["before"],e["after"],1)
 need(p==b,"whole control forward")
 for e in reversed(x["exact_edits"]):need(p.count(e["after"])==1,"unique control inverse");p=p.replace(e["after"],e["before"],1)
 need(p==a,"whole control reverse");return a,b
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"declared -I -S -B without -O")
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,default=Path(__file__).resolve().parent);q=ap.parse_args();root=q.package.resolve()
 lock=json.loads(raw(root/"LOCK.json"));mraw=raw(root/"MANIFEST.json");need(pin(mraw)==lock["manifest"],"complete manifest")
 M=json.loads(mraw);contents={}
 for path,decl in M["files"].items():
  need(not Path(path).is_absolute()and".."not in Path(path).parts,"strict relative member")
  b=raw(root/path);need(pin(b)==decl,"full member "+path);contents[path]=b
 need(pin(contents["VERIFY.py"])==lock["reader"],"fixed declared reader")
 found={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
 need(found==set(contents)|{"MANIFEST.json","LOCK.json"},"complete exact archive membership")
 J=lambda n:json.loads(contents[n]);R=J("owner-v6/REPORT.json");PR=J("protocol-v4/REPORT.json")
 ids={"owner-v6":"dpty-ce32ce6a729b3e672d9ef5bcaf0ee9c1ed5d3c7183352036010f0ffc06b04ac9","protocol-v4":"dpty-7ece8f65d8a751182b491c589db4a92912cb7f400b4fb202931198aa725f342f","owner-v5-failed":"dpty-f674e59e53745afa661328717564413b424c6fab3fab2914e834a22299b3a853"}
 actual=[]
 for phase,session in ids.items():
  request=J(phase+"/terminal/request.json");start=J(phase+"/terminal/started.json");end=J(phase+"/terminal/exit.json");api=J(phase+"/terminal/READBACK_API.json");out=contents[phase+"/terminal/output.log"];model=contents[phase+"/MODEL.py"];inputs=J(phase+"/INPUTS.json")
  need(request["session_id"]==session and request["executable"]=="/usr/bin/python3"and request["cwd"]=="/home/qian-qi/HeptaTorch-work"and request["env"]=={},"original executable/cwd/env/session")
  args=request["args"];need(len(args)==6 and args[:4]==["-I","-S","-B","-c"]and args[4].encode()==model and json.loads(args[5])==inputs,"whole actual command and declaration")
  need(end["state"]=="exited"and end["output_complete"]is True and end["capture_error"]is None,"complete actual terminal")
  need(end["pid"]==start["pid"]and end["owner_pid"]==start["owner_pid"]and end["boot"]==start["boot"]and end["created_unix_ms"]==start["created_unix_ms"],"same actual process")
  need(end["bytes_seen"]==end["bytes_stored"]==len(out),"full merged PTY stream")
  need(api["status"]==end and api["session_id"]==session and api["offset"]==0 and api["next_offset"]==len(out)and api["output_complete"]and not api["text_is_lossy"],"complete original readback API")
  need(bytes.fromhex(api["bytes_hex"])==out and hashlib.sha256(out).hexdigest()==api["chunk_sha256"],"exact original output bytes")
  expected=-9 if phase=="owner-v5-failed"else 0;need(end["exit_code"]==expected,"exact separate terminal outcome")
  cpu,space,alarm=(10,536870912,60)if phase=="protocol-v4"else(30,1073741824,90)
  for token in("resource.setrlimit(resource.RLIMIT_CPU,("+str(cpu)+","+str(cpu)+"))","resource.setrlimit(resource.RLIMIT_AS,("+str(space)+","+str(space)+"))","signal.alarm("+str(alarm)+")"):need(token.encode()in model,"unchanged declared model budget")
  row=dict(phase=phase,session_id=session,exit_code=expected,output=pin(out),cpu_limit_seconds=cpu,address_space_limit_bytes=space,alarm_seconds=alarm)
  if expected==0:
   report=R if phase=="owner-v6"else PR;summary=json.loads(out.decode().splitlines()[-1])
   need({k:report["controller"][k]for k in("bytes","sha256")}==pin(model)and{k:report["inputs"][k]for k in("bytes","sha256")}==pin(contents[phase+"/INPUTS.json"]),"actual report controls")
   need({k:summary["report"][k]for k in("bytes","sha256")}==pin(contents[phase+"/REPORT.json"])and summary["status"]==report["status"]and summary["proof"]==report["proof"],"stdout to full actual report")
   need(type(report["started_ns"])is int and type(report["finished_ns"])is int and report["finished_ns"]>report["started_ns"],"raw integer ns retained")
   need(all(report[k]is False for k in("source_gate_executed","compiler_executed","native_executed")),"model-only actual scope")
   row["elapsed_ns"]=report["finished_ns"]-report["started_ns"]
  else:need(out==b"","original killed run has no output; cause is not inferred")
  actual.append(row)
 joined=b"".join(contents["owner-v6/data/COMPLETE_PROOF.part"+str(i)+".b64"][:-1]for i in range(2))
 for i in range(2):unb64(contents["owner-v6/data/COMPLETE_PROOF.part"+str(i)+".b64"])
 compressed=base64.b64decode(joined,validate=True);need(base64.b64encode(compressed)==joined,"full ordered base64 proof")
 need(pin(compressed)=={k:R["proof"]["compressed"][k]for k in("bytes","sha256")},"complete original compressed Owner proof")
 decoded=decompress(compressed,R["proof"]["decoded"]);F=json.loads(decoded);need(enc(F)==decoded,"whole original canonical JSON proof")
 need([x["case_id"]for x in F["results"]]==[1386,1584,1782,1980]and R["cases"]==4 and len(F["visited_functions"])==R["visited_functions"]==327,"complete four-case model and helper closure")
 need(all(F[k]is False for k in("source_gate_executed","compiler_executed","native_executed")),"no native authority in Owner proof")
 need(F["source_index"]==J("owner-v6/INPUTS.json")["source_index"]and{k:F["source_index"][k]for k in("bytes","sha256")}==pin(contents["source/PARENT_SOURCE_INDEX.json"]),"original full ef9b index")
 reference=decompress(unb64(contents["source/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"]),dict(bytes=3637350,sha256="a15287ba30f5681973c8439d2387f104a5ce44c1993c6d0121fd5b82cd91fcd7"));ref=json.loads(reference);refs={r["case_id"]:r for r in ref["rows"]}
 for name,row in F["visited_functions"].items():
  need(name==row["context"]+"__"+row["name"]and pin(row["whole_utf8"].encode())==row["pin"],"whole visited original helper "+name)
 for digest,item in F["whole_memory_objects"].items():
  b=bytes.fromhex(item["hex"]);need(pin(b)==dict(bytes=item["bytes"],sha256=digest),"all complete model Owner buffers")
 for row in F["results"]:
  refrow=refs[row["case_id"]]
  for k in("plan","reference"):need(pin(refrow[k]["whole_utf8"].encode())==row[k],"original exact reference member")
  expected=json.loads(refrow["reference"]["whole_utf8"])["backward"][0]["after"]["root_grad"]["value"]
  need(row["gradient_raw_hex"]==expected["raw_hex"]and row["private_gradient"]["rows"]["version"]["words"][2]==expected["version"]==0,"original first gradient bytes/version")
  need(row["graph"]==2 and row["private_gradient"]["fields"]["200"]==0 and row["public_gradient"]["fields"]["200"]==1 and row["private_gradient"]["fields"]["400"]==row["public_gradient"]["fields"]["400"]>0,"complete private/public gradient binding")
  d=row["first_backward"];need(d["sha256"]in F["whole_memory_objects"]and F["whole_memory_objects"][d["sha256"]]["bytes"]==d["bytes"],"complete first Owner endpoint")
  need(row["steps"]<=2500000,"original per-VM block limit")
 S=J("source/PATCH_SPEC.json");relations={r["name"]:r for r in F["body_relations"]};executed_changes=[];source_bound_only=[]
 for row in S["functions"]:
  a=row["whole_before"];b=row["whole_after"];need(pin(a.encode())==row["before"]and pin(b.encode())==row["after"],"full HIA endpoints")
  for e in row["edits"]:need(a.count(e["before"])==1,"unique HIA edit");a=a.replace(e["before"],e["after"],1)
  need(a==b,"whole HIA forward")
  for e in reversed(row["edits"]):need(a.count(e["after"])==1,"unique HIA reverse");a=a.replace(e["after"],e["before"],1)
  need(a==row["whole_before"],"whole HIA inverse")
  need(relations[row["name"]]["before"]==row["before"]and relations[row["name"]]["after"]==row["after"]and relations[row["name"]]["edits"]==row["edits"],"whole actual source application relation")
  if "runtime__"+row["name"]in F["visited_functions"]:
   need(F["visited_functions"]["runtime__"+row["name"]]["pin"]==row["after"],"actual visited HIA postimage");executed_changes.append(row["name"])
  else:source_bound_only.append(row["name"])
 for row in S["new_functions"]:need(pin(row["whole_after"].encode())==row["after"]==F["visited_functions"]["runtime__"+row["name"]]["pin"],"actual new helper whole body")
 need(pin(contents["owner-v6/VM.original.py"])=={k:F["vm"][k]for k in("bytes","sha256")}and pin(contents["owner-v6/TOKEN_CACHE.py"])=={k:F["lexical_cache"]["controller"][k]for k in("bytes","sha256")}and pin(contents["owner-v6/NAMESPACE_PRIMITIVES.py"])=={k:F["primitive_projection"]["controller"][k]for k in("bytes","sha256")},"complete exact model controllers")
 P=J("protocol-v4/COMPLETE_PROOF.json");need(pin(contents["protocol-v4/COMPLETE_PROOF.json"])=={k:PR["proof"][k]for k in("bytes","sha256")},"complete actual protocol proof")
 need((len(P["parser"]),len(P["backward"]),len(P["literal"]))==(PR["parser_controls"],PR["backward_controls"],PR["literal_controls"])==(58,336,408),"all original protocol populations")
 need({x["role"]for x in P["parser"]}=={"matching","canonical"}and not PR["owner_validated"],"two original decoders; protocol alone is not Owner proof")
 for role in("matching","canonical"):need(pin(contents["source/"+role+"_native.py"])=={k:PR["native_modules"][role][k]for k in("bytes","sha256")},"full original native decoder")
 a,b=inverse(J("controls/OWNER_V5_TO_V6_WHOLE_INVERSE.json"));need(a.encode()==contents["owner-v5-failed/MODEL.py"]and b.encode()==contents["owner-v6/MODEL.py"],"actual Owner control lineage")
 a,b=inverse(J("controls/PROTOCOL_V3_TO_V4_WHOLE_INVERSE.json"));c,d=inverse(J("controls/PROTOCOL_V4_DESKTOP_LOCATOR_INVERSE.json"));need(b==c and d.encode()==contents["protocol-v4/MODEL.py"],"exact protocol control and one output locator")
 X=J("controls/OWNER_V5_TO_V6_DECLARATION_INVERSE.json");A=json.loads(X["whole_before_utf8"]);B=json.loads(X["whole_after_utf8"])
 need(A==J("owner-v5-failed/INPUTS.json")and B==J("owner-v6/INPUTS.json"),"actual unchanged declaration semantics with complete original raw bytes retained")
 print(json.dumps(dict(status="PASS_COMPLETE_READONLY_ARCHIVE",files=len(contents)+2,owner_cases=4,complete_owner_helpers=327,executed_changed_functions=executed_changes,applied_but_not_visited_functions=source_bound_only,protocol_counts=[58,336,408],actual=actual,source_gate_executed=False,compiler_executed=False,native_executed=False,model_executed_by_reader=False,repeat_owner_followup_complete=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
