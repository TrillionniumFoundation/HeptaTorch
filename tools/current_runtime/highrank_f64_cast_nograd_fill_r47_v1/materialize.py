"""Reconstruct high-rank F64 cast no-grad fill admission and verify the complete recorded evidence."""
import argparse,ast,base64,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"regular path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def put(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"regular output");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output readback")
def module(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),str(path),"exec"),m.__dict__);return m
def evidence(here):
 ix=json.loads(read(here/"evidence/ARCHIVE_INDEX.json"));packed=b""
 for row in ix["parts"]:
  b=read(here/rel(row["name"]));need(pin(b)==row["identity"],"complete compressed part");packed+=base64.b64decode(b,validate=True)
 need(pin(packed)==ix["compressed"],"whole compressed archive")
 d=zlib.decompressobj();raw=d.decompress(packed,ix["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==ix["decoded"],"bounded complete archive decode")
 strings=json.loads(raw);need(set(strings)==set(ix["members"]),"exact evidence members")
 files={n:s.encode()for n,s in strings.items()}
 for n,b in files.items():need(pin(b)==ix["members"][n],"whole evidence file "+n)
 return files
def actual(a,expected):
 six=a["whole_six_utf8"];need(set(six)==set(a["six"])=={"request.json","stdin.bin","exit.json","exit.witness.json","stdout.log","stderr.log"},"six original records")
 b={n:v.encode()for n,v in six.items()}
 for n,v in b.items():need(pin(v)==ident(a["six"][n]),"whole original raw "+n)
 r=json.loads(b["request.json"]);e=json.loads(b["exit.json"]);w=json.loads(b["exit.witness.json"]);s=a["api_status"]
 for x in(r,e,w,s):need(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"],"actual job and nonce")
 need(w["exit_sha256"]==pin(b["exit.json"])["sha256"],"terminal witness")
 for k,v in expected["request"].items():need(r[k]==v,"original execution request "+k)
 need(pin(b["stdin.bin"])==expected["stdin"],"original full input")
 need(r["stdin_path"]==a["six"]["stdin.bin"]["path"],"original stdin path")
 for x in(e,s):
  need(x["exit_code"]==expected["exit_code"]and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"actual full terminal")
  for n in("stdout","stderr"):need(x["log_synced"][n]and not x["log_truncated"][n]and x["log_errors"][n]is None and x["log_bytes"][n]==dict(seen=len(b[n+".log"]),stored=len(b[n+".log"])),"whole durable logs")
 need(s["terminal_publication_confirmed"]and s["automatic_retry"]is False and a["api_streams"]["job_id"]==a["job_id"],"actual API completion")
 for n in("stdout","stderr"):
  v=a["api_streams"][n];need(v["offset"]==0 and v["eof"]and v["size"]==v["next_offset"]==len(b[n+".log"])and bytes.fromhex(v["bytes_hex"])==v["text"].encode()==b[n+".log"],"whole API byte streams")
 need(not b["stderr.log"],"empty actual stderr")
 return json.loads(b["stdout.log"].splitlines()[-1])

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"owned_rankn_existing_public_handle_r47_v2").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");manifest=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package population")
 for n,e in manifest["files"].items():need(pin(read(here/rel(n)))==e,"whole package "+n)
 dep=json.loads(read(here/"PARENT.json"));need(len(dep["files"])==56,"fixed published parent56")
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"exact parent members")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"whole frozen parent "+n)
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source-only materialization")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no numerical fallback")
 sys.addaudithook(audit)
 out.mkdir(parents=True);pm=module("fixed_accumulator_parent",parent/"materialize.py");argv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"original complete parent materialization")
 finally:sys.argv=argv
 put(out/"PARENT.stdout.log",log.getvalue().encode())
 endpoints=json.loads(read(here/"SOURCE_ENDPOINTS.json"));spec=json.loads(read(here/"source/TRANSFORM_SPEC.json"));dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={}
 for g,d in dirs:
  need(len(endpoints["before"][g])==len(endpoints["after"][g])==(82 if g=="source82"else 14)and set(endpoints["before"][g])==set(endpoints["after"][g]),"all source/client members")
  before[g]={}
  for n,e in endpoints["before"][g].items():
   b=read(out/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"complete frozen parent endpoint");before[g][n]=b
 builder=module("fixed_accumulator_builder",out/"parent"/"candidate"/"source82"/"tools/current_runtime/build.py")
 transform=module("complete_accumulator_transform",here/"source/APPLY.py")
 root=out/"parent"/"candidate"/"source82"/"tools/current_runtime/source"
 changed,proof=transform.apply(before["source82"],builder,spec,root)
 after=dict(source82=changed,client14=before["client14"],canonical_client14=before["canonical_client14"])
 need(proof["counts"]==endpoints["counts"]and builder.LIMITS==endpoints["limits"],"exact complete typed endpoint")
 for g,d in dirs:
  for n,b in after[g].items():
   need(pin(b)==endpoints["after"][g][n],"complete candidate endpoint")
   if g!="source82":need(b==before[g][n],"all28 clients unchanged");ast.parse(b,n)
   put(out/"candidate"/d/rel(n),b)
 records=evidence(here);expected=json.loads(records["EXPECTED_ACTUALS.json"]);authorities=json.loads(records["ACTUALS.json"])
 need(set(authorities)==set(expected)=={"static","cold","native3043","delta3043","readback3043"},"all five actual stages")
 terminal={n:actual(authorities[n],expected[n])for n in expected}
 S=json.loads(records["SOURCE_INDEX.json"]);SR=json.loads(records["STATIC_REPORT.json"]);SH=json.loads(records["STATIC_HANDOFF.json"])
 for g,d in dirs:need({n:ident(e)for n,e in S[g].items()}==endpoints["after"][g],"actual source110 equality")
 need(SR["counts"]==endpoints["counts"]and SR["whole_source_inverse"]and SR["matching_client14_unchanged"]and SR["canonical_client14_unchanged"],"actual source and inverse")
 need(pin(records["STATIC_REPORT.json"])==ident(SH["report"])and terminal["static"]["report"]==SH["report"],"complete actual static report")
 CR=json.loads(records["COLD_REPORT.json"]);CH=json.loads(records["COLD_HANDOFF.json"]);J=json.loads(records["ORIGINAL65.json"])
 need(pin(records["COLD_REPORT.json"])==ident(CH["report"])and pin(records["ORIGINAL65.json"])==ident(CH["original65"]),"complete actual cold records")
 need(terminal["cold"]["report"]==CH["report"]and terminal["cold"]["native"]==CH["native"]==CR["native"],"same actual cold image")
 need(CR["changed_objects"]==["resize_inplace_storage_v1"]and CR["unchanged_objects"]==63 and CR["all65_products_fully_reread"]and CR["all_clients_unchanged"],"one changed object and63 unchanged")
 need(len(J["units"])==J["units_planned"]==64 and len(J["processes"])==len(CR["children"])==65 and J["limits"]==builder.LIMITS,"all original64 plus linker")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False and J["complete_core_bodies_matched"]==4444 and J["link_exit"]==0,"complete original cold state")
 need(J["native_bytes"]==CH["native"]["bytes"]<=builder.LIMITS["image_bytes"]and J["native_sha256"]==CH["native"]["sha256"],"original image limit")
 for p in J["processes"]:need(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["stderr_bytes"]==0,"all65 complete child exits")
 N=json.loads(records["NATIVE3043_REPORT.json"]);D=json.loads(records["DELTA3043_REPORT.json"]);R=json.loads(records["READBACK3043_REPORT.json"])
 need(pin(records["NATIVE3043_REPORT.json"])==ident(terminal["native3043"]["report"])and pin(records["DELTA3043_REPORT.json"])==ident(terminal["delta3043"]["report"])and pin(records["READBACK3043_REPORT.json"])==ident(terminal["readback3043"]["report"]),"whole original3043 reports")
 need(N["native"]==CH["native"]==R["native"]and N["counts"]==D["counts"][1]==R["counts"],"same actual native and complete3043 counts")
 need(N["counts"]==dict(cases=3043,observed=3043,matched=175,mismatched=2868,fields=5302,values=384,errors=2659),"exact observed original result")
 need(N["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and authorities["native3043"]["actual_exit_code"]==1,"preserved semantic failure")
 need(D["counts"][0]["matched"]==173 and len(D["newly_matched"])==2 and D["matched_to_mismatched"]==[]and D["changed_observations"]==2 and D["unchanged_observations"]==3041 and len(D["all_changed_case_records"])==2,"complete observed delta")
 need(R["complete_frames"]==239635 and R["owner_reads"]==12957 and R["artifacts_fully_read"]==17015 and R["watched_inputs_fully_read"]==480 and R["all48_children_exit0"],"full original frame and Owner readback")
 need(len(R["batches"])==24 and all(b["all84_and_all8_redecoded"]and b["whole_wire_replay_equal"]and b["both_processes_exit0"]and b["descriptor_only_after_release"]for b in R["batches"]),"all24 original batches")
 need(R["native_report"]==terminal["native3043"]["report"]and R["delta"]==terminal["delta3043"]["report"]and R["native_actual_job"]==authorities["native3043"]["job_id"],"actual native/delta/readback linkage")
 state=json.loads(read(here/"QUALIFICATION.json"));need(state["full_SOURCE_admission"]is None and state["full_PyTorch_qualification"]is None,"full qualification remains open")
 for g,d in dirs:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"whole final reread")
 put(out/"SOURCE_INVERSE_REPORT.json",encode(proof))
 result=dict(status="PASS_HIGHRANK_F64_CAST_NOGRAD_FILL_SOURCE_AND_RECORDED_EVIDENCE",counts=proof["counts"],source_files=82,client_files=28,changed_functions=proof["changed_functions"],unchanged_functions=4443,whole_source_inverse=True,original14_limits=builder.LIMITS,recorded_native=CH["native"],recorded3043=N["counts"],newly_matched=2,matched_to_mismatched=0,recorded_frames=239635,recorded_owner_reads=12957,raw_frame_files_in_package=False,compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
 put(out/"MATERIALIZATION_REPORT.json",encode(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
