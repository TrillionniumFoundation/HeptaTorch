"""Install15 complete genuine-bound readonly controls; execute no verifier."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-readonly-machine-controls-v1","bundle":{"bytes":416569,"sha256":"93a2e9968ab9578b89f56843f9eb1385c704311dab91aa15cfbcecab0644f0a5"},"files":{"READONLY_BINDING_FACTORY.py":{"bytes":29692,"sha256":"92ecd61e60a1b31d34252f0925fc68535240deaf9f15fb88b7fe3c6dcffdb585","git_blob":"17c444e971f6dd8873f0e2393c82257402078d78"},"FACTORY_REQUEST.ready.json":{"bytes":5906,"sha256":"ca15ab94c8ff96f9ec202168313fc878999a31d847d4ccbfbb7763d2214f3e60","git_blob":"83cb39d55a32fa96ee2dd547af7b2f7cd9f773ca"},"CURRENT_READONLY_MACHINE_BINDING.py":{"bytes":9665,"sha256":"624b6a8554547468385ba635dc135e18dfaa976a6a48ad8c8e9fb1a5b772b736","git_blob":"0d405c738d8c3627fcb93e11886071f7086bc3e7"},"READONLY_REQUEST.ready.json":{"bytes":1952,"sha256":"dced7ef13408fe469bddaf9469b43752fedbf2f3932b98da2a0f24955a694a02","git_blob":"e982ddf2e704f8597e4d3e52e0e20116b5d3a643"},"READONLY_WHOLE_INVERSE.json":{"bytes":31331,"sha256":"742ee3baf6dfe5fd6cc0933781fc6e4c5809302678d88172675efe894aa47e3e","git_blob":"8b38861ac86df30331cdb254910fea8b91a0a5ae"},"READONLY_ACTUAL_ENDPOINT_INVERSE.json":{"bytes":23604,"sha256":"8d29169df0ea21f1521b7bb587352f9f92654cd57dabaf0d788d23b043b6bf17","git_blob":"1c5bf6307222ee047d1c0e600c2a1e3c144b31b6"},"READONLY_REQUEST_WHOLE_INVERSE.json":{"bytes":8764,"sha256":"27cfe7b5d170294a58525f2a33d87de37c00cdf2679b2c52740b2b8087bc269a","git_blob":"cdfe20048e05b913dc892fe1187327e32f239601"},"BINDING_FACT.json":{"bytes":9760,"sha256":"995f4b945889eb865f333cf1997e4c504fd14b2131b07af25da752bab7beb06b","git_blob":"3fa1f46ded67220d5afc4c65f6efec778b50e41e"},"RUN_READONLY_MACHINE.py":{"bytes":38872,"sha256":"8f2c752d90cee8386fea882603856461add274882eeae0e841d735dd8be550cf","git_blob":"bce1f11d630cc8f0ef64705f9c3a6e48452a955e"},"REPLAY_WRAPPER_WHOLE_INVERSE.json":{"bytes":114586,"sha256":"b4ed8b52acce5da092781d1fc61b501a764b29b316774a35abc91cccf8190bf4","git_blob":"f32646a425c0fe38a8e76c252049fce8432b0de8"},"REPLAY_REQUEST.ready.json":{"bytes":4999,"sha256":"92e1e9896cac5a6862fed353c2295e8e7fd8b2a191d75cc5a4586ff91c453c6b","git_blob":"c0f3b70f8de8154c9254b3431aa402bfc0e03ad0"},"REPLAY_LAUNCH.json":{"bytes":46763,"sha256":"c2598fe57ea35bf2f1d0094d974253ec9205cd6801091e7473322def8bb960b3","git_blob":"8bc17bb0ed48dc96f8b1e2195068ef4f97ef0044"},"MACHINE_START.raw.json":{"bytes":48410,"sha256":"5276403539f2307d0aae9a5008bef2d79090219f78d4f7c991656223e71ad19f","git_blob":"0f4a5af712f628ae2f5e040cd6797200d64d9ed8"},"MACHINE_STATUS.raw.json":{"bytes":730,"sha256":"ee20a4120cfcb0b4fcb02a7c9a479a3287578fddbf39d79a162609d889ac8f14","git_blob":"3507dce00116cffd0de3d0ab24fa7c44b1f615d2"},"MACHINE_STREAMS.raw.json":{"bytes":2570,"sha256":"31ab0949f4e02dc9f32663b112afb3614f38fa6d70bffd474fff8bee3eb2da5f","git_blob":"7982658e2feca894329c68bc5ec7d2f204a4ae4a"}},"native":{"bytes":16777216,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1/cold/heptatorch","sha256":"91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a"},"source_index":{"bytes":41581,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/SOURCE_INDEX.json","sha256":"31e41f6403b4076b6e5e92e569491c752b775bbc956811169fcd3ccf9cd98313"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"replay_request":{"bytes":4999,"sha256":"92e1e9896cac5a6862fed353c2295e8e7fd8b2a191d75cc5a4586ff91c453c6b"},"replay_launch":{"bytes":46763,"sha256":"c2598fe57ea35bf2f1d0094d974253ec9205cd6801091e7473322def8bb960b3"},"actual_report":{"bytes":248914,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-actual-v1/REPORT.json","sha256":"77ba47106000aea068db6ea3b9f5f583e50a44b5a7df47f16f72e78ec82324be"},"actual_proof":{"compressed":{"bytes":396368,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-actual-v1/COMPLETE64_MACHINE_STACK_PROOF.json.zlib","sha256":"ad25b5677a963cfa1dbdd75f31f59009042d0781bdcea95945700af1be2e1350"},"decoded":{"bytes":3910057,"sha256":"01c6a74652b0abd0531516b0952c4aac93978eb9b9495d85d262faa6866f89dc"}},"python_count":3,"transport":{"bytes":112808,"sha256":"ef438a95e39519941b2a3a9415430fc94e1ee895123fd01fbac5fa2a418574f5"},"compressed":{"bytes":84344,"sha256":"4c7a17d048f25a83376482437965aaf482f395defd7e7108a6d2a380b47bcd08"}}')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,b):
 need(str(PurePosixPath(name))==name and "/"not in name and name not in(".",".."),"fixed filename")
 p=ordinary(root/name)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"whole new control")
 return dict(path=str(p),**pin(b))
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
transport_raw=sys.stdin.buffer.read(FIXED["transport"]["bytes"]+1)
need(pin(transport_raw)==FIXED["transport"]and len(transport_raw)<=1048576,"entire fixed H stdin transport")
t=parse(transport_raw)
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.smallint-classify.readonly-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
q=parse(raw);need(q["schema"]=="r54.smallint-classify.readonly-machine.installation-bundle.v1"and len(q["files"])==q["file_count"]==15 and q["readonly_replay_executed"]is False,"all15 exact unexecuted readonly controls")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"])and sum(map(len,files.values()))==q["total_bytes"]and len(syntax)==FIXED["python_count"]==3,"closed15 complete controls and3 syntax checks")
req=parse(files["REPLAY_REQUEST.ready.json"]);launch=parse(files["REPLAY_LAUNCH.json"])
need(pin(files["REPLAY_REQUEST.ready.json"])==FIXED["replay_request"]and pin(files["REPLAY_LAUNCH.json"])==FIXED["replay_launch"],"whole readonly request and launch")
need(launch["stdin"].encode()==files["REPLAY_REQUEST.ready.json"]and launch["args"]==["-I","-S","-B","-c",files["RUN_READONLY_MACHINE.py"].decode()],"exact whole-source readonly replay launch")
fact=parse(files["BINDING_FACT.json"]);factory=parse(files["FACTORY_REQUEST.ready.json"])
need(req["ready"]is True and req["native"]==FIXED["native"]and req["source_index"]==FIXED["source_index"]and fact["original14_limits"]==FIXED["limits"]and len(FIXED["limits"])==14,"all14 original bounds and genuine source/native endpoint")
need(req["native"]["bytes"]==FIXED["limits"]["image_bytes"]==16777216 and req["execution"]==dict(cwd=str(Path(FIXED["root"]).parent),environment=dict(LC_ALL="C",PATH=""),wall_limit_seconds=600),"exact16MiB image and original reader execution profile")
need(launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==19 and launch["env"]=={}and launch["cwd"]==str(Path(FIXED["root"]).parent)and "cpu_quota_percent"not in launch,"unchanged600s4GiB readonly replay launch")
need(req["full_SOURCE_admission"]is None and req["numerical_qualification"]is None,"readonly machine-only scope")
for key,name in (("replay_controller","RUN_READONLY_MACHINE.py"),("wrapper_inverse","REPLAY_WRAPPER_WHOLE_INVERSE.json"),("factory","READONLY_BINDING_FACTORY.py"),("factory_request","FACTORY_REQUEST.ready.json"),("readonly","CURRENT_READONLY_MACHINE_BINDING.py"),("readonly_request","READONLY_REQUEST.ready.json")):
 need(req[key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete installed readonly dependency")
need(set(req["factory_outputs"])=={"CURRENT_READONLY_MACHINE_BINDING.py","READONLY_REQUEST.ready.json","READONLY_WHOLE_INVERSE.json","READONLY_ACTUAL_ENDPOINT_INVERSE.json","READONLY_REQUEST_WHOLE_INVERSE.json","BINDING_FACT.json"},"all6 original factory outputs")
for name,row in req["factory_outputs"].items():need(row==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"every factory output installed byte")
for key in ("start","status","streams"):
 name="MACHINE_"+key.upper()+".raw.json";need(factory["inputs"]["actual_"+key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete original actual machine receipt")
need(factory["ready"]is True and factory["job_id"]==q["original_machine_job"]=="1a2c61087e0-49c7-1f5aa"and fact["status"]=="PASS_GENUINE_MACHINE_RECORDS_AND_ARCHIVED_PROOF_BINDING_ONLY"and fact["readonly_physical_replay_executed"]is False and fact["full_SOURCE_admission"]is None,"genuine machine authority without readonly replay claim")
readonly=parse(files["READONLY_REQUEST.ready.json"])
need(readonly["actual_report"]==FIXED["actual_report"]and readonly["actual_proof"]==FIXED["actual_proof"]and readonly["native"]==req["native"]and readonly["source_index"]==req["source_index"],"exact new genuine report and whole proof binding")
need(factory["inputs"]["actual_report"]==readonly["actual_report"]and factory["complete_machine_proof"]==readonly["actual_proof"],"same factory and readonly actual proof")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw);original_transport=put(root,"ORIGINAL_TRANSPORT.json",transport_raw)
report=dict(schema="r54.smallint-classify.readonly-control-materialization.v1",status="PASS_EXACT15_READONLY_CONTROLS_AND3_SYNTAX_ONLY",files=written,original_bundle=bundle,original_transport=original_transport,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"},"closed15 readonly controls plus exact transport, original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
