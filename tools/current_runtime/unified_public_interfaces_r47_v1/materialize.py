"""Reconstruct both unified Python transport clients and replay their exact composition checks."""
import argparse,base64,hashlib,json,os,stat,sys,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def stable(p):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"regular absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input");return b
def safe_rel(n):
 p=Path(n);need(not p.is_absolute()and ".."not in p.parts and str(p)==n,"relative member");return p
def actual(a,expected):
 names={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 need(set(a["six"])==set(a["whole_six_utf8"])==names,"complete original actual records")
 raw={n:s.encode()for n,s in a["whole_six_utf8"].items()}
 for n,b in raw.items():need(pin(b)==ident(a["six"][n]),"full actual record "+n)
 r=json.loads(raw["request.json"]);e=json.loads(raw["exit.json"]);w=json.loads(raw["exit.witness.json"]);s=a["api_status"];streams=a["api_streams"]
 for x in(r,e,w,s,streams):need(x["job_id"]==a["job_id"],"actual job")
 for x in(r,e,w,s):need(x["launch_nonce"]==a["nonce"],"actual nonce")
 need(w["exit_sha256"]==pin(raw["exit.json"])["sha256"],"terminal witness")
 for x in(e,s):
  need(x["exit_code"]==0 and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"actual complete success")
  need(not any(x["log_truncated"].values())and all(x["log_synced"].values())and not any(x["log_errors"].values()),"durable complete streams")
  for n in("stdout","stderr"):need(x["log_bytes"][n]==dict(seen=len(raw[n+".log"]),stored=len(raw[n+".log"])),"actual stream lengths")
 need(s["state"]=="succeeded"and s["terminal_publication_confirmed"],"published actual exit")
 for k in("executable","args","cwd","env","timeout_seconds","memory_max_bytes"):need(r[k]==expected[k],"original launch "+k)
 need(r["nice"]==0 and r["cpu_quota_percent"]is None and expected["stdin"].encode()==raw["stdin.bin"],"original whole request")
 for n in("stdout","stderr"):
  v=streams[n];need(v["offset"]==0 and v["next_offset"]==v["size"]==len(raw[n+".log"])and v["eof"],"complete API stream")
  need(bytes.fromhex(v["bytes_hex"])==v["text"].encode()==raw[n+".log"],"raw/API stream equality")
 need(not raw["stderr.log"],"empty original stderr")
 return json.loads(raw["stdout.log"].splitlines()[-1])
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 here=Path(__file__).absolute().parent;out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents,"new separate output")
 manifest=json.loads(stable(here/"PACKAGE_MANIFEST.json"));files={}
 for n,e in manifest["files"].items():
  b=stable(here/safe_rel(n));need(pin(b)==e,"whole package file "+n);files[n]=b
 need(set(str(p.relative_to(here))for p in here.rglob("*")if p.is_file())==set(files)|{"PACKAGE_MANIFEST.json"},"exact package membership")
 correction=json.loads(files["MATERIALIZER_CORRECTION.json"])
 prior=correction["whole_before_utf8"];current=correction["whole_after_utf8"]
 need(prior.encode()!=current.encode()and current.encode()==files["materialize.py"],"explicit complete materializer correction")
 made=prior
 for e0 in correction["edits"]:need(made.count(e0["before"])==1,"unique correction preimage");made=made.replace(e0["before"],e0["after"],1)
 need(made==current,"whole corrected materializer")
 for e0 in reversed(correction["edits"]):need(made.count(e0["after"])==1,"unique correction inverse");made=made.replace(e0["after"],e0["before"],1)
 need(made==prior,"complete original materializer preserved")
 failure=json.loads(files["PRESERVED_DECLARED_CLI_V1_FAILURE.json"]);fa=failure["actual"];rawfail={n:s.encode()for n,s in fa["whole_six_utf8"].items()}
 need(set(rawfail)==set(fa["six"])=={"request.json","exit.json","exit.witness.json","stdout.log","stderr.log"},"complete original five-file no-stdin failure")
 for n,b0 in rawfail.items():need(pin(b0)==ident(fa["six"][n]),"whole original failed file")
 fr=json.loads(rawfail["request.json"]);fe=json.loads(rawfail["exit.json"]);fw=json.loads(rawfail["exit.witness.json"]);fs=fa["api_status"]
 for x in(fr,fe,fw,fs):need(x["job_id"]==fa["job_id"]and x["launch_nonce"]==fa["nonce"],"actual original failure identity")
 need(fw["exit_sha256"]==pin(rawfail["exit.json"])["sha256"],"failed terminal witness")
 for x in(fe,fs):
  need(x["exit_code"]==1 and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"actual complete failed CLI")
  need(not any(x["log_truncated"].values())and all(x["log_synced"].values())and not any(x["log_errors"].values()),"failed durable streams")
  for n in("stdout","stderr"):need(x["log_bytes"][n]==dict(seen=len(rawfail[n+".log"]),stored=len(rawfail[n+".log"])),"failed original stream lengths")
 for k in("executable","args","cwd","env","timeout_seconds","memory_max_bytes"):need(fr[k]==failure["request"][k],"original failed launch")
 need("stdin_path"not in fr and fr["nice"]==0 and fr["cpu_quota_percent"]is None,"original no-stdin failure context")
 for n in("stdout","stderr"):
  x=fa["api_streams"][n];need(x["offset"]==0 and x["next_offset"]==x["size"]==len(rawfail[n+".log"])and x["eof"],"failed full API ranges")
  need(bytes.fromhex(x["bytes_hex"])==x["text"].encode()==rawfail[n+".log"],"failed API/raw equality")
 need(not rawfail["stdout.log"]and b"ValueError: all original static interface facts"in rawfail["stderr.log"],"retained tuple/list validation failure")
 ar=json.loads(files["ARCHIVE_INDEX.json"]);packed=b"".join(base64.b64decode(files[n],validate=True)for n in ar["parts"]);need(pin(packed)==ar["compressed"],"whole compressed archive")
 payload=zlib.decompress(packed);need(pin(payload)==ar["decoded"],"whole decoded archive");R=json.loads(payload)
 records={n:v.encode()for n,v in R["records"].items()};I=R["source_index"];DI=R["default_index"];proof=R["complete_proof"]
 for g in("client14","canonical_client14"):
  need(len(I[g])==len(DI[g])==14,"both complete client roles")
  for n,e in I[g].items():
   b=proof["before"][g][n].encode();need(pin(b)==ident(e),"original whole client");need(e["path"]not in records or records[e["path"]]==b,"consistent original path");records[e["path"]]=b
  for n,e in DI[g].items():
   b=proof["default"][g][n].encode();need(pin(b)==ident(e),"default whole client");need(e["path"]not in records or records[e["path"]]==b,"consistent default path");records[e["path"]]=b
 def read(e):
  need(e["path"]in records,"archived input only");b=records[e["path"]];need(pin(b)==ident(e),"archived complete input");return b
 S=json.loads(read(R["composition_spec"]));m=types.ModuleType("_portable_unified_composer");m.__file__=str(here/"source/COMPOSE.py");sys.modules[m.__name__]=m;exec(compile(files["source/COMPOSE.py"],m.__file__,"exec"),m.__dict__)
 final,fact,recomputed=m.compose(read,I,S);need(recomputed==proof,"entire forward/inverse proof recomputed")
 need(enc(fact)==enc(R["static_facts"]["facts"]),"all original static interface facts")
 H=R["handoff"];need(H["source_index"]==R["source_index_entry"]and H["native"]["sha256"]=="822e0ca384990635b30bf2ee9ec1407cfaee7501c4ee24744f94c27eea2c9c35","recorded source/native identity")
 endpoints=R["effective_index"]
 for g in final:
  for n,b in final[g].items():need(pin(b)==ident(endpoints[g][n]),"exact final interface file")
 t=actual(R["composition_actual"],R["composition_request"]);need(t["handoff"]==R["handoff_entry"]and t["control_cases"]==320,"actual original composition")
 u=actual(R["controls_actual"],R["controls_request"]);need(u["status"]=="PASS_STATIC_UNIFIED_FULL3043_INTERFACE_PREPARATION_ONLY","actual original unchanged-population controls")
 out.mkdir(parents=True,exist_ok=False)
 def put(n,b):
  p=out/safe_rel(n);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(stable(p)==b,"complete materialization readback")
 for g,entries in final.items():
  for n,b in entries.items():put(g+"/"+n,b)
 put("COMPOSITION_FACT.json",enc(fact))
 report=dict(status="PASS_UNIFIED_PUBLIC_CLIENT_SOURCE_AND_RECORDED_STATIC_CHECKS",client_files=28,whole_forward_inverse=True,default_integer_graph_two_orders_equal=True,legacy_owned_ToCopy25_single_class=True,strided_saved_None_preserved=True,canonical_seed_control_cases=320,recorded_static_jobs=[R["composition_actual"]["job_id"],R["controls_actual"]["job_id"]],source_index_recorded=H["source_index"],native_identity_recorded=H["native"],HIA_sources_reconstructed=False,compiler_executed=False,native_executed=False,Torch_executed=False,original3043_qualification=None,original1208_qualification=None,original2582_qualification=None,full_SOURCE_admission=None,full_PyTorch_qualification=None,default_profile_changed=False)
 put("MATERIALIZATION_REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
