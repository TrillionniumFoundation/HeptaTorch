import hashlib,json,os,resource,subprocess,time,zlib
from pathlib import Path
R=Path("/tmp/heptatorch-root-owner-journal-page-cache-v12-recovery-v1")
S=Path("/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def limits():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
cmd=["python3","-I","-S","-B",str(R/"v11-original/CHECK_QUERY_JOURNAL_WORD_COPY.py"),"--runtime",str(S/"runtime.hepta"),"--old-owner",str(S/"units/owners.hepta"),"--new-owner",str(R/"v11-original/owners.after.hepta"),"--output",str(R/"v11-recomputed")]
start=time.monotonic()
try:
 p=subprocess.run(cmd,capture_output=True,timeout=120,preexec_fn=limits);code=p.returncode;out=p.stdout;err=p.stderr;timeout=False
except subprocess.TimeoutExpired as e:
 code=None;out=e.stdout or b"";err=e.stderr or b"";timeout=True
(R/"v11-recomputed.stdout").write_bytes(out);(R/"v11-recomputed.stderr").write_bytes(err)
report={"schema":"heptatorch.recovery.independent-v11-prior-model.v1","command":cmd,"exit_code":code,"timed_out":timeout,"elapsed_seconds":time.monotonic()-start,"stdout":pin(out),"stderr":pin(err),"limits":{"CPU_seconds":90,"wall_seconds":120,"address_space_bytes":2<<30,"nice":19},"native_execution":False}
(R/"V11_RECOMPUTE_PROCESS.json").write_bytes(enc(report))
assert code==0 and not timeout and not err,report
packed=(R/"v11-recomputed/COMPLETE_PROOF.json.zlib").read_bytes()
assert pin(packed)=={"bytes":29411,"sha256":"e797d8ed760bad4780f1cae0ae216929fe2dce09599d867392f3457c8635fae1"},pin(packed)
d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail
assert pin(raw)=={"bytes":1632463,"sha256":"07cca44062bb1a45a46277a5ba7e466907b4753299454ba0436bd3a1375ea6c0"},pin(raw)
report["complete_newly_recomputed_proof_matches_original_pin"]=True
(R/"V11_RECOMPUTE_PROCESS.json").write_bytes(enc(report))
print(json.dumps({"v11_original_proof_recomputed":True,"elapsed":report["elapsed_seconds"]}),flush=True)
q=subprocess.run(["python3","-I","-S","-B",str(R/"RUN_RECOVERED_MODEL.py")],timeout=140)
raise SystemExit(q.returncode)
