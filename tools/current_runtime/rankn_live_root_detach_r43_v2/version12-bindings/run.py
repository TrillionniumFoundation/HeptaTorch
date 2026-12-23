import argparse,hashlib,json,os,sys,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/public_tensor_version_r43_v1/version12"
p=argparse.ArgumentParser();p.add_argument("--kind",choices=("baseline","candidate"),required=True);a=p.parse_args()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,x):
 b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
native=P/"native.py";assert pin(native.read_bytes())=={"bytes":19064,"sha256":"679d6df4e561ca1327f08cf1255da6e4853a2d207771c60d95a92729d1c357e3"}
assert pin((P/"VERSION12_NATIVE_INPUTS.json").read_bytes())=={"bytes":1738,"sha256":"1c8d8e3e7b6b4fa7e4523e1e9d17468c81efa2873a1b6cb47732a3c27395d519"}
client=R/("build/public-gradfn-mul5-client-r43-v1"if a.kind=="baseline"else"build/public-version-client-r43-v1")
index=R/("tools/current_runtime/public_grad_fn_r43_v1/mul5/after-index.json"if a.kind=="baseline"else"tools/current_runtime/public_tensor_version_r43_v1/after-index.json")
expected={"baseline":"0335573c6b8198f0ad2ae5c5d336ecdb7f57c5f984c6cc611b2fc2e165a005da","candidate":"9e46a0882e3116f234b7722f3419b301813ef3a556f214591c152a9c9ec479ff"}[a.kind]
assert pin(index.read_bytes())=={"bytes":1786,"sha256":expected};modules=json.loads(index.read_bytes());assert len(modules)==14 and {p.name for p in (client/"heptatorch").iterdir()}==set(modules)
assert {name:pin((client/"heptatorch"/name).read_bytes())for name in modules}==modules
out=R/("build/public-version12-"+a.kind+"-live-root-detach-r2");outer=Path(str(out)+"-supervision");outer.mkdir(mode=0o700)
argv=[sys.executable,"-I","-S","-B",str(native),"--client",str(client),"--binary",str(R/"build/native-live-root-detach-v6-r2-cold/heptatorch"),"--expected-image-sha256","0dc64d79fa11efdb3c2965d4dae11bb818545016768e425c9f860cb32e48c978","--output",str(out)]
sup=R/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";raw=sup.read_bytes();assert pin(raw)=={"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
m=types.ModuleType("public_version12_owned");m.__file__=str(sup);exec(compile(raw,str(sup),"exec"),m.__dict__)
put(outer/"invocation.json",{"argv":argv,"controller":pin(Path(__file__).read_bytes()),"runner":pin(native.read_bytes()),"client_index":pin(index.read_bytes()),"supervisor":pin(raw),"timeout_seconds":600})
os.chdir(outer)
with(outer/"stdout").open("xb")as stdout,(outer/"stderr").open("xb")as stderr:receipt=m.supervise(argv,stdout,stderr,600)
put(outer/"supervision.json",receipt)
assert receipt["timed_out"]is False and all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
rp=out/"report.json";report=json.loads(rp.read_bytes())if rp.exists()else None
summary={"exit_code":receipt["exit_code"],"entry_streams_closed":stdout.closed and stderr.closed,"report":pin(rp.read_bytes())if rp.exists()else None,"qualification":None if report is None else {k:report[k]for k in("status","cases","passed","failed","lifetime_passed","wire_replay_passed","all_inputs_unchanged")}}
put(outer/"report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(receipt["exit_code"])
