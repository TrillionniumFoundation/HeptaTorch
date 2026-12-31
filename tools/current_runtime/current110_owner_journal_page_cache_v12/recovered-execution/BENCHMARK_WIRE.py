#!/usr/bin/env python3
"""Diagnostic canonical/Owner-page-cache replay of all exact original copy112 wire inputs."""
import argparse,hashlib,json,os,resource,signal,subprocess,time,zipfile
from pathlib import Path
ZIPPIN=(73749709,"aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd")
IMAGES={"baseline":("native/result/cold/heptatorch",16756736,"8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d"),"candidate":("explicit-local-owner-bulk-image",16777216,"bc824faca1e8792e3761e384e2605847bbd532602f2bfc9f035798f2d7c3e423")}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(x):return (json.dumps(x,sort_keys=True,separators=(",",":"))+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"create-only readback")
def timeout(signum,frame):raise TimeoutError("original 330 second worker wall bound")
def spawn_native(argv,si,so,se,env):
 actions=[(os.POSIX_SPAWN_DUP2,si.fileno(),0),(os.POSIX_SPAWN_DUP2,so.fileno(),1),(os.POSIX_SPAWN_DUP2,se.fileno(),2)]
 return os.posix_spawn(argv[0],argv,env,file_actions=actions,setpgroup=0)
def main():
 p=argparse.ArgumentParser();p.add_argument("--zip",required=True,type=Path);p.add_argument("--native",required=True,type=Path);p.add_argument("--output",required=True,type=Path);p.add_argument("--rounds",type=int,default=2);p.add_argument("--preflight-one-pair",action="store_true");a=p.parse_args()
 need(1<=a.rounds<=5,"bounded repetitions");need(not a.output.exists() and not a.output.is_symlink(),"fresh diagnostic directory")
 h=hashlib.sha256();n=0
 with a.zip.open("rb") as f:
  for b in iter(lambda:f.read(1048576),b""):n+=len(b);h.update(b)
 need((n,h.hexdigest())==ZIPPIN,"complete actual artifact")
 a.output.mkdir();(a.output/"images").mkdir();(a.output/"inputs").mkdir();(a.output/"samples").mkdir();samples=[];input_rows=[]
 start=time.monotonic();os.nice(19);resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));signal.signal(signal.SIGALRM,timeout);signal.alarm(330)
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LANG":"C","TZ":"UTC"}
 try:
  with zipfile.ZipFile(a.zip) as z:
   images={}
   for label,(member,size,sha) in IMAGES.items():
    b=a.native.read_bytes() if label=="candidate" else z.read(member);need(pin(b)==dict(bytes=size,sha256=sha),"exact original baseline or separately compiled Owner-page-cache image");target=a.output/"images"/label;put(target,b);target.chmod(0o500);images[label]=target
   names=sorted(n for n in z.namelist() if n.startswith("capacity-copy112/result/actual/") and n.endswith("/native/transport.json"))
   need(len(names)==112 and [int(n.split("/")[3].split("-")[0]) for n in names]==list(range(112)),"entire original112 capture population")
   cases=[]
   for name in names:
    T=json.loads(z.read(name));need(T["clean_eof"] and T["process_stopped"] and T["exit_code"]==0 and T["error"] is None and not T["cleanup_errors"] and not T["automatic_request_retry"],"original successful stopped capture")
    root=name.rsplit("/",1)[0];req=z.read(root+"/requests.frames.bin");res=z.read(root+"/responses.frames.bin")
    need(pin(req)==T["requests.frames.bin"] and pin(res)==T["responses.frames.bin"] and T["completed_frames"]==T["attempted_frames"],"full original requests/responses")
    cid=name.split("/")[3];ip=a.output/"inputs"/(cid+".requests.bin");put(ip,req);cases.append((cid,ip,res,T["completed_frames"],root));input_rows.append(dict(case=cid,original_path=root,request=pin(req),response=pin(res),frames=T["completed_frames"]))
   put(a.output/"INPUTS.json",enc(input_rows))
   if a.preflight_one_pair:cases=[cases[18]]
   for roundno in range(a.rounds if not a.preflight_one_pair else 1):
    for caseno,(cid,ip,expected,frames,original) in enumerate(cases):
     order=["baseline","candidate"] if (roundno+caseno)%2==0 else ["candidate","baseline"]
     for label in order:
      tag="%02d-%s-%s"%(roundno,cid,label);op=a.output/"samples"/(tag+".stdout");ep=a.output/"samples"/(tag+".stderr");child=None
      t=time.perf_counter_ns()
      try:
       with ip.open("rb") as si,op.open("xb") as so,ep.open("xb") as se:
        child=spawn_native([str(images[label])],si,so,se,env)
        pid,status,ru=os.wait4(child,0);returncode=os.waitstatus_to_exitcode(status);child=None
       wall=time.perf_counter_ns()-t;out=op.read_bytes();err=ep.read_bytes()
       row=dict(round=roundno,case=cid,endpoint=label,pid=pid,exit_code=returncode,wall_ns=wall,user_cpu_seconds=ru.ru_utime,system_cpu_seconds=ru.ru_stime,maxrss_KiB=ru.ru_maxrss,minor_faults=ru.ru_minflt,major_faults=ru.ru_majflt,voluntary_switches=ru.ru_nvcsw,involuntary_switches=ru.ru_nivcsw,frames=frames,request=input_rows[int(cid.split("-")[0])]["request"],stdout=pin(out),stderr=pin(err),original_capture=original,whole_original_response_equal=out==expected)
       samples.append(row);put(a.output/"samples"/(tag+".json"),enc(row))
       need(returncode==0 and out==expected and err==b"","whole native response/exit/stderr")
      except BaseException:
       if child is not None:
        try:os.killpg(child,signal.SIGKILL)
        except ProcessLookupError:pass
        try:os.wait4(child,0)
        except ChildProcessError:pass
       raise
 finally:
  signal.alarm(0);put(a.output/"COMPLETE_SAMPLES.json",enc(samples))
 totals={}
 for label in IMAGES:
  S=[x for x in samples if x["endpoint"]==label]
  totals[label]=dict(samples=len(S),frames=sum(x["frames"] for x in S),wall_ns=sum(x["wall_ns"] for x in S),user_cpu_seconds=sum(x["user_cpu_seconds"] for x in S),system_cpu_seconds=sum(x["system_cpu_seconds"] for x in S),maxrss_KiB=max(x["maxrss_KiB"] for x in S))
 report=dict(schema="owner-journal.word-copy.same-input-native-cost.v1",status="PASS_EXACT_NATIVE_WIRE_PAIR_PREFLIGHT" if a.preflight_one_pair else "PASS_ALL112_ORIGINAL_WIRES_BOTH_IMAGES_DIAGNOSTIC",diagnostic_only=True,qualification=False,active_PROFILE_modified=False,original_artifact=ZIPPIN,rounds=1 if a.preflight_one_pair else a.rounds,cases=len(cases),samples=len(samples),totals=totals,elapsed_seconds=time.monotonic()-start,environment=env,limits=dict(worker_wall_seconds=330,local_address_space_bytes=4<<30,nice=19,aggregate_cgroup_limits_verified=False),note="Recorded process CPU/wall/RSS accounting only. Native peak allocation is not inferred from inherited RSS high-water records. Regular-file replay excludes Python tensor/Owner capture overhead. The baseline comes from the fixed original capacity-application archive; the candidate is the independently compiled Owner-page-cache image. No full application or original3043 qualification is transferred.")
 put(a.output/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
