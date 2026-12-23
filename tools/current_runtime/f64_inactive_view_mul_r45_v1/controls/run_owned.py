#!/usr/bin/env python3
"""Own all descendants for the fixed leaf-view rebase16 native controller."""
import argparse,hashlib,json,os,sys,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repository",type=Path,required=True);p.add_argument("--client",type=Path,required=True);p.add_argument("--binary",type=Path,required=True);p.add_argument("--expected-image-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 for path in(a.repository,a.client,a.binary,a.output):assert path.is_absolute()
 here=Path(__file__).resolve().parent;out=a.output.with_name(a.output.name+"-supervision");out.mkdir(mode=0o700)
 sp=a.repository/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";raw=sp.read_bytes();assert pin(raw)=={"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
 s=types.ModuleType("leafview_rebase16_owned_supervisor");s.__file__=str(sp);exec(compile(raw,str(sp),"exec"),s.__dict__)
 argv=[sys.executable,"-I","-S","-B",str(here/"native.py"),"--client",str(a.client),"--binary",str(a.binary),"--expected-image-sha256",a.expected_image_sha256,"--output",str(a.output)]
 put(out/"request.json",{"argv":argv,"supervisor":pin(raw),"native_controller":pin((here/"native.py").read_bytes()),"timeout_seconds":1200})
 with(out/"stdout").open("xb")as stdout,(out/"stderr").open("xb")as stderr:r=s.supervise(argv,stdout,stderr,1200)
 put(out/"process.json",r)
 assert not r["timed_out"]and all(r.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
 rp=a.output/"report.json";report=json.loads(rp.read_bytes())if rp.exists()else None
 result={"exit_code":r["exit_code"],"entry_streams_closed":stdout.closed and stderr.closed,"report":None if report is None else pin(rp.read_bytes()),"status":None if report is None else report["status"],"cases":None if report is None else report["cases"],"passed":None if report is None else report["passed"],"failed":None if report is None else report["failed"],"lifetime_passed":None if report is None else report["lifetime_passed"],"wire_replay_passed":None if report is None else report["wire_replay_passed"],"stdout":pin((out/"stdout").read_bytes()),"stderr":pin((out/"stderr").read_bytes())}
 put(out/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True);raise SystemExit(r["exit_code"])
if __name__=="__main__":main()
